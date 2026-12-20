"""Request and response schemas for Memora memory notes."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class MemoryCreate(BaseModel):
    """Payload for creating a memory note."""

    title: str = Field(min_length=1, max_length=120)
    content: str = Field(min_length=1, max_length=5000)


class MemoryUpdate(BaseModel):
    """Payload for updating an existing memory note."""

    title: str | None = Field(default=None, min_length=1, max_length=120)
    content: str | None = Field(default=None, min_length=1, max_length=5000)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null.")

        return self


class MemoryResponse(BaseModel):
    """Memory note returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime