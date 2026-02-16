from __future__ import annotations

import logging
from collections.abc import AsyncGenerator

from app.domain.entities import ChatMessage, MessageRole, SourceReference
from app.infrastructure.database import ChatDatabase
from app.infrastructure.ollama_service import OllamaLLMService
from app.infrastructure.qdrant_repository import QdrantDocumentRepository

logger = logging.getLogger(__name__)


class ChatWithDocsUseCase:
    def __init__(
        self,
        repository: QdrantDocumentRepository,
        llm_service: OllamaLLMService,
        database: ChatDatabase,
    ) -> None:
        self._repository = repository
        self._llm_service = llm_service
        self._database = database

    async def execute(
        self,
        query: str,
        session_id: str | None = None,
        filters: dict | None = None,
    ) -> AsyncGenerator[dict, None]:
        if not session_id:
            session_id = await self._database.create_session(
                title=query[:50],
            )

        # Save user message
        user_message = ChatMessage(
            role=MessageRole.USER,
            content=query,
            session_id=session_id,
        )
        await self._database.save_message(user_message)

        # Retrieve relevant documents
        sources = await self._repository.search(
            query=query,
            top_k=5,
            filters=filters,
        )

        # Build context from sources
        context = self._build_context(sources)

        # Yield session_id first
        yield {"type": "session_id", "data": session_id}

        # Stream LLM response
        full_response = ""
        async for token in self._llm_service.generate_response(query, context):
            full_response += token
            yield {"type": "token", "data": token}

        # Yield sources
        yield {
            "type": "sources",
            "data": [
                {
                    "title": s.title,
                    "url": s.url,
                    "source_type": s.source_type.value,
                    "score": s.score,
                    "snippet": s.snippet,
                }
                for s in sources
            ],
        }

        # Save assistant message
        assistant_message = ChatMessage(
            role=MessageRole.ASSISTANT,
            content=full_response,
            session_id=session_id,
            sources=sources,
        )
        await self._database.save_message(assistant_message)

    @staticmethod
    def _build_context(sources: list[SourceReference]) -> str:
        if not sources:
            return "関連するドキュメントが見つかりませんでした。"
        parts = []
        for i, source in enumerate(sources, 1):
            parts.append(
                f"[{i}] {source.title}\n{source.snippet}"
            )
        return "\n\n".join(parts)
