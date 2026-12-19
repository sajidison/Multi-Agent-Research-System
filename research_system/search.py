import os
from langchain_tavily import TavilySearch
from .config import get_settings


def search_web(query: str, max_results: int | None = None) -> list[dict]:
    """Search the web and normalize Tavily results to title/url/content dictionaries."""
    settings = get_settings()
    if not settings.tavily_api_key:
        raise RuntimeError("TAVILY_API_KEY is missing. Add it to your .env file.")
    # The LangChain Tavily integration reads its credential from this environment variable.
    os.environ["TAVILY_API_KEY"] = settings.tavily_api_key
    tool = TavilySearch(
        max_results=max_results or settings.max_search_results,
        include_answer=False,
        include_raw_content=False,
    )
    raw = tool.invoke({"query": query})
    if isinstance(raw, dict):
        items = raw.get("results", [])
    elif isinstance(raw, list):
        items = raw
    else:
        items = []
    normalized = []
    for item in items:
        if not isinstance(item, dict):
            continue
        url = item.get("url")
        if not url:
            continue
        normalized.append({
            "title": str(item.get("title") or url),
            "url": str(url),
            "content": str(item.get("content") or item.get("snippet") or "")[:5000],
        })
    return normalized
