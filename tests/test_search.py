import pytest
from research_system import search


def test_search_requires_api_key(monkeypatch):
    class Settings:
        tavily_api_key = ""
        max_search_results = 6

    monkeypatch.setattr(search, "get_settings", lambda: Settings())
    with pytest.raises(RuntimeError, match="TAVILY_API_KEY"):
        search.search_web("test query")


def test_search_normalizes_results(monkeypatch):
    class Settings:
        tavily_api_key = "test-key"
        max_search_results = 6

    class FakeTavilySearch:
        def __init__(self, **kwargs):
            assert kwargs["max_results"] == 2

        def invoke(self, payload):
            assert payload == {"query": "test query"}
            return {"results": [
                {"title": "A result", "url": "https://example.com", "content": "Snippet"},
                {"title": "No URL", "content": "Ignored"},
            ]}

    monkeypatch.setattr(search, "get_settings", lambda: Settings())
    monkeypatch.setattr(search, "TavilySearch", FakeTavilySearch)
    results = search.search_web("test query", max_results=2)
    assert results == [{"title": "A result", "url": "https://example.com", "content": "Snippet"}]
