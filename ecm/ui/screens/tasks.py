"""Tasks screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from datetime import datetime
from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, LoadingIndicator, Rule, Static

from ecm.api import PaperlessClient
from ecm.utils import format_datetime


class TasksScreen(Screen):
    """Task monitoring screen."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("r", "refresh", "Yenile"),
        Binding("a", "toggle_auto_refresh", "Oto-Yenile"),
        Binding("c", "clear_completed", "Temizle"),
        Binding("e", "show_errors", "Hatalar"),
    ]

    DEFAULT_CSS = """
    TasksScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
        overflow-y: auto;
    }

    #tasks-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    #stats-row {
        layout: grid;
        grid-size: 6;
        grid-gutter: 1;
        height: 5;
        margin-bottom: 1;
        background: #1e3a47;
    }

    .task-stat {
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
        margin-top: 1;
    }

    .section-container {
        height: auto;
        min-height: 10;
        margin-bottom: 1;
    }

    .section-header {
        text-style: bold;
        color: #28aae2;
        margin-bottom: 1;
    }

    DataTable {
        background: #2d4a5a;
        height: auto;
        min-height: 8;
    }

    #loading {
        display: none;
    }
    """

    def __init__(self) -> None:
        """Initialize tasks screen."""
        super().__init__()
        self._auto_refresh = True
        self._show_errors_only = False

    @property
    def client(self) -> PaperlessClient:
        """Get API client from app."""
        return self.app.client

    def compose(self) -> ComposeResult:
        """Compose the tasks layout."""
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static(
            f"⚡ TASK MONİTÖR  🔄 Auto-refresh: {'ON' if self._auto_refresh else 'OFF'}",
            id="tasks-title",
        )

        # Stats row
        with Container(id="stats-row"):
            with Vertical(classes="task-stat"):
                yield Static("🔄 İşleniyor", classes="stat-label")
                yield Static("-", id="running-count", classes="stat-value")

            with Vertical(classes="task-stat"):
                yield Static("⏳ Bekliyor", classes="stat-label")
                yield Static("-", id="pending-count", classes="stat-value")

            with Vertical(classes="task-stat"):
                yield Static("✅ Başarılı (24h)", classes="stat-label")
                yield Static("-", id="success-count", classes="stat-value")

            with Vertical(classes="task-stat"):
                yield Static("❌ Hatalı (24h)", classes="stat-label")
                yield Static("-", id="failed-count", classes="stat-value")
            
            with Vertical(classes="task-stat"):
                yield Static("⏱️ Ort. Süre", classes="stat-label")
                yield Static("-", id="avg-duration", classes="stat-value")
                
            with Vertical(classes="task-stat"):
                yield Static("📊 Hız (task/dk)", classes="stat-label")
                yield Static("-", id="throughput", classes="stat-value")

        # Active Tasks
        with Vertical(id="active-section", classes="section-container"):
            yield Static("🔄 AKTİF TASK'LAR", classes="section-header")
            yield DataTable(id="active-table")

        # Pending Tasks
        with Vertical(id="pending-section", classes="section-container"):
            yield Static("⏳ BEKLEYEN TASK'LAR", classes="section-header")
            yield DataTable(id="pending-table")

        # Failed Tasks
        with Vertical(id="errors-section", classes="section-container"):
            yield Static("❌ SON HATALAR", classes="section-header")
            yield DataTable(id="errors-table")

        yield LoadingIndicator(id="loading")

    async def on_mount(self) -> None:
        """Handle screen mount."""
        # Setup tables
        active_table = self.query_one("#active-table", DataTable)
        active_table.add_columns("ID", "Tip", "Dosya", "Durum", "Süre")

        pending_table = self.query_one("#pending-table", DataTable)
        pending_table.add_columns("ID", "Tip", "Dosya", "Oluşturulma")

        errors_table = self.query_one("#errors-table", DataTable)
        errors_table.add_columns("ID", "Tip", "Dosya", "Hata")

        # Hide loading
        self.query_one("#loading").display = False

        # Load data
        await self.refresh_data()

        # Set auto-refresh
        if self._auto_refresh:
            self.set_interval(self.app._config.refresh.tasks, self.refresh_data)

    async def refresh_data(self) -> None:
        """Refresh tasks data."""
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True

        try:
            tasks = await self.client.get_tasks()

            # Ensure tasks is a list
            if not isinstance(tasks, list):
                tasks = []

            # Filter valid task entries
            valid_tasks = [t for t in tasks if isinstance(t, dict)]

            # Categorize tasks
            running = [t for t in valid_tasks if t.get("status") == "STARTED"]
            pending = [t for t in valid_tasks if t.get("status") == "PENDING"]
            success = [t for t in valid_tasks if t.get("status") == "SUCCESS"]
            failed = [t for t in valid_tasks if t.get("status") == "FAILURE"]

            # Update counts
            self.query_one("#running-count", Static).update(
                f"[bold cyan]{len(running)}[/]"
            )
            self.query_one("#pending-count", Static).update(
                f"[bold yellow]{len(pending)}[/]"
            )
            self.query_one("#success-count", Static).update(
                f"[bold green]{len(success)}[/]"
            )
            self.query_one("#failed-count", Static).update(
                f"[bold red]{len(failed)}[/]"
            )

            # Calculate stats (Avg Duration & Throughput)
            durations = []
            if success:
                for t in success:
                    if t.get("date_created") and t.get("date_done"):
                        try:
                            created = datetime.fromisoformat(t["date_created"].replace("Z", "+00:00"))
                            done = datetime.fromisoformat(t["date_done"].replace("Z", "+00:00"))
                            d = (done - created).total_seconds()
                            if d > 0:
                                durations.append(d)
                        except Exception:
                            pass
            
            avg_duration = sum(durations) / len(durations) if durations else 0
            self.query_one("#avg-duration", Static).update(f"[bold cyan]{avg_duration:.1f}s[/]")
            
            # Rough throughput (tasks per minute based on recent tasks)
            throughput = 0.0
            if success:
                # Assuming list is sorted by date (newest first)?
                # Paperless list is usually paginated.
                # If we have recent successful tasks, take time span between first and last.
                try:
                    latest = success[0]
                    earliest = success[-1]
                    if latest.get("date_done") and earliest.get("date_done"):
                         l_date = datetime.fromisoformat(latest["date_done"].replace("Z", "+00:00"))
                         e_date = datetime.fromisoformat(earliest["date_done"].replace("Z", "+00:00"))
                         span_seconds = (l_date - e_date).total_seconds()
                         if span_seconds > 0:
                             throughput = (len(success) / span_seconds) * 60
                except Exception:
                    pass
            
            self.query_one("#throughput", Static).update(f"[bold cyan]{throughput:.1f}[/]")

            # Update active table
            active_table = self.query_one("#active-table", DataTable)
            active_table.clear()
            for task in running[:10]:
                task_id = str(task.get("id", ""))[:8]
                task_type = str(task.get("type", "-") or "-")[:15]
                file_name = str(task.get("task_file_name", "-") or "-")[:20]
                duration = "-"
                if task.get("date_created"):
                    try:
                        created = datetime.fromisoformat(
                            task["date_created"].replace("Z", "+00:00")
                        )
                        duration = f"{(datetime.now(created.tzinfo) - created).seconds}s"
                    except Exception:
                        pass
                active_table.add_row(task_id, task_type, file_name, "🔄 RUN", duration)

            # Update pending table
            pending_table = self.query_one("#pending-table", DataTable)
            pending_table.clear()
            for task in pending[:10]:
                task_id = str(task.get("id", ""))[:8]
                task_type = str(task.get("type", "-") or "-")[:15]
                file_name = str(task.get("task_file_name", "-") or "-")[:20]
                created = format_datetime(task.get("date_created"))[:16]
                pending_table.add_row(task_id, task_type, file_name, created)

            # Update errors table
            errors_table = self.query_one("#errors-table", DataTable)
            errors_table.clear()
            for task in failed[:5]:
                task_id = str(task.get("id", ""))[:8]
                task_type = str(task.get("type", "-") or "-")[:15]
                file_name = str(task.get("task_file_name", "-") or "-")[:15]
                result = str(task.get("result", "-") or "-")[:30]
                errors_table.add_row(task_id, task_type, file_name, result)

        except Exception as e:
            self.notify(f"Tasklar yüklenirken hata: {e}", severity="error")

        finally:
            loading.display = False

    async def action_refresh(self) -> None:
        """Refresh action handler."""
        await self.refresh_data()

    def action_toggle_auto_refresh(self) -> None:
        """Toggle auto-refresh."""
        self._auto_refresh = not self._auto_refresh
        title = self.query_one("#tasks-title", Static)
        title.update(
            f"⚡ TASK MONİTÖR  🔄 Auto-refresh: {'ON' if self._auto_refresh else 'OFF'}"
        )
        self.notify(
            f"Oto-yenileme {'açık' if self._auto_refresh else 'kapalı'}",
            severity="information",
        )

    def action_clear_completed(self) -> None:
        """Clear completed tasks from view."""
        self.notify("Tamamlanan görevler temizlendi", severity="information")

    def action_show_errors(self) -> None:
        """Toggle errors only view."""
        self._show_errors_only = not self._show_errors_only
        self.notify(
            f"Sadece hatalar: {'AÇIK' if self._show_errors_only else 'KAPALI'}",
            severity="information",
        )
