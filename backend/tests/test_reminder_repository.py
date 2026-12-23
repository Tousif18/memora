
from datetime import UTC, datetime, timedelta

from app.repositories.reminder_in_memory import InMemoryReminderRepository
from app.schemas.reminder import ReminderCreate, ReminderUpdate


def make_reminder(title="Take medicine"):
    return ReminderCreate(
        title=title,
        description="After breakfast",
        due_at=datetime.now(UTC) + timedelta(hours=2),
    )


def test_create_reminder():
    repository = InMemoryReminderRepository()

    reminder = repository.create("user-a", make_reminder())

    assert reminder.title == "Take medicine"
    assert reminder.description == "After breakfast"
    assert reminder.status == "pending"
    assert reminder.created_at.tzinfo is not None
    assert reminder.updated_at.tzinfo is not None


def test_list_reminders_only_returns_user_reminders():
    repository = InMemoryReminderRepository()

    repository.create("user-a", make_reminder("Reminder A"))
    repository.create("user-b", make_reminder("Reminder B"))

    reminders = repository.list_for_user("user-a")

    assert len(reminders) == 1
    assert reminders[0].title == "Reminder A"


def test_get_reminder_enforces_user_ownership():
    repository = InMemoryReminderRepository()

    reminder = repository.create("user-a", make_reminder())

    assert repository.get_for_user("user-a", reminder.id) is not None
    assert repository.get_for_user("user-b", reminder.id) is None


def test_update_reminder():
    repository = InMemoryReminderRepository()

    reminder = repository.create("user-a", make_reminder())

    updated = repository.update(
        "user-a",
        reminder.id,
        ReminderUpdate(
            title="Take medicine in the evening",
            status="completed",
        ),
    )

    assert updated is not None
    assert updated.title == "Take medicine in the evening"
    assert updated.status == "completed"


def test_update_does_not_change_other_user_reminder():
    repository = InMemoryReminderRepository()

    reminder = repository.create("user-a", make_reminder())

    updated = repository.update(
        "user-b",
        reminder.id,
        ReminderUpdate(status="completed"),
    )

    assert updated is None
    assert reminder.status == "pending"


def test_due_time_passing_does_not_auto_complete_reminder():
    repository = InMemoryReminderRepository()

    reminder = repository.create(
        "user-a",
        ReminderCreate(
            title="Past reminder",
            due_at=datetime.now(UTC) - timedelta(hours=1),
        ),
    )

    assert reminder.status == "pending"


def test_delete_reminder():
    repository = InMemoryReminderRepository()

    reminder = repository.create("user-a", make_reminder())

    assert repository.delete("user-a", reminder.id) is True
    assert repository.get_for_user("user-a", reminder.id) is None


def test_user_cannot_delete_another_users_reminder():
    repository = InMemoryReminderRepository()

    reminder = repository.create("user-a", make_reminder())

    assert repository.delete("user-b", reminder.id) is False
    assert repository.get_for_user("user-a", reminder.id) is not None
