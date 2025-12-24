"""Logs screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Label, LoadingIndicator, Select, Static

from ecm.api import PaperlessClient
from ecm.utils import format_datetime


class LogsScreen(Screen):
    """Log viewer screen."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("r", "refresh", "Yenile"),
        Binding("s", "toggle_scroll", "Oto-Kaydır"),
        Binding("f", "filter", "Filtre"),
        Binding("e", "export", "Dışa Aktar"),
    ]

    DEFAULT_CSS = """
    LogsScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
    }

    #logs-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    #filter-bar {
        layout: grid;
        grid-size: 2;
        grid-gutter: 1;
        height: 3;
        background: #1e3a47;
        margin-bottom: 1;
    }

    .filter-container {
        background: #2d4a5a;
        padding: 0 1;
        height: 100%;
        align: center middle;
        layout: horizontal;
    }

    .filter-label {
        color: #94a3b8;
        padding-right: 1;
    }

    #level-select {
        width: 20;
    }

    #logs-table {
        background: #2d4a5a;
        height: 1fr;
        margin-bottom: 1;
    }

    #stats-bar {
        layout: grid;
        grid-size: 3;
        grid-gutter: 1;
        height: 3;
        background: #1e3a47;
        margin-bottom: 1;
    }

    .stat-box {
        background: #2d4a5a;
        padding: 0 1;
        height: 100%;
        align: center middle;
    }

    #loading {
        display: none;
    }
    """

    def __init__(self) -> None:
        """Initialize logs screen."""
        super().__init__()
        self._auto_scroll = True
        self._level_filter = "ALL"

    @property
    def client(self) -> PaperlessClient:
        """Get API client from app."""
        return self.app.client

    def compose(self) -> ComposeResult:
        """Compose the logs layout."""
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static(
            f"📝 LOG İZLEYİCİ  🔄 Oto-kaydır: {'AÇIK' if self._auto_scroll else 'KAPALI'}",
            id="logs-title",
        )

        with Container(id="filter-bar"):
            with Container(classes="filter-container"):
                yield Label("Seviye:", classes="filter-label")
                yield Select(
                    [
                        ("Tümü", "ALL"),
                        ("Bilgi", "INFO"),
                        ("Uyarı", "WARNING"),
                        ("Hata", "ERROR"),
                    ],
                    value="ALL",
                    id="level-select",
                )
            
            with Container(classes="filter-container"):
                yield Label("🔍 Ara: (Yapım aşamasında)", classes="filter-label")

        yield DataTable(id="logs-table")

        with Container(id="stats-bar"):
            with Container(classes="stat-box"):
                yield Static("✅ INFO: -", id="info-stat")
            with Container(classes="stat-box"):
                yield Static("⚠️ WARNING: -", id="warn-stat")
            with Container(classes="stat-box"):
                yield Static("❌ ERROR: -", id="error-stat")

        yield LoadingIndicator(id="loading")

    async def on_mount(self) -> None:
        """Handle screen mount."""
        table = self.query_one("#logs-table", DataTable)
        table.add_columns("Zaman", "Level", "Grup", "Mesaj")
        table.cursor_type = "row"

        self.query_one("#loading").display = False
        await self.refresh_data()
        self.set_interval(self.app._config.refresh.logs, self.refresh_data)

    async def on_select_changed(self, event: Select.Changed) -> None:
        """Handle level filter change."""
        if event.select.id == "level-select":
            self._level_filter = str(event.value)
            await self.refresh_data()

    async def refresh_data(self) -> None:
        """Refresh logs data."""
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True

        try:
            level = self._level_filter if self._level_filter != "ALL" else None
            logs = await self.client.get_logs(level=level)

            # Ensure logs is a list
            if not isinstance(logs, list):
                logs = []

            # Filter valid log entries (must be dicts)
            valid_logs = [l for l in logs if isinstance(l, dict)]

            # Count by level
            info_count = len([l for l in valid_logs if l.get("level") == "INFO"])
            warn_count = len([l for l in valid_logs if l.get("level") == "WARNING"])
            error_count = len([l for l in valid_logs if l.get("level") == "ERROR"])

            # Update stats
            self.query_one("#info-stat", Static).update(f"[bold cyan]✅ INFO: {info_count}[/]")
            self.query_one("#warn-stat", Static).update(f"[bold yellow]⚠️ WARNING: {warn_count}[/]")
            self.query_one("#error-stat", Static).update(f"[bold red]❌ ERROR: {error_count}[/]")

            table = self.query_one("#logs-table", DataTable)
            table.clear()

            for log in valid_logs[:100]:
                time_str = format_datetime(log.get("created"))[:19]
                level_str = log.get("level", "INFO")
                level_emoji = {"INFO": "✅", "WARNING": "⚠️", "ERROR": "❌"}.get(level_str, "📝")
                group = log.get("group", "-")[:15]
                message = log.get("message", "")[:50]

                table.add_row(time_str, f"{level_emoji} {level_str}", group, message)

        except Exception as e:
            self.notify(f"Logları yüklerken hata: {e}", severity="error")

        finally:
            loading.display = False

    async def action_refresh(self) -> None:
        await self.refresh_data()

    def action_toggle_scroll(self) -> None:
        self._auto_scroll = not self._auto_scroll
        title = self.query_one("#logs-title", Static)
        title.update(
            f"📝 LOG İZLEYİCİ  🔄 Oto-kaydır: {'AÇIK' if self._auto_scroll else 'KAPALI'}"
        )

    def action_filter(self) -> None:
        self.notify("Seviyeye göre filtrelemek için menüyü kullanın", severity="information")

    def action_export(self) -> None:
        self.notify("Dışa aktarma özelliği yakında...", severity="information")
