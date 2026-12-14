"""
VectorStoreStrategy - abstract vector store.
"""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class RetrievedChunk(BaseModel):
    chunk_id: int
    document_id: int
    source: str
    content: str
    score: float
    metadata: dict[str, Any] = {}


class VectorStoreStrategy(ABC):
    @abstractmethod
    async def add_document(
        self,
        source: str,
        chunks: list[str],
        embeddings: list[list[float]],
        title: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> int:
        """Store a document and its chunks; return the document id."""

    @abstractmethod
    async def search(self, query_embedding: list[float], top_k: int) -> list[RetrievedChunk]:
        """Return the top_k most similar chunks."""

    @abstractmethod
    async def delete_document(self, document_id: int) -> bool:
        """Delete a document and its chunks."""
