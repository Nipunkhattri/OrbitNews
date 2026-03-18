"""
agents/publisher_agent.py — Persists the final news article to the database.

Takes all pipeline outputs (headline, summary, image_url, citations, category, confidence)
and creates a NewsPost record + updates category trending score.

Includes a quality gate to reject garbage/placeholder articles.
"""

import logging
import re
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models.news import NewsPost
from models.category import Category

logger = logging.getLogger(__name__)

# Patterns that indicate a garbage/placeholder article
REJECT_PATTERNS = [
    r"^no\s+(widely|strongly|currently)\s+verified",
    r"^no\s+.*available",
    r"^not\s+available",
    r"^unavailable",
    r"^untitled$",
    r"^no\s+news",
    r"sources?\s+limited$",
]


def _passes_quality_check(article: dict, fact_report: dict) -> tuple[bool, str]:
    """
    Returns (passes, reason) — checks if article is worth publishing.
    Rejects garbage/placeholder articles before they reach the database.
    """
    headline = article.get("headline", "").strip()
    summary = article.get("summary", "").strip()
    confidence = fact_report.get("confidence_score", 0.0)

    # Reject empty content
    if not headline or not summary:
        return False, "empty headline or summary"

    # Reject very short summaries (< 50 chars means something went wrong)
    if len(summary) < 50:
        return False, f"summary too short ({len(summary)} chars)"

    # Reject placeholder/negative headlines
    headline_lower = headline.lower()
    for pattern in REJECT_PATTERNS:
        if re.search(pattern, headline_lower):
            return False, f"placeholder headline matches reject pattern: '{headline}'"

    # Reject zero-confidence articles with no facts
    verified_facts = fact_report.get("verified_facts", [])
    single_facts = fact_report.get("single_source_facts", [])
    if confidence < 0.15 and not verified_facts and not single_facts:
        return False, f"confidence too low ({confidence}) with no facts"

    return True, "ok"


async def publish_news(
    db: AsyncSession,
    *,
    category_info: dict,        # {category, slug, trending_score, keywords}
    article: dict,              # {headline, summary, citations}
    image_url: str | None,
    fact_report: dict,          # {confidence_score, key_entities, ...}
    research_reports: list[dict],
) -> NewsPost | None:
    """
    Persists the fully processed news article to the database.
    Returns the created NewsPost, or None on failure or quality rejection.
    """
    # ── Quality gate ──
    passes, reason = _passes_quality_check(article, fact_report)
    if not passes:
        logger.warning(f"⛔ Quality gate rejected article: {reason} — headline: '{article.get('headline', '')}'")
        return None

    logger.info(f"📰 Publishing: {article.get('headline', '')}")

    try:
        # Upsert category
        category = await _get_or_create_category(db, category_info)

        # Build AI metadata for debugging/audit
        ai_metadata = {
            "confidence_score": fact_report.get("confidence_score", 0.0),
            "key_entities": fact_report.get("key_entities", []),
            "research_sources": [r.get("source") for r in research_reports],
            "verified_facts_count": len(fact_report.get("verified_facts", [])),
            "single_source_facts_count": len(fact_report.get("single_source_facts", [])),
        }

        news_post = NewsPost(
            title=article.get("headline", "Untitled"),
            summary=article.get("summary", ""),
            image_url=image_url,
            sources=article.get("citations", []),
            category_id=category.id if category else None,
            ai_metadata=ai_metadata,
        )
        db.add(news_post)
        await db.commit()
        await db.refresh(news_post)

        logger.info(f"✅ Published NewsPost id={news_post.id}: {news_post.title}")
        return news_post

    except Exception as e:
        logger.error(f"Publisher failed: {e}")
        await db.rollback()
        return None


async def _get_or_create_category(db: AsyncSession, category_info: dict) -> Category | None:
    """Gets existing category or creates a new one, updates trending score."""
    slug = category_info.get("slug", "")
    if not slug:
        return None

    result = await db.execute(select(Category).where(Category.slug == slug))
    category = result.scalars().first()

    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)

    if category:
        # Update trending score
        category.trending_score = category_info.get("trending_score", category.trending_score)
        category.last_detected_at = now
    else:
        category = Category(
            name=category_info.get("category", slug),
            slug=slug,
            trending_score=category_info.get("trending_score", 5.0),
            last_detected_at=now,
        )
        db.add(category)

    await db.flush()  # Get ID without committing
    return category
