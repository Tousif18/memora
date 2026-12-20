
"""In-memory implementation of the memory repository."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from app.repositories.memory import MemoryRepository
from app.schemas.memory import MemoryCreate, MemoryUpdate


@dataclass(slots=True)
class StoredMemory:
    """A stored memory note."""

    id: str
    user_id: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime


class InMemoryMemoryRepository(MemoryRepository):
    """In-memory repository for development and automated testing."""

    def __init__(self) -> None:
        self._memories: dict[str, StoredMemory] = {}

    def create(
        self,
        user_id: str,
        memory: MemoryCreate,
    ) -> StoredMemory:
        now = datetime.now(UTC)

        record = StoredMemory(
            id=str(uuid4()),
            user_id=user_id,
            title=memory.title,
            content=memory.content,
            created_at=now,
            updated_at=now,
        )

        self._memories[record.id] = record
        return record

    def list_for_user(self, user_id: str) -> list[StoredMemory]:
        return sorted(
            (
                memory
                for memory in self._memories.values()
                if memory.user_id == user_id
            ),
            key=lambda memory: memory.created_at,
            reverse=True,
        )

    def get_for_user(
        self,
        user_id: str,
        memory_id: str,
    ) -> StoredMemory | None:
        memory = self._memories.get(memory_id)

        if memory is None or memory.user_id != user_id:
            return None

        return memory

    def update(
        self,
        user_id: str,
        memory_id: str,
        changes: MemoryUpdate,
    ) -> StoredMemory | None:
        memory = self.get_for_user(user_id, memory_id)

        if memory is None:
            return None

        update_data = changes.model_dump(exclude_unset=True)

        for field_name, value in update_data.items():
            setattr(memory, field_name, value)

        memory.updated_at = datetime.now(UTC)
        return memory

    def delete(self, user_id: str, memory_id: str) -> bool:
        memory = self.get_for_user(user_id, memory_id)

        if memory is None:
            return False

        del self._memories[memory_id]
        return True
