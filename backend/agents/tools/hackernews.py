"""
agents/tools/hackernews.py — Hacker News top stories via official Firebase API.
No API key required.
"""

import asyncio
import logging
import httpx

logger = logging.getLogger(__name__)

HN_TOP_STORIES = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{id}.json"


async def get_hn_top_stories(limit: int = 10) -> list[dict]:
    """
    Fetches top N Hacker News stories with title, URL, score, and comment count.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            resp = await client.get(HN_TOP_STORIES)
            story_ids = resp.json()[:limit]
        except Exception as e:
            logger.error(f"HN top stories fetch failed: {e}")
            return []

        tasks = [client.get(HN_ITEM.format(id=sid)) for sid in story_ids]
        responses = await asyncio.gather(*tasks, return_exceptions=True)

    stories = []
    for resp in responses:
        if isinstance(resp, Exception):
            continue
        try:
            item = resp.json()
            if item and item.get("type") == "story" and item.get("url"):
                stories.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "score": item.get("score", 0),
                    "num_comments": item.get("descendants", 0),
                    "author": item.get("by", ""),
                    "source": "Hacker News",
                })
        except Exception as e:
            logger.warning(f"HN item parse error: {e}")

    return sorted(stories, key=lambda x: x["score"], reverse=True)
