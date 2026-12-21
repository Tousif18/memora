
"""Shared API dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from app.core.firebase_auth import (
    FirebaseAuthenticationError,
    verify_firebase_token,
)
from app.repositories.memory import MemoryRepository
from app.services.memory import MemoryService


def get_memory_repository(request: Request) -> MemoryRepository:
    """Return the repository configured for this application."""
    return request.app.state.memory_repository


def get_memory_service(
    repository: Annotated[
        MemoryRepository,
        Depends(get_memory_repository),
    ],
) -> MemoryService:
    """Build a memory service using the application repository."""
    return MemoryService(repository)


def get_current_user_id(request: Request) -> str:
    """Resolve the current user from Firebase or explicit dev identity."""

    settings = request.app.state.settings

    authorization = request.headers.get("Authorization")

    # Firebase authentication is preferred whenever an Authorization
    # header is supplied. Never fall back to development identity if
    # that header is malformed or its token is invalid.
    if authorization is not None:
        scheme, separator, token = authorization.partition(" ")

        if (
            not separator
            or scheme.lower() != "bearer"
            or not token.strip()
            or " " in token.strip()
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication is required.",
            )

        try:
            decoded_token = verify_firebase_token(
                token.strip(),
                settings,
            )
        except FirebaseAuthenticationError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication is required.",
            ) from None

        return decoded_token["uid"]

    # Temporary development identity is allowed only when explicitly
    # enabled in the development environment.
    if (
        settings.environment == "development"
        and settings.allow_dev_identity
    ):
        user_id = request.headers.get("X-Dev-User-ID", "").strip()

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication is required.",
            )

        if len(user_id) > 128:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication is required.",
            )

        return user_id

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication is required.",
    )
