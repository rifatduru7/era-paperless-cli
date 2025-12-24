"""Stats card widget for Era Cloud DMS Monitor."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static


class StatsCard(Static):
    """Statistics card widget."""

    DEFAULT_CSS = """
    StatsCard {
        background: $surface;
        border: solid $text-muted;
        padding: 1 2;
        margin: 0 1 1 0;
        height: auto;
        min-width: 20;
    }

    StatsCard:hover {
        border: solid $primary;
    }

    StatsCard .card-title {
        color: $text-muted;
        margin-bottom: 1;
    }

    StatsCard .card-value {
        text-style: bold;
        color: $primary;
    }

    StatsCard .card-trend {
        color: $text-muted;
        margin-top: 1;
    }

    StatsCard .trend-up {
        color: $success;
    }

    StatsCard .trend-down {
        color: $error;
    }
    """

    def __init__(
        self,
        title: str,
        value: str,
        icon: str = "📊",
        trend: str | None = None,
        trend_direction: str = "neutral",
        **kwargs,
    ) -> None:
        """Initialize stats card.

        Args:
            title: Card title.
            value: Main value to display.
            icon: Emoji icon.
            trend: Optional trend text.
            trend_direction: up, down, or neutral.
            **kwargs: Additional widget arguments.
        """
        super().__init__(**kwargs)
        self._title = title
        self._value = value
        self._icon = icon
        self._trend = trend
        self._trend_direction = trend_direction

    def compose(self) -> ComposeResult:
        """Compose the card layout."""
        with Vertical():
            yield Static(f"[dim]{self._icon}[/] {self._title}", classes="card-title")
            yield Static(f"[bold cyan]{self._value}[/]", classes="card-value")
            if self._trend:
                trend_class = f"card-trend trend-{self._trend_direction}"
                trend_icon = {
                    "up": "▲",
                    "down": "▼",
                    "neutral": "→",
                }.get(self._trend_direction, "")
                yield Static(
                    f"[dim]{trend_icon} {self._trend}[/]", classes=trend_class
                )

    def update_value(self, value: str, trend: str | None = None) -> None:
        """Update the card value.

        Args:
            value: New value to display.
            trend: Optional new trend text.
        """
        self._value = value
        if trend:
            self._trend = trend
        self.refresh()
