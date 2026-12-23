
"""Request and response schemas for Memora conversations."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    """Payload for starting a conversation."""

    title: str | None = Field(default=None, max_length=120)


class ChatMessageCreate(BaseModel):
    """Payload for sending a user message."""

    content: str = Field(min_length=1, max_length=4000)


class ChatMessageResponse(BaseModel):
    """A message returned by the chat API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class ConversationResponse(BaseModel):
    """Conversation metadata returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int


class ConversationDetailResponse(ConversationResponse):
    """Conversation metadata and its messages."""

    messages: list[ChatMessageResponse]
class ChatExchangeResponse(BaseModel):
    """A user message and its assistant response."""

    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse