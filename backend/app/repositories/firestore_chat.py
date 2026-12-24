
"""REST-based Firestore implementation for conversations."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

import requests

from app.repositories.chat import (
    ChatMessageRecord,
    ConversationRecord,
    ConversationRepository,
)
from app.repositories.firestore_memory import FirestoreMemoryRepository


MAX_DELETE_ATTEMPTS = 3
MESSAGE_DELETE_BATCH_SIZE = 450


@dataclass(slots=True)
class StoredConversation:
    """A conversation stored in Firestore."""

    id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int


@dataclass(slots=True)
class StoredChatMessage:
    """A chat message stored in Firestore."""

    id: str
    role: str
    content: str
    created_at: datetime


class FirestoreChatRepository(ConversationRepository):
    """Persistent conversation repository using Firestore REST API."""

    def __init__(
        self,
        memory_repository: FirestoreMemoryRepository,
    ) -> None:
        self.project_id = memory_repository.project_id
        self.timeout = memory_repository.timeout
        self.credentials = memory_repository.credentials
        self.session = requests.Session()
        self.base_url = memory_repository.base_url

    def _headers(self) -> dict[str, str]:
        """Reuse the authenticated Firestore credentials."""

        from google.auth.transport.requests import Request

        if not self.credentials.valid:
            self.credentials.refresh(Request())

        return {
            "Authorization": f"Bearer {self.credentials.token}",
            "Content-Type": "application/json",
        }

    @staticmethod
    def _encode_datetime(value: datetime) -> dict:
        return {
            "timestampValue": value.isoformat().replace("+00:00", "Z")
        }

    @staticmethod
    def _decode_datetime(value: dict) -> datetime:
        timestamp = value["timestampValue"]
        return datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

    def _conversation_collection(self, user_id: str) -> str:
        return f"users/{user_id}/conversations"

    def _conversation_url(
        self,
        user_id: str,
        conversation_id: str,
    ) -> str:
        return (
            f"{self.base_url}/"
            f"{self._conversation_collection(user_id)}"
            f"/{conversation_id}"
        )

    def _messages_url(
        self,
        user_id: str,
        conversation_id: str,
    ) -> str:
        return f"{self._conversation_url(user_id, conversation_id)}/messages"

    def _decode_conversation(
        self,
        document: dict,
        user_id: str,
    ) -> StoredConversation:
        fields = document["fields"]

        return StoredConversation(
            id=document["name"].rsplit("/", 1)[-1],
            user_id=user_id,
            title=fields["title"]["stringValue"],
            created_at=self._decode_datetime(fields["created_at"]),
            updated_at=self._decode_datetime(fields["updated_at"]),
            message_count=int(fields["message_count"]["integerValue"]),
        )

    def _decode_message(self, document: dict) -> StoredChatMessage:
        fields = document["fields"]

        return StoredChatMessage(
            id=document["name"].rsplit("/", 1)[-1],
            role=fields["role"]["stringValue"],
            content=fields["content"]["stringValue"],
            created_at=self._decode_datetime(fields["created_at"]),
        )

    @staticmethod
    def _is_precondition_failure(response: requests.Response) -> bool:
        """Recognize Firestore optimistic-concurrency conflicts."""

        if response.status_code in (409, 412):
            return True

        if response.status_code != 400:
            return False

        try:
            error_status = (
                response.json()
                .get("error", {})
                .get("status")
            )
        except (ValueError, AttributeError):
            return False

        return error_status == "FAILED_PRECONDITION"

    def create(
        self,
        user_id: str,
        title: str,
    ) -> StoredConversation:
        now = datetime.now(UTC)

        conversation = StoredConversation(
            id=str(uuid4()),
            user_id=user_id,
            title=title,
            created_at=now,
            updated_at=now,
            message_count=0,
        )

        response = self.session.patch(
            self._conversation_url(user_id, conversation.id),
            headers=self._headers(),
            json={
                "fields": {
                    "title": {"stringValue": conversation.title},
                    "created_at": self._encode_datetime(now),
                    "updated_at": self._encode_datetime(now),
                    "message_count": {"integerValue": "0"},
                }
            },
            params={"currentDocument.exists": "false"},
            timeout=self.timeout,
        )
        response.raise_for_status()

        return conversation

    def list_for_user(
        self,
        user_id: str,
    ) -> list[StoredConversation]:
        response = self.session.get(
            f"{self.base_url}/{self._conversation_collection(user_id)}",
            headers=self._headers(),
            params={"orderBy": "updated_at desc"},
            timeout=self.timeout,
        )
        response.raise_for_status()

        documents = response.json().get("documents", [])

        return [
            self._decode_conversation(document, user_id)
            for document in documents
        ]

    def get_for_user(
        self,
        user_id: str,
        conversation_id: str,
    ) -> StoredConversation | None:
        response = self.session.get(
            self._conversation_url(user_id, conversation_id),
            headers=self._headers(),
            timeout=self.timeout,
        )

        if response.status_code == 404:
            return None

        response.raise_for_status()

        return self._decode_conversation(response.json(), user_id)

    def list_messages(
        self,
        user_id: str,
        conversation_id: str,
        limit: int = 20,
    ) -> list[StoredChatMessage]:
        if self.get_for_user(user_id, conversation_id) is None:
            return []

        response = self.session.get(
            self._messages_url(user_id, conversation_id),
            headers=self._headers(),
            params={
                "orderBy": "created_at desc",
                "pageSize": limit,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()

        documents = response.json().get("documents", [])

        messages = [
            self._decode_message(document)
            for document in documents
        ]

        return list(reversed(messages))

    def add_message(
        self,
        user_id: str,
        conversation_id: str,
        role: str,
        content: str,
        message_id: str | None = None,
    ) -> StoredChatMessage | None:
        """Atomically save a message and update conversation metadata."""

        conversation = self.get_for_user(user_id, conversation_id)

        if conversation is None:
            return None

        if role not in {"user", "assistant"}:
            raise ValueError("Invalid conversation message role.")

        now = datetime.now(UTC)

        message = StoredChatMessage(
            id=message_id or str(uuid4()),
            role=role,
            content=content,
            created_at=now,
        )

        conversation_document_name = (
            f"projects/{self.project_id}/databases/(default)/documents/"
            f"users/{user_id}/conversations/{conversation_id}"
        )

        message_document_name = (
            f"{conversation_document_name}/messages/{message.id}"
        )

        message_url = (
            f"{self._messages_url(user_id, conversation_id)}/{message.id}"
        )

        commit_url = (
            "https://firestore.googleapis.com/v1/"
            f"projects/{self.project_id}/databases/(default)/documents:commit"
        )

        try:
            response = self.session.post(
                commit_url,
                headers=self._headers(),
                json={
                    "writes": [
                        {
                            "update": {
                                "name": message_document_name,
                                "fields": {
                                    "role": {"stringValue": role},
                                    "content": {"stringValue": content},
                                    "created_at": self._encode_datetime(now),
                                },
                            },
                            "currentDocument": {"exists": False},
                        },
                        {
                            "update": {
                                "name": conversation_document_name,
                                "fields": {
                                    "updated_at": self._encode_datetime(now),
                                },
                            },
                            "updateMask": {
                                "fieldPaths": ["updated_at"],
                            },
                            "updateTransforms": [
                                {
                                    "fieldPath": "message_count",
                                    "increment": {"integerValue": "1"},
                                }
                            ],
                            "currentDocument": {"exists": True},
                        },
                    ]
                },
                timeout=self.timeout,
            )

            response.raise_for_status()

        except requests.RequestException as commit_error:
            # The commit may have succeeded even if its response was lost.
            # Check the stable message ID before reporting a failure.
            try:
                lookup_response = self.session.get(
                    message_url,
                    headers=self._headers(),
                    timeout=self.timeout,
                )

                if lookup_response.status_code == 404:
                    raise commit_error

                lookup_response.raise_for_status()

                existing_message = self._decode_message(
                    lookup_response.json()
                )

            except requests.RequestException:
                raise commit_error

            if (
                existing_message.role == role
                and existing_message.content == content
            ):
                return existing_message

            raise RuntimeError(
                "Message ID already exists with different content."
            ) from commit_error

        return message

    def _delete_conversation_document(
        self,
        user_id: str,
        conversation_id: str,
    ) -> bool:
        """Delete the parent document with optimistic concurrency."""

        url = self._conversation_url(user_id, conversation_id)

        for _ in range(MAX_DELETE_ATTEMPTS):
            lookup_response = self.session.get(
                url,
                headers=self._headers(),
                timeout=self.timeout,
            )

            if lookup_response.status_code == 404:
                return False

            lookup_response.raise_for_status()

            document = lookup_response.json()
            update_time = document.get("updateTime")

            if not update_time:
                raise RuntimeError(
                    "Firestore conversation is missing its updateTime."
                )

            delete_response = self.session.delete(
                url,
                headers=self._headers(),
                params={"currentDocument.updateTime": update_time},
                timeout=self.timeout,
            )

            if delete_response.status_code == 404:
                return False

            if self._is_precondition_failure(delete_response):
                continue

            delete_response.raise_for_status()
            return True

        raise RuntimeError(
            "Conversation changed repeatedly during deletion. "
            "Please retry."
        )

    def _delete_conversation_messages(
        self,
        user_id: str,
        conversation_id: str,
    ) -> bool:
        """Delete all remaining message documents in bounded batches."""

        messages_url = self._messages_url(user_id, conversation_id)
        deleted_any = False

        while True:
            response = self.session.get(
                messages_url,
                headers=self._headers(),
                params={"pageSize": MESSAGE_DELETE_BATCH_SIZE},
                timeout=self.timeout,
            )
            response.raise_for_status()

            documents = response.json().get("documents", [])

            if not documents:
                return deleted_any

            writes = [
                {"delete": document["name"]}
                for document in documents
            ]

            batch_response = self.session.post(
                (
                    "https://firestore.googleapis.com/v1/"
                    f"projects/{self.project_id}/databases/(default)/"
                    "documents:commit"
                ),
                headers=self._headers(),
                json={"writes": writes},
                timeout=self.timeout,
            )
            batch_response.raise_for_status()

            deleted_any = True

    def delete(
        self,
        user_id: str,
        conversation_id: str,
    ) -> bool:
        """Delete a conversation before cleaning up its messages.

        The parent deletion prevents subsequent atomic message writes.
        Message cleanup remains retryable if a previous cleanup failed.
        """

        parent_deleted = self._delete_conversation_document(
            user_id,
            conversation_id,
        )

        messages_deleted = self._delete_conversation_messages(
            user_id,
            conversation_id,
        )

        return parent_deleted or messages_deleted
