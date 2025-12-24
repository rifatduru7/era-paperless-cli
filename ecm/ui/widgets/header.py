"""Header widget for Era Cloud DMS Monitor."""

from __future__ import annotations

from datetime import datetime

from textual.app import ComposeResult
from textual.reactive import reactive
from textual.widgets import Static


class HeaderWidget(Static):
    """Custom header widget with status indicator."""

    system_status: reactive[str] = reactive("healthy")
    last_update: reactive[datetime | None] = reactive(None)

    def __init__(
        self,
        title: str = "Era Cloud DMS Monitor",
        version: str = "1.0.0",
    ) -> None:
        """Initialize header widget.

        Args:
            title: Application title.
            version: Application version.
        """
        super().__init__()
        self.title = title
        self.version = version

    def compose(self) -> ComposeResult:
        """Compose the header layout."""
        yield Static(self._render_header(), id="header-content")

    def _render_header(self) -> str:
        """Render header content."""
        status_emoji = {
            "healthy": "🟢",
            "degraded": "🟡",
            "down": "🔴",
        }.get(self.system_status, "⚪")

        time_str = datetime.now().strftime("%H:%M:%S")
        update_str = ""
        if self.last_update:
            update_str = f" (Updated: {self.last_update.strftime('%H:%M:%S')})"

        return (
            f"[bold cyan]📊 {self.title}[/] v{self.version}  "
            f"[bold]{status_emoji} {self.system_status.upper()}[/]  "
            f"[dim]⏰ {time_str}{update_str}[/]"
        )

    def watch_system_status(self) -> None:
        """React to system status changes."""
        self._update_display()

    def watch_last_update(self) -> None:
        """React to last update changes."""
        self._update_display()

    def _update_display(self) -> None:
        """Update the display."""
        content = self.query_one("#header-content", Static)
        content.update(self._render_header())

    def set_status(self, status: str, last_update: datetime | None = None) -> None:
        """Set the system status.

        Args:
            status: Status string (healthy, degraded, down).
            last_update: Last data update time.
        """
        self.system_status = status
        self.last_update = last_update or datetime.now()
