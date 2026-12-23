
"""In-memory implementation of the reminder repository."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from app.repositories.reminder import ReminderRepository
from app.schemas.reminder import ReminderCreate, ReminderUpdate


@dataclass(slots=True)
class StoredReminder:
    """A stored reminder."""

    id: str
    user_id: str
    title: str
    description: str | None
    due_at: datetime
    status: str
    created_at: datetime
    updated_at: datetime


class InMemoryReminderRepository(ReminderRepository):
    """In-memory repository for development and automated testing."""

    def __init__(self) -> None:
        self._reminders: dict[str, StoredReminder] = {}

    def create(
        self,
        user_id: str,
        reminder: ReminderCreate,
    ) -> StoredReminder:
        now = datetime.now(UTC)

        record = StoredReminder(
            id=str(uuid4()),
            user_id=user_id,
            title=reminder.title,
            description=reminder.description,
            due_at=reminder.due_at,
            status="pending",
            created_at=now,
            updated_at=now,
        )

        self._reminders[record.id] = record
        return record

    def list_for_user(self, user_id: str) -> list[StoredReminder]:
        return sorted(
            (
                reminder
                for reminder in self._reminders.values()
                if reminder.user_id == user_id
            ),
            key=lambda reminder: reminder.due_at,
        )

    def get_for_user(
        self,
        user_id: str,
        reminder_id: str,
    ) -> StoredReminder | None:
        reminder = self._reminders.get(reminder_id)

        if reminder is None or reminder.user_id != user_id:
            return None

        return reminder

    def update(
        self,
        user_id: str,
        reminder_id: str,
        changes: ReminderUpdate,
    ) -> StoredReminder | None:
        reminder = self.get_for_user(user_id, reminder_id)

        if reminder is None:
            return None

        for field_name, value in changes.model_dump(
            exclude_unset=True
        ).items():
            setattr(reminder, field_name, value)

        reminder.updated_at = datetime.now(UTC)
        return reminder

    def delete(self, user_id: str, reminder_id: str) -> bool:
        reminder = self.get_for_user(user_id, reminder_id)

        if reminder is None:
            return False

        del self._reminders[reminder_id]
        return True
