from __future__ import annotations

import logging

from app.domain.entities import SourceType
from app.domain.schemas import IngestResponse
from app.infrastructure.atlassian_provider import AtlassianContentProvider
from app.infrastructure.qdrant_repository import QdrantDocumentRepository

logger = logging.getLogger(__name__)


class IngestKnowledgeUseCase:
    def __init__(
        self,
        provider: AtlassianContentProvider,
        repository: QdrantDocumentRepository,
    ) -> None:
        self._provider = provider
        self._repository = repository

    async def ingest_jira(
        self, jql: str, max_results: int = 50
    ) -> IngestResponse:
        documents = await self._provider.fetch_jira_issues(
            jql=jql, max_results=max_results
        )
        count = await self._repository.add_documents(documents)
        logger.info("Ingested %d Jira issues", count)
        return IngestResponse(
            status="completed",
            documents_indexed=count,
            source_type=SourceType.JIRA,
        )

    async def ingest_confluence(
        self, space_key: str, limit: int = 50
    ) -> IngestResponse:
        documents = await self._provider.fetch_confluence_pages(
            space_key=space_key, limit=limit
        )
        count = await self._repository.add_documents(documents)
        logger.info("Ingested %d Confluence pages", count)
        return IngestResponse(
            status="completed",
            documents_indexed=count,
            source_type=SourceType.CONFLUENCE,
        )
