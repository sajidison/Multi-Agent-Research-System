from research_system import graph


def test_graph_runs_agents_in_order(monkeypatch):
    calls = []

    def planner(state):
        calls.append("planner")
        return {"plan": "Find adoption trends and risks."}

    def researcher(state):
        calls.append("researcher")
        return {"search_results": [{"title": "Example", "url": "https://example.com", "content": "Evidence"}]}

    def analyst(state):
        calls.append("analyst")
        return {"analysis": "A finding supported by [1]."}

    def verifier(state):
        calls.append("verifier")
        return {"verification": "Claim traceable to source [1]."}

    def writer(state):
        calls.append("writer")
        return {"report": "# Research report"}

    monkeypatch.setattr(graph, "planner_node", planner)
    monkeypatch.setattr(graph, "researcher_node", researcher)
    monkeypatch.setattr(graph, "analyst_node", analyst)
    monkeypatch.setattr(graph, "verifier_node", verifier)
    monkeypatch.setattr(graph, "writer_node", writer)

    result = graph.build_research_graph().invoke({"question": "How are teams adopting AI?", "max_results": 3})

    assert calls == ["planner", "researcher", "analyst", "verifier", "writer"]
    assert result["report"] == "# Research report"
    assert result["search_results"][0]["url"] == "https://example.com"
