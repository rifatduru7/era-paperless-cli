"""Log entry models."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class LogLevel(str, Enum):
    """Log level enum."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogEntry(BaseModel):
    """Paperless-ngx log entry model."""

    id: int
    created: datetime
    level: LogLevel
    message: str
    group: str | None = None

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> LogEntry:
        """Create log entry from API response."""
        level_str = data.get("level", "INFO").upper()
        # Map numeric levels if needed
        level_map = {
            "10": LogLevel.DEBUG,
            "20": LogLevel.INFO,
            "30": LogLevel.WARNING,
            "40": LogLevel.ERROR,
            "50": LogLevel.CRITICAL,
        }
        if level_str in level_map:
            level = level_map[level_str]
        else:
            try:
                level = LogLevel(level_str)
            except ValueError:
                level = LogLevel.INFO

        return cls(
            id=data.get("id", 0),
            created=data.get("created", datetime.now()),
            level=level,
            message=data.get("message", ""),
            group=data.get("group"),
        )

    @property
    def level_emoji(self) -> str:
        """Get emoji for log level."""
        return {
            LogLevel.DEBUG: "🔍",
            LogLevel.INFO: "ℹ️",
            LogLevel.WARNING: "⚠️",
            LogLevel.ERROR: "❌",
            LogLevel.CRITICAL: "🔥",
        }.get(self.level, "📝")

    @property
    def level_color(self) -> str:
        """Get color name for log level."""
        return {
            LogLevel.DEBUG: "dim",
            LogLevel.INFO: "green",
            LogLevel.WARNING: "yellow",
            LogLevel.ERROR: "red",
            LogLevel.CRITICAL: "bold red",
        }.get(self.level, "white")


class LogList(BaseModel):
    """Log entry list."""

    entries: list[LogEntry] = Field(default_factory=list)

    @classmethod
    def from_api(cls, data: list[dict[str, Any]]) -> LogList:
        """Create log list from API response."""
        return cls(entries=[LogEntry.from_api(e) for e in data])

    def filter_by_level(self, level: LogLevel) -> list[LogEntry]:
        """Filter entries by level."""
        return [e for e in self.entries if e.level == level]

    @property
    def errors(self) -> list[LogEntry]:
        """Get error entries."""
        return [
            e
            for e in self.entries
            if e.level in (LogLevel.ERROR, LogLevel.CRITICAL)
        ]

    @property
    def warnings(self) -> list[LogEntry]:
        """Get warning entries."""
        return [e for e in self.entries if e.level == LogLevel.WARNING]
