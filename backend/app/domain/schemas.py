from __future__ import annotations

from pydantic import BaseModel

from app.domain.entities import SourceType


class SourceMetadata(BaseModel):
    title: str
    url: str
    source_type: SourceType
    score: float = 0.0
    snippet: str = ""


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    filters: dict | None = None


class ChatResponse(BaseModel):
    message: str
    session_id: str
    sources: list[SourceMetadata] = []


class IngestJiraRequest(BaseModel):
    jql: str
    max_results: int = 50


class IngestConfluenceRequest(BaseModel):
    space_key: str
    limit: int = 50


class IngestResponse(BaseModel):
    status: str
    documents_indexed: int
    source_type: SourceType


class ServiceStatus(BaseModel):
    status: str
    available: bool


class StatusResponse(BaseModel):
    ollama: ServiceStatus
    qdrant: ServiceStatus
    doc_count: int = 0
