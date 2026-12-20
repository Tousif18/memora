
"""Repository contract for user-owned memory notes."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Protocol

from app.schemas.memory import MemoryCreate, MemoryUpdate


class MemoryRecord(Protocol):
    """Stored memory record."""

    id: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime


class MemoryRepository(ABC):
    """Abstract interface for memory persistence."""

    @abstractmethod
    def create(
        self,
        user_id: str,
        memory: MemoryCreate,
    ) -> MemoryRecord:
        """Create a memory owned by the specified user."""

    @abstractmethod
    def list_for_user(
        self,
        user_id: str,
    ) -> list[MemoryRecord]:
        """Return memories belonging to the specified user."""

    @abstractmethod
    def get_for_user(
        self,
        user_id: str,
        memory_id: str,
    ) -> MemoryRecord | None:
        """Retrieve one memory if it belongs to the specified user."""

    @abstractmethod
    def update(
        self,
        user_id: str,
        memory_id: str,
        changes: MemoryUpdate,
    ) -> MemoryRecord | None:
        """Update a memory belonging to the specified user."""

    @abstractmethod
    def delete(
        self,
        user_id: str,
        memory_id: str,
    ) -> bool:
        """Delete a memory belonging to the specified user."""
