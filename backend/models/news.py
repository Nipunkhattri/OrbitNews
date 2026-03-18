"""
models/news.py — NewsPost model representing an AI-generated news article.
"""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Text, Integer, Float, DateTime, JSON, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class NewsPost(Base):
    __tablename__ = "news_post"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(512), nullable=False)

    # AI-generated summary (200-300 words)
    summary: Mapped[str] = mapped_column(Text, nullable=False)

    # Path or URL to the Gemini-generated cover image
    image_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    # JSON array of citation URLs: ["https://...", "https://..."]
    sources: Mapped[Optional[list]] = mapped_column(JSON, default=list)

    # FK to category
    category_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("category.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Engagement counters
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    view_count: Mapped[int] = mapped_column(Integer, default=0)

    # AI pipeline metadata (which agents ran, confidence, processing time)
    ai_metadata: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    # Relationships
    category: Mapped[Optional["Category"]] = relationship(  # type: ignore[name-defined]
        "Category", back_populates="news_posts", lazy="joined"
    )
