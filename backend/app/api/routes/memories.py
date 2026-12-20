
"""HTTP endpoints for user-owned memory notes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.dependencies import get_current_user_id, get_memory_service
from app.schemas.memory import MemoryCreate, MemoryResponse, MemoryUpdate
from app.services.memory import MemoryNotFoundError, MemoryService


router = APIRouter(
    prefix="/api/v1/memories",
    tags=["memories"],
)

CurrentUser = Annotated[str, Depends(get_current_user_id)]
MemoryServiceDependency = Annotated[
    MemoryService,
    Depends(get_memory_service),
]


@router.post(
    "",
    response_model=MemoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_memory(
    data: MemoryCreate,
    user_id: CurrentUser,
    service: MemoryServiceDependency,
) -> MemoryResponse:
    return service.create(user_id, data)


@router.get(
    "",
    response_model=list[MemoryResponse],
)
def list_memories(
    user_id: CurrentUser,
    service: MemoryServiceDependency,
) -> list[MemoryResponse]:
    return service.list_for_user(user_id)


@router.get(
    "/{memory_id}",
    response_model=MemoryResponse,
)
def get_memory(
    memory_id: str,
    user_id: CurrentUser,
    service: MemoryServiceDependency,
) -> MemoryResponse:
    try:
        return service.get(user_id, memory_id)
    except MemoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found.",
        ) from exc


@router.patch(
    "/{memory_id}",
    response_model=MemoryResponse,
)
def update_memory(
    memory_id: str,
    changes: MemoryUpdate,
    user_id: CurrentUser,
    service: MemoryServiceDependency,
) -> MemoryResponse:
    try:
        return service.update(user_id, memory_id, changes)
    except MemoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found.",
        ) from exc


@router.delete(
    "/{memory_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_memory(
    memory_id: str,
    user_id: CurrentUser,
    service: MemoryServiceDependency,
) -> Response:
    try:
        service.delete(user_id, memory_id)
    except MemoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Memory not found.",
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
