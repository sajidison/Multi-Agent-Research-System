from langgraph.graph import END, START, StateGraph
from .nodes import analyst_node, planner_node, researcher_node, verifier_node, writer_node
from .state import ResearchState


def build_research_graph():
    """Build a deterministic multi-agent workflow with explicit state transitions."""
    workflow = StateGraph(ResearchState)
    workflow.add_node("planner", planner_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("source_verifier", verifier_node)
    workflow.add_node("writer", writer_node)
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "analyst")
    workflow.add_edge("analyst", "source_verifier")
    workflow.add_edge("source_verifier", "writer")
    workflow.add_edge("writer", END)
    return workflow.compile()


research_graph = build_research_graph()


def run_research(question: str, max_results: int = 6) -> dict:
    result = research_graph.invoke({
        "question": question,
        "max_results": max_results,
        "errors": [],
    })
    return result
