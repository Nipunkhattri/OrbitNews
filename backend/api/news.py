"""
api/news.py — News feed, detail, trending, and interaction endpoints.
All endpoints are fully public (no authentication).
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from services import news_service
from schemas.news import NewsCard, NewsDetail, NewsFeedResponse, LikeResponse, CategoryResponse

router = APIRouter(prefix="/news", tags=["news"])


@router.get("/feed", response_model=NewsFeedResponse)
async def get_feed(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    category_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Returns the news feed sorted by recency, optionally filtered by category."""
    posts, total = await news_service.get_feed(db, page=page, limit=limit, category_id=category_id)

    items = [NewsCard.model_validate(p) for p in posts]

    return NewsFeedResponse(
        items=items,
        total=total,
        page=page,
        limit=limit,
        has_more=(page * limit) < total,
    )


@router.get("/trending", response_model=list[NewsCard])
async def get_trending(
    db: AsyncSession = Depends(get_db),
):
    """Top news from last 24 hours by engagement."""
    posts = await news_service.get_trending(db)
    return [NewsCard.model_validate(p) for p in posts]


@router.get("/categories", response_model=list[CategoryResponse])
async def get_categories(db: AsyncSession = Depends(get_db)):
    """All AI-detected trending categories."""
    cats = await news_service.get_categories(db)
    return [CategoryResponse.model_validate(c) for c in cats]


@router.get("/search", response_model=list[NewsCard])
async def search_news(
    q: str = Query("", min_length=0),
    db: AsyncSession = Depends(get_db),
):
    """Search news articles by title or summary (case-insensitive)."""
    posts = await news_service.search_news(db, query=q)
    return [NewsCard.model_validate(p) for p in posts]


@router.get("/{news_id}", response_model=NewsDetail)
async def get_news_detail(
    news_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Full news article detail. Increments view count."""
    post = await news_service.get_news_by_id(db, news_id)
    if not post:
        raise HTTPException(status_code=404, detail="News post not found")

    await news_service.record_view(db, news_id)

    return NewsDetail.model_validate(post)


@router.post("/{news_id}/like", response_model=LikeResponse)
async def like_news(
    news_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Increment like count on a news post."""
    post = await news_service.get_news_by_id(db, news_id)
    if not post:
        raise HTTPException(status_code=404, detail="News post not found")

    like_count = await news_service.add_like(db, news_id)

    return LikeResponse(liked=True, like_count=like_count)
