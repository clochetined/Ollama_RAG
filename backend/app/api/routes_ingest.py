from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from app.api.dependencies import get_ingest_usecase
from app.domain.schemas import IngestConfluenceRequest, IngestJiraRequest
from app.usecases.ingest import IngestKnowledgeUseCase

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ingest", tags=["ingest"])


@router.post("/jira")
async def ingest_jira(
    request: IngestJiraRequest,
    usecase: IngestKnowledgeUseCase = Depends(get_ingest_usecase),
):
    result = await usecase.ingest_jira(
        jql=request.jql,
        max_results=request.max_results,
    )
    return result


@router.post("/confluence")
async def ingest_confluence(
    request: IngestConfluenceRequest,
    usecase: IngestKnowledgeUseCase = Depends(get_ingest_usecase),
):
    result = await usecase.ingest_confluence(
        space_key=request.space_key,
        limit=request.limit,
    )
    return result
