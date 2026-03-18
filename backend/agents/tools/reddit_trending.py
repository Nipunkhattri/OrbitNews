"""
agents/tools/reddit_trending.py — Reddit trending topics via public JSON API.

Uses Reddit's public .json endpoint — no API key needed.
Includes India-relevant subreddits for broader coverage.
"""

import asyncio
import logging
import httpx

logger = logging.getLogger(__name__)

SUBREDDITS_FOR_TRENDS = [
    "worldnews", "news", "technology", "science",
    "business", "politics", "sports",
    # India-relevant
    "india", "Cricket", "IndiaTech",
]


async def get_reddit_trending(
    subreddits: list[str] | None = None,
    limit: int = 5,
) -> list[dict]:
    """
    Fetches top posts from given subreddits using Reddit's public JSON API.
    Returns list of {title, url, subreddit, score, num_comments}.
    """
    subreddits = subreddits or SUBREDDITS_FOR_TRENDS
    results = []

    async with httpx.AsyncClient(
        timeout=10,
        headers={"User-Agent": "SamacharBot/1.0"},
        follow_redirects=True,
    ) as client:
        tasks = []
        for sub in subreddits:
            tasks.append(
                client.get(f"https://www.reddit.com/r/{sub}/hot.json?limit={limit}")
            )

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        for resp in responses:
            if isinstance(resp, Exception):
                continue
            try:
                data = resp.json()
                for post in data.get("data", {}).get("children", []):
                    d = post.get("data", {})
                    if not d.get("stickied"):
                        results.append({
                            "title": d.get("title", ""),
                            "url": d.get("url", ""),
                            "subreddit": d.get("subreddit", ""),
                            "score": d.get("score", 0),
                            "num_comments": d.get("num_comments", 0),
                            "source": "Reddit",
                        })
            except Exception as e:
                logger.warning(f"Reddit parse error: {e}")

    # Sort by score descending
    return sorted(results, key=lambda x: x["score"], reverse=True)


async def get_trending_topics_from_reddit() -> list[str]:
    """
    Extract trending topic keywords from Reddit headlines.
    Used by the trend agent to identify what's hot.
    """
    posts = await get_reddit_trending(limit=10)
    return [p["title"] for p in posts]
