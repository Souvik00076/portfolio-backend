"""
PgVectorStore - VectorStoreStrategy backed by Postgres + pgvector.

Schema lives in db/init/001_extensions.sql.
"""

import json
from typing import Any

import asyncpg
import numpy as np

from .vector_store_strategy import RetrievedChunk, VectorStoreStrategy


class PgVectorStore(VectorStoreStrategy):
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    async def add_document(
        self,
        source: str,
        chunks: list[str],
        embeddings: list[list[float]],
        title: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> int:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must be the same length")

        async with self._pool.acquire() as conn, conn.transaction():
            document_id: int = await conn.fetchval(
                "INSERT INTO documents (source, title, metadata) VALUES ($1, $2, $3::jsonb) RETURNING id",
                source,
                title,
                json.dumps(metadata or {}),
            )
            await conn.executemany(
                "INSERT INTO chunks (document_id, chunk_index, content, embedding) VALUES ($1, $2, $3, $4)",
                [
                    (document_id, i, content, np.asarray(emb, dtype=np.float32))
                    for i, (content, emb) in enumerate(zip(chunks, embeddings, strict=True))
                ],
            )
        return document_id

    async def search(self, query_embedding: list[float], top_k: int) -> list[RetrievedChunk]:
        rows = await self._pool.fetch(
            """
            SELECT c.id, c.document_id, d.source, c.content, c.metadata,
                   1 - (c.embedding <=> $1) AS score
            FROM chunks c
            JOIN documents d ON d.id = c.document_id
            ORDER BY c.embedding <=> $1
            LIMIT $2
            """,
            np.asarray(query_embedding, dtype=np.float32),
            top_k,
        )
        return [
            RetrievedChunk(
                chunk_id=r["id"],
                document_id=r["document_id"],
                source=r["source"],
                content=r["content"],
                score=float(r["score"]),
                metadata=json.loads(r["metadata"])
                if isinstance(r["metadata"], str)
                else r["metadata"],
            )
            for r in rows
        ]

    async def delete_document(self, document_id: int) -> bool:
        result = await self._pool.execute("DELETE FROM documents WHERE id = $1", document_id)
        return result.endswith(" 1")
