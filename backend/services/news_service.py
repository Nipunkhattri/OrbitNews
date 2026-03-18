"""
services/news_service.py — Feed retrieval and engagement counters.
All operations are public and anonymous.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload

from models.news import NewsPost
from models.category import Category


async def get_feed(
    db: AsyncSession,
    page: int = 1,
    limit: int = 10,
    category_id: int | None = None,
) -> tuple[list[NewsPost], int]:
    """
    Returns paginated news posts ordered by recency.
    Optionally filtered by category.
    """
    offset = (page - 1) * limit

    q = select(NewsPost).options(joinedload(NewsPost.category)).order_by(NewsPost.created_at.desc())
    cnt_q = select(func.count()).select_from(NewsPost)

    if category_id:
        q = q.where(NewsPost.category_id == category_id)
        cnt_q = cnt_q.where(NewsPost.category_id == category_id)

    total_result = await db.scalar(cnt_q)
    result = await db.execute(q.offset(offset).limit(limit))
    posts = result.scalars().all()

    return list(posts), total_result or 0


async def get_news_by_id(db: AsyncSession, news_id: int) -> NewsPost | None:
    result = await db.execute(
        select(NewsPost).options(joinedload(NewsPost.category)).where(NewsPost.id == news_id)
    )
    return result.scalars().first()


async def add_like(db: AsyncSession, news_id: int) -> int:
    """Increment like_count on a news post. Returns the new count."""
    post = await db.get(NewsPost, news_id)
    if not post:
        return 0
    post.like_count += 1
    await db.commit()
    await db.refresh(post)
    return post.like_count


async def record_view(db: AsyncSession, news_id: int) -> None:
    """Increment view_count on a news post."""
    post = await db.get(NewsPost, news_id)
    if not post:
        return
    post.view_count += 1
    await db.commit()


async def get_trending(db: AsyncSession, limit: int = 10) -> list[NewsPost]:
    """Returns most-liked news from the last 2 days. Falls back to all-time top if none found."""
    from datetime import datetime, timedelta, timezone
    cutoff = datetime.now(timezone.utc) - timedelta(days=2)

    result = await db.execute(
        select(NewsPost)
        .options(joinedload(NewsPost.category))
        .where(NewsPost.created_at >= cutoff)
        .order_by(NewsPost.like_count.desc(), NewsPost.view_count.desc())
        .limit(limit)
    )
    posts = list(result.scalars().all())

    if not posts:
        result = await db.execute(
            select(NewsPost)
            .options(joinedload(NewsPost.category))
            .order_by(NewsPost.like_count.desc(), NewsPost.view_count.desc(), NewsPost.created_at.desc())
            .limit(limit)
        )
        posts = list(result.scalars().all())

    return posts


async def get_categories(db: AsyncSession) -> list[Category]:
    result = await db.execute(
        select(Category).order_by(Category.trending_score.desc())
    )
    return list(result.scalars().all())


async def search_news(db: AsyncSession, query: str, limit: int = 10) -> list[NewsPost]:
    """Full-text search on title and summary (case-insensitive)."""
    from sqlalchemy import or_
    q = query.strip()
    if not q:
        return []
    pattern = f"%{q}%"
    result = await db.execute(
        select(NewsPost)
        .options(joinedload(NewsPost.category))
        .where(
            or_(
                NewsPost.title.ilike(pattern),
                NewsPost.summary.ilike(pattern),
            )
        )
        .order_by(NewsPost.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())

