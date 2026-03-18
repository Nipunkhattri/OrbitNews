"""
agents/tools/web_scraper.py — Article text extraction.

Uses newspaper3k (Article) as primary extractor.
Falls back to BeautifulSoup if newspaper3k fails.
"""

import logging
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


async def scrape_article(url: str) -> dict:
    """
    Extracts the main text, title, and publish date from any news URL.
    Returns: {url, title, text, publish_date, authors}
    """
    # Try newspaper3k first (handles main content extraction very well)
    try:
        # newspaper3k is synchronous — run in executor
        import asyncio
        from newspaper import Article

        loop = asyncio.get_event_loop()

        def _fetch():
            art = Article(url)
            art.download()
            art.parse()
            return {
                "url": url,
                "title": art.title,
                "text": art.text[:3000],  # Cap at 3000 chars for LLM token efficiency
                "publish_date": str(art.publish_date) if art.publish_date else None,
                "authors": art.authors,
            }

        return await loop.run_in_executor(None, _fetch)

    except Exception as e:
        logger.warning(f"newspaper3k failed for {url}: {e} — trying BeautifulSoup")

    # Fallback: BeautifulSoup
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "SamacharBot/1.0"})
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "lxml")
        # Remove boilerplate tags
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        title = soup.find("title")
        title_text = title.get_text(strip=True) if title else ""
        body_text = soup.get_text(separator=" ", strip=True)[:3000]

        return {"url": url, "title": title_text, "text": body_text, "publish_date": None, "authors": []}

    except Exception as e2:
        logger.error(f"Both scrapers failed for {url}: {e2}")
        return {"url": url, "title": "", "text": "", "publish_date": None, "authors": []}
