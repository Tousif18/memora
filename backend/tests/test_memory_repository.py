
"""Tests for the in-memory memory repository."""

from app.repositories.memory_in_memory import InMemoryMemoryRepository
from app.schemas.memory import MemoryCreate, MemoryUpdate


def test_create_memory():
    repo = InMemoryMemoryRepository()

    memory = repo.create(
        "user_a",
        MemoryCreate(title="Family", content="Family birthday."),
    )

    assert memory.id
    assert memory.user_id == "user_a"
    assert memory.title == "Family"
    assert memory.content == "Family birthday."
    assert memory.created_at == memory.updated_at


def test_get_memory_for_owner():
    repo = InMemoryMemoryRepository()
    created = repo.create(
        "user_a",
        MemoryCreate(title="Family", content="Birthday."),
    )

    retrieved = repo.get_for_user("user_a", created.id)

    assert retrieved is created


def test_user_cannot_get_another_users_memory():
    repo = InMemoryMemoryRepository()
    created = repo.create(
        "user_a",
        MemoryCreate(title="Private", content="Private note."),
    )

    assert repo.get_for_user("user_b", created.id) is None


def test_list_memories_is_user_scoped():
    repo = InMemoryMemoryRepository()

    repo.create("user_a", MemoryCreate(title="A", content="Note A"))
    repo.create("user_a", MemoryCreate(title="B", content="Note B"))
    repo.create("user_b", MemoryCreate(title="C", content="Note C"))

    memories = repo.list_for_user("user_a")

    assert len(memories) == 2
    assert all(memory.user_id == "user_a" for memory in memories)


def test_update_memory():
    repo = InMemoryMemoryRepository()
    created = repo.create(
        "user_a",
        MemoryCreate(title="Old title", content="Old content"),
    )

    updated = repo.update(
        "user_a",
        created.id,
        MemoryUpdate(title="New title"),
    )

    assert updated is not None
    assert updated.title == "New title"
    assert updated.content == "Old content"


def test_user_cannot_update_another_users_memory():
    repo = InMemoryMemoryRepository()
    created = repo.create(
        "user_a",
        MemoryCreate(title="Private", content="Original content"),
    )

    updated = repo.update(
        "user_b",
        created.id,
        MemoryUpdate(title="Unauthorized change"),
    )

    assert updated is None
    assert created.title == "Private"


def test_delete_memory():
    repo = InMemoryMemoryRepository()
    created = repo.create(
        "user_a",
        MemoryCreate(title="Temporary", content="Delete me."),
    )

    assert repo.delete("user_a", created.id) is True
    assert repo.get_for_user("user_a", created.id) is None


def test_user_cannot_delete_another_users_memory():
    repo = InMemoryMemoryRepository()
    created = repo.create(
        "user_a",
        MemoryCreate(title="Private", content="Keep me."),
    )

    assert repo.delete("user_b", created.id) is False
    assert repo.get_for_user("user_a", created.id) is not None
