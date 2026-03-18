"""
agents/writer_agent.py — Generates the final news summary and headline.

Uses GPT-5.2 to write a clean, engaging news article (200-300 words)
from the fact-checked report.
"""

import logging
import json
import asyncio
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings

logger = logging.getLogger(__name__)

WRITER_PROMPT = """You are a professional news writer for a popular news app. You will receive 
verified facts about a news topic and your job is to write a clean, engaging news article.

Requirements:
- Write 200-300 words in clear, accessible language
- Start with the most important fact (inverted pyramid style)
- Include key entities (people, organizations, places)
- Be neutral and objective — no opinion
- Use active voice
- Write a compelling headline (max 12 words)
- IMPORTANT: Only write articles about real, verified events. If the facts are insufficient to write a meaningful article, still write the best possible article from the available information.

Return a JSON object with:
- "headline": compelling title string (max 12 words)
- "summary": the 200-300 word news article
- "citations": list of the 3-5 best source URLs from the provided sources

Return ONLY the JSON object."""


async def write_news_article(topic: str, fact_report: dict) -> dict:
    """
    Takes a fact-checked report and generates the final news article.
    """
    logger.info(f"✍️ Writing article: {topic}")

    facts_text = "\n".join(f"- {f}" for f in fact_report.get("verified_facts", []))
    single_facts = "\n".join(f"- {f}" for f in fact_report.get("single_source_facts", []))
    sources_text = "\n".join(fact_report.get("best_sources", []))

    prompt = f"""Topic: {topic}

Verified Facts (confirmed by multiple sources):
{facts_text if facts_text else "No strongly verified facts — use single-source facts below."}

Additional Facts (single source):
{single_facts if single_facts else "None"}

Available citation URLs:
{sources_text if sources_text else "None"}

Confidence Score: {fact_report.get('confidence_score', 0.5)}"""

    for attempt in range(3):
        try:
            llm = ChatOpenAI(
                model="gpt-5.2",
                api_key=settings.openai_api_key,
                max_tokens=1500,
                temperature=0.4,
            )

            response = await llm.ainvoke([
                SystemMessage(content=WRITER_PROMPT),
                HumanMessage(content=prompt),
            ])

            content = response.content.strip()
            if not content:
                logger.warning(f"Empty LLM response for writer (attempt {attempt + 1}/3)")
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
            logger.info(f"✅ Article written: {result.get('headline', topic)}")
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Writer agent JSON parse error (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue
        except Exception as e:
            logger.error(f"Writer agent failed (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue

    return {
        "headline": topic,
        "summary": " ".join(fact_report.get("verified_facts", [])[:5]),
        "citations": fact_report.get("best_sources", [])[:3],
    }
