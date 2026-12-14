import json
import logging
from collections.abc import AsyncIterator

import openai
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from core.llm import ChatMessage
from dependencies import LLMDep

from .prompts import SYSTEM_PROMPT
from .schema import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])


def build_messages(request: ChatRequest) -> list[ChatMessage]:
    # TODO (RAG): embed request.message, retrieve top-k chunks and add them to
    # the system prompt as context.
    return [
        ChatMessage(role="system", content=SYSTEM_PROMPT),
        *(ChatMessage(role=m.role, content=m.content) for m in request.history),
        ChatMessage(role="user", content=request.message),
    ]


def llm_error_to_http(e: openai.OpenAIError) -> HTTPException:
    if isinstance(e, openai.RateLimitError):
        return HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "LLM rate limit reached, try again shortly"
        )
    if isinstance(e, openai.APIConnectionError):  # includes timeouts
        return HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "LLM provider unreachable")
    return HTTPException(status.HTTP_502_BAD_GATEWAY, "LLM provider error")


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, llm: LLMDep):
    """Answer a question about the portfolio owner."""
    try:
        answer = await llm.generate(build_messages(request))
    except openai.OpenAIError as e:
        logger.exception("LLM call failed")
        raise llm_error_to_http(e) from e
    return ChatResponse(answer=answer, sources=[])


@router.post("/stream")
async def chat_stream(request: ChatRequest, llm: LLMDep):
    """
    Stream the answer as Server-Sent Events:

        event: token   data: {"content": "..."}     (repeated)
        event: done    data: {"sources": []}
        event: error   data: {"detail": "..."}      (instead of done, on failure)
    """
    messages = build_messages(request)

    async def events() -> AsyncIterator[str]:
        try:
            async for token in llm.stream(messages):
                yield sse("token", {"content": token})
        except openai.OpenAIError as e:
            # Headers are already sent, so report the failure in-band.
            logger.exception("LLM stream failed")
            yield sse("error", {"detail": llm_error_to_http(e).detail})
            return
        yield sse("done", {"sources": []})

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
