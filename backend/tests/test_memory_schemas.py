
"""Tests for Memora memory request and response schemas."""

import pytest
from pydantic import ValidationError

from app.schemas.memory import MemoryCreate, MemoryUpdate


def test_memory_create_accepts_valid_data():
    memory = MemoryCreate(
        title="Family birthday",
        content="Remember the family birthday celebration.",
    )

    assert memory.title == "Family birthday"
    assert memory.content == "Remember the family birthday celebration."


def test_memory_create_rejects_empty_title():
    with pytest.raises(ValidationError):
        MemoryCreate(title="", content="A valid note.")


def test_memory_create_rejects_empty_content():
    with pytest.raises(ValidationError):
        MemoryCreate(title="Valid title", content="")


def test_memory_create_rejects_title_over_120_characters():
    with pytest.raises(ValidationError):
        MemoryCreate(title="T" * 121, content="A valid note.")


def test_memory_create_rejects_content_over_5000_characters():
    with pytest.raises(ValidationError):
        MemoryCreate(title="Valid title", content="C" * 5001)


def test_memory_update_accepts_title_only():
    memory = MemoryUpdate(title="Updated title")

    assert memory.title == "Updated title"
    assert memory.content is None


def test_memory_update_accepts_content_only():
    memory = MemoryUpdate(content="Updated content")

    assert memory.content == "Updated content"
    assert memory.title is None


def test_memory_update_rejects_empty_payload():
    with pytest.raises(ValidationError):
        MemoryUpdate()


def test_memory_update_rejects_explicit_null():
    with pytest.raises(ValidationError):
        MemoryUpdate(title=None)


def test_memory_update_rejects_empty_title():
    with pytest.raises(ValidationError):
        MemoryUpdate(title="")


def test_memory_update_rejects_oversized_content():
    with pytest.raises(ValidationError):
        MemoryUpdate(content="C" * 5001)
