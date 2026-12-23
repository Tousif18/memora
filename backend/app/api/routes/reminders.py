
"""HTTP endpoints for user-owned reminders."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.dependencies import (
    get_current_user_id,
    get_reminder_service,
)
from app.repositories.reminder import ReminderUpdateConflictError
from app.schemas.reminder import (
    ReminderCreate,
    ReminderResponse,
    ReminderUpdate,
)
from app.services.reminder import ReminderNotFoundError, ReminderService


router = APIRouter(
    prefix="/api/v1/reminders",
    tags=["reminders"],
)

CurrentUser = Annotated[str, Depends(get_current_user_id)]

ReminderServiceDependency = Annotated[
    ReminderService,
    Depends(get_reminder_service),
]


@router.post(
    "",
    response_model=ReminderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_reminder(
    data: ReminderCreate,
    user_id: CurrentUser,
    service: ReminderServiceDependency,
) -> ReminderResponse:
    return service.create(user_id, data)


@router.get(
    "",
    response_model=list[ReminderResponse],
)
def list_reminders(
    user_id: CurrentUser,
    service: ReminderServiceDependency,
) -> list[ReminderResponse]:
    return service.list_for_user(user_id)


@router.get(
    "/{reminder_id}",
    response_model=ReminderResponse,
)
def get_reminder(
    reminder_id: str,
    user_id: CurrentUser,
    service: ReminderServiceDependency,
) -> ReminderResponse:
    try:
        return service.get(user_id, reminder_id)
    except ReminderNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found.",
        ) from None


@router.patch(
    "/{reminder_id}",
    response_model=ReminderResponse,
)
def update_reminder(
    reminder_id: str,
    changes: ReminderUpdate,
    user_id: CurrentUser,
    service: ReminderServiceDependency,
) -> ReminderResponse:
    try:
        return service.update(user_id, reminder_id, changes)
    except ReminderNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found.",
        ) from None
    except ReminderUpdateConflictError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "This reminder was changed by another request. "
                "Please refresh it and try again."
            ),
        ) from None


@router.delete(
    "/{reminder_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_reminder(
    reminder_id: str,
    user_id: CurrentUser,
    service: ReminderServiceDependency,
) -> Response:
    try:
        service.delete(user_id, reminder_id)
    except ReminderNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found.",
        ) from None

    return Response(status_code=status.HTTP_204_NO_CONTENT)
