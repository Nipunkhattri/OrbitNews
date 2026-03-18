"""
agents/tools/twitter_trending.py — Twitter/X trending news via API v2.

Primary:  Tweepy v4 with Bearer Token (Twitter API v2 free tier)
Fallback: Major news RSS feeds (Nitter project is defunct as of 2024)

ROOT CAUSE FIX: tweepy was not installed (ModuleNotFoundError). Now installed.
The bearer token IS configured in .env, so the API path should work.
"""

import asyncio
import logging
import feedparser

logger = logging.getLogger(__name__)

# Reliable news RSS feeds as fallback when Twitter API returns no results
# (Nitter is permanently defunct — these are direct news org feeds)
FALLBACK_NEWS_RSS = [
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
    "https://feeds.reuters.com/reuters/topNews",
    "https://rss.cnn.com/rss/edition.rss",
    "https://feeds.washingtonpost.com/rss/world",
    "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
]

# News queries to search recent tweets for (used when Bearer Token is available)
NEWS_SEARCH_QUERIES = [
    "breaking news -is:retweet lang:en",
    "top story today -is:retweet lang:en",
    "world news -is:retweet lang:en",
]


def _fetch_rss_fallback(url: str, max_items: int = 5) -> list[dict]:
    """Fetch news as RSS from reliable news outlets (replaces dead Nitter)."""
    try:
        d = feedparser.parse(url, request_headers={"User-Agent": "SamacharBot/1.0"})
        items = []
        for entry in d.entries[:max_items]:
            source = d.feed.get("title", url)
            items.append({
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "published": entry.get("published", ""),
                "source": f"News/{source}",
            })
        return items
    except Exception as e:
        logger.warning(f"RSS fallback fetch failed ({url}): {e}")
        return []


async def _get_news_via_rss_fallback(max_items: int = 5) -> list[dict]:
    """Fallback: fetch headlines from major news RSS feeds when Twitter is unavailable."""
    loop = asyncio.get_event_loop()
    tasks = [
        loop.run_in_executor(None, _fetch_rss_fallback, url, max_items)
        for url in FALLBACK_NEWS_RSS
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_items: list[dict] = []
    for r in results:
        if isinstance(r, list):
            all_items.extend(r)

    return all_items


async def _get_twitter_via_api(bearer_token: str, query: str, max_results: int = 10) -> list[dict]:
    """Primary: search recent tweets using Twitter API v2 via tweepy."""
    try:
        import tweepy

        client = tweepy.Client(bearer_token=bearer_token, wait_on_rate_limit=False)

        loop = asyncio.get_event_loop()

        def _search():
            response = client.search_recent_tweets(
                query=query,
                max_results=min(max_results, 10),
                tweet_fields=["created_at", "author_id", "public_metrics", "entities"],
                expansions=["author_id"],
                user_fields=["username", "name"],
            )
            tweets = []
            if not response.data:
                return tweets

            # Build a username lookup from includes
            user_map = {}
            if response.includes and "users" in response.includes:
                for user in response.includes["users"]:
                    user_map[user.id] = user.username

            for tweet in response.data:
                username = user_map.get(tweet.author_id, "twitter")
                metrics = tweet.public_metrics or {}
                tweets.append({
                    "title": tweet.text[:120].replace("\n", " "),
                    "url": f"https://twitter.com/{username}/status/{tweet.id}",
                    "summary": tweet.text,
                    "published": str(tweet.created_at),
                    "source": f"Twitter/@{username}",
                    "engagement": metrics.get("retweet_count", 0) + metrics.get("like_count", 0),
                })

            # Sort by engagement
            return sorted(tweets, key=lambda x: x["engagement"], reverse=True)

        return await loop.run_in_executor(None, _search)

    except ImportError:
        logger.warning("tweepy not installed — install with: pip install tweepy")
        return []
    except Exception as e:
        logger.warning(f"Twitter API search failed: {e}")
        return []


async def get_twitter_trending(
    query: str | None = None,
    max_items: int = 10,
    bearer_token: str | None = None,
) -> list[dict]:
    """
    Main entry point. Returns a list of trending tweets/news from Twitter.

    If bearer_token is provided → uses Twitter API v2 (tweepy).
    Otherwise → falls back to major news RSS feeds (Nitter is dead).

    Each item has: title, url, summary, published, source.
    """
    if bearer_token:
        search_q = query if query else NEWS_SEARCH_QUERIES[0]
        # Add context filter if query is topic-specific
        if query and "-is:retweet" not in query:
            search_q = f"{query} -is:retweet lang:en"

        results = await _get_twitter_via_api(bearer_token, search_q, max_results=max_items)
        if results:
            logger.info(f"Twitter API returned {len(results)} tweets for: {search_q}")
            return results
        logger.warning("Twitter API returned no results — falling back to news RSS")

    # Fallback to reliable news RSS feeds (replaces dead Nitter)
    results = await _get_news_via_rss_fallback(max_items=5)
    if query:
        # Filter by any keyword from the query (fuzzy multi-word match)
        keywords = [kw.lower() for kw in query.split() if len(kw) > 2]
        if keywords:
            filtered = [
                r for r in results
                if any(kw in r["title"].lower() or kw in r.get("summary", "").lower() for kw in keywords)
            ]
            if filtered:
                results = filtered

    logger.info(f"Twitter/News source returned {len(results)} items")
    return results
