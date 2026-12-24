
"""Authenticated API routes for Memora conversations."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.dependencies import (
    get_chat_service,
    get_current_user_id,
)
from app.schemas.chat import (
    ChatExchangeResponse,
    ChatMessageCreate,
    ConversationCreate,
    ConversationDetailResponse,
    ConversationResponse,
)
from app.services.chat import (
    ChatGenerationError,
    ChatPersistenceError,
    ChatService,
    ConversationNotFoundError,
)


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


CurrentUser = Annotated[str, Depends(get_current_user_id)]
CurrentChatService = Annotated[ChatService, Depends(get_chat_service)]


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    payload: ConversationCreate,
    user_id: CurrentUser,
    chat_service: CurrentChatService,
):
    """Create a new conversation."""

    return chat_service.create_conversation(user_id, payload)


@router.get(
    "",
    response_model=list[ConversationResponse],
)
def list_conversations(
    user_id: CurrentUser,
    chat_service: CurrentChatService,
):
    """List conversations belonging to the current user."""

    return chat_service.list_conversations(user_id)


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetailResponse,
)
def get_conversation(
    conversation_id: str,
    user_id: CurrentUser,
    chat_service: CurrentChatService,
):
    """Retrieve a conversation and its messages."""

    try:
        conversation, messages = chat_service.get_conversation(
            user_id,
            conversation_id,
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        ) from None

    return {
        "id": conversation.id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
        "message_count": conversation.message_count,
        "messages": messages,
    }


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_conversation(
    conversation_id: str,
    user_id: CurrentUser,
    chat_service: CurrentChatService,
):
    """Delete a conversation belonging to the current user."""

    try:
        chat_service.delete_conversation(
            user_id,
            conversation_id,
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        ) from None

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{conversation_id}/messages",
    response_model=ChatExchangeResponse,
)
async def send_message(
    conversation_id: str,
    payload: ChatMessageCreate,
    user_id: CurrentUser,
    chat_service: CurrentChatService,
):
    """Send a message and receive the assistant's response."""

    try:
        user_message, assistant_message = (
            await chat_service.send_message(
                user_id,
                conversation_id,
                payload.content,
            )
        )

    except ConversationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        ) from None

    except ChatGenerationError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "The AI companion is temporarily unavailable. "
                "Your message has been saved; please try again."
            ),
        ) from None

    except ChatPersistenceError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "The response was generated but could not be saved. "
                "Your message has been saved; please try again."
            ),
        ) from None

    return ChatExchangeResponse(
        user_message=user_message,
        assistant_message=assistant_message,
    )