
"""REST-based Firestore implementation of the memory repository."""

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

import google.auth
import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

from app.repositories.memory import MemoryRepository
from app.schemas.memory import MemoryCreate, MemoryUpdate


FIRESTORE_SCOPE = "https://www.googleapis.com/auth/datastore"


@dataclass(slots=True)
class StoredFirestoreMemory:
    """A memory note stored in Cloud Firestore."""

    id: str
    user_id: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime


class FirestoreMemoryRepository(MemoryRepository):
    """Persistent memory repository using the Firestore REST API."""

    def __init__(
        self,
        project_id: str,
        credentials_path: str | None = None,
        timeout: float = 10.0,
    ) -> None:
        self.project_id = project_id
        self.timeout = timeout

        detected_project_id = None

        if credentials_path:
            self.credentials = (
                service_account.Credentials.from_service_account_file(
                    credentials_path,
                    scopes=[FIRESTORE_SCOPE],
                )
            )
            detected_project_id = getattr(
                self.credentials,
                "project_id",
                None,
            )
        else:
            self.credentials, detected_project_id = google.auth.default(
                scopes=[FIRESTORE_SCOPE],
            )

        if detected_project_id and detected_project_id != project_id:
            raise RuntimeError(
                "Google credentials project does not match "
                "the configured Firebase project."
            )

        self.base_url = (
            "https://firestore.googleapis.com/v1/"
            f"projects/{project_id}/databases/(default)/documents"
        )

        self.session = requests.Session()
    def _headers(self) -> dict[str, str]:
        """Generate an authorized request header."""

        if not self.credentials.valid:
            self.credentials.refresh(Request())

        return {
            "Authorization": f"Bearer {self.credentials.token}",
            "Content-Type": "application/json",
        }

    def _collection_path(self, user_id: str) -> str:
        """Return the collection path for a specific user."""

        return f"users/{user_id}/memories"

    @staticmethod
    def _encode_datetime(value: datetime) -> dict:
        return {"timestampValue": value.isoformat().replace("+00:00", "Z")}

    @staticmethod
    def _decode_datetime(value: dict) -> datetime:
        timestamp = value["timestampValue"]
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

    def _encode_document(self, record: StoredFirestoreMemory) -> dict:
        return {
            "fields": {
                "title": {"stringValue": record.title},
                "content": {"stringValue": record.content},
                "created_at": self._encode_datetime(record.created_at),
                "updated_at": self._encode_datetime(record.updated_at),
            }
        }

    def _decode_document(
        self,
        document: dict,
        user_id: str,
    ) -> StoredFirestoreMemory:
        fields = document["fields"]

        memory_id = document["name"].rsplit("/", 1)[-1]

        return StoredFirestoreMemory(
            id=memory_id,
            user_id=user_id,
            title=fields["title"]["stringValue"],
            content=fields["content"]["stringValue"],
            created_at=self._decode_datetime(fields["created_at"]),
            updated_at=self._decode_datetime(fields["updated_at"]),
        )

    def create(
        self,
        user_id: str,
        memory: MemoryCreate,
    ) -> StoredFirestoreMemory:
        now = datetime.now(UTC)

        record = StoredFirestoreMemory(
            id=str(uuid4()),
            user_id=user_id,
            title=memory.title,
            content=memory.content,
            created_at=now,
            updated_at=now,
        )

        url = f"{self.base_url}/{self._collection_path(user_id)}"

        response = self.session.patch(
            f"{url}/{record.id}",
            headers=self._headers(),
            json=self._encode_document(record),
            timeout=self.timeout,
        )
        response.raise_for_status()

        return record

    def list_for_user(
        self,
        user_id: str,
    ) -> list[StoredFirestoreMemory]:
        url = f"{self.base_url}/{self._collection_path(user_id)}"

        response = self.session.get(
            url,
            headers=self._headers(),
            params={"orderBy": "created_at desc"},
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
        memory_id: str,
    ) -> StoredFirestoreMemory | None:
        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{memory_id}"
        )

        response = self.session.get(
            url,
            headers=self._headers(),
            timeout=self.timeout,
        )

        if response.status_code == 404:
            return None

        response.raise_for_status()

        return self._decode_document(response.json(), user_id)

    def update(
        self,
        user_id: str,
        memory_id: str,
        changes: MemoryUpdate,
    ) -> StoredFirestoreMemory | None:
        current = self.get_for_user(user_id, memory_id)

        if current is None:
            return None

        update_data = changes.model_dump(exclude_unset=True)

        if "title" in update_data:
            current.title = update_data["title"]

        if "content" in update_data:
            current.content = update_data["content"]

        current.updated_at = datetime.now(UTC)

        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{memory_id}"
        )

        response = self.session.patch(
            url,
            headers=self._headers(),
            params={
                "updateMask.fieldPaths": [
                    "title",
                    "content",
                    "updated_at",
                ]
            },
            json=self._encode_document(current),
            timeout=self.timeout,
        )
        response.raise_for_status()

        return current

    def delete(
        self,
        user_id: str,
        memory_id: str,
    ) -> bool:
        """Delete a memory only if it exists for the specified user."""

        url = (
            f"{self.base_url}/"
            f"{self._collection_path(user_id)}/{memory_id}"
        )

        # Verify that the document exists in this user's collection.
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
                "Firestore document is missing its updateTime."
            )

        # Delete only if the document has not changed since lookup.
        response = self.session.delete(
            url,
            headers=self._headers(),
            params={"currentDocument.updateTime": update_time},
            timeout=self.timeout,
        )

        if response.status_code == 404:
            return False

        response.raise_for_status()
        return True
