from __future__ import annotations

import abc

from app.domain.entities import Document, SourceReference


class IDocumentRepository(abc.ABC):
    @abc.abstractmethod
    async def add_documents(self, documents: list[Document]) -> int:
        """Index documents into vector store. Returns count indexed."""
        ...

    @abc.abstractmethod
    async def search(
        self,
        query: str,
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[SourceReference]:
        """Search for relevant documents."""
        ...

    @abc.abstractmethod
    async def get_document_count(self) -> int:
        """Get total number of documents in the store."""
        ...


class IKnowledgeSource(abc.ABC):
    @abc.abstractmethod
    async def fetch_documents(self, **kwargs) -> list[Document]:
        """Fetch documents from the knowledge source."""
        ...
