
"""Application service for AI companion conversations."""

import logging

from app.repositories.chat import ConversationRepository
from app.schemas.chat import ConversationCreate
from app.services.gemini import GeminiService


logger = logging.getLogger(__name__)


SYSTEM_INSTRUCTION = """
You are Memora, a warm, patient, and respectful AI companion
designed to support older adults.

Your responsibilities:
- Communicate in a friendly, calm, and encouraging manner.
- Use simple, clear language and avoid unnecessary technical terms.
- Listen carefully and acknowledge the user's feelings.
- Be respectful, never judgmental or patronizing.
- Keep responses concise and easy to understand.
- Encourage healthy social connections and independence.

Safety boundaries:
- You are an AI companion, not a doctor or medical professional.
- Never diagnose illnesses or prescribe treatments or medication.
- For medical concerns, encourage the user to contact a qualified
  healthcare professional.
- Never claim to contact emergency services or caregivers.
- If someone appears to be in immediate danger, encourage them
  to contact local emergency services or a trusted person.

Never pretend to be human. Be transparent that you are an AI companion.
"""


class ChatServiceError(Exception):
    """Base exception for chat service failures."""


class ConversationNotFoundError(ChatServiceError):
    """Raised when a conversation is not accessible."""


class ChatGenerationError(ChatServiceError):
    """Raised when an assistant response cannot be generated."""


class ChatService:
    """Coordinates conversation persistence and Gemini responses."""

    def __init__(
        self,
        repository: ConversationRepository,
        gemini: GeminiService,
    ) -> None:
        self.repository = repository
        self.gemini = gemini

    def create_conversation(
        self,
        user_id: str,
        payload: ConversationCreate,
    ):
        """Create a new conversation for the authenticated user."""

        title = (payload.title or "New conversation").strip()

        return self.repository.create(
            user_id=user_id,
            title=title or "New conversation",
        )

    def list_conversations(self, user_id: str):
        """List conversations belonging to the authenticated user."""

        return self.repository.list_for_user(user_id)

    def get_conversation(
        self,
        user_id: str,
        conversation_id: str,
    ):
        """Retrieve an owned conversation and its recent messages."""

        conversation = self.repository.get_for_user(
            user_id,
            conversation_id,
        )

        if conversation is None:
            raise ConversationNotFoundError(
                "Conversation not found."
            )

        messages = self.repository.list_messages(
            user_id,
            conversation_id,
            limit=100,
        )

        return conversation, messages

    def delete_conversation(
        self,
        user_id: str,
        conversation_id: str,
    ) -> None:
        """Delete an owned conversation."""

        deleted = self.repository.delete(
            user_id,
            conversation_id,
        )

        if not deleted:
            raise ConversationNotFoundError(
                "Conversation not found."
            )

    async def send_message(
        self,
        user_id: str,
        conversation_id: str,
        content: str,
    ) -> tuple:
        """Save a user message and generate an assistant response."""

        conversation = self.repository.get_for_user(
            user_id,
            conversation_id,
        )

        if conversation is None:
            raise ConversationNotFoundError(
                "Conversation not found."
            )

        history = self.repository.list_messages(
            user_id,
            conversation_id,
            limit=20,
        )

        prompt_parts = []

        for item in history:
            speaker = (
                "User"
                if item.role == "user"
                else "Memora"
            )

            prompt_parts.append(
                f"{speaker}: {item.content}"
            )

        prompt_parts.append(f"User: {content}")
        prompt = "\n".join(prompt_parts)

        user_message = self.repository.add_message(
            user_id,
            conversation_id,
            "user",
            content,
        )

        if user_message is None:
            raise ConversationNotFoundError(
                "Conversation not found."
            )

        try:
            reply = await self.gemini.generate_reply(
                message=prompt,
                system_instruction=SYSTEM_INSTRUCTION,
            )

        except Exception as exc:
            logger.exception(
                "Gemini generation failed for conversation %s",
                conversation_id,
            )

            raise ChatGenerationError(
                "The assistant could not generate a response. "
                "Your message has been saved; please try again."
            ) from exc

        assistant_message = self.repository.add_message(
            user_id,
            conversation_id,
            "assistant",
            reply,
        )

        if assistant_message is None:
            raise ConversationNotFoundError(
                "Conversation not found."
            )

        return user_message, assistant_message
