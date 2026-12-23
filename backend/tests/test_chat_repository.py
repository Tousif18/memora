
"""Tests for the in-memory conversation repository."""

import pytest

from app.repositories.chat_in_memory import InMemoryChatRepository


@pytest.fixture
def repo():
    return InMemoryChatRepository()


def test_create_conversation(repo):
    conversation = repo.create("user_a", "Daily Life")

    assert conversation.id
    assert conversation.user_id == "user_a"
    assert conversation.title == "Daily Life"
    assert conversation.message_count == 0


def test_list_conversations_is_user_scoped(repo):
    repo.create("user_a", "Conversation A")
    repo.create("user_b", "Conversation B")

    conversations = repo.list_for_user("user_a")

    assert len(conversations) == 1
    assert conversations[0].title == "Conversation A"


def test_get_conversation_for_another_user_returns_none(repo):
    conversation = repo.create("user_a", "Private conversation")

    result = repo.get_for_user("user_b", conversation.id)

    assert result is None


def test_add_message_updates_conversation(repo):
    conversation = repo.create("user_a", "Daily Life")

    message = repo.add_message(
        "user_a",
        conversation.id,
        "user",
        "Hello Memora",
    )

    assert message is not None
    assert message.role == "user"
    assert message.content == "Hello Memora"
    assert conversation.message_count == 1


def test_list_messages_preserves_chronological_order(repo):
    conversation = repo.create("user_a", "Daily Life")

    repo.add_message("user_a", conversation.id, "user", "Hello")
    repo.add_message(
        "user_a",
        conversation.id,
        "assistant",
        "Hello! How are you?",
    )

    messages = repo.list_messages(
        "user_a",
        conversation.id,
    )

    assert [message.content for message in messages] == [
        "Hello",
        "Hello! How are you?",
    ]


def test_list_messages_respects_limit(repo):
    conversation = repo.create("user_a", "Daily Life")

    for number in range(5):
        repo.add_message(
            "user_a",
            conversation.id,
            "user",
            f"Message {number}",
        )

    messages = repo.list_messages(
        "user_a",
        conversation.id,
        limit=2,
    )

    assert len(messages) == 2
    assert messages[0].content == "Message 3"
    assert messages[1].content == "Message 4"


def test_invalid_message_role_is_rejected(repo):
    conversation = repo.create("user_a", "Daily Life")

    with pytest.raises(ValueError):
        repo.add_message(
            "user_a",
            conversation.id,
            "admin",
            "Invalid role",
        )


def test_delete_conversation_removes_messages(repo):
    conversation = repo.create("user_a", "Daily Life")

    repo.add_message(
        "user_a",
        conversation.id,
        "user",
        "Hello",
    )

    deleted = repo.delete("user_a", conversation.id)

    assert deleted is True
    assert repo.get_for_user("user_a", conversation.id) is None
    assert repo.list_messages("user_a", conversation.id) == []


def test_user_cannot_delete_another_users_conversation(repo):
    conversation = repo.create("user_a", "Private conversation")

    deleted = repo.delete("user_b", conversation.id)

    assert deleted is False
    assert repo.get_for_user("user_a", conversation.id) is not None
