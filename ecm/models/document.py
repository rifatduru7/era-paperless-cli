"""Document models."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CustomFieldValue(BaseModel):
    """Custom field value on a document."""

    field: int
    value: Any


class Document(BaseModel):
    """Paperless-ngx document model."""

    id: int
    title: str
    content: str = ""
    created: datetime | None = None
    modified: datetime | None = None
    added: datetime | None = None
    correspondent: int | None = None
    correspondent_name: str | None = None
    document_type: int | None = None
    document_type_name: str | None = None
    storage_path: int | None = None
    tags: list[int] = Field(default_factory=list)
    tag_names: list[str] = Field(default_factory=list)
    archive_serial_number: str | None = None
    original_file_name: str | None = None
    archived_file_name: str | None = None
    custom_fields: list[CustomFieldValue] = Field(default_factory=list)
    # Metadata
    page_count: int | None = None
    file_size: int | None = None  # bytes

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Document:
        """Create document from API response."""
        return cls(
            id=data.get("id", 0),
            title=data.get("title", ""),
            content=data.get("content", ""),
            created=data.get("created"),
            modified=data.get("modified"),
            added=data.get("added"),
            correspondent=data.get("correspondent"),
            correspondent_name=data.get("correspondent__name"),
            document_type=data.get("document_type"),
            document_type_name=data.get("document_type__name"),
            storage_path=data.get("storage_path"),
            tags=data.get("tags", []),
            tag_names=data.get("tags__name", []),
            archive_serial_number=data.get("archive_serial_number"),
            original_file_name=data.get("original_file_name"),
            archived_file_name=data.get("archived_file_name"),
            custom_fields=[
                CustomFieldValue(**cf) for cf in data.get("custom_fields", [])
            ],
            page_count=data.get("page_count"),
        )

    @property
    def size_mb(self) -> float | None:
        """Get file size in MB."""
        if self.file_size:
            return self.file_size / (1024 * 1024)
        return None


class DocumentList(BaseModel):
    """Paginated document list."""

    count: int
    next: str | None = None
    previous: str | None = None
    results: list[Document] = Field(default_factory=list)

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> DocumentList:
        """Create document list from API response."""
        return cls(
            count=data.get("count", 0),
            next=data.get("next"),
            previous=data.get("previous"),
            results=[Document.from_api(d) for d in data.get("results", [])],
        )
