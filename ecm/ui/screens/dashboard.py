"""Dashboard screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from datetime import datetime
from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Grid, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, LoadingIndicator, Rule, Static

from ecm.api import PaperlessClient
from ecm.utils import format_number


class DashboardScreen(Screen):
    """Dashboard screen with overview statistics."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("r", "refresh", "Yenile"),
    ]

    DEFAULT_CSS = """
    DashboardScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
    }

    #dashboard-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    #main-content {
        layout: vertical;
        background: #1e3a47;
    }

    #stats-row {
        layout: grid;
        grid-size: 4;
        grid-gutter: 1;
        height: 5;
        margin-bottom: 1;
        background: #1e3a47;
    }

    .stat-box {
        background: #2d4a5a;
        padding: 1 2;
        height: 100%;
    }

    .stat-label {
        color: #94a3b8;
    }

    .stat-value {
        text-style: bold;
        color: #28aae2;
    }

    #task-row {
        layout: grid;
        grid-size: 4;
        grid-gutter: 1;
        height: 5;
        margin-bottom: 1;
        background: #1e3a47;
    }

    #charts-section {
        layout: grid;
        grid-size: 3;
        grid-gutter: 1;
        height: 1fr;
        background: #1e3a47;
        margin-bottom: 1;
    }

    .chart-container {
        background: #2d4a5a;
        padding: 1;
        height: 100%;
    }

    .section-title {
        text-style: bold;
        color: #28aae2;
        margin-bottom: 1;
    }

    #loading {
        display: none;
    }
    """

    def __init__(self) -> None:
        """Initialize dashboard screen."""
        super().__init__()
        self._client: PaperlessClient | None = None
        self._last_update: datetime | None = None

    @property
    def client(self) -> PaperlessClient:
        """Get API client from app."""
        return self.app.client

    def compose(self) -> ComposeResult:
        """Compose the dashboard layout."""
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static("📊 PANEL", id="dashboard-title")

        with Container(id="main-content"):
            # Stats row - Document counts
            with Container(id="stats-row"):
                with Vertical(classes="stat-box"):
                    yield Static("📄 Doküman", classes="stat-label")
                    yield Static("0", id="total-docs", classes="stat-value")

                with Vertical(classes="stat-box"):
                    yield Static("📅 Bugün", classes="stat-label")
                    yield Static("0", id="docs-today", classes="stat-value")

                with Vertical(classes="stat-box"):
                    yield Static("📆 Hafta", classes="stat-label")
                    yield Static("0", id="docs-week", classes="stat-value")

                with Vertical(classes="stat-box"):
                    yield Static("📆 Ay", classes="stat-label")
                    yield Static("0", id="docs-month", classes="stat-value")

            # Task row
            with Container(id="task-row"):
                with Vertical(classes="stat-box"):
                    yield Static("🔄 İşleniyor", classes="stat-label")
                    yield Static("0", id="tasks-running", classes="stat-value")

                with Vertical(classes="stat-box"):
                    yield Static("⏳ Bekliyor", classes="stat-label")
                    yield Static("0", id="tasks-pending", classes="stat-value")

                with Vertical(classes="stat-box"):
                    yield Static("✅ Başarılı", classes="stat-label")
                    yield Static("0", id="tasks-success", classes="stat-value")

                with Vertical(classes="stat-box"):
                    yield Static("❌ Hatalı", classes="stat-label")
                    yield Static("0", id="tasks-failed", classes="stat-value")

            # Charts section
            with Container(id="charts-section"):
                with Vertical(classes="chart-container"):
                    yield Static("🏷️ EN ÇOK KULLANILAN ETİKETLER", classes="section-title")
                    yield Static("", id="tags-chart")

                with Vertical(classes="chart-container"):
                    yield Static("🏢 EN SIK GÖNDERENLER", classes="section-title")
                    yield Static("", id="corr-chart")

                with Vertical(classes="chart-container"):
                    yield Static("📄 SON EKLENENLER", classes="section-title")
                    yield Static("", id="recent-chart")

        yield LoadingIndicator(id="loading")

    async def on_mount(self) -> None:
        """Handle screen mount."""
        # Load data
        await self.refresh_data()

        # Set auto-refresh interval
        self.set_interval(self.app._config.refresh.dashboard, self.refresh_data)

    def _make_bar_chart(self, items: list, name_key: str, count_key: str, max_items: int = 5) -> str:
        """Create ASCII bar chart from items."""
        if not items:
            return "[dim]Veri yok[/]"

        lines = []
        max_count = max(item.get(count_key, 0) for item in items[:max_items]) or 1

        for item in items[:max_items]:
            name = str(item.get(name_key, "-") or "-")[:12]
            count = item.get(count_key, 0)
            bar_len = int(count / max_count * 15)
            bar = "█" * bar_len
            lines.append(f"{name:12} [cyan]{bar}[/] {count}")

        return "\n".join(lines)

    def _make_doc_list(self, docs: list, max_items: int = 5) -> str:
        """Create document list."""
        if not docs:
            return "[dim]Veri yok[/]"

        lines = []
        for doc in docs[:max_items]:
            doc_id = str(doc.get("id", ""))[:4]
            title = str(doc.get("title", "-") or "-")[:18]
            lines.append(f"[cyan]#{doc_id}[/] {title}")

        return "\n".join(lines)

    async def refresh_data(self) -> None:
        """Refresh dashboard data."""
        try:
            # Get statistics
            stats = await self.client.get_statistics()

            # Update document stats
            self.query_one("#total-docs", Static).update(
                f"[bold cyan]{format_number(stats.get('total_documents', 0))}[/]"
            )
            self.query_one("#docs-today", Static).update(
                f"[bold cyan]{format_number(stats.get('documents_today', 0))}[/]"
            )
            self.query_one("#docs-week", Static).update(
                f"[bold cyan]{format_number(stats.get('documents_this_week', 0))}[/]"
            )
            self.query_one("#docs-month", Static).update(
                f"[bold cyan]{format_number(stats.get('documents_this_month', 0))}[/]"
            )

            # Get tasks
            tasks = await self.client.get_tasks()
            if not isinstance(tasks, list):
                tasks = []
            valid_tasks = [t for t in tasks if isinstance(t, dict)]
            running = len([t for t in valid_tasks if t.get("status") == "STARTED"])
            pending = len([t for t in valid_tasks if t.get("status") == "PENDING"])
            success = len([t for t in valid_tasks if t.get("status") == "SUCCESS"])
            failed = len([t for t in valid_tasks if t.get("status") == "FAILURE"])

            self.query_one("#tasks-running", Static).update(f"[bold cyan]{running}[/]")
            self.query_one("#tasks-pending", Static).update(f"[bold yellow]{pending}[/]")
            self.query_one("#tasks-success", Static).update(f"[bold green]{success}[/]")
            self.query_one("#tasks-failed", Static).update(f"[bold red]{failed}[/]")

            # Update charts
            tags_chart = self._make_bar_chart(stats.get("top_tags", []), "name", "document_count")
            self.query_one("#tags-chart", Static).update(tags_chart)

            corr_chart = self._make_bar_chart(stats.get("top_correspondents", []), "name", "document_count")
            self.query_one("#corr-chart", Static).update(corr_chart)

            # Get recent documents
            docs_data = await self.client.get_documents(page_size=5)
            recent_list = self._make_doc_list(docs_data.get("results", []))
            self.query_one("#recent-chart", Static).update(recent_list)

            self._last_update = datetime.now()

        except Exception as e:
            self.notify(f"Veri yüklenirken hata: {e}", severity="error")

    async def action_refresh(self) -> None:
        """Refresh action handler."""
        await self.refresh_data()
        self.notify("Panel yenilendi", severity="information")
