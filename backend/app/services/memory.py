
"""Business logic for Memora memory notes."""

from app.repositories.memory import MemoryRepository
from app.schemas.memory import MemoryCreate, MemoryResponse, MemoryUpdate


class MemoryNotFoundError(Exception):
    """Raised when a memory does not exist or is not accessible."""


class MemoryService:
    """Coordinates memory operations between API and repository."""

    def __init__(self, repository: MemoryRepository) -> None:
        self.repository = repository

    def create(self, user_id: str, data: MemoryCreate) -> MemoryResponse:
        memory = self.repository.create(user_id, data)
        return MemoryResponse.model_validate(memory)

    def list_for_user(self, user_id: str) -> list[MemoryResponse]:
        memories = self.repository.list_for_user(user_id)
        return [MemoryResponse.model_validate(memory) for memory in memories]

    def get(self, user_id: str, memory_id: str) -> MemoryResponse:
        memory = self.repository.get_for_user(user_id, memory_id)

        if memory is None:
            raise MemoryNotFoundError("Memory not found.")

        return MemoryResponse.model_validate(memory)

    def update(
        self,
        user_id: str,
        memory_id: str,
        changes: MemoryUpdate,
    ) -> MemoryResponse:
        memory = self.repository.update(user_id, memory_id, changes)

        if memory is None:
            raise MemoryNotFoundError("Memory not found.")

        return MemoryResponse.model_validate(memory)

    def delete(self, user_id: str, memory_id: str) -> None:
        deleted = self.repository.delete(user_id, memory_id)

        if not deleted:
            raise MemoryNotFoundError("Memory not found.")
