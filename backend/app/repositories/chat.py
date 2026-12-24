
"""Repository contract for user-owned conversations."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Protocol


class ChatMessageRecord(Protocol):
    """Stored conversation message."""

    id: str
    role: str
    content: str
    created_at: datetime


class ConversationRecord(Protocol):
    """Stored conversation metadata."""

    id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int


class ConversationRepository(ABC):
    """Abstract interface for conversation persistence."""

    @abstractmethod
    def create(
        self,
        user_id: str,
        title: str,
    ) -> ConversationRecord:
        """Create a conversation for a user."""

    @abstractmethod
    def list_for_user(
        self,
        user_id: str,
    ) -> list[ConversationRecord]:
        """List conversations belonging to a user."""

    @abstractmethod
    def get_for_user(
        self,
        user_id: str,
        conversation_id: str,
    ) -> ConversationRecord | None:
        """Retrieve a conversation owned by a user."""

    @abstractmethod
    def list_messages(
        self,
        user_id: str,
        conversation_id: str,
        limit: int = 20,
    ) -> list[ChatMessageRecord]:
        """Retrieve recent messages from an owned conversation."""

    @abstractmethod
    def add_message(
        self,
        user_id: str,
        conversation_id: str,
        role: str,
        content: str,
        message_id: str | None = None,
    ) -> ChatMessageRecord | None:
        """Add a message with an optional caller-supplied stable ID."""

    @abstractmethod
    def delete(
        self,
        user_id: str,
        conversation_id: str,
    ) -> bool:
        """Delete an owned conversation and its messages."""
