
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.schemas.reminder import ReminderCreate, ReminderUpdate


def test_create_reminder_accepts_timezone_aware_datetime():
    reminder = ReminderCreate(
        title="Doctor appointment",
        due_at=datetime(2027, 1, 10, 10, 0, tzinfo=UTC),
    )

    assert reminder.due_at.tzinfo is not None


def test_create_reminder_rejects_timezone_naive_datetime():
    with pytest.raises(ValidationError):
        ReminderCreate(
            title="Doctor appointment",
            due_at=datetime(2027, 1, 10, 10, 0),
        )


def test_update_requires_at_least_one_field():
    with pytest.raises(ValidationError):
        ReminderUpdate()


def test_update_rejects_null_status():
    with pytest.raises(ValidationError):
        ReminderUpdate(status=None)


def test_update_accepts_valid_status():
    update = ReminderUpdate(status="dismissed")

    assert update.status == "dismissed"


def test_update_rejects_invalid_status():
    with pytest.raises(ValidationError):
        ReminderUpdate(status="snoozed")
