"""
agents/tools/web_search.py — Web search tool using Tavily (primary) + DuckDuckGo (fallback).

Uses LangChain's built-in TavilySearchResults tool, no custom HTTP code needed.

ROOT CAUSE FIX: TavilySearchAPIWrapper uses get_from_dict_or_env() which looks
for the key either as a constructor param named `tavily_api_key` or as an OS
environment variable `TAVILY_API_KEY`. Pydantic-settings loads .env into Python
object attributes but does NOT set OS env vars — so we must set os.environ
explicitly before creating the tool.
"""

import os
import logging
from config import settings

logger = logging.getLogger(__name__)

# ── Fix: ensure TAVILY_API_KEY is in os.environ so TavilySearchAPIWrapper finds it ──
if settings.tavily_api_key:
    os.environ["TAVILY_API_KEY"] = settings.tavily_api_key


def get_web_search_tool(max_results: int = 5):
    """
    Returns the best available web search tool.
    Prefers Tavily (structured results with content snippets).
    Falls back to DuckDuckGo if Tavily key is missing.
    """
    if settings.tavily_api_key:
        try:
            from langchain_community.tools.tavily_search import TavilySearchResults
            return TavilySearchResults(
                max_results=max_results,
                include_answer=True,
                include_raw_content=False,
            )
        except Exception as e:
            logger.warning(f"Tavily initialization failed: {e} — falling back to DuckDuckGo")

    logger.info("Using DuckDuckGo search (Tavily API key not configured)")
    from langchain_community.tools import DuckDuckGoSearchResults
    return DuckDuckGoSearchResults(num_results=max_results)


async def search_web(query: str, max_results: int = 5) -> list[dict]:
    """
    Convenience function: run a web search and return results as a list.
    Each item has keys: url, content (snippet), title.
    """
    try:
        tool = get_web_search_tool(max_results=max_results)
        results = await tool.ainvoke(query)
        if isinstance(results, list):
            return results
        # DuckDuckGo returns a string — wrap it
        return [{"url": "", "content": str(results), "title": "Search Results"}]
    except Exception as e:
        logger.error(f"Web search failed for '{query}': {e}")
        return []
