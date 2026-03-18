"""
agents/research_agent.py — Multi-source research for a given topic.

Runs 3 parallel research agents, each querying different source pools:
  Agent A: Web search (Tavily/DuckDuckGo)
  Agent B: RSS feeds (Reuters, AP, BBC, etc.)
  Agent C: Social + aggregators (Reddit, HackerNews, Google News)
"""

import asyncio
import json
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from agents.tools.web_search import search_web
from agents.tools.rss_reader import get_rss_news
from agents.tools.reddit_trending import get_reddit_trending
from agents.tools.hackernews import get_hn_top_stories
from agents.tools.google_news import get_google_news
from agents.tools.twitter_trending import get_twitter_trending

logger = logging.getLogger(__name__)

RESEARCH_SYSTEM_PROMPT = """You are a research agent gathering information about a specific news topic.
You will receive raw search results and your job is to extract the key facts, claims, and information.

Return a JSON object with:
- "facts": list of key factual claims (strings)
- "source_urls": list of URLs from the search results
- "key_entities": list of key people/organizations/places mentioned
- "summary": 2-3 sentence summary of the raw information
- "confidence": float 0-1, how confident you are in the information quality

Return ONLY the JSON object, no other text."""


async def _agent_a_web_search(topic: str, keywords: list[str]) -> dict:
    """Agent A: Web search via Tavily/DuckDuckGo."""
    query = f"{topic} {' '.join(keywords[:2])}"
    results = await search_web(query, max_results=5)

    content = "\n\n".join([
        f"Title: {r.get('title', '')}\nURL: {r.get('url', '')}\nContent: {r.get('content', '')}"
        for r in results
    ])

    return await _summarize_research("Web Search", content, topic)


async def _agent_b_rss(topic: str, keywords: list[str]) -> dict:
    """Agent B: RSS feeds from major news outlets."""
    # Use the full topic + first keyword for better matching
    filter_str = " ".join([topic] + keywords[:2])
    items = await get_rss_news(topic_filter=filter_str)

    content = "\n\n".join([
        f"Title: {item['title']}\nSource: {item['source']}\nURL: {item['url']}\nSummary: {item['summary']}"
        for item in items[:10]
    ])

    return await _summarize_research("RSS Feeds", content, topic)


async def _agent_c_social(topic: str, keywords: list[str]) -> dict:
    """Agent C: Social aggregators — Reddit, HN, Google News, News RSS."""
    kw = " ".join([topic] + keywords[:1])

    reddit, hn, gnews, twitter = await asyncio.gather(
        get_reddit_trending(),
        get_hn_top_stories(limit=5),
        get_google_news(query=kw, max_items=5),
        get_twitter_trending(
            query=kw,
            max_items=10,
            bearer_token=settings.twitter_bearer_token or None,
        ),
    )

    items = reddit[:5] + hn[:5] + gnews[:5] + twitter[:5]
    content = "\n\n".join([
        f"Title: {item.get('title', '')}\nURL: {item.get('url', '')}\nSource: {item.get('source', '')}"
        for item in items
    ])

    return await _summarize_research("Social/Aggregators", content, topic)


async def _summarize_research(source_name: str, raw_content: str, topic: str) -> dict:
    """Uses GPT-5.2 to extract structured facts from raw search results."""
    if not raw_content.strip():
        return {"facts": [], "source_urls": [], "key_entities": [], "summary": "", "confidence": 0.0, "source": source_name}

    for attempt in range(3):
        try:
            llm = ChatOpenAI(
                model="gpt-5.2",
                api_key=settings.openai_api_key,
                max_tokens=1500,
                temperature=0.2,
            )

            response = await llm.ainvoke([
                SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
                HumanMessage(content=f"Topic: {topic}\n\nRaw search results:\n\n{raw_content[:4000]}"),
            ])

            content = response.content.strip()
            if not content:
                logger.warning(f"Empty LLM response for {source_name} (attempt {attempt + 1}/3)")
                if attempt < 2:
                    await asyncio.sleep(1 * (attempt + 1))
                    continue
                raise ValueError("Empty LLM response after 3 attempts")

            # Strip markdown code fences
            if "```" in content:
                parts = content.split("```")
                if len(parts) >= 2:
                    content = parts[1]
                    if content.startswith("json"):
                        content = content[4:]
                    content = content.strip()

            result = json.loads(content)
            result["source"] = source_name
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Research agent ({source_name}) JSON parse error (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue
        except Exception as e:
            logger.error(f"Research agent ({source_name}) summarization failed (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue

    # Final fallback: return raw content snippet as summary
    return {"facts": [], "source_urls": [], "key_entities": [], "summary": raw_content[:500], "confidence": 0.3, "source": source_name}


async def research_topic(topic: str, keywords: list[str]) -> list[dict]:
    """
    Runs all 3 research agents in parallel.
    Returns list of 3 research reports.
    """
    logger.info(f"🔬 Researching topic: {topic}")
    reports = await asyncio.gather(
        _agent_a_web_search(topic, keywords),
        _agent_b_rss(topic, keywords),
        _agent_c_social(topic, keywords),
        return_exceptions=True,
    )

    # Filter out exceptions
    valid = []
    for r in reports:
        if isinstance(r, Exception):
            logger.error(f"Research agent failed: {r}")
        else:
            valid.append(r)

    return valid
