"""Main TUI Application for Era Cloud DMS Monitor."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from ecm import __version__
from ecm.api import PaperlessClient
from ecm.config import get_config


class EraCloudMonitorApp(App):
    """Era Cloud DMS Monitor TUI Application."""

    TITLE = "Era Cloud DMS Monitor"
    SUB_TITLE = f"v{__version__}"

    CSS_PATH = Path(__file__).parent / "styles" / "app.tcss"

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("1", "switch_to('dashboard')", "Panel", show=True),
        Binding("2", "switch_to('documents')", "Belgeler", show=True),
        Binding("3", "switch_to('statistics')", "İstatistik", show=True),
        Binding("4", "switch_to('tasks')", "Görevler", show=True),
        Binding("5", "switch_to('logs')", "Loglar", show=True),
        Binding("6", "switch_to('search')", "Ara", show=True),
        Binding("7", "switch_to('tags')", "Etiketler", show=True),
        Binding("8", "switch_to('settings')", "Ayarlar", show=True),
        Binding("0", "quit", "Çıkış", show=True),
        Binding("q", "quit", "Çıkış", show=False),
        Binding("r", "refresh", "Yenile", show=True),
        Binding("h", "help", "Yardım", show=True),
        Binding("escape", "go_back", "Geri", show=False),
    ]

    def __init__(self, initial_screen: str | None = None) -> None:
        """Initialize the application.

        Args:
            initial_screen: Screen to start with (default: dashboard).
        """
        super().__init__()
        self._initial_screen = initial_screen or "dashboard"
        self._config = get_config()
        self._client: PaperlessClient | None = None
        self._current_screen_name = "dashboard"
        self._screens_installed = False

    @property
    def client(self) -> PaperlessClient:
        """Get or create the API client."""
        if self._client is None:
            self._client = PaperlessClient()
        return self._client

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        yield Header(show_clock=True)
        yield Footer()

    async def on_mount(self) -> None:
        """Handle application mount."""
        if self._screens_installed:
            return

        # Import screens
        from ecm.ui.screens import (
            DashboardScreen,
            DocumentsScreen,
            LogsScreen,
            SearchScreen,
            SettingsScreen,
            StatisticsScreen,
            TagsScreen,
            TasksScreen,
        )

        # Install screens
        self.install_screen(DashboardScreen(), name="dashboard")
        self.install_screen(DocumentsScreen(), name="documents")
        self.install_screen(StatisticsScreen(), name="statistics")
        self.install_screen(TasksScreen(), name="tasks")
        self.install_screen(LogsScreen(), name="logs")
        self.install_screen(SearchScreen(), name="search")
        self.install_screen(TagsScreen(), name="tags")
        self.install_screen(SettingsScreen(), name="settings")

        self._screens_installed = True

        # Push initial screen
        await self.push_screen(self._initial_screen)
        self._current_screen_name = self._initial_screen

    async def action_switch_to(self, screen_name: str) -> None:
        """Switch to a different screen.

        Args:
            screen_name: Name of the screen to switch to.
        """
        if screen_name == self._current_screen_name:
            return

        valid_screens = [
            "dashboard", "documents", "statistics", "tasks",
            "logs", "search", "tags", "settings"
        ]
        if screen_name in valid_screens:
            await self.switch_screen(screen_name)
            self._current_screen_name = screen_name

    async def action_refresh(self) -> None:
        """Refresh current screen data."""
        screen = self.screen
        if hasattr(screen, "refresh_data"):
            await screen.refresh_data()
        self.notify("Yenilendi", severity="information")

    async def action_go_back(self) -> None:
        """Go back to dashboard or quit."""
        current = self.screen.name
        if current and current != "dashboard":
            await self.switch_screen("dashboard")
            self._current_screen_name = "dashboard"
        else:
            self.exit()

    async def action_help(self) -> None:
        """Show help dialog."""
        help_text = """
[bold cyan]Era Cloud DMS Monitor - Yardım[/]

[bold]Navigasyon:[/]
  [1-8]  Ekran değiştir
  [0/Q]  Çıkış
  [R]    Yenile
  [H]    Yardım
  [Esc]  Geri / İptal

[bold]Ekranlar:[/]
  [1] Panel       - Genel bakış ve istatistik
  [2] Belgeler    - Belge listesi ve indirme
  [3] İstatistik  - Detaylı grafikler
  [4] Görevler    - Task durumu (Celery)
  [5] Loglar      - Sistem logları
  [6] Arama       - Gelişmiş arama
  [7] Etiketler   - Etiket yönetimi
  [8] Ayarlar     - Konfigürasyon
"""
        self.notify(help_text, title="Yardım", severity="information", timeout=10)

    async def on_unmount(self) -> None:
        """Handle application unmount."""
        if self._client:
            await self._client.close()
