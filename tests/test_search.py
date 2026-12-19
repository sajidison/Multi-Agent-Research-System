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


def test_researcher_searches_multiple_angles_and_deduplicates(monkeypatch):
    from research_system import nodes

    calls = []

    def fake_search(query, max_results):
        calls.append(query)
        if query == "main question":
            return [{"title": "Shared", "url": "https://same.test", "content": "A"}]
        return [
            {"title": "Shared duplicate", "url": "https://same.test", "content": "A"},
            {"title": f"Result {len(calls)}", "url": f"https://source{len(calls)}.test", "content": "B"},
        ]

    monkeypatch.setattr(nodes, "search_web", fake_search)
    result = nodes.researcher_node({
        "question": "main question",
        "plan": "1. market adoption\n2. implementation risks\n3. irrelevant fourth angle",
        "max_results": 4,
    })

    assert len(calls) == 3
    assert len(result["search_results"]) == 3
    assert len({item["url"] for item in result["search_results"]}) == 3
    assert len(result["search_queries"]) == 3
