from fastapi import FastAPI, HTTPException
from research_system.config import get_settings
from research_system.graph import run_research
from research_system.schemas import ResearchRequest, ResearchResponse, Source

app = FastAPI(
    title="Multi-Agent Research API",
    description="A source-grounded research workflow orchestrated with LangGraph.",
    version="1.0.0",
)


@app.get("/health")
def health():
    settings = get_settings()
    return {"status": "ok", "model": settings.ollama_model, "search_configured": bool(settings.tavily_api_key)}


@app.post("/research", response_model=ResearchResponse)
def research(request: ResearchRequest):
    try:
        result = run_research(request.question, request.max_results)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Research workflow failed: {exc}") from exc
    sources = [Source(**item) for item in result.get("search_results", [])]
    return ResearchResponse(
        question=request.question,
        report=result.get("report", "No report was generated."),
        sources=sources,
        plan=result.get("plan", ""),
        analysis=result.get("analysis", ""),
        verification=result.get("verification", ""),
        errors=result.get("errors", []),
    )
