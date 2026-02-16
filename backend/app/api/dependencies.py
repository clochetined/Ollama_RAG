from __future__ import annotations

from functools import lru_cache

from app.config import Settings, get_settings
from app.infrastructure.atlassian_provider import AtlassianContentProvider
from app.infrastructure.database import ChatDatabase
from app.infrastructure.embedding_service import create_embedding_model
from app.infrastructure.ollama_service import OllamaLLMService
from app.infrastructure.qdrant_repository import QdrantDocumentRepository
from app.usecases.chat import ChatWithDocsUseCase
from app.usecases.ingest import IngestKnowledgeUseCase


@lru_cache
def _get_settings() -> Settings:
    return get_settings()


@lru_cache
def _get_embed_model():
    settings = _get_settings()
    return create_embedding_model(settings.embedding)


@lru_cache
def _get_qdrant_repository() -> QdrantDocumentRepository:
    settings = _get_settings()
    return QdrantDocumentRepository(settings.qdrant, _get_embed_model())


@lru_cache
def _get_ollama_service() -> OllamaLLMService:
    settings = _get_settings()
    return OllamaLLMService(settings.ollama)


@lru_cache
def _get_atlassian_provider() -> AtlassianContentProvider:
    settings = _get_settings()
    return AtlassianContentProvider(settings.atlassian)


@lru_cache
def _get_database() -> ChatDatabase:
    settings = _get_settings()
    return ChatDatabase(settings.database.sqlite_db_path)


def get_chat_usecase() -> ChatWithDocsUseCase:
    return ChatWithDocsUseCase(
        repository=_get_qdrant_repository(),
        llm_service=_get_ollama_service(),
        database=_get_database(),
    )


def get_ingest_usecase() -> IngestKnowledgeUseCase:
    return IngestKnowledgeUseCase(
        provider=_get_atlassian_provider(),
        repository=_get_qdrant_repository(),
    )


def get_qdrant_repository() -> QdrantDocumentRepository:
    return _get_qdrant_repository()


def get_ollama_service() -> OllamaLLMService:
    return _get_ollama_service()


def get_database() -> ChatDatabase:
    return _get_database()
