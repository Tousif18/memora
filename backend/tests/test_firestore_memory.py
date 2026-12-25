
"""Tests for the REST-based Firestore memory repository."""

from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from app.repositories.firestore_memory import (
    FIRESTORE_SCOPE,
    FirestoreMemoryRepository,
)
from app.schemas.memory import MemoryCreate, MemoryUpdate


@pytest.fixture
def repo():
    """Create a repository with mocked HTTP dependencies."""

    repository = FirestoreMemoryRepository.__new__(
        FirestoreMemoryRepository
    )

    repository.project_id = "test-project"
    repository.timeout = 10.0
    repository.base_url = (
        "https://firestore.googleapis.com/v1/"
        "projects/test-project/databases/(default)/documents"
    )
    repository.session = Mock()
    repository._headers = Mock(return_value={
        "Authorization": "Bearer test-token",
        "Content-Type": "application/json",
    })

    return repository


def test_create_memory(repo):
    response = Mock()
    response.raise_for_status.return_value = None
    repo.session.patch.return_value = response

    memory = repo.create(
        "user_a",
        MemoryCreate(title="Family", content="Birthday."),
    )

    assert memory.id
    assert memory.user_id == "user_a"
    assert memory.title == "Family"
    assert memory.content == "Birthday."
    assert memory.created_at == memory.updated_at

    call = repo.session.patch.call_args
    assert "/users/user_a/memories/" in call.args[0]


def test_list_memories_is_user_scoped(repo):
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    repo.session.get.return_value.json.return_value = {
        "documents": [
            {
                "name": "projects/test-project/databases/(default)/documents/"
                        "users/user_a/memories/memory_1",
                "fields": {
                    "title": {"stringValue": "Family"},
                    "content": {"stringValue": "Birthday."},
                    "created_at": {"timestampValue": now},
                    "updated_at": {"timestampValue": now},
                },
            }
        ]
    }

    memories = repo.list_for_user("user_a")

    assert len(memories) == 1
    assert memories[0].id == "memory_1"
    assert memories[0].user_id == "user_a"

    url = repo.session.get.call_args.args[0]
    assert "/users/user_a/memories" in url
    assert "/users/user_b/" not in url


def test_get_memory_for_owner(repo):
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    repo.session.get.return_value.json.return_value = {
        "name": "projects/test-project/databases/(default)/documents/"
                "users/user_a/memories/memory_1",
        "fields": {
            "title": {"stringValue": "Family"},
            "content": {"stringValue": "Birthday."},
            "created_at": {"timestampValue": now},
            "updated_at": {"timestampValue": now},
        },
    }

    memory = repo.get_for_user("user_a", "memory_1")

    assert memory is not None
    assert memory.id == "memory_1"
    assert memory.title == "Family"


def test_get_missing_memory_returns_none(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    memory = repo.get_for_user("user_a", "missing")

    assert memory is None


def test_update_memory(repo):
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    repo.session.get.return_value.json.return_value = {
        "name": "projects/test-project/databases/(default)/documents/"
                "users/user_a/memories/memory_1",
        "fields": {
            "title": {"stringValue": "Old title"},
            "content": {"stringValue": "Old content"},
            "created_at": {"timestampValue": now},
            "updated_at": {"timestampValue": now},
        },
    }

    response = Mock()
    response.raise_for_status.return_value = None
    repo.session.patch.return_value = response

    updated = repo.update(
        "user_a",
        "memory_1",
        MemoryUpdate(title="New title"),
    )

    assert updated is not None
    assert updated.title == "New title"
    assert updated.content == "Old content"
    repo.session.patch.assert_called_once()



def test_delete_memory(repo):
    lookup_response = Mock()
    lookup_response.status_code = 200
    lookup_response.json.return_value = {
        "updateTime": "2026-12-21T10:00:00.000000Z"
    }
    repo.session.get.return_value = lookup_response

    delete_response = Mock()
    delete_response.status_code = 200
    delete_response.raise_for_status.return_value = None
    repo.session.delete.return_value = delete_response

    deleted = repo.delete("user_a", "memory_1")

    assert deleted is True

    # Verify that existence was checked first.
    repo.session.get.assert_called_once()

    get_url = repo.session.get.call_args.args[0]
    assert "/users/user_a/memories/memory_1" in get_url

    # Verify that deletion uses Firestore's updateTime precondition.
    repo.session.delete.assert_called_once()

    delete_call = repo.session.delete.call_args
    assert "/users/user_a/memories/memory_1" in delete_call.args[0]
    assert delete_call.kwargs["params"] == {
        "currentDocument.updateTime": "2026-12-21T10:00:00.000000Z"
    }


def test_delete_missing_memory(repo):
    lookup_response = Mock()
    lookup_response.status_code = 404
    repo.session.get.return_value = lookup_response

    deleted = repo.delete("user_a", "missing")

    assert deleted is False

    # A missing document must never trigger a DELETE request.
    repo.session.get.assert_called_once()
    repo.session.delete.assert_not_called()


def test_delete_fails_if_update_time_is_missing(repo):
    lookup_response = Mock()
    lookup_response.status_code = 200
    lookup_response.json.return_value = {}
    repo.session.get.return_value = lookup_response

    with pytest.raises(
        RuntimeError,
        match="Firestore document is missing its updateTime",
    ):
        repo.delete("user_a", "memory_1")

    repo.session.delete.assert_not_called()

def test_user_cannot_get_another_users_memory(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    memory = repo.get_for_user("user_b", "memory_1")

    assert memory is None
    request_url = repo.session.get.call_args.args[0]
    assert "/users/user_b/memories/memory_1" in request_url
    assert "/users/user_a/" not in request_url



def test_user_cannot_update_another_users_memory(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    memory = repo.update(
        "user_b",
        "memory_1",
        MemoryUpdate(title="Unauthorized change"),
    )

    assert memory is None
    repo.session.patch.assert_not_called()



def test_user_cannot_delete_another_users_memory(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    deleted = repo.delete("user_b", "memory_1")

    assert deleted is False
    repo.session.delete.assert_not_called()


def test_constructor_loads_service_account_credentials(monkeypatch):
    """Explicit credential paths must use the service-account loader."""
    credentials = Mock()
    credentials.project_id = "test-project"
    loader = Mock(return_value=credentials)

    monkeypatch.setattr(
        "app.repositories.firestore_memory.service_account."
        "Credentials.from_service_account_file",
        loader,
    )

    repository = FirestoreMemoryRepository(
        project_id="test-project",
        credentials_path="test-service-account.json",
    )

    loader.assert_called_once_with(
        "test-service-account.json",
        scopes=[FIRESTORE_SCOPE],
    )
    assert repository.credentials is credentials
    assert repository.project_id == "test-project"


def test_constructor_uses_application_default_credentials(monkeypatch):
    """Missing credential paths must use Application Default Credentials."""
    credentials = Mock()
    default_credentials = Mock(return_value=(credentials, "test-project"))

    monkeypatch.setattr(
        "app.repositories.firestore_memory.google.auth.default",
        default_credentials,
    )

    repository = FirestoreMemoryRepository(
        project_id="test-project",
    )

    default_credentials.assert_called_once_with(
        scopes=[FIRESTORE_SCOPE],
    )
    assert repository.credentials is credentials
    assert repository.project_id == "test-project"


def test_constructor_rejects_mismatched_adc_project(monkeypatch):
    """ADC project mismatch must prevent accidental cross-project access."""
    credentials = Mock()
    default_credentials = Mock(return_value=(credentials, "other-project"))

    monkeypatch.setattr(
        "app.repositories.firestore_memory.google.auth.default",
        default_credentials,
    )

    with pytest.raises(
        RuntimeError,
        match="Google credentials project does not match",
    ):
        FirestoreMemoryRepository(
            project_id="test-project",
        )


def test_create_memory_uses_only_requested_users_collection(repo):
    response = Mock()
    response.raise_for_status.return_value = None
    repo.session.patch.return_value = response

    memory = repo.create(
        "user_b",
        MemoryCreate(
            title="Private note",
            content="This belongs to user B.",
        ),
    )

    request_url = repo.session.patch.call_args.args[0]

    assert memory.user_id == "user_b"
    assert "/users/user_b/memories/" in request_url
    assert "/users/user_a/" not in request_url


def test_list_memories_uses_only_requested_users_collection(repo):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {"documents": []}
    repo.session.get.return_value = response

    memories = repo.list_for_user("user_b")

    request_url = repo.session.get.call_args.args[0]

    assert memories == []
    assert "/users/user_b/memories" in request_url
    assert "/users/user_a/" not in request_url


def test_constructor_rejects_mismatched_service_account_project(
    monkeypatch,
):
    credentials = Mock()
    credentials.project_id = "other-project"

    loader = Mock(return_value=credentials)

    monkeypatch.setattr(
        "app.repositories.firestore_memory.service_account."
        "Credentials.from_service_account_file",
        loader,
    )

    with pytest.raises(
        RuntimeError,
        match="Google credentials project does not match",
    ):
        FirestoreMemoryRepository(
            project_id="test-project",
            credentials_path="test-service-account.json",
        )