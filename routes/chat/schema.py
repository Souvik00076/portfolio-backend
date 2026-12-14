from pydantic import BaseModel, Field

from core.llm import ChatMessage


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="Visitor's question")
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)
    session_id: str | None = Field(None, description="Client-generated id for the conversation")


class Source(BaseModel):
    source: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = []
