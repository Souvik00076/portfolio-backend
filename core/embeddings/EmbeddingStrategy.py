"""
EmbeddingStrategy - abstract embedding provider.

Output dimension must match EMBEDDING_DIMENSIONS and the vector(N) column.
"""

from abc import ABC, abstractmethod


class EmbeddingStrategy(ABC):
    @abstractmethod
    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed chunks for storage."""

    @abstractmethod
    async def embed_query(self, text: str) -> list[float]:
        """Embed a user query for retrieval."""
