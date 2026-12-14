import logging

from fastapi import APIRouter, HTTPException, status

from .schema import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Answer a question about the portfolio owner using RAG.

    TODO:
      1. embed request.message      (EmbeddingStrategy.embed_query)
      2. retrieve top-k chunks      (PgVectorStore.search)
      3. build prompt with context  -> LLMStrategy.generate / stream
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Chat not implemented yet"
    )


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """Streaming variant (SSE). TODO: return StreamingResponse over LLMStrategy.stream."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Streaming not implemented yet"
    )
