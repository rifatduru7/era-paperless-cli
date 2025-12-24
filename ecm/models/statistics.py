"""Statistics models."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TaskStatistics(BaseModel):
    """Task statistics model."""

    pending: int = 0
    active: int = 0
    succeeded_24h: int = 0
    failed_24h: int = 0
    avg_duration_seconds: float = 0.0
    throughput_per_hour: float = 0.0


class DocumentStatistics(BaseModel):
    """Document statistics model."""

    total: int = 0
    today: int = 0
    this_week: int = 0
    this_month: int = 0
    total_size_mb: float = 0.0
    avg_size_mb: float = 0.0


class SystemStatistics(BaseModel):
    """System-wide statistics model."""

    # General
    documents: DocumentStatistics = Field(default_factory=DocumentStatistics)
    tasks: TaskStatistics = Field(default_factory=TaskStatistics)

    # Top items
    top_tags: list[dict[str, Any]] = Field(default_factory=list)
    top_correspondents: list[dict[str, Any]] = Field(default_factory=list)
    top_document_types: list[dict[str, Any]] = Field(default_factory=list)

    # System health
    system_health: str = "healthy"
    api_response_time_ms: float = 0.0
    last_update: datetime = Field(default_factory=datetime.now)

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> SystemStatistics:
        """Create statistics from aggregated API data."""
        return cls(
            documents=DocumentStatistics(
                total=data.get("total_documents", 0),
                today=data.get("documents_today", 0),
                this_week=data.get("documents_this_week", 0),
                this_month=data.get("documents_this_month", 0),
            ),
            top_tags=data.get("top_tags", []),
            top_correspondents=data.get("top_correspondents", []),
            top_document_types=data.get("top_document_types", []),
            last_update=datetime.now(),
        )

    @property
    def health_emoji(self) -> str:
        """Get emoji for system health."""
        return {
            "healthy": "🟢",
            "degraded": "🟡",
            "down": "🔴",
        }.get(self.system_health, "⚪")
