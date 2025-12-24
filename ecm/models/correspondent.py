"""Correspondent models."""

from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class Correspondent(BaseModel):
    """Paperless-ngx correspondent model."""

    id: int
    name: str
    match: str = ""
    matching_algorithm: int = 0
    is_insensitive: bool = True
    document_count: int = 0
    last_correspondence: date | None = None
    owner: int | None = None

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Correspondent:
        """Create correspondent from API response."""
        return cls(
            id=data.get("id", 0),
            name=data.get("name", ""),
            match=data.get("match", ""),
            matching_algorithm=data.get("matching_algorithm", 0),
            is_insensitive=data.get("is_insensitive", True),
            document_count=data.get("document_count", 0),
            last_correspondence=data.get("last_correspondence"),
            owner=data.get("owner"),
        )


class CorrespondentList(BaseModel):
    """Correspondent list."""

    correspondents: list[Correspondent] = Field(default_factory=list)

    @classmethod
    def from_api(cls, data: list[dict[str, Any]]) -> CorrespondentList:
        """Create correspondent list from API response."""
        return cls(correspondents=[Correspondent.from_api(c) for c in data])

    @property
    def by_document_count(self) -> list[Correspondent]:
        """Get correspondents sorted by document count."""
        return sorted(
            self.correspondents, key=lambda c: c.document_count, reverse=True
        )

    @property
    def total_documents(self) -> int:
        """Get total documents across all correspondents."""
        return sum(c.document_count for c in self.correspondents)
