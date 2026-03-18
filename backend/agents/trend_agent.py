"""
agents/trend_agent.py — Discovers top 5 trending news categories.

Uses Google News, Reddit, HackerNews, and news RSS to collect headlines.
GPT-5.2 analyzes them to determine top trending themes.
"""

import logging
import asyncio
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from agents.tools.google_news import get_google_news
from agents.tools.reddit_trending import get_reddit_trending
from agents.tools.hackernews import get_hn_top_stories
from agents.tools.twitter_trending import get_twitter_trending

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a news trend analyst. You will receive a list of recent headlines from 
multiple sources (Google News, Reddit, Hacker News, News RSS). Analyze them and identify the TOP 5 trending 
news categories/themes happening right now.

IMPORTANT: Category names MUST be SHORT — 1-2 words maximum. Use simple labels like:
  Tech, Business, World, Sports, Health, Science, Politics, Finance, Cricket, Entertainment
Do NOT use long descriptive names like "U.S.-Iran Conflict & Gulf Security". Keep it SHORT.

Return ONLY a JSON array of 5 objects, each with:
- "category": short 1-2 word category name (e.g. "Tech", "Business", "World")
- "slug": URL-friendly slug (e.g. "tech", "business")
- "keywords": list of 3-5 search keywords for this topic
- "trending_score": float 0-10 representing how much this topic is trending

Example:
[
  {"category": "Tech", "slug": "tech", "keywords": ["AI", "ChatGPT", "startup"], "trending_score": 9.2},
  {"category": "World", "slug": "world", "keywords": ["war", "conflict", "diplomacy"], "trending_score": 8.5},
  {"category": "Business", "slug": "business", "keywords": ["stocks", "economy", "trade"], "trending_score": 7.8}
]

Return ONLY the JSON array, no other text."""


async def detect_trending_categories() -> list[dict]:
    """
    Fetches headlines from multiple sources and uses GPT-5.2 to identify
    the top 5 trending news categories.
    """
    logger.info("🔍 Detecting trending categories...")

    # Gather headlines from all sources in parallel
    google_news, reddit_posts, hn_stories, twitter_posts = await asyncio.gather(
        get_google_news(max_items=15),
        get_reddit_trending(limit=10),
        get_hn_top_stories(limit=10),
        get_twitter_trending(
            max_items=15,
            bearer_token=settings.twitter_bearer_token or None,
        ),
    )

    # Build a list of all headlines
    headlines = []
    for item in google_news:
        headlines.append(f"[Google News] {item['title']}")
    for item in reddit_posts:
        headlines.append(f"[Reddit/{item['subreddit']}] {item['title']}")
    for item in hn_stories:
        headlines.append(f"[HackerNews] {item['title']}")
    for item in twitter_posts:
        headlines.append(f"[News] {item['title']}")

    if not headlines:
        logger.warning("No headlines collected — returning default categories")
        return _default_categories()

    headlines_text = "\n".join(headlines[:50])  # Cap to avoid token overflow

    # Use GPT-5.2 to analyze with retry logic
    for attempt in range(3):
        try:
            llm = ChatOpenAI(
                model="gpt-5.2",
                api_key=settings.openai_api_key,
                max_tokens=2048,
                temperature=0.3,
            )

            response = await llm.ainvoke([
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=f"Here are today's headlines:\n\n{headlines_text}"),
            ])

            content = response.content.strip()
            if not content:
                logger.warning(f"Empty LLM response on attempt {attempt + 1}/3")
                if attempt < 2:
                    await asyncio.sleep(1 * (attempt + 1))
                    continue
                raise ValueError("Empty LLM response after 3 attempts")

            # Strip markdown code fences if model wrapped in ```json ... ```
            if "```" in content:
                parts = content.split("```")
                if len(parts) >= 2:
                    content = parts[1]
                    if content.startswith("json"):
                        content = content[4:]
                    content = content.strip()

            categories = json.loads(content)
            logger.info(f"✅ Detected {len(categories)} trending categories")
            return categories

        except json.JSONDecodeError as e:
            logger.error(f"Trend detection JSON parse error (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue
        except Exception as e:
            logger.error(f"Trend detection failed (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue

    logger.warning("All trend detection attempts failed — using defaults")
    return _default_categories()


def _default_categories() -> list[dict]:
    """Fallback categories if AI trend detection fails."""
    return [
        {"category": "Tech", "slug": "tech", "keywords": ["AI", "tech", "startup", "software", "cybersecurity"], "trending_score": 8.0},
        {"category": "World", "slug": "world", "keywords": ["international", "global", "geopolitics", "conflict", "diplomacy"], "trending_score": 7.5},
        {"category": "Business", "slug": "business", "keywords": ["economy", "markets", "finance", "stocks", "trade"], "trending_score": 7.0},
        {"category": "Science", "slug": "science", "keywords": ["research", "discovery", "space", "climate", "physics"], "trending_score": 6.5},
        {"category": "India", "slug": "india", "keywords": ["India", "cricket", "Bollywood", "Modi", "economy"], "trending_score": 6.0},
    ]
