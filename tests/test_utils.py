"""Tests for utility functions."""

import pytest
from datetime import datetime

from ecm.utils.formatters import (
    format_size,
    format_date,
    format_datetime,
    format_duration,
    format_number,
    truncate_text,
    percentage,
)


class TestFormatters:
    """Tests for formatting utilities."""

    def test_format_size(self):
        """Test size formatting."""
        assert format_size(1024) == "1.0 KiB"
        assert format_size(1024 * 1024) == "1.0 MiB"
        assert format_size(None) == "-"
        assert format_size(0) == "0 Bytes"

    def test_format_date(self):
        """Test date formatting."""
        dt = datetime(2024, 12, 24, 10, 30, 0)
        assert format_date(dt) == "2024-12-24"
        assert format_date(dt, "%d/%m/%Y") == "24/12/2024"
        assert format_date(None) == "-"

    def test_format_date_from_string(self):
        """Test date formatting from ISO string."""
        iso_str = "2024-12-24T10:30:00Z"
        result = format_date(iso_str)
        assert "2024-12-24" in result

    def test_format_datetime(self):
        """Test datetime formatting."""
        dt = datetime(2024, 12, 24, 10, 30, 45)
        assert format_datetime(dt) == "2024-12-24 10:30:45"
        assert format_datetime(None) == "-"

    def test_format_duration(self):
        """Test duration formatting."""
        result = format_duration(60)
        assert "minute" in result or "60" in result

        result = format_duration(3600)
        assert "hour" in result or "3600" in result

        assert format_duration(None) == "-"

    def test_format_number(self):
        """Test number formatting."""
        assert format_number(1234567) == "1,234,567"
        assert format_number(1234.567) == "1,234.6"
        assert format_number(1234.567, precision=2) == "1,234.57"
        assert format_number(None) == "-"

    def test_truncate_text(self):
        """Test text truncation."""
        text = "This is a very long text that should be truncated"

        result = truncate_text(text, 20)
        assert len(result) == 20
        assert result.endswith("...")

        # Short text should not be truncated
        short = "Short"
        assert truncate_text(short, 20) == "Short"

    def test_truncate_text_custom_suffix(self):
        """Test truncation with custom suffix."""
        text = "This is a long text"
        result = truncate_text(text, 15, suffix="…")
        assert result.endswith("…")

    def test_percentage(self):
        """Test percentage formatting."""
        assert percentage(50, 100) == "50.0%"
        assert percentage(1, 3, precision=2) == "33.33%"
        assert percentage(0, 0) == "0%"
        assert percentage(100, 100) == "100.0%"
