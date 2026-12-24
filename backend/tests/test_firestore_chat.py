
"""Tests for the Firestore conversation repository."""

from datetime import UTC, datetime
from unittest.mock import Mock, call

import pytest

from app.repositories.firestore_chat import FirestoreChatRepository


@pytest.fixture
def repo():
    """Create a repository with mocked HTTP dependencies."""

    repository = FirestoreChatRepository.__new__(
        FirestoreChatRepository
    )

    repository.project_id = "test-project"
    repository.timeout = 10.0
    repository.base_url = (
        "https://firestore.googleapis.com/v1/"
        "projects/test-project/databases/(default)/documents"
    )
    repository.credentials = Mock()
    repository.credentials.valid = True
    repository.credentials.token = "test-token"
    repository.session = Mock()

    return repository


def conversation_document(update_time="2026-12-23T10:00:00Z"):
    return {
        "updateTime": update_time,
        "fields": {
            "title": {"stringValue": "Daily Life"},
            "created_at": {
                "timestampValue": "2026-12-23T09:00:00Z"
            },
            "updated_at": {
                "timestampValue": "2026-12-23T10:00:00Z"
            },
            "message_count": {"integerValue": "2"},
        },
        "name": (
            "projects/test-project/databases/(default)/documents/"
            "users/user_a/conversations/chat_1"
        ),
    }


def message_document(
    message_id="message_1",
    role="assistant",
    content="Hello there!",
):
    return {
        "name": (
            "projects/test-project/databases/(default)/documents/"
            "users/user_a/conversations/chat_1/messages/"
            f"{message_id}"
        ),
        "fields": {
            "role": {"stringValue": role},
            "content": {"stringValue": content},
            "created_at": {
                "timestampValue": "2026-12-23T10:00:00Z"
            },
        },
    }

def successful_response(status_code=200):
    response = Mock()
    response.status_code = status_code
    response.raise_for_status.return_value = None
    return response


def test_create_conversation(repo):
    repo.session.patch.return_value = successful_response()

    conversation = repo.create("user_a", "Daily Life")

    assert conversation.id
    assert conversation.user_id == "user_a"
    assert conversation.title == "Daily Life"
    assert conversation.message_count == 0

    url = repo.session.patch.call_args.args[0]
    assert "/users/user_a/conversations/" in url

    params = repo.session.patch.call_args.kwargs["params"]
    assert params == {"currentDocument.exists": "false"}


def test_list_conversations_is_user_scoped(repo):
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    repo.session.get.return_value.json.return_value = {
        "documents": [
            {
                "name": (
                    "projects/test-project/databases/(default)/documents/"
                    "users/user_a/conversations/chat_1"
                ),
                "fields": {
                    "title": {"stringValue": "Daily Life"},
                    "created_at": {"timestampValue": now},
                    "updated_at": {"timestampValue": now},
                    "message_count": {"integerValue": "2"},
                },
            }
        ]
    }

    conversations = repo.list_for_user("user_a")

    assert len(conversations) == 1
    assert conversations[0].id == "chat_1"
    assert conversations[0].user_id == "user_a"

    url = repo.session.get.call_args.args[0]
    assert "/users/user_a/conversations" in url
    assert "/users/user_b/" not in url


def test_get_missing_conversation_returns_none(repo):
    response = successful_response(404)
    repo.session.get.return_value = response

    conversation = repo.get_for_user("user_a", "missing")

    assert conversation is None


def test_list_messages_returns_chronological_order(repo):
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    repo.get_for_user = Mock(return_value=Mock())
    repo.session.get.return_value.json.return_value = {
        "documents": [
            {
                "name": "message_2",
                "fields": {
                    "role": {"stringValue": "assistant"},
                    "content": {"stringValue": "Hello there!"},
                    "created_at": {"timestampValue": now},
                },
            },
            {
                "name": "message_1",
                "fields": {
                    "role": {"stringValue": "user"},
                    "content": {"stringValue": "Hello"},
                    "created_at": {"timestampValue": now},
                },
            },
        ]
    }

    messages = repo.list_messages("user_a", "chat_1")

    assert len(messages) == 2
    assert messages[0].id == "message_1"
    assert messages[1].id == "message_2"


def test_add_message_updates_conversation_metadata(repo):
    from types import SimpleNamespace

    conversation = SimpleNamespace(
        id="chat_1",
        user_id="user_a",
        title="Daily Life",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        message_count=2,
    )

    repo.get_for_user = Mock(return_value=conversation)
    repo.session.post.return_value = successful_response()

    message = repo.add_message(
        "user_a",
        "chat_1",
        "user",
        "I went for a walk today.",
    )

    assert message is not None
    assert message.role == "user"
    assert message.content == "I went for a walk today."

    repo.session.post.assert_called_once()

    writes = repo.session.post.call_args.kwargs["json"]["writes"]

    assert len(writes) == 2
    assert writes[0]["update"]["fields"]["content"]["stringValue"] == (
        "I went for a walk today."
    )
    assert writes[0]["currentDocument"] == {"exists": False}
    assert writes[1]["currentDocument"] == {"exists": True}
    assert writes[1]["updateTransforms"][0]["fieldPath"] == "message_count"
    assert writes[1]["updateTransforms"][0]["increment"]["integerValue"] == "1"
    assert writes[1]["updateMask"]["fieldPaths"] == ["updated_at"]


def test_add_message_to_missing_conversation_returns_none(repo):
    repo.get_for_user = Mock(return_value=None)

    result = repo.add_message(
        "user_a",
        "missing",
        "user",
        "Hello",
    )

    assert result is None
    repo.session.post.assert_not_called()


def test_add_message_rejects_invalid_role(repo):
    repo.get_for_user = Mock(return_value=Mock())

    with pytest.raises(ValueError, match="Invalid conversation message role"):
        repo.add_message(
            "user_a",
            "chat_1",
            "admin",
            "This role should not be accepted.",
        )

    repo.session.post.assert_not_called()


def test_delete_missing_conversation_returns_false(repo):
    missing_parent = successful_response(404)

    empty_messages = successful_response()
    empty_messages.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        missing_parent,
        empty_messages,
    ]

    assert repo.delete("user_a", "missing") is False
    repo.session.delete.assert_not_called()
    repo.session.post.assert_not_called()

def test_delete_conversation_deletes_parent_before_messages(repo):
    parent_response = successful_response()
    parent_response.json.return_value = conversation_document()

    messages_response = successful_response()
    messages_response.json.return_value = {
        "documents": [message_document()]
    }

    empty_messages_response = successful_response()
    empty_messages_response.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        parent_response,
        messages_response,
        empty_messages_response,
    ]
    repo.session.delete.return_value = successful_response()
    repo.session.post.return_value = successful_response()

    assert repo.delete("user_a", "chat_1") is True

    repo.session.delete.assert_called_once()

    delete_call = repo.session.delete.call_args
    assert delete_call.kwargs["params"] == {
        "currentDocument.updateTime": "2026-12-23T10:00:00Z"
    }

    repo.session.post.assert_called_once()

    deleted_message = (
        repo.session.post.call_args.kwargs["json"]["writes"][0]["delete"]
    )
    assert deleted_message.endswith("/messages/message_1")

    # Parent deletion must happen before the message cleanup request.
    methods = [item[0] for item in repo.session.method_calls]
    assert methods.index("delete") < methods.index("post")


def test_delete_retries_when_parent_changes_concurrently(repo):
    first_lookup = successful_response()
    first_lookup.json.return_value = conversation_document("version-1")

    conflict_response = successful_response(409)

    second_lookup = successful_response()
    second_lookup.json.return_value = conversation_document("version-2")

    final_delete = successful_response()

    empty_messages = successful_response()
    empty_messages.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        first_lookup,
        second_lookup,
        empty_messages,
    ]
    repo.session.delete.side_effect = [
        conflict_response,
        final_delete,
    ]

    assert repo.delete("user_a", "chat_1") is True

    assert repo.session.delete.call_count == 2

    first_params = repo.session.delete.call_args_list[0].kwargs["params"]
    second_params = repo.session.delete.call_args_list[1].kwargs["params"]

    assert first_params["currentDocument.updateTime"] == "version-1"
    assert second_params["currentDocument.updateTime"] == "version-2"


def test_delete_continues_cleanup_if_parent_is_already_missing(repo):
    missing_parent = successful_response(404)

    messages_response = successful_response()
    messages_response.json.return_value = {
        "documents": [message_document()]
    }

    empty_messages = successful_response()
    empty_messages.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        missing_parent,
        messages_response,
        empty_messages,
    ]
    repo.session.post.return_value = successful_response()

    assert repo.delete("user_a", "chat_1") is True

    repo.session.delete.assert_not_called()
    repo.session.post.assert_called_once()


def test_delete_returns_false_when_parent_and_messages_are_missing(repo):
    missing_parent = successful_response(404)

    empty_messages = successful_response()
    empty_messages.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        missing_parent,
        empty_messages,
    ]

    assert repo.delete("user_a", "chat_1") is False

    repo.session.delete.assert_not_called()
    repo.session.post.assert_not_called()


def test_delete_fails_after_repeated_parent_conflicts(repo):
    lookups = []

    for version in range(1, 4):
        lookup = successful_response()
        lookup.json.return_value = conversation_document(
            f"version-{version}"
        )
        lookups.append(lookup)

    repo.session.get.side_effect = lookups
    repo.session.delete.side_effect = [
        successful_response(409),
        successful_response(409),
        successful_response(409),
    ]

    with pytest.raises(RuntimeError, match="changed repeatedly"):
        repo._delete_conversation_document("user_a", "chat_1")

    assert repo.session.delete.call_count == 3


def test_message_cleanup_failure_can_be_retried(repo):
    parent_missing = successful_response(404)

    messages_response = successful_response()
    messages_response.json.return_value = {
        "documents": [message_document()]
    }

    failed_batch = Mock()
    failed_batch.status_code = 500
    failed_batch.raise_for_status.side_effect = RuntimeError(
        "Simulated Firestore cleanup failure"
    )

    repo.session.get.side_effect = [
        parent_missing,
        messages_response,
    ]
    repo.session.post.return_value = failed_batch

    with pytest.raises(RuntimeError, match="Simulated Firestore"):
        repo.delete("user_a", "chat_1")

    # A later delete attempt can continue cleaning messages even though
    # the parent document has already been removed.
    remaining_messages = successful_response()
    remaining_messages.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        successful_response(404),
        remaining_messages,
    ]

    assert repo.delete("user_a", "chat_1") is False

def test_user_cannot_get_another_users_conversation(repo):
    response = successful_response(404)
    repo.session.get.return_value = response

    result = repo.get_for_user("user_b", "chat_1")

    assert result is None
    url = repo.session.get.call_args.args[0]
    assert "/users/user_b/conversations/chat_1" in url
    assert "/users/user_a/" not in url



def test_user_cannot_read_another_users_messages(repo):
    repo.get_for_user = Mock(return_value=None)

    result = repo.list_messages("user_b", "chat_1")

    assert result == []
    repo.session.get.assert_not_called()



def test_user_cannot_add_message_to_another_users_conversation(repo):
    repo.get_for_user = Mock(return_value=None)

    result = repo.add_message(
        "user_b",
        "chat_1",
        "user",
        "Unauthorized message",
    )

    assert result is None
    repo.session.post.assert_not_called()



def test_user_cannot_delete_another_users_conversation(repo):
    missing_parent = successful_response(404)

    empty_messages = successful_response()
    empty_messages.json.return_value = {"documents": []}

    repo.session.get.side_effect = [
        missing_parent,
        empty_messages,
    ]

    result = repo.delete("user_b", "chat_1")

    assert result is False

    requested_urls = [
        call.args[0]
        for call in repo.session.get.call_args_list
    ]

    assert any(
        "/users/user_b/conversations/chat_1" in url
        for url in requested_urls
    )

    assert all(
        "/users/user_a/" not in url
        for url in requested_urls
    )

    repo.session.delete.assert_not_called()
    repo.session.post.assert_not_called()

def test_add_message_uses_supplied_message_id(repo):
    from types import SimpleNamespace

    repo.get_for_user = Mock(return_value=SimpleNamespace())
    repo.session.post.return_value = successful_response()

    message = repo.add_message(
        "user_a",
        "chat_1",
        "assistant",
        "Hello there!",
        message_id="stable-message-id",
    )

    assert message is not None
    assert message.id == "stable-message-id"

    writes = repo.session.post.call_args.kwargs["json"]["writes"]
    assert writes[0]["update"]["name"].endswith(
        "/messages/stable-message-id"
    )


def test_add_message_recovers_after_uncertain_commit(repo):
    from types import SimpleNamespace
    import requests

    repo.get_for_user = Mock(return_value=SimpleNamespace())

    failed_commit = Mock()
    failed_commit.raise_for_status.side_effect = requests.Timeout(
        "Commit response timed out"
    )

    recovered_document = successful_response()
    recovered_document.json.return_value = message_document(
        message_id="stable-message-id",
        role="assistant",
        content="Hello there!",
    )

    repo.session.post.return_value = failed_commit
    repo.session.get.return_value = recovered_document

    message = repo.add_message(
        "user_a",
        "chat_1",
        "assistant",
        "Hello there!",
        message_id="stable-message-id",
    )

    assert message is not None
    assert message.id == "stable-message-id"
    assert message.content == "Hello there!"

    repo.session.post.assert_called_once()
    repo.session.get.assert_called_once()

    lookup_url = repo.session.get.call_args.args[0]
    assert lookup_url.endswith("/messages/stable-message-id")


def test_add_message_rethrows_commit_error_when_message_not_found(repo):
    from types import SimpleNamespace
    import requests

    repo.get_for_user = Mock(return_value=SimpleNamespace())

    failed_commit = Mock()
    failed_commit.raise_for_status.side_effect = requests.Timeout(
        "Commit response timed out"
    )

    missing_message = successful_response(404)

    repo.session.post.return_value = failed_commit
    repo.session.get.return_value = missing_message

    with pytest.raises(requests.Timeout, match="Commit response timed out"):
        repo.add_message(
            "user_a",
            "chat_1",
            "assistant",
            "Hello there!",
            message_id="stable-message-id",
        )


def test_add_message_rejects_existing_id_with_different_content(repo):
    from types import SimpleNamespace
    import requests

    repo.get_for_user = Mock(return_value=SimpleNamespace())

    failed_commit = Mock()
    failed_commit.raise_for_status.side_effect = requests.HTTPError(
        "Message already exists"
    )

    existing_document = successful_response()
    existing_document.json.return_value = message_document(
        message_id="stable-message-id",
        role="assistant",
        content="Different response",
    )

    repo.session.post.return_value = failed_commit
    repo.session.get.return_value = existing_document

    with pytest.raises(
        RuntimeError,
        match="Message ID already exists with different content",
    ):
        repo.add_message(
            "user_a",
            "chat_1",
            "assistant",
            "Hello there!",
            message_id="stable-message-id",
        )
def test_add_message_recovers_when_post_raises_connection_error(repo):
    import requests

    repo.session.post.side_effect = requests.ConnectionError(
        "Connection lost after sending request"
    )

    conversation_document = {
        "name": (
            "projects/test-project/databases/(default)/documents/"
            "users/user_a/conversations/chat_1"
        ),
        "fields": {
            "title": {"stringValue": "Test conversation"},
            "created_at": {
                "timestampValue": "2026-12-24T08:00:00Z"
            },
            "updated_at": {
                "timestampValue": "2026-12-24T08:00:00Z"
            },
            "message_count": {"integerValue": "1"},
        },
    }

    existing_document = message_document()
    existing_document["name"] = (
        repo._messages_url("user_a", "chat_1")
        + "/stable-message-123"
    )
    existing_document["fields"] = {
        "role": {"stringValue": "assistant"},
        "content": {"stringValue": "Hello!"},
        "created_at": {
            "timestampValue": "2026-12-24T08:00:00Z"
        },
    }

    conversation_response = successful_response()
    conversation_response.json.return_value = conversation_document

    message_response = successful_response()
    message_response.json.return_value = existing_document

    repo.session.get.side_effect = [
        conversation_response,
        message_response,
    ]

    result = repo.add_message(
        "user_a",
        "chat_1",
        "assistant",
        "Hello!",
        message_id="stable-message-123",
    )

    assert result.id == "stable-message-123"
    assert result.role == "assistant"
    assert result.content == "Hello!"

    repo.session.post.assert_called_once()
    assert repo.session.get.call_count == 2