"""Tag models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Tag(BaseModel):
    """Paperless-ngx tag model."""

    id: int
    name: str
    color: str = "#a6cee3"
    text_color: str = "#000000"
    is_inbox_tag: bool = False
    match: str = ""
    matching_algorithm: int = 0
    document_count: int = 0
    owner: int | None = None

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Tag:
        """Create tag from API response."""
        return cls(
            id=data.get("id", 0),
            name=data.get("name", ""),
            color=data.get("color", "#a6cee3"),
            text_color=data.get("text_color", "#000000"),
            is_inbox_tag=data.get("is_inbox_tag", False),
            match=data.get("match", ""),
            matching_algorithm=data.get("matching_algorithm", 0),
            document_count=data.get("document_count", 0),
            owner=data.get("owner"),
        )

    @property
    def color_emoji(self) -> str:
        """Get emoji representing the color."""
        # Map common colors to emojis
        color_lower = self.color.lower()
        if "a6ce" in color_lower or "blue" in color_lower:
            return "🔵"
        elif "b2df" in color_lower or "green" in color_lower:
            return "🟢"
        elif "fb91" in color_lower or "red" in color_lower:
            return "🔴"
        elif "fdbf" in color_lower or "yellow" in color_lower:
            return "🟡"
        elif "cab2" in color_lower or "purple" in color_lower:
            return "🟣"
        elif "ffa5" in color_lower or "orange" in color_lower:
            return "🟠"
        else:
            return "⚪"


class TagList(BaseModel):
    """Tag list."""

    tags: list[Tag] = Field(default_factory=list)

    @classmethod
    def from_api(cls, data: list[dict[str, Any]]) -> TagList:
        """Create tag list from API response."""
        return cls(tags=[Tag.from_api(t) for t in data])

    @property
    def by_document_count(self) -> list[Tag]:
        """Get tags sorted by document count."""
        return sorted(self.tags, key=lambda t: t.document_count, reverse=True)

    @property
    def total_documents(self) -> int:
        """Get total documents across all tags."""
        return sum(t.document_count for t in self.tags)
