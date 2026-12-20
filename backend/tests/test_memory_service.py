
"""Tests for the Memora memory service."""

import pytest

from app.repositories.memory_in_memory import InMemoryMemoryRepository
from app.schemas.memory import MemoryCreate, MemoryUpdate
from app.services.memory import MemoryNotFoundError, MemoryService


@pytest.fixture
def service():
    repository = InMemoryMemoryRepository()
    return MemoryService(repository)


def test_service_creates_memory(service):
    memory = service.create(
        "user_a",
        MemoryCreate(title="Family", content="Family birthday."),
    )

    assert memory.id
    assert memory.title == "Family"
    assert memory.content == "Family birthday."
    assert not hasattr(memory, "user_id")


def test_service_lists_user_memories(service):
    service.create("user_a", MemoryCreate(title="A", content="Note A"))
    service.create("user_a", MemoryCreate(title="B", content="Note B"))
    service.create("user_b", MemoryCreate(title="C", content="Note C"))

    memories = service.list_for_user("user_a")

    assert len(memories) == 2
    assert {memory.title for memory in memories} == {"A", "B"}


def test_service_gets_memory(service):
    created = service.create(
        "user_a",
        MemoryCreate(title="Family", content="Birthday."),
    )

    retrieved = service.get("user_a", created.id)

    assert retrieved.id == created.id
    assert retrieved.title == "Family"


def test_service_raises_when_memory_is_not_accessible(service):
    created = service.create(
        "user_a",
        MemoryCreate(title="Private", content="Private note."),
    )

    with pytest.raises(MemoryNotFoundError):
        service.get("user_b", created.id)


def test_service_updates_memory(service):
    created = service.create(
        "user_a",
        MemoryCreate(title="Old title", content="Original content"),
    )

    updated = service.update(
        "user_a",
        created.id,
        MemoryUpdate(title="New title"),
    )

    assert updated.title == "New title"
    assert updated.content == "Original content"


def test_service_raises_when_updating_inaccessible_memory(service):
    created = service.create(
        "user_a",
        MemoryCreate(title="Private", content="Private note."),
    )

    with pytest.raises(MemoryNotFoundError):
        service.update(
            "user_b",
            created.id,
            MemoryUpdate(title="Unauthorized"),
        )


def test_service_deletes_memory(service):
    created = service.create(
        "user_a",
        MemoryCreate(title="Temporary", content="Delete me."),
    )

    service.delete("user_a", created.id)

    with pytest.raises(MemoryNotFoundError):
        service.get("user_a", created.id)


def test_service_raises_when_deleting_inaccessible_memory(service):
    created = service.create(
        "user_a",
        MemoryCreate(title="Private", content="Keep me."),
    )

    with pytest.raises(MemoryNotFoundError):
        service.delete("user_b", created.id)
