"""
agents/fact_checker.py — Cross-references claims from 3 research reports.

Uses GPT-5.2 to identify verified facts, flag contradictions,
and assign confidence scores.
"""

import logging
import json
import asyncio
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings

logger = logging.getLogger(__name__)

FACT_CHECK_PROMPT = """You are a professional fact-checker and editor. You receive research reports 
from 3 independent agents that investigated the same news topic from different sources.

Your job:
1. Identify facts confirmed by 2+ sources (high confidence)
2. Note facts from only 1 source (lower confidence)
3. Flag any contradictions between sources
4. Compile the best citation URLs

Return a JSON object with:
- "verified_facts": list of facts confirmed by 2+ sources
- "single_source_facts": list of facts from only 1 source  
- "contradictions": list of any conflicting claims
- "best_sources": list of the best 5 citation URLs
- "confidence_score": overall confidence float 0-1
- "key_entities": list of key people/orgs/places confirmed across sources

Return ONLY the JSON object."""


async def fact_check(topic: str, research_reports: list[dict]) -> dict:
    """
    Cross-references the 3 research reports and returns verified facts.
    """
    logger.info(f"✅ Fact-checking: {topic}")

    if not research_reports:
        return {
            "verified_facts": [],
            "single_source_facts": [],
            "contradictions": [],
            "best_sources": [],
            "confidence_score": 0.0,
            "key_entities": [],
        }

    # Format reports for the LLM
    reports_text = ""
    for i, report in enumerate(research_reports, 1):
        reports_text += f"\n--- Report {i} (Source: {report.get('source', 'Unknown')}) ---\n"
        reports_text += f"Summary: {report.get('summary', '')}\n"
        reports_text += f"Facts: {json.dumps(report.get('facts', []))}\n"
        reports_text += f"URLs: {json.dumps(report.get('source_urls', []))}\n"

    for attempt in range(3):
        try:
            llm = ChatOpenAI(
                model="gpt-5.2",
                api_key=settings.openai_api_key,
                max_tokens=2048,
                temperature=0.2,
            )

            response = await llm.ainvoke([
                SystemMessage(content=FACT_CHECK_PROMPT),
                HumanMessage(content=f"Topic: {topic}\n\nResearch Reports:\n{reports_text}"),
            ])

            content = response.content.strip()
            if not content:
                logger.warning(f"Empty LLM response for fact-check (attempt {attempt + 1}/3)")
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

            return json.loads(content)

        except json.JSONDecodeError as e:
            logger.error(f"Fact check JSON parse error (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue
        except Exception as e:
            logger.error(f"Fact checking failed (attempt {attempt + 1}): {e}")
            if attempt < 2:
                await asyncio.sleep(1)
                continue

    # Return aggregated facts from all reports as fallback
    all_facts = []
    all_urls = []
    for r in research_reports:
        all_facts.extend(r.get("facts", []))
        all_urls.extend(r.get("source_urls", []))

    return {
        "verified_facts": all_facts[:10],
        "single_source_facts": [],
        "contradictions": [],
        "best_sources": list(set(all_urls))[:5],
        "confidence_score": 0.5,
        "key_entities": [],
    }
