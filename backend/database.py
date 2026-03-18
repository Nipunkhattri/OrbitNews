"""
database.py — Async SQLAlchemy engine, session factory, and Base model.
All models import Base from here.
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from config import settings


# ── Declarative base for all ORM models ───────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ── Engine ────────────────────────────────────────────────────────────────────
engine = create_async_engine(
    settings.database_url,
    echo=False,  # Set True during development to log SQL queries
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
)

# ── Session factory ───────────────────────────────────────────────────────────
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ── Dependency — use in FastAPI route handlers ────────────────────────────────
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


# ── Create all tables (called on startup) ─────────────────────────────────────
async def create_all_tables():
    """Creates all tables defined via Base subclasses. Safe to run multiple times."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
