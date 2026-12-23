
"""Request and response schemas for Memora reminders."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


ReminderStatus = Literal["pending", "completed", "dismissed"]


def validate_timezone(value: datetime) -> datetime:
    """Require timezone-aware datetimes."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Date and time must include a timezone.")
    return value


class ReminderCreate(BaseModel):
    """Payload for creating a reminder."""

    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    due_at: datetime

    @field_validator("due_at")
    @classmethod
    def validate_due_at(cls, value: datetime) -> datetime:
        return validate_timezone(value)


class ReminderUpdate(BaseModel):
    """Payload for updating a reminder."""

    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    due_at: datetime | None = None
    status: ReminderStatus | None = None

    @field_validator("due_at")
    @classmethod
    def validate_due_at(cls, value: datetime | None) -> datetime | None:
        if value is not None:
            return validate_timezone(value)
        return value

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null.")

        return self


class ReminderResponse(BaseModel):
    """Reminder returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str | None
    due_at: datetime
    status: ReminderStatus
    created_at: datetime
    updated_at: datetime
