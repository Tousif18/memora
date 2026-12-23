
"""REST-based Firestore implementation of the reminder repository."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

import requests

from app.repositories.reminder import (
    ReminderRepository,
    ReminderUpdateConflictError,
)
from app.repositories.firestore_memory import FirestoreMemoryRepository
from app.schemas.reminder import ReminderCreate, ReminderUpdate


@dataclass(slots=True)
class StoredFirestoreReminder:
    """A reminder stored in Cloud Firestore."""

    id: str
    user_id: str
    title: str
    description: str | None
    due_at: datetime
    status: str
    created_at: datetime
    updated_at: datetime


class FirestoreReminderRepository(ReminderRepository):
    """Persistent reminder repository using the Firestore REST API."""

    def __init__(
        self,
        memory_repository: FirestoreMemoryRepository,
    ) -> None:
        self.project_id = memory_repository.project_id
        self.timeout = memory_repository.timeout
        self.credentials = memory_repository.credentials
        self.base_url = memory_repository.base_url
        self.session = memory_repository.session

    def _collection_path(self, user_id: str) -> str:
        return f"users/{user_id}/reminders"

    @staticmethod
    def _encode_datetime(value: datetime) -> dict:
        return {
            "timestampValue": value.isoformat().replace("+00:00", "Z")
        }

    @staticmethod
    def _decode_datetime(value: dict) -> datetime:
        timestamp = value["timestampValue"]
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

    def _encode_document(self, record: StoredFirestoreReminder) -> dict:
        description = (
            {"stringValue": record.description}
            if record.description is not None
            else {"nullValue": None}
        )

        return {
            "fields": {
                "title": {"stringValue": record.title},
                "description": description,
                "due_at": self._encode_datetime(record.due_at),
                "status": {"stringValue": record.status},
                "created_at": self._encode_datetime(record.created_at),
                "updated_at": self._encode_datetime(record.updated_at),
            }
        }

    def _decode_document(
        self,
        document: dict,
        user_id: str,
    ) -> StoredFirestoreReminder:
        fields = document["fields"]
        reminder_id = document["name"].rsplit("/", 1)[-1]

        description_field = fields.get("description", {})
        description = description_field.get("stringValue")

        return StoredFirestoreReminder(
            id=reminder_id,
            user_id=user_id,
            title=fields["title"]["stringValue"],
            description=description,
            due_at=self._decode_datetime(fields["due_at"]),
            status=fields["status"]["stringValue"],
            created_at=self._decode_datetime(fields["created_at"]),
            updated_at=self._decode_datetime(fields["updated_at"]),
        )

    def create(
        self,
        user_id: str,
        reminder: ReminderCreate,
    ) -> StoredFirestoreReminder:
        now = datetime.now(UTC)

        record = StoredFirestoreReminder(
            id=str(uuid4()),
            user_id=user_id,
            title=reminder.title,
            description=reminder.description,
            due_at=reminder.due_at,
            status="pending",
            created_at=now,
            updated_at=now,
        )

        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{record.id}"
        )

        response = self.session.patch(
            url,
            headers=self.credentials_headers(),
            json=self._encode_document(record),
            params={"currentDocument.exists": "false"},
            timeout=self.timeout,
        )
        response.raise_for_status()

        return record

    def credentials_headers(self) -> dict[str, str]:
        """Generate an authorized Firestore request header."""

        from google.auth.transport.requests import Request

        if not self.credentials.valid:
            self.credentials.refresh(Request())

        return {
            "Authorization": f"Bearer {self.credentials.token}",
            "Content-Type": "application/json",
        }

    def list_for_user(
        self,
        user_id: str,
    ) -> list[StoredFirestoreReminder]:
        url = f"{self.base_url}/{self._collection_path(user_id)}"

        response = self.session.get(
            url,
            headers=self.credentials_headers(),
            params={"orderBy": "due_at"},
            timeout=self.timeout,
        )
        response.raise_for_status()

        documents = response.json().get("documents", [])

        return [
            self._decode_document(document, user_id)
            for document in documents
        ]

    def get_for_user(
        self,
        user_id: str,
        reminder_id: str,
    ) -> StoredFirestoreReminder | None:
        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{reminder_id}"
        )

        response = self.session.get(
            url,
            headers=self.credentials_headers(),
            timeout=self.timeout,
        )

        if response.status_code == 404:
            return None

        response.raise_for_status()

        return self._decode_document(response.json(), user_id)

    def update(
        self,
        user_id: str,
        reminder_id: str,
        changes: ReminderUpdate,
    ) -> StoredFirestoreReminder | None:
        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{reminder_id}"
        )

        # Read the document and retain its version for optimistic concurrency.
        lookup_response = self.session.get(
            url,
            headers=self.credentials_headers(),
            timeout=self.timeout,
        )

        if lookup_response.status_code == 404:
            return None

        lookup_response.raise_for_status()

        document = lookup_response.json()
        update_time = document.get("updateTime")

        if not update_time:
            raise RuntimeError(
                "Firestore document is missing its updateTime."
            )

        current = self._decode_document(document, user_id)

        update_data = changes.model_dump(exclude_unset=True)

        for field_name, value in update_data.items():
            setattr(current, field_name, value)

        current.updated_at = datetime.now(UTC)

        update_fields = list(update_data.keys()) + ["updated_at"]

        response = self.session.patch(
            url,
            headers=self.credentials_headers(),
            params={
                "updateMask.fieldPaths": update_fields,
                "currentDocument.updateTime": update_time,
            },
            json=self._encode_document(current),
            timeout=self.timeout,
        )

        if response.status_code == 404:
            return None

        if response.status_code in (400, 409, 412):
            error_status = None

            try:
                error_status = (
                    response.json()
                    .get("error", {})
                    .get("status")
                )
            except (ValueError, AttributeError):
                pass

            if response.status_code in (409, 412) or (
                response.status_code == 400
                and error_status == "FAILED_PRECONDITION"
            ):
                raise ReminderUpdateConflictError(
                    "Reminder changed during update. Please reload and try again."
                )

        response.raise_for_status()

        return current

    def delete(
        self,
        user_id: str,
        reminder_id: str,
    ) -> bool:
        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{reminder_id}"
        )

        lookup_response = self.session.get(
            url,
            headers=self.credentials_headers(),
            timeout=self.timeout,
        )

        if lookup_response.status_code == 404:
            return False

        lookup_response.raise_for_status()

        document = lookup_response.json()
        update_time = document.get("updateTime")

        if not update_time:
            raise RuntimeError(
                "Firestore document is missing its updateTime."
            )

        response = self.session.delete(
            url,
            headers=self.credentials_headers(),
            params={"currentDocument.updateTime": update_time},
            timeout=self.timeout,
        )

        if response.status_code == 404:
            return False

        response.raise_for_status()
        return True
