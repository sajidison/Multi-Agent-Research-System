from langchain_core.messages import HumanMessage, SystemMessage
from .llm import get_llm, response_text
from .search import search_web
from .state import ResearchState


def _invoke(system: str, prompt: str) -> str:
    llm = get_llm()
    result = llm.invoke([SystemMessage(content=system), HumanMessage(content=prompt)])
    return response_text(result)


def planner_node(state: ResearchState) -> dict:
    question = state["question"]
    plan = _invoke(
        "You are a research planner. Create a concise, neutral research plan. "
        "Break the question into 3-5 focused search angles, identify important definitions "
        "and possible counterarguments. Do not answer the question yet.",
        f"Research question: {question}\nReturn a numbered plan.",
    )
    return {"plan": plan}


def researcher_node(state: ResearchState) -> dict:
    question = state["question"]
    plan = state.get("plan", "")
    max_results = state.get("max_results", 6)
    plan_queries = []
    for line in plan.splitlines():
        cleaned = line.strip().lstrip("-*•0123456789. )").strip()
        if len(cleaned) > 12:
            plan_queries.append(cleaned)
    queries = [question] + plan_queries[:2]
    per_query = max(1, (max_results + len(queries) - 1) // len(queries))
    results, errors, seen = [], [], set()
    for query in queries:
        try:
            for item in search_web(query, per_query):
                url = item.get("url")
                if url and url not in seen:
                    seen.add(url)
                    results.append(item)
        except Exception as exc:
            errors.append(f"Search failed for '{query[:100]}': {exc}")
    update = {"search_results": results[:max_results], "search_queries": queries}
    if errors:
        update["errors"] = errors
    return update


def analyst_node(state: ResearchState) -> dict:
    sources = state.get("search_results", [])
    if not sources:
        return {"analysis": "No web sources were retrieved. Findings cannot be substantiated; configure Tavily and retry."}
    source_text = "\n\n".join(
        f"[{i}] {s['title']}\nURL: {s['url']}\nExcerpt: {s['content']}"
        for i, s in enumerate(sources, 1)
    )
    analysis = _invoke(
        "You are a careful research analyst. Use only the supplied source excerpts. "
        "Separate supported findings from interpretation, note disagreements and evidence gaps, "
        "and cite every factual point using the supplied [n] source numbers. Never invent details.",
        f"Question: {state['question']}\nPlan:\n{state.get('plan', '')}\n\nSources:\n{source_text}\n\nWrite an evidence-focused analysis.",
    )
    return {"analysis": analysis}


def verifier_node(state: ResearchState) -> dict:
    sources = state.get("search_results", [])
    source_text = "\n".join(f"[{i}] {s['title']} — {s['url']} — {s['content'][:900]}" for i, s in enumerate(sources, 1))
    verification = _invoke(
        "You are a source-grounding reviewer, not an omniscient fact checker. Compare the analysis "
        "with the supplied excerpts. Identify claims with clear support, weak or missing support, "
        "and source limitations. Do not claim to have opened or independently verified URLs. "
        "If there are no sources, say so plainly.",
        f"Question: {state['question']}\nAnalysis:\n{state.get('analysis', '')}\n\nRetrieved sources:\n{source_text}\n\nReturn a concise verification note.",
    )
    return {"verification": verification}


def writer_node(state: ResearchState) -> dict:
    sources = state.get("search_results", [])
    source_list = "\n".join(f"[{i}] {s['title']} — {s['url']}" for i, s in enumerate(sources, 1))
    report = _invoke(
        "You are a clear, balanced research report writer. Produce Markdown with: Executive Summary, "
        "Key Findings, Analysis, Counterpoints and Limitations, Conclusion. Cite factual claims inline "
        "using [1], [2] etc. Use only the provided research analysis and source list. Do not invent "
        "citations, facts, dates, statistics, or quotations. If evidence is insufficient, state that clearly.",
        f"Research question: {state['question']}\n\nResearch plan:\n{state.get('plan', '')}\n\nAnalysis:\n{state.get('analysis', '')}\n\nSource review:\n{state.get('verification', '')}\n\nAvailable sources:\n{source_list}\n\nWrite the final report.",
    )
    return {"report": report}
