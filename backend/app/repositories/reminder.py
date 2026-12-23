
"""Repository contract for user-owned reminders."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Protocol

from app.schemas.reminder import ReminderCreate, ReminderUpdate


class ReminderUpdateConflictError(Exception):
    """Raised when a reminder changes during a concurrent update."""


class ReminderRecord(Protocol):
    """Stored reminder record."""

    id: str
    title: str
    description: str | None
    due_at: datetime
    status: str
    created_at: datetime
    updated_at: datetime


class ReminderRepository(ABC):
    """Abstract interface for reminder persistence."""

    @abstractmethod
    def create(
        self,
        user_id: str,
        reminder: ReminderCreate,
    ) -> ReminderRecord:
        """Create a reminder for the specified user."""

    @abstractmethod
    def list_for_user(self, user_id: str) -> list[ReminderRecord]:
        """Return reminders belonging to the specified user."""

    @abstractmethod
    def get_for_user(
        self,
        user_id: str,
        reminder_id: str,
    ) -> ReminderRecord | None:
        """Retrieve a reminder if it belongs to the specified user."""

    @abstractmethod
    def update(
        self,
        user_id: str,
        reminder_id: str,
        changes: ReminderUpdate,
    ) -> ReminderRecord | None:
        """Update a reminder belonging to the specified user."""

    @abstractmethod
    def delete(self, user_id: str, reminder_id: str) -> bool:
        """Delete a reminder belonging to the specified user."""
