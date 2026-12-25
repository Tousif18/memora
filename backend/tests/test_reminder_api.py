
"""Integration tests for the Reminder API."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.api.dependencies import get_reminder_service
from app.repositories.reminder import ReminderUpdateConflictError
from app.repositories.memory_in_memory import InMemoryMemoryRepository

@pytest.fixture
def client():
    """Create a test client with development identity enabled."""
    settings = Settings(
        environment="development",
        allow_dev_identity=True,
    )
    application = create_app(settings=settings)

    with TestClient(application) as test_client:
        yield test_client


def user_headers(user_id: str) -> dict[str, str]:
    """Build temporary development identity headers."""
    return {"X-Dev-User-ID": user_id}


def reminder_payload(
    title: str = "Take medicine",
) -> dict:
    return {
        "title": title,
        "description": "After breakfast",
        "due_at": "2027-01-10T08:00:00+05:30",
    }


def create_reminder(client, user_id="user-a", title="Take medicine"):
    return client.post(
        "/api/v1/reminders",
        headers=user_headers(user_id),
        json=reminder_payload(title),
    )


def test_reminder_api_requires_authentication():
    application = create_app(
        settings=Settings(
            environment="development",
            allow_dev_identity=False,
        )
    )

    with TestClient(application) as test_client:
        response = test_client.get("/api/v1/reminders")

    assert response.status_code == 401


def test_create_reminder(client):
    response = create_reminder(client)

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Take medicine"
    assert data["description"] == "After breakfast"
    assert data["status"] == "pending"
    assert data["due_at"] == "2027-01-10T08:00:00+05:30"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data
    assert "user_id" not in data


def test_list_reminders_only_returns_current_users_records(client):
    create_reminder(client, "user-a", "A's reminder")
    create_reminder(client, "user-b", "B's reminder")

    response = client.get(
        "/api/v1/reminders",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "A's reminder"


def test_get_reminder(client):
    created = create_reminder(client)
    reminder_id = created.json()["id"]

    response = client.get(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Take medicine"


def test_get_missing_reminder(client):
    response = client.get(
        "/api/v1/reminders/missing-id",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 404


def test_update_reminder(client):
    created = create_reminder(client)
    reminder_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
        json={
            "title": "Take medicine in the evening",
            "status": "completed",
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Take medicine in the evening"
    assert response.json()["status"] == "completed"


def test_dismiss_reminder(client):
    created = create_reminder(client)
    reminder_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
        json={"status": "dismissed"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "dismissed"


def test_delete_reminder(client):
    created = create_reminder(client)
    reminder_id = created.json()["id"]

    response = client.delete(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
    )

    assert get_response.status_code == 404


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_user_cannot_access_another_users_reminder(client, method):
    created = create_reminder(client, "user-a")
    reminder_id = created.json()["id"]

    url = f"/api/v1/reminders/{reminder_id}"
    headers = user_headers("user-b")

    if method == "get":
        response = client.get(url, headers=headers)
    elif method == "patch":
        response = client.patch(
            url,
            headers=headers,
            json={"status": "completed"},
        )
    else:
        response = client.delete(url, headers=headers)

    assert response.status_code == 404


def test_missing_development_identity_is_rejected(client):
    response = client.get("/api/v1/reminders")

    assert response.status_code == 401


def test_invalid_reminder_creation_is_rejected(client):
    response = client.post(
        "/api/v1/reminders",
        headers=user_headers("user-a"),
        json={
            "title": "",
            "due_at": "2027-01-10T08:00:00+05:30",
        },
    )

    assert response.status_code == 422


def test_timezone_naive_reminder_is_rejected(client):
    response = client.post(
        "/api/v1/reminders",
        headers=user_headers("user-a"),
        json={
            "title": "Take medicine",
            "due_at": "2027-01-10T08:00:00",
        },
    )

    assert response.status_code == 422


def test_invalid_reminder_status_is_rejected(client):
    created = create_reminder(client)
    reminder_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
        json={"status": "snoozed"},
    )

    assert response.status_code == 422


def test_empty_reminder_update_is_rejected(client):
    created = create_reminder(client)
    reminder_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/reminders/{reminder_id}",
        headers=user_headers("user-a"),
        json={},
    )

    assert response.status_code == 422


def test_reminder_api_rejects_development_identity_in_production():
    application = create_app(
        settings=Settings(
            environment="production",
            storage_backend="firestore",
            allow_dev_identity=True,
        ),
        memory_repository=InMemoryMemoryRepository(),
    )

    with TestClient(application) as test_client:
        response = test_client.get(
            "/api/v1/reminders",
            headers=user_headers("user-a"),
        )

    assert response.status_code == 401
def test_update_reminder_returns_409_on_concurrent_conflict():
    class ConflictingReminderService:
        def update(self, user_id, reminder_id, changes):
            raise ReminderUpdateConflictError(
                "Reminder changed during update."
            )

    application = create_app(
        settings=Settings(
            environment="development",
            allow_dev_identity=True,
        )
    )

    application.dependency_overrides[get_reminder_service] = (
        lambda: ConflictingReminderService()
    )

    try:
        with TestClient(application) as test_client:
            response = test_client.patch(
                "/api/v1/reminders/reminder_1",
                headers=user_headers("user-a"),
                json={"status": "completed"},
            )
    finally:
        application.dependency_overrides.clear()

    assert response.status_code == 409
    assert "changed by another request" in response.json()["detail"]
