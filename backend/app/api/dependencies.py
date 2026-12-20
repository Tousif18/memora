
"""Shared API dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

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
    """Temporary development identity; not production authentication."""
    settings = request.app.state.settings

    if (
        settings.environment != "development"
        or not settings.allow_dev_identity
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication is required.",
        )

    user_id = request.headers.get("X-Dev-User-ID", "").strip()

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Development user identity is missing.",
        )

    if len(user_id) > 128:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid development user identity.",
        )

    return user_id
