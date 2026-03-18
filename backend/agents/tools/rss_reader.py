"""
agents/tools/rss_reader.py — RSS/Atom feed parser using feedparser.

Pre-configured with major news RSS feeds (global + India).
Fetches n latest items per feed with improved topic filtering.
"""

import asyncio
import logging
import feedparser

logger = logging.getLogger(__name__)

# Major RSS feeds — global + India-centric outlets
DEFAULT_FEEDS = [
    # Global
    "https://feeds.reuters.com/reuters/topNews",
    "https://rss.ap.org/APNewsTop25",
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://www.aljazeera.com/xml/rss/all.xml",
    "https://feeds.npr.org/1001/rss.xml",
    "https://www.theguardian.com/world/rss",
    "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
    "https://rss.cnn.com/rss/edition.rss",
    # India
    "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
    "https://www.thehindu.com/news/feeder/default.rss",
    "https://indianexpress.com/feed/",
    "https://feeds.feedburner.com/ndtvnews-top-stories",
]


def _parse_feed(url: str, max_items: int = 5) -> list[dict]:
    """Synchronous feedparser call — runs in thread executor."""
    try:
        d = feedparser.parse(url)
        items = []
        for entry in d.entries[:max_items]:
            items.append({
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "published": entry.get("published", ""),
                "source": d.feed.get("title", url),
            })
        return items
    except Exception as e:
        logger.warning(f"RSS feed failed ({url}): {e}")
        return []


async def get_rss_news(
    feeds: list[str] | None = None,
    max_items_per_feed: int = 5,
    topic_filter: str | None = None,
) -> list[dict]:
    """
    Fetches latest news from all configured RSS feeds in parallel.
    Uses fuzzy multi-keyword matching for topic filtering.
    Falls back to returning top unfiltered items if filtering yields 0 results.
    """
    feeds = feeds or DEFAULT_FEEDS
    loop = asyncio.get_event_loop()

    tasks = [
        loop.run_in_executor(None, _parse_feed, url, max_items_per_feed)
        for url in feeds
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_items: list[dict] = []
    for r in results:
        if isinstance(r, list):
            all_items.extend(r)

    if topic_filter:
        # Fuzzy multi-keyword matching: split topic into words, match any word ≥3 chars
        keywords = [kw.lower() for kw in topic_filter.split() if len(kw) >= 3]
        if keywords:
            filtered = [
                item for item in all_items
                if any(
                    kw in item["title"].lower() or kw in item["summary"].lower()
                    for kw in keywords
                )
            ]
            if filtered:
                return filtered
            # If strict filtering returns nothing, return top unfiltered items
            logger.info(f"RSS topic filter '{topic_filter}' matched 0 items — returning top {min(15, len(all_items))} unfiltered")

    return all_items[:15]
