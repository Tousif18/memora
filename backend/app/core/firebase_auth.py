
"""Firebase Authentication integration."""

from typing import Any

import firebase_admin
from firebase_admin import auth

from app.core.config import Settings


class FirebaseAuthenticationError(Exception):
    """Raised when a Firebase ID token cannot be verified."""


def get_firebase_app(settings: Settings) -> firebase_admin.App:
    """Return the Firebase Admin app, initializing it when necessary."""

    project_id = settings.firebase_project_id.strip()

    if not project_id:
        raise RuntimeError("Firebase project ID is not configured.")

    try:
        app = firebase_admin.get_app()
    except ValueError:
        app = firebase_admin.initialize_app(
            options={"projectId": project_id}
        )

    configured_project = app.project_id

    if configured_project != project_id:
        raise RuntimeError("Firebase project configuration mismatch.")

    return app


def verify_firebase_token(
    token: str,
    settings: Settings,
) -> dict[str, Any]:
    """Verify a Firebase ID token and return its decoded claims."""

    if not token or not token.strip():
        raise FirebaseAuthenticationError(
            "Firebase authentication failed."
        )

    try:
        app = get_firebase_app(settings)

        decoded_token = auth.verify_id_token(
            token,
            app=app,
            check_revoked=True,
            clock_skew_seconds=5,
        )

    except (
        auth.InvalidIdTokenError,
        auth.ExpiredIdTokenError,
        auth.RevokedIdTokenError,
        auth.UserDisabledError,
        ValueError,
    ) as exc:
        raise FirebaseAuthenticationError(
            "Firebase authentication failed."
        ) from exc

    uid = decoded_token.get("uid")

    if not isinstance(uid, str) or not uid.strip():
        raise FirebaseAuthenticationError(
            "Firebase authentication failed."
        )

    return decoded_token
