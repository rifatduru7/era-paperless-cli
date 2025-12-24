"""Data formatting utilities."""

from __future__ import annotations

from datetime import datetime, timedelta

import humanize


def format_size(size_bytes: int | float | None) -> str:
    """Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes.

    Returns:
        Human-readable size string (e.g., "15.6 MB").
    """
    if size_bytes is None:
        return "-"
    return humanize.naturalsize(size_bytes, binary=True)


def format_date(dt: datetime | str | None, format_str: str = "%Y-%m-%d") -> str:
    """Format date in specified format.

    Args:
        dt: Datetime object or ISO string.
        format_str: Date format string.

    Returns:
        Formatted date string.
    """
    if dt is None:
        return "-"
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except ValueError:
            return dt
    return dt.strftime(format_str)


def format_datetime(
    dt: datetime | str | None, format_str: str = "%Y-%m-%d %H:%M:%S"
) -> str:
    """Format datetime in specified format.

    Args:
        dt: Datetime object or ISO string.
        format_str: Datetime format string.

    Returns:
        Formatted datetime string.
    """
    return format_date(dt, format_str)


def format_duration(seconds: float | None) -> str:
    """Format duration in human-readable format.

    Args:
        seconds: Duration in seconds.

    Returns:
        Human-readable duration string (e.g., "2 minutes, 30 seconds").
    """
    if seconds is None:
        return "-"
    td = timedelta(seconds=seconds)
    return humanize.naturaldelta(td)


def format_number(num: int | float | None, precision: int = 1) -> str:
    """Format number with thousand separators.

    Args:
        num: Number to format.
        precision: Decimal precision for floats.

    Returns:
        Formatted number string.
    """
    if num is None:
        return "-"
    if isinstance(num, float):
        return f"{num:,.{precision}f}"
    return f"{num:,}"


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate text to max length.

    Args:
        text: Text to truncate.
        max_length: Maximum length.
        suffix: Suffix to add if truncated.

    Returns:
        Truncated text.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def relative_time(dt: datetime | str | None) -> str:
    """Format datetime as relative time.

    Args:
        dt: Datetime object or ISO string.

    Returns:
        Relative time string (e.g., "2 hours ago").
    """
    if dt is None:
        return "-"
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except ValueError:
            return dt
    return humanize.naturaltime(dt)


def percentage(value: float, total: float, precision: int = 1) -> str:
    """Format as percentage.

    Args:
        value: Value.
        total: Total.
        precision: Decimal precision.

    Returns:
        Percentage string (e.g., "45.5%").
    """
    if total == 0:
        return "0%"
    pct = (value / total) * 100
    return f"{pct:.{precision}f}%"
