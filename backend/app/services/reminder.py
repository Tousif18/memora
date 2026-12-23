
"""Business logic for Memora reminders."""

from app.repositories.reminder import ReminderRepository
from app.schemas.reminder import (
    ReminderCreate,
    ReminderResponse,
    ReminderUpdate,
)


class ReminderNotFoundError(Exception):
    """Raised when a reminder does not exist or is inaccessible."""


class ReminderService:
    """Coordinates reminder operations between API and repository."""

    def __init__(self, repository: ReminderRepository) -> None:
        self.repository = repository

    def create(
        self,
        user_id: str,
        data: ReminderCreate,
    ) -> ReminderResponse:
        reminder = self.repository.create(user_id, data)
        return ReminderResponse.model_validate(reminder)

    def list_for_user(self, user_id: str) -> list[ReminderResponse]:
        reminders = self.repository.list_for_user(user_id)
        return [
            ReminderResponse.model_validate(reminder)
            for reminder in reminders
        ]

    def get(self, user_id: str, reminder_id: str) -> ReminderResponse:
        reminder = self.repository.get_for_user(user_id, reminder_id)

        if reminder is None:
            raise ReminderNotFoundError("Reminder not found.")

        return ReminderResponse.model_validate(reminder)

    def update(
        self,
        user_id: str,
        reminder_id: str,
        changes: ReminderUpdate,
    ) -> ReminderResponse:
        reminder = self.repository.update(
            user_id,
            reminder_id,
            changes,
        )

        if reminder is None:
            raise ReminderNotFoundError("Reminder not found.")

        return ReminderResponse.model_validate(reminder)

    def delete(self, user_id: str, reminder_id: str) -> None:
        deleted = self.repository.delete(user_id, reminder_id)

        if not deleted:
            raise ReminderNotFoundError("Reminder not found.")
