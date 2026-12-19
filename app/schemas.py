"""Shared graph state and API schemas."""
from typing import TypedDict

from pydantic import BaseModel, Field


class Source(TypedDict):
    source_id: str
    title: str
    url: str
    content: str


class ResearchState(TypedDict, total=False):
    question: str
    max_results: int
    search_queries: list[str]
    sources: list[Source]
    analysis: str
    verification: str
    report: str
    errors: list[str]


class ResearchRequest(BaseModel):
    question: str = Field(min_length=8, max_length=2000)
    max_results: int = Field(default=5, ge=1, le=10)


class ResearchResponse(BaseModel):
    question: str
    report: str
    sources: list[dict[str, str]]
    analysis: str
    verification: str
    errors: list[str] = []
