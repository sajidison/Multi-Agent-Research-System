from typing import TypedDict, Any

class ResearchState(TypedDict, total=False):
    question: str
    max_results: int
    plan: str
    search_queries: list[str]
    search_results: list[dict[str, Any]]
    analysis: str
    verification: str
    report: str
    errors: list[str]
