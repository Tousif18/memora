
"""In-memory implementation of the conversation repository."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from app.repositories.chat import ConversationRepository


@dataclass(slots=True)
class StoredConversation:
    """A stored conversation."""

    id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int


@dataclass(slots=True)
class StoredChatMessage:
    """A stored conversation message."""

    id: str
    role: str
    content: str
    created_at: datetime


class InMemoryChatRepository(ConversationRepository):
    """In-memory conversation repository for development and testing."""

    def __init__(self) -> None:
        self._conversations: dict[str, StoredConversation] = {}
        self._messages: dict[str, list[StoredChatMessage]] = {}

    def create(
        self,
        user_id: str,
        title: str,
    ) -> StoredConversation:
        now = datetime.now(UTC)

        conversation = StoredConversation(
            id=str(uuid4()),
            user_id=user_id,
            title=title,
            created_at=now,
            updated_at=now,
            message_count=0,
        )

        self._conversations[conversation.id] = conversation
        self._messages[conversation.id] = []

        return conversation

    def list_for_user(
        self,
        user_id: str,
    ) -> list[StoredConversation]:
        return sorted(
            (
                conversation
                for conversation in self._conversations.values()
                if conversation.user_id == user_id
            ),
            key=lambda conversation: conversation.updated_at,
            reverse=True,
        )

    def get_for_user(
        self,
        user_id: str,
        conversation_id: str,
    ) -> StoredConversation | None:
        conversation = self._conversations.get(conversation_id)

        if conversation is None or conversation.user_id != user_id:
            return None

        return conversation

    def list_messages(
        self,
        user_id: str,
        conversation_id: str,
        limit: int = 20,
    ) -> list[StoredChatMessage]:
        conversation = self.get_for_user(
            user_id,
            conversation_id,
        )

        if conversation is None:
            return []

        if limit <= 0:
            return []

        messages = self._messages[conversation_id]

        return list(messages[-limit:])

    def add_message(
        self,
        user_id: str,
        conversation_id: str,
        role: str,
        content: str,
        message_id: str | None = None,
    ) -> StoredChatMessage | None:
        conversation = self.get_for_user(
            user_id,
            conversation_id,
        )

        if conversation is None:
            return None

        if role not in {"user", "assistant"}:
            raise ValueError("Invalid conversation message role.")

        messages = self._messages[conversation_id]

        if message_id is not None:
            for existing_message in messages:
                if existing_message.id == message_id:
                    if (
                        existing_message.role != role
                        or existing_message.content != content
                    ):
                        raise ValueError(
                            "Message ID already exists with different content."
                        )

                    return existing_message

        message = StoredChatMessage(
            id=message_id or str(uuid4()),
            role=role,
            content=content,
            created_at=datetime.now(UTC),
        )

        messages.append(message)

        conversation.message_count += 1
        conversation.updated_at = message.created_at

        return message

    def delete(
        self,
        user_id: str,
        conversation_id: str,
    ) -> bool:
        conversation = self.get_for_user(
            user_id,
            conversation_id,
        )

        if conversation is None:
            return False

        del self._messages[conversation_id]
        del self._conversations[conversation_id]

        return True
