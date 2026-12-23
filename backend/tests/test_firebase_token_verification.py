
import pytest

from firebase_admin import auth

from app.core.config import Settings
from app.core.firebase_auth import (
    FirebaseAuthenticationError,
    verify_firebase_token,
)


@pytest.fixture
def settings():
    return Settings(
        environment="production",
        allow_dev_identity=False,
        firebase_project_id="memora-5e25c",
    )


@pytest.fixture
def firebase_app(monkeypatch):
    app = object()

    monkeypatch.setattr(
        "app.core.firebase_auth.get_firebase_app",
        lambda settings: app,
    )

    return app


def test_valid_token_returns_decoded_claims(
    settings,
    firebase_app,
    monkeypatch,
):
    decoded = {
        "uid": "firebase-user-123",
        "email": "user@example.com",
    }

    verify_mock = lambda *args, **kwargs: decoded

    monkeypatch.setattr(
        "app.core.firebase_auth.auth.verify_id_token",
        verify_mock,
    )

    result = verify_firebase_token("valid-token", settings)

    assert result == decoded


def test_token_verification_uses_five_second_clock_skew(
    settings,
    firebase_app,
    monkeypatch,
):
    calls = []

    def fake_verify(token, **kwargs):
        calls.append((token, kwargs))
        return {"uid": "firebase-user-123"}

    monkeypatch.setattr(
        "app.core.firebase_auth.auth.verify_id_token",
        fake_verify,
    )

    verify_firebase_token("valid-token", settings)

    assert len(calls) == 1
    assert calls[0][0] == "valid-token"
    assert calls[0][1]["clock_skew_seconds"] == 5
    assert calls[0][1]["check_revoked"] is True
    assert calls[0][1]["app"] is firebase_app


@pytest.mark.parametrize(
    "exception",
    [
        auth.InvalidIdTokenError("Invalid token"),
        auth.ExpiredIdTokenError("Expired token", Exception("expired")),
        auth.RevokedIdTokenError("Revoked token"),
        auth.UserDisabledError("Disabled user"),
    ],
)
def test_authentication_exceptions_are_converted_to_authentication_error(
    settings,
    firebase_app,
    monkeypatch,
    exception,
):
    def fake_verify(*args, **kwargs):
        raise exception

    monkeypatch.setattr(
        "app.core.firebase_auth.auth.verify_id_token",
        fake_verify,
    )

    with pytest.raises(FirebaseAuthenticationError):
        verify_firebase_token("invalid-token", settings)


def test_certificate_fetch_failure_is_not_misclassified_as_invalid_token(
    settings,
    firebase_app,
    monkeypatch,
):
    infrastructure_error = auth.CertificateFetchError(
        "Unable to fetch Firebase certificates",
        Exception("network failure"),
    )

    def fake_verify(*args, **kwargs):
        raise infrastructure_error

    monkeypatch.setattr(
        "app.core.firebase_auth.auth.verify_id_token",
        fake_verify,
    )

    with pytest.raises(auth.CertificateFetchError):
        verify_firebase_token("valid-token", settings)


@pytest.mark.parametrize(
    "decoded",
    [
        {},
        {"uid": ""},
        {"uid": "   "},
        {"uid": None},
        {"uid": 123},
    ],
)
def test_missing_or_invalid_uid_is_rejected(
    settings,
    firebase_app,
    monkeypatch,
    decoded,
):
    def fake_verify(*args, **kwargs):
        return decoded

    monkeypatch.setattr(
        "app.core.firebase_auth.auth.verify_id_token",
        fake_verify,
    )

    with pytest.raises(FirebaseAuthenticationError):
        verify_firebase_token("valid-token", settings)


@pytest.mark.parametrize("token", ["", " ", "\t"])
def test_empty_token_is_rejected_without_verification(
    settings,
    monkeypatch,
    token,
):
    def fail_if_called(*args, **kwargs):
        pytest.fail("Firebase verification should not run for an empty token")

    monkeypatch.setattr(
        "app.core.firebase_auth.auth.verify_id_token",
        fail_if_called,
    )

    with pytest.raises(FirebaseAuthenticationError):
        verify_firebase_token(token, settings)
