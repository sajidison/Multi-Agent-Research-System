from pydantic import BaseModel, Field

class ResearchRequest(BaseModel):
    question: str = Field(..., min_length=8, max_length=1200, description="The research question to investigate")
    max_results: int = Field(default=6, ge=1, le=10)

class Source(BaseModel):
    title: str
    url: str
    content: str = ""

class ResearchResponse(BaseModel):
    question: str
    report: str
    sources: list[Source]
    plan: str
    analysis: str
    verification: str
    errors: list[str] = []
