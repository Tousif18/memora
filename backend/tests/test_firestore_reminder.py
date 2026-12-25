
"""Tests for the Firestore reminder repository."""

from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from app.repositories.firestore_reminder import (
    FirestoreReminderRepository,
)
from app.repositories.reminder import ReminderUpdateConflictError
from app.schemas.reminder import ReminderCreate, ReminderUpdate


@pytest.fixture
def repo():
    """Create a repository with mocked HTTP dependencies."""

    memory_repository = Mock()
    memory_repository.project_id = "test-project"
    memory_repository.timeout = 10.0
    memory_repository.base_url = (
        "https://firestore.googleapis.com/v1/"
        "projects/test-project/databases/(default)/documents"
    )
    memory_repository.credentials = Mock()
    memory_repository.credentials.valid = True
    memory_repository.credentials.token = "test-token"
    memory_repository.session = Mock()

    return FirestoreReminderRepository(memory_repository)


def firestore_timestamp():
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def firestore_document(
    reminder_id="reminder_1",
    user_id="user_a",
):
    now = firestore_timestamp()

    return {
        "name": (
            "projects/test-project/databases/(default)/documents/"
            f"users/{user_id}/reminders/{reminder_id}"
        ),
        "fields": {
            "title": {"stringValue": "Take medicine"},
            "description": {"stringValue": "After breakfast"},
            "due_at": {"timestampValue": now},
            "status": {"stringValue": "pending"},
            "created_at": {"timestampValue": now},
            "updated_at": {"timestampValue": now},
        },
        "updateTime": now,
    }


def test_create_reminder(repo):
    response = Mock()
    response.raise_for_status.return_value = None
    repo.session.patch.return_value = response

    reminder = repo.create(
        "user_a",
        ReminderCreate(
            title="Take medicine",
            description="After breakfast",
            due_at=datetime(2027, 1, 10, 8, 0, tzinfo=UTC),
        ),
    )

    assert reminder.id
    assert reminder.user_id == "user_a"
    assert reminder.status == "pending"

    call = repo.session.patch.call_args

    assert "/users/user_a/reminders/" in call.args[0]
    assert call.kwargs["params"] == {"currentDocument.exists": "false"}

    fields = call.kwargs["json"]["fields"]
    assert fields["title"]["stringValue"] == "Take medicine"
    assert fields["description"]["stringValue"] == "After breakfast"
    assert fields["status"]["stringValue"] == "pending"


def test_create_reminder_with_no_description(repo):
    response = Mock()
    response.raise_for_status.return_value = None
    repo.session.patch.return_value = response

    reminder = repo.create(
        "user_a",
        ReminderCreate(
            title="Morning walk",
            due_at=datetime(2027, 1, 10, 7, 0, tzinfo=UTC),
        ),
    )

    fields = repo.session.patch.call_args.kwargs["json"]["fields"]

    assert reminder.description is None
    assert fields["description"] == {"nullValue": None}


def test_list_reminders_is_user_scoped(repo):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {
        "documents": [firestore_document()]
    }
    repo.session.get.return_value = response

    reminders = repo.list_for_user("user_a")

    assert len(reminders) == 1
    assert reminders[0].id == "reminder_1"
    assert reminders[0].user_id == "user_a"
    assert reminders[0].title == "Take medicine"

    url = repo.session.get.call_args.args[0]
    assert "/users/user_a/reminders" in url
    assert "/users/user_b/" not in url


def test_get_reminder(repo):
    response = Mock()
    response.status_code = 200
    response.raise_for_status.return_value = None
    response.json.return_value = firestore_document()
    repo.session.get.return_value = response

    reminder = repo.get_for_user("user_a", "reminder_1")

    assert reminder is not None
    assert reminder.id == "reminder_1"
    assert reminder.status == "pending"
    assert reminder.description == "After breakfast"


def test_get_reminder_is_user_scoped(repo):
    response = Mock()
    response.status_code = 200
    response.raise_for_status.return_value = None
    response.json.return_value = firestore_document(user_id="user_b")
    repo.session.get.return_value = response

    reminder = repo.get_for_user("user_b", "reminder_1")

    assert reminder is not None
    assert reminder.user_id == "user_b"

    url = repo.session.get.call_args.args[0]
    assert "/users/user_b/reminders/reminder_1" in url
    assert "/users/user_a/" not in url


def test_get_missing_reminder_returns_none(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    reminder = repo.get_for_user("user_a", "missing")

    assert reminder is None


def test_update_reminder_uses_update_time_precondition(repo):
    document = firestore_document()

    lookup_response = Mock()
    lookup_response.status_code = 200
    lookup_response.raise_for_status.return_value = None
    lookup_response.json.return_value = document

    update_response = Mock()
    update_response.status_code = 200
    update_response.raise_for_status.return_value = None

    repo.session.get.return_value = lookup_response
    repo.session.patch.return_value = update_response

    reminder = repo.update(
        "user_a",
        "reminder_1",
        ReminderUpdate(status="completed"),
    )

    assert reminder is not None
    assert reminder.status == "completed"

    update_call = repo.session.patch.call_args
    params = update_call.kwargs["params"]
    fields = update_call.kwargs["json"]["fields"]

    assert params["currentDocument.updateTime"] == document["updateTime"]
    assert "status" in params["updateMask.fieldPaths"]
    assert fields["status"]["stringValue"] == "completed"


def test_update_reminder_rejects_stale_firestore_version(repo):
    lookup_response = Mock()
    lookup_response.status_code = 200
    lookup_response.raise_for_status.return_value = None
    lookup_response.json.return_value = firestore_document()

    conflict_response = Mock()
    conflict_response.status_code = 409

    repo.session.get.return_value = lookup_response
    repo.session.patch.return_value = conflict_response

    with pytest.raises(ReminderUpdateConflictError):
        repo.update(
            "user_a",
            "reminder_1",
            ReminderUpdate(status="completed"),
        )


def test_update_reminder_rejects_failed_precondition(repo):
    lookup_response = Mock()
    lookup_response.status_code = 200
    lookup_response.raise_for_status.return_value = None
    lookup_response.json.return_value = firestore_document()

    conflict_response = Mock()
    conflict_response.status_code = 400
    conflict_response.json.return_value = {
        "error": {
            "status": "FAILED_PRECONDITION",
        }
    }

    repo.session.get.return_value = lookup_response
    repo.session.patch.return_value = conflict_response

    with pytest.raises(ReminderUpdateConflictError):
        repo.update(
            "user_a",
            "reminder_1",
            ReminderUpdate(status="completed"),
        )


def test_update_missing_reminder_returns_none(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    reminder = repo.update(
        "user_a",
        "missing",
        ReminderUpdate(status="completed"),
    )

    assert reminder is None
    repo.session.patch.assert_not_called()


def test_user_cannot_update_another_users_reminder(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    reminder = repo.update(
        "user_b",
        "reminder_1",
        ReminderUpdate(status="completed"),
    )

    assert reminder is None
    repo.session.patch.assert_not_called()


def test_delete_missing_reminder(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    assert repo.delete("user_a", "missing") is False
    repo.session.delete.assert_not_called()


def test_delete_reminder_uses_update_time_precondition(repo):
    lookup_response = Mock()
    lookup_response.status_code = 200
    lookup_response.raise_for_status.return_value = None
    lookup_response.json.return_value = firestore_document()

    delete_response = Mock()
    delete_response.status_code = 200
    delete_response.raise_for_status.return_value = None

    repo.session.get.return_value = lookup_response
    repo.session.delete.return_value = delete_response

    assert repo.delete("user_a", "reminder_1") is True

    call = repo.session.delete.call_args

    assert call.kwargs["params"]["currentDocument.updateTime"]
    assert call.args[0].endswith("/users/user_a/reminders/reminder_1")


def test_user_cannot_delete_another_users_reminder(repo):
    response = Mock()
    response.status_code = 404
    repo.session.get.return_value = response

    assert repo.delete("user_b", "reminder_1") is False
    repo.session.delete.assert_not_called()


def test_decode_null_description(repo):
    document = firestore_document()
    document["fields"]["description"] = {"nullValue": None}

    reminder = repo._decode_document(document, "user_a")

    assert reminder.description is None
