from __future__ import annotations

import logging
from typing import Any

from llama_index.core import Document as LIDocument
from llama_index.core import StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse

from app.config import QdrantSettings
from app.domain.entities import Document, SourceReference, SourceType
from app.domain.repositories import IDocumentRepository

logger = logging.getLogger(__name__)


class QdrantDocumentRepository(IDocumentRepository):
    def __init__(
        self,
        settings: QdrantSettings,
        embed_model: HuggingFaceEmbedding,
    ) -> None:
        self._settings = settings
        self._embed_model = embed_model
        self._client = QdrantClient(host=settings.host, port=settings.port)
        self._vector_store = QdrantVectorStore(
            client=self._client,
            collection_name=settings.collection,
        )
        self._splitter = SentenceSplitter(chunk_size=512, chunk_overlap=50)

    async def add_documents(self, documents: list[Document]) -> int:
        li_docs = [
            LIDocument(
                text=doc.content,
                metadata={
                    "title": doc.title,
                    "url": doc.url,
                    "source_type": doc.source_type.value,
                    **doc.metadata,
                },
            )
            for doc in documents
        ]

        storage_context = StorageContext.from_defaults(
            vector_store=self._vector_store,
        )
        VectorStoreIndex.from_documents(
            li_docs,
            storage_context=storage_context,
            embed_model=self._embed_model,
            transformations=[self._splitter],
        )

        logger.info("Indexed %d documents into Qdrant", len(documents))
        return len(documents)

    async def search(
        self,
        query: str,
        top_k: int = 5,
        filters: dict[str, Any] | None = None,
    ) -> list[SourceReference]:
        index = VectorStoreIndex.from_vector_store(
            self._vector_store,
            embed_model=self._embed_model,
        )
        retriever = index.as_retriever(similarity_top_k=top_k)
        nodes = await retriever.aretrieve(query)

        results: list[SourceReference] = []
        for node in nodes:
            meta = node.metadata or {}
            source_type_str = meta.get("source_type", "jira")
            try:
                source_type = SourceType(source_type_str)
            except ValueError:
                source_type = SourceType.JIRA

            if filters and "source_type" in filters:
                if source_type.value != filters["source_type"]:
                    continue

            results.append(
                SourceReference(
                    title=meta.get("title", ""),
                    url=meta.get("url", ""),
                    source_type=source_type,
                    score=node.score or 0.0,
                    snippet=node.text[:300] if node.text else "",
                )
            )

        return results

    async def get_document_count(self) -> int:
        try:
            collection_info = self._client.get_collection(
                self._settings.collection
            )
            return collection_info.points_count or 0
        except (UnexpectedResponse, Exception):
            return 0

    def check_health(self) -> bool:
        try:
            self._client.get_collections()
            return True
        except Exception:
            return False
