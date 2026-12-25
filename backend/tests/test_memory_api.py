
"""Integration tests for the Memory API."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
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


def test_memory_api_requires_authentication_by_default():
    """The API must reject requests when development identity is disabled."""
    application = create_app(
        settings=Settings(
            environment="development",
            allow_dev_identity=False,
        )
    )

    with TestClient(application) as test_client:
        response = test_client.get("/api/v1/memories")

    assert response.status_code == 401


def test_create_memory(client):
    response = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={
            "title": "Family memories",
            "content": "A lovely family gathering.",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Family memories"
    assert data["content"] == "A lovely family gathering."
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data
    assert "user_id" not in data


def test_list_memories_only_returns_current_users_records(client):
    client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "A's note", "content": "Private note A."},
    )
    client.post(
        "/api/v1/memories",
        headers=user_headers("user-b"),
        json={"title": "B's note", "content": "Private note B."},
    )

    response = client.get(
        "/api/v1/memories",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "A's note"


def test_get_memory(client):
    created = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "My note", "content": "Remember this."},
    )
    memory_id = created.json()["id"]

    response = client.get(
        f"/api/v1/memories/{memory_id}",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 200
    assert response.json()["title"] == "My note"


def test_update_memory(client):
    created = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "Old title", "content": "Old content."},
    )
    memory_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/memories/{memory_id}",
        headers=user_headers("user-a"),
        json={"title": "Updated title"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"
    assert response.json()["content"] == "Old content."


def test_delete_memory(client):
    created = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "Temporary note", "content": "Delete me."},
    )
    memory_id = created.json()["id"]

    response = client.delete(
        f"/api/v1/memories/{memory_id}",
        headers=user_headers("user-a"),
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/v1/memories/{memory_id}",
        headers=user_headers("user-a"),
    )
    assert get_response.status_code == 404



@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_user_cannot_access_another_users_memory(client, method):
    created = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "Private note", "content": "User A's content."},
    )
    memory_id = created.json()["id"]

    url = f"/api/v1/memories/{memory_id}"
    headers = user_headers("user-b")

    if method == "get":
        response = client.get(url, headers=headers)
    elif method == "patch":
        response = client.patch(
            url,
            headers=headers,
            json={"title": "Attempted change"},
        )
    else:
        response = client.delete(url, headers=headers)

    assert response.status_code == 404


def test_missing_development_identity_is_rejected(client):
    response = client.get("/api/v1/memories")

    assert response.status_code == 401


def test_invalid_memory_creation_is_rejected(client):
    response = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "", "content": "Some content."},
    )

    assert response.status_code == 422


def test_empty_memory_update_is_rejected(client):
    created = client.post(
        "/api/v1/memories",
        headers=user_headers("user-a"),
        json={"title": "My note", "content": "Some content."},
    )
    memory_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/memories/{memory_id}",
        headers=user_headers("user-a"),
        json={},
    )

    assert response.status_code == 422

def test_memory_api_rejects_development_identity_in_production():
    """Development identity must never be accepted in production."""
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
            "/api/v1/memories",
            headers=user_headers("user-a"),
        )

    assert response.status_code == 401
