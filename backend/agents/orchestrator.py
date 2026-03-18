"""
agents/orchestrator.py — LangGraph state machine wiring all agents together.

Pipeline flow for each category:
  detect_trends → [for each category] research → fact_check → write → generate_image → publish

State is a TypedDict tracked by LangGraph across all nodes.
"""

import asyncio
import logging
from typing import TypedDict, Annotated
from datetime import datetime

from langgraph.graph import StateGraph, END
import operator

from agents.trend_agent import detect_trending_categories
from agents.research_agent import research_topic
from agents.fact_checker import fact_check
from agents.writer_agent import write_news_article
from agents.image_agent import generate_news_image

logger = logging.getLogger(__name__)


# ── State definition ──────────────────────────────────────────────────────────
class PipelineState(TypedDict):
    # Detected categories from trend agent
    categories: list[dict]

    # Current category being processed
    current_category: dict

    # Research output (3 agent reports)
    research_reports: list[dict]

    # Fact-checked report
    fact_report: dict

    # Written article
    article: dict

    # Generated image URL
    image_url: str | None

    # Published news post IDs
    published_ids: Annotated[list[int], operator.add]

    # Errors per stage for debugging
    errors: Annotated[list[str], operator.add]


# ── Graph nodes ───────────────────────────────────────────────────────────────
async def node_detect_trends(state: PipelineState) -> dict:
    """Step 1: Detect top 5 trending categories."""
    try:
        categories = await detect_trending_categories()
        logger.info(f"  Trending: {[c['category'] for c in categories]}")
        return {"categories": categories}
    except Exception as e:
        logger.error(f"Trend detection node error: {e}")
        return {"categories": [], "errors": [f"trend_detection: {e}"]}


async def node_research(state: PipelineState) -> dict:
    """Step 2: Research the current category using 3 parallel agents."""
    category = state.get("current_category", {})
    topic = category.get("category", "")
    keywords = category.get("keywords", [])

    try:
        reports = await research_topic(topic, keywords)
        return {"research_reports": reports}
    except Exception as e:
        logger.error(f"Research node error: {e}")
        return {"research_reports": [], "errors": [f"research[{topic}]: {e}"]}


async def node_fact_check(state: PipelineState) -> dict:
    """Step 3: Cross-reference research reports."""
    category = state.get("current_category", {})
    topic = category.get("category", "")
    reports = state.get("research_reports", [])

    try:
        report = await fact_check(topic, reports)
        return {"fact_report": report}
    except Exception as e:
        logger.error(f"Fact check node error: {e}")
        return {"fact_report": {}, "errors": [f"fact_check[{topic}]: {e}"]}


async def node_write(state: PipelineState) -> dict:
    """Step 4: Write the news article."""
    category = state.get("current_category", {})
    topic = category.get("category", "")
    fact_report = state.get("fact_report", {})

    try:
        article = await write_news_article(topic, fact_report)
        return {"article": article}
    except Exception as e:
        logger.error(f"Write node error: {e}")
        return {"article": {"headline": topic, "summary": "", "citations": []}, "errors": [f"write[{topic}]: {e}"]}


async def node_quality_gate(state: PipelineState) -> dict:
    """Step 4.5: Check article quality before generating image."""
    from agents.publisher_agent import _passes_quality_check

    article = state.get("article", {})
    fact_report = state.get("fact_report", {})

    passes, reason = _passes_quality_check(article, fact_report)
    if not passes:
        logger.warning(f"⛔ Quality gate: skipping '{article.get('headline', '')}' — {reason}")
        return {"article": {**article, "_skip_publish": True}, "errors": [f"quality_gate: {reason}"]}

    return {}


async def node_generate_image(state: PipelineState) -> dict:
    """Step 5: Generate cover image via Gemini (skipped if quality gate fails)."""
    article = state.get("article", {})

    # Skip image generation for rejected articles
    if article.get("_skip_publish"):
        return {"image_url": None}

    category = state.get("current_category", {})

    try:
        image_url = await generate_news_image(
            headline=article.get("headline", ""),
            summary=article.get("summary", ""),
            category=category.get("category", ""),
        )
        return {"image_url": image_url}
    except Exception as e:
        logger.error(f"Image generation node error: {e}")
        return {"image_url": None, "errors": [f"image_gen: {e}"]}


# ── Build the graph ───────────────────────────────────────────────────────────
def build_single_category_graph() -> StateGraph:
    """
    Builds the LangGraph for processing a single category:
    research → fact_check → write → quality_gate → generate_image
    """
    graph = StateGraph(PipelineState)

    graph.add_node("research", node_research)
    graph.add_node("fact_check", node_fact_check)
    graph.add_node("write", node_write)
    graph.add_node("quality_gate", node_quality_gate)
    graph.add_node("generate_image", node_generate_image)

    graph.set_entry_point("research")
    graph.add_edge("research", "fact_check")
    graph.add_edge("fact_check", "write")
    graph.add_edge("write", "quality_gate")
    graph.add_edge("quality_gate", "generate_image")
    graph.add_edge("generate_image", END)

    return graph.compile()


# ── Main orchestrator entry point ─────────────────────────────────────────────
async def run_pipeline(db) -> dict:
    """
    Runs the full multi-agent news generation pipeline.
    
    1. Detects top 5 trending categories
    2. For each category: runs research → fact_check → write → image → publish
    3. Returns a summary of what was published

    Args:
        db: AsyncSession for database access (publisher agent uses it)
    """
    from agents.publisher_agent import publish_news

    start_time = datetime.now()
    logger.info("🚀 Starting Samachar AI pipeline...")

    # Step 1: Detect trends
    trend_state: PipelineState = {
        "categories": [],
        "current_category": {},
        "research_reports": [],
        "fact_report": {},
        "article": {},
        "image_url": None,
        "published_ids": [],
        "errors": [],
    }
    trend_result = await node_detect_trends(trend_state)
    categories = trend_result.get("categories", [])

    if not categories:
        logger.warning("No categories detected — aborting pipeline")
        return {"published": 0, "errors": ["No categories detected"]}

    # Step 2: Process each category through the sub-graph
    category_graph = build_single_category_graph()
    published_ids = []
    all_errors = []

    # Process categories in parallel (up to 3 at a time to avoid rate limits)
    semaphore = asyncio.Semaphore(3)

    async def process_category(category: dict):
        async with semaphore:
            logger.info(f"  🔄 Processing: {category['category']}")

            initial_state: PipelineState = {
                "categories": categories,
                "current_category": category,
                "research_reports": [],
                "fact_report": {},
                "article": {},
                "image_url": None,
                "published_ids": [],
                "errors": [],
            }

            try:
                result = await category_graph.ainvoke(initial_state)
                all_errors.extend(result.get("errors", []))

                # Step 3: Publish to database (skip if quality gate rejected)
                article = result.get("article", {})
                if article.get("_skip_publish"):
                    logger.info(f"  ⏭️ Skipped publishing: {article.get('headline', 'unknown')} (quality gate)")
                else:
                    news_post = await publish_news(
                        db,
                        category_info=category,
                        article=article,
                        image_url=result.get("image_url"),
                        fact_report=result.get("fact_report", {}),
                        research_reports=result.get("research_reports", []),
                    )

                    if news_post:
                        published_ids.append(news_post.id)

            except Exception as e:
                logger.error(f"Category pipeline failed ({category['category']}): {e}")
                all_errors.append(str(e))

    await asyncio.gather(*[process_category(cat) for cat in categories])

    elapsed = (datetime.now() - start_time).total_seconds()
    logger.info(f"✅ Pipeline complete — {len(published_ids)} articles published in {elapsed:.1f}s")

    return {
        "published": len(published_ids),
        "published_ids": published_ids,
        "categories_processed": [c["category"] for c in categories],
        "elapsed_seconds": elapsed,
        "errors": all_errors,
    }


# ── CLI test mode ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    import asyncio

    async def _test():
        """Quick smoke test — runs one pipeline cycle with a mock DB session."""
        from database import AsyncSessionLocal
        import models  # noqa — ensures all tables are imported

        async with AsyncSessionLocal() as db:
            result = await run_pipeline(db)
            print("\n=== Pipeline Result ===")
            import json
            print(json.dumps(result, indent=2))

    asyncio.run(_test())
