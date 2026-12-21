
"""Tests for Firebase-backed API authentication."""

import pytest
from fastapi import FastAPI, Depends, HTTPException
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user_id
from app.core.config import Settings
from app.core.firebase_auth import FirebaseAuthenticationError


@pytest.fixture
def app():
    application = FastAPI()

    application.state.settings = Settings(
        environment="production",
        allow_dev_identity=False,
    )

    application.add_api_route(
        "/protected",
        lambda user_id=Depends(get_current_user_id): {
            "user_id": user_id
        },
        methods=["GET"],
    )

    return application


def test_valid_firebase_token_returns_verified_uid(app, monkeypatch):
    def fake_verify(token, settings):
        assert token == "valid-token"
        return {"uid": "firebase-user-123"}

    monkeypatch.setattr(
        "app.api.dependencies.verify_firebase_token",
        fake_verify,
    )

    with TestClient(app) as client:
        response = client.get(
            "/protected",
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 200
    assert response.json() == {"user_id": "firebase-user-123"}


@pytest.mark.parametrize(
    "authorization",
    [
        "invalid-token",
        "Basic some-token",
        "Bearer",
        "Bearer ",
        "Bearer token extra",
    ],
)
def test_malformed_authorization_header_is_rejected(
    app,
    authorization,
):
    with TestClient(app) as client:
        response = client.get(
            "/protected",
            headers={"Authorization": authorization},
        )

    assert response.status_code == 401


def test_invalid_firebase_token_is_rejected(app, monkeypatch):
    def fake_verify(token, settings):
        raise FirebaseAuthenticationError(
            "Firebase authentication failed."
        )

    monkeypatch.setattr(
        "app.api.dependencies.verify_firebase_token",
        fake_verify,
    )

    with TestClient(app) as client:
        response = client.get(
            "/protected",
            headers={"Authorization": "Bearer invalid-token"},
        )

    assert response.status_code == 401


def test_missing_authentication_is_rejected(app):
    with TestClient(app) as client:
        response = client.get("/protected")

    assert response.status_code == 401


def test_development_identity_is_rejected_in_production(app):
    with TestClient(app) as client:
        response = client.get(
            "/protected",
            headers={"X-Dev-User-ID": "test-user"},
        )

    assert response.status_code == 401


def test_invalid_firebase_token_does_not_fall_back_to_dev_identity(
    app,
    monkeypatch,
):
    app.state.settings = Settings(
        environment="development",
        allow_dev_identity=True,
    )

    def fake_verify(token, settings):
        raise FirebaseAuthenticationError(
            "Firebase authentication failed."
        )

    monkeypatch.setattr(
        "app.api.dependencies.verify_firebase_token",
        fake_verify,
    )

    with TestClient(app) as client:
        response = client.get(
            "/protected",
            headers={
                "Authorization": "Bearer invalid-token",
                "X-Dev-User-ID": "fallback-user",
            },
        )

    assert response.status_code == 401


def test_development_identity_works_when_explicitly_enabled(app):
    app.state.settings = Settings(
        environment="development",
        allow_dev_identity=True,
    )

    with TestClient(app) as client:
        response = client.get(
            "/protected",
            headers={"X-Dev-User-ID": "local-user"},
        )

    assert response.status_code == 200
    assert response.json() == {"user_id": "local-user"}
