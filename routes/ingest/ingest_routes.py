import logging

from fastapi import APIRouter, HTTPException, status

from dependencies import AdminDep

from .schema import IngestRequest, IngestResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ingest", tags=["Ingestion"])


@router.post("", response_model=IngestResponse)
async def ingest(request: IngestRequest, _: AdminDep):
    """
    Admin-only: chunk, embed and store a document.

    TODO:
      1. split request.content into chunks
      2. EmbeddingStrategy.embed_documents(chunks)
      3. PgVectorStore.add_document(...)
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Ingestion not implemented yet"
    )


@router.delete("/{document_id}")
async def delete_document(document_id: int, _: AdminDep):
    """Admin-only: delete a document and its chunks."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented yet")
