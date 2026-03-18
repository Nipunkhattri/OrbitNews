"""
schemas/news.py — Pydantic schemas for news API endpoints.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CategoryResponse(BaseModel):
    id: int
    name: str
    slug: str
    trending_score: float

    model_config = {"from_attributes": True}


class NewsCard(BaseModel):
    """Compact news item for the feed list."""
    id: int
    title: str
    summary: str
    image_url: Optional[str] = None
    like_count: int
    view_count: int
    created_at: datetime
    category: Optional[CategoryResponse] = None

    model_config = {"from_attributes": True}


class NewsDetail(NewsCard):
    """Full news article with sources and AI metadata."""
    sources: Optional[list[str]] = None
    ai_metadata: Optional[dict] = None


class NewsFeedResponse(BaseModel):
    """Paginated feed response."""
    items: list[NewsCard]
    total: int
    page: int
    limit: int
    has_more: bool


class LikeResponse(BaseModel):
    liked: bool
    like_count: int
