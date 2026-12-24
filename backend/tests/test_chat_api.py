
"""API tests for Memora conversations."""

from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.core.config import Settings
from app.repositories.chat_in_memory import InMemoryChatRepository


@pytest.fixture
def setup_app():
    settings = Settings(allow_dev_identity=True)

    repository = InMemoryChatRepository()
    app = create_app(
        settings=settings,
        chat_repository=repository,
    )

    gemini = Mock()
    gemini.generate_reply = AsyncMock(
        return_value="Hello! How are you today?"
    )

    app.state.gemini_service = gemini

    return app, repository, gemini


@pytest.fixture
def client(setup_app):
    app, _, _ = setup_app
    return TestClient(app)


def auth(user_id="user_a"):
    return {"X-Dev-User-ID": user_id}


def test_create_conversation(client):
    response = client.post(
        "/conversations",
        headers=auth(),
        json={"title": "Daily Life"},
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Daily Life"
    assert response.json()["message_count"] == 0


def test_list_conversations_is_user_scoped(client):
    client.post(
        "/conversations",
        headers=auth("user_a"),
        json={"title": "User A conversation"},
    )

    client.post(
        "/conversations",
        headers=auth("user_b"),
        json={"title": "User B conversation"},
    )

    response = client.get(
        "/conversations",
        headers=auth("user_a"),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "User A conversation"


def test_get_conversation(client):
    created = client.post(
        "/conversations",
        headers=auth(),
        json={"title": "Daily Life"},
    )

    conversation_id = created.json()["id"]

    response = client.get(
        f"/conversations/{conversation_id}",
        headers=auth(),
    )

    assert response.status_code == 200
    assert response.json()["id"] == conversation_id
    assert response.json()["messages"] == []


def test_user_cannot_get_another_users_conversation(client):
    created = client.post(
        "/conversations",
        headers=auth("user_a"),
        json={"title": "Private conversation"},
    )

    conversation_id = created.json()["id"]

    response = client.get(
        f"/conversations/{conversation_id}",
        headers=auth("user_b"),
    )

    assert response.status_code == 404


def test_delete_conversation(client):
    created = client.post(
        "/conversations",
        headers=auth(),
        json={"title": "Temporary conversation"},
    )

    conversation_id = created.json()["id"]

    response = client.delete(
        f"/conversations/{conversation_id}",
        headers=auth(),
    )

    assert response.status_code == 204


def test_user_cannot_delete_another_users_conversation(client):
    created = client.post(
        "/conversations",
        headers=auth("user_a"),
        json={"title": "Private conversation"},
    )

    conversation_id = created.json()["id"]

    response = client.delete(
        f"/conversations/{conversation_id}",
        headers=auth("user_b"),
    )

    assert response.status_code == 404


def test_send_message(client, setup_app):
    app, _, gemini = setup_app

    created = client.post(
        "/conversations",
        headers=auth(),
        json={"title": "Daily Life"},
    )

    conversation_id = created.json()["id"]

    response = client.post(
        f"/conversations/{conversation_id}/messages",
        headers=auth(),
        json={"content": "Hello Memora"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user_message"]["content"] == "Hello Memora"
    assert data["user_message"]["role"] == "user"

    assert (
        data["assistant_message"]["content"]
        == "Hello! How are you today?"
    )
    assert data["assistant_message"]["role"] == "assistant"

    gemini.generate_reply.assert_awaited_once()


def test_user_cannot_send_message_to_another_users_conversation(
    client,
    setup_app,
):
    _, _, gemini = setup_app

    created = client.post(
        "/conversations",
        headers=auth("user_a"),
        json={"title": "Private conversation"},
    )

    conversation_id = created.json()["id"]

    response = client.post(
        f"/conversations/{conversation_id}/messages",
        headers=auth("user_b"),
        json={"content": "Can I access this?"},
    )

    assert response.status_code == 404
    gemini.generate_reply.assert_not_awaited()


def test_chat_requires_authentication():
    app = create_app(settings=Settings())

    client = TestClient(app)

    response = client.get("/conversations")

    assert response.status_code == 401


def test_gemini_failure_returns_service_unavailable(setup_app):
    app, _, gemini = setup_app

    gemini.generate_reply.side_effect = RuntimeError(
        "Gemini unavailable"
    )

    client = TestClient(app)

    created = client.post(
        "/conversations",
        headers=auth(),
        json={"title": "Daily Life"},
    )

    conversation_id = created.json()["id"]

    response = client.post(
        f"/conversations/{conversation_id}/messages",
        headers=auth(),
        json={"content": "Hello"},
    )

    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"]
def test_assistant_persistence_failure_returns_service_unavailable(
    setup_app,
):
    app, repository, gemini = setup_app

    original_add_message = repository.add_message

    def fail_assistant_save(
        user_id,
        conversation_id,
        role,
        content,
        message_id=None,
    ):
        if role == "assistant":
            raise RuntimeError("Firestore unavailable")

        return original_add_message(
            user_id,
            conversation_id,
            role,
            content,
            message_id=message_id,
        )

    repository.add_message = fail_assistant_save

    client = TestClient(app)

    created = client.post(
        "/conversations",
        headers=auth(),
        json={"title": "Daily Life"},
    )

    conversation_id = created.json()["id"]

    response = client.post(
        f"/conversations/{conversation_id}/messages",
        headers=auth(),
        json={"content": "Hello"},
    )

    assert response.status_code == 503

    assert "response was generated" in response.json()["detail"]
    assert "could not be saved" in response.json()["detail"]

    gemini.generate_reply.assert_awaited_once()
