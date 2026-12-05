"""Request and response models used by the HTTP API."""

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=20)


class SourceReference(BaseModel):
    document: str
    page: int
    text: str
    score: float


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceReference]
    mode: str
