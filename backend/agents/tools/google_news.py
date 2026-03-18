"""
agents/tools/google_news.py — Google News RSS scraper.

Uses feedparser on Google News RSS URL — no API key required.
"""

import asyncio
import logging
import feedparser

logger = logging.getLogger(__name__)

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
GOOGLE_NEWS_TOP = "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"


def _fetch_google_news(query: str | None = None, max_items: int = 10) -> list[dict]:
    url = GOOGLE_NEWS_RSS.format(query=query.replace(" ", "+")) if query else GOOGLE_NEWS_TOP
    try:
        d = feedparser.parse(url)
        items = []
        for entry in d.entries[:max_items]:
            items.append({
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "published": entry.get("published", ""),
                "source": "Google News",
            })
        return items
    except Exception as e:
        logger.error(f"Google News fetch failed: {e}")
        return []


async def get_google_news(query: str | None = None, max_items: int = 10) -> list[dict]:
    """Async wrapper around feedparser Google News RSS fetch."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _fetch_google_news, query, max_items)
