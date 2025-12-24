"""Task models."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task status enum."""

    PENDING = "PENDING"
    STARTED = "STARTED"
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    REVOKED = "REVOKED"


class TaskType(str, Enum):
    """Task type enum."""

    CONSUMPTION = "document_consumption"
    OCR = "ocr"
    THUMBNAIL = "thumbnail"
    CLASSIFICATION = "classification"
    MAIL = "mail_fetch"


class Task(BaseModel):
    """Paperless-ngx task model."""

    id: str
    task_id: str | None = None
    task_file_name: str | None = None
    status: TaskStatus
    result: str | None = None
    date_created: datetime | None = None
    date_done: datetime | None = None
    type: str | None = None
    acknowledged: bool = False

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Task:
        """Create task from API response."""
        return cls(
            id=str(data.get("id", "")),
            task_id=data.get("task_id"),
            task_file_name=data.get("task_file_name"),
            status=TaskStatus(data.get("status", "PENDING")),
            result=data.get("result"),
            date_created=data.get("date_created"),
            date_done=data.get("date_done"),
            type=data.get("type"),
            acknowledged=data.get("acknowledged", False),
        )

    @property
    def is_active(self) -> bool:
        """Check if task is still active."""
        return self.status in (TaskStatus.PENDING, TaskStatus.STARTED)

    @property
    def is_success(self) -> bool:
        """Check if task succeeded."""
        return self.status == TaskStatus.SUCCESS

    @property
    def is_failure(self) -> bool:
        """Check if task failed."""
        return self.status == TaskStatus.FAILURE

    @property
    def duration_seconds(self) -> float | None:
        """Get task duration in seconds."""
        if self.date_created and self.date_done:
            return (self.date_done - self.date_created).total_seconds()
        return None

    @property
    def status_emoji(self) -> str:
        """Get emoji for status."""
        return {
            TaskStatus.PENDING: "⏳",
            TaskStatus.STARTED: "🔄",
            TaskStatus.SUCCESS: "✅",
            TaskStatus.FAILURE: "❌",
            TaskStatus.REVOKED: "🚫",
        }.get(self.status, "❓")


class TaskList(BaseModel):
    """Task list."""

    tasks: list[Task] = Field(default_factory=list)

    @property
    def pending(self) -> list[Task]:
        """Get pending tasks."""
        return [t for t in self.tasks if t.status == TaskStatus.PENDING]

    @property
    def active(self) -> list[Task]:
        """Get active (running) tasks."""
        return [t for t in self.tasks if t.status == TaskStatus.STARTED]

    @property
    def succeeded(self) -> list[Task]:
        """Get successful tasks."""
        return [t for t in self.tasks if t.status == TaskStatus.SUCCESS]

    @property
    def failed(self) -> list[Task]:
        """Get failed tasks."""
        return [t for t in self.tasks if t.status == TaskStatus.FAILURE]

    @classmethod
    def from_api(cls, data: list[dict[str, Any]]) -> TaskList:
        """Create task list from API response."""
        return cls(tasks=[Task.from_api(t) for t in data])
