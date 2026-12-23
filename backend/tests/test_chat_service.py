
"""Tests for the Memora chat application service."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from app.schemas.chat import ConversationCreate
from app.services.chat import (
    ChatGenerationError,
    ChatService,
    ConversationNotFoundError,
)


@pytest.fixture
def repository():
    repo = Mock()

    now = datetime.now(UTC)

    conversation = SimpleNamespace(
        id="chat_1",
        user_id="user_a",
        title="Daily Life",
        created_at=now,
        updated_at=now,
        message_count=0,
    )

    repo.create.return_value = conversation
    repo.get_for_user.return_value = conversation
    repo.list_for_user.return_value = [conversation]
    repo.list_messages.return_value = []
    repo.add_message.side_effect = [
        SimpleNamespace(
            id="message_1",
            role="user",
            content="Hello",
            created_at=now,
        ),
        SimpleNamespace(
            id="message_2",
            role="assistant",
            content="Hello! How are you?",
            created_at=now,
        ),
    ]
    repo.delete.return_value = True

    return repo


@pytest.fixture
def gemini():
    service = Mock()
    service.generate_reply = AsyncMock(
        return_value="Hello! How are you?"
    )
    return service


@pytest.fixture
def chat_service(repository, gemini):
    return ChatService(repository, gemini)


def test_create_conversation(chat_service, repository):
    payload = ConversationCreate(title="Daily Life")

    result = chat_service.create_conversation("user_a", payload)

    assert result.id == "chat_1"
    repository.create.assert_called_once_with(
        user_id="user_a",
        title="Daily Life",
    )


def test_create_conversation_uses_default_title(
    chat_service,
    repository,
):
    payload = ConversationCreate()

    chat_service.create_conversation("user_a", payload)

    repository.create.assert_called_once_with(
        user_id="user_a",
        title="New conversation",
    )


def test_list_conversations(chat_service, repository):
    result = chat_service.list_conversations("user_a")

    assert len(result) == 1
    repository.list_for_user.assert_called_once_with("user_a")


def test_get_conversation_returns_messages(
    chat_service,
    repository,
):
    conversation, messages = chat_service.get_conversation(
        "user_a",
        "chat_1",
    )

    assert conversation.id == "chat_1"
    assert messages == []

    repository.list_messages.assert_called_once_with(
        "user_a",
        "chat_1",
        limit=100,
    )


def test_get_missing_conversation_raises_error(
    chat_service,
    repository,
):
    repository.get_for_user.return_value = None

    with pytest.raises(ConversationNotFoundError):
        chat_service.get_conversation("user_a", "missing")


def test_delete_conversation(chat_service, repository):
    chat_service.delete_conversation("user_a", "chat_1")

    repository.delete.assert_called_once_with(
        "user_a",
        "chat_1",
    )


def test_delete_missing_conversation_raises_error(
    chat_service,
    repository,
):
    repository.delete.return_value = False

    with pytest.raises(ConversationNotFoundError):
        chat_service.delete_conversation("user_a", "missing")


@pytest.mark.anyio
async def test_send_message_saves_user_and_assistant_messages(
    chat_service,
    repository,
    gemini,
):
    user_message, assistant_message = (
        await chat_service.send_message(
            "user_a",
            "chat_1",
            "Hello",
        )
    )

    assert user_message.role == "user"
    assert assistant_message.role == "assistant"

    assert repository.add_message.call_count == 2

    gemini.generate_reply.assert_awaited_once()


@pytest.mark.anyio
async def test_send_message_includes_recent_history(
    chat_service,
    repository,
    gemini,
):
    previous_message = SimpleNamespace(
        id="old_1",
        role="assistant",
        content="Welcome back!",
        created_at=datetime.now(UTC),
    )

    repository.list_messages.return_value = [previous_message]

    await chat_service.send_message(
        "user_a",
        "chat_1",
        "How are you?",
    )

    prompt = gemini.generate_reply.call_args.kwargs["message"]

    assert "Memora: Welcome back!" in prompt
    assert "User: How are you?" in prompt


@pytest.mark.anyio
async def test_send_message_to_missing_conversation_raises_error(
    chat_service,
    repository,
    gemini,
):
    repository.get_for_user.return_value = None

    with pytest.raises(ConversationNotFoundError):
        await chat_service.send_message(
            "user_a",
            "missing",
            "Hello",
        )

    gemini.generate_reply.assert_not_awaited()


@pytest.mark.anyio
async def test_gemini_failure_preserves_user_message(
    chat_service,
    repository,
    gemini,
):
    gemini.generate_reply.side_effect = RuntimeError(
        "Gemini unavailable"
    )

    with pytest.raises(ChatGenerationError):
        await chat_service.send_message(
            "user_a",
            "chat_1",
            "Hello",
        )

    repository.add_message.assert_called_once_with(
        "user_a",
        "chat_1",
        "user",
        "Hello",
    )


@pytest.mark.anyio
async def test_invalid_conversation_during_message_save(
    chat_service,
    repository,
    gemini,
):
    repository.add_message.side_effect = None
    repository.add_message.return_value = None

    with pytest.raises(ConversationNotFoundError):
        await chat_service.send_message(
            "user_a",
            "chat_1",
            "Hello",
        )

    gemini.generate_reply.assert_not_awaited()