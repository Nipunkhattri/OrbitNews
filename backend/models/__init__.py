"""
models/__init__.py — Exports all ORM models so they're registered with Base.
Import this module before calling create_all_tables() so SQLAlchemy finds all tables.
"""

from models.category import Category       # noqa: F401
from models.news import NewsPost           # noqa: F401
