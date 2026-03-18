"""
models/category.py — News category model.
Categories are dynamically detected by the trend agent.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Float, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    # AI-computed score based on search volume / social activity
    trending_score: Mapped[float] = mapped_column(Float, default=0.0)
    last_detected_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationship
    news_posts: Mapped[list["NewsPost"]] = relationship(  # type: ignore[name-defined]
        "NewsPost", back_populates="category", lazy="select"
    )
