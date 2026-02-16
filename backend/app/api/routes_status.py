from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_ollama_service, get_qdrant_repository
from app.domain.schemas import ServiceStatus, StatusResponse
from app.infrastructure.ollama_service import OllamaLLMService
from app.infrastructure.qdrant_repository import QdrantDocumentRepository

router = APIRouter(prefix="/api", tags=["status"])


@router.get("/status", response_model=StatusResponse)
async def get_status(
    ollama: OllamaLLMService = Depends(get_ollama_service),
    qdrant: QdrantDocumentRepository = Depends(get_qdrant_repository),
):
    ollama_ok = await ollama.check_health()
    qdrant_ok = qdrant.check_health()
    doc_count = await qdrant.get_document_count() if qdrant_ok else 0

    return StatusResponse(
        ollama=ServiceStatus(
            status="ok" if ollama_ok else "error",
            available=ollama_ok,
        ),
        qdrant=ServiceStatus(
            status="ok" if qdrant_ok else "error",
            available=qdrant_ok,
        ),
        doc_count=doc_count,
    )
