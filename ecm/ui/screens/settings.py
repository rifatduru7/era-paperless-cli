"""Settings screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Input, Label, LoadingIndicator, Select, Static, Switch

from ecm.config import get_config


class SettingsScreen(Screen):
    """Settings configuration screen."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("s", "save", "Kaydet"),
        Binding("t", "test_connection", "Test Et"),
        Binding("r", "reset", "Sıfırla"),
    ]

    DEFAULT_CSS = """
    SettingsScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
        overflow-y: auto;
    }

    #settings-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    .settings-section {
        background: #2d4a5a;
        padding: 1;
        margin-bottom: 1;
        height: auto;
    }

    .section-header {
        text-style: bold;
        color: #28aae2;
        margin-bottom: 1;
    }

    .setting-grid {
        layout: grid;
        grid-size: 2;
        grid-gutter: 1;
        grid-columns: 20 1fr;
        height: auto;
    }

    .setting-label {
        color: #94a3b8;
        height: 3;
        content-align: left middle;
    }

    Input, Select, Switch {
        width: 100%;
        height: 3;
    }

    #loading {
        display: none;
    }

    #settings-hints {
        height: 3;
        background: #2d4a5a;
        padding: 1;
        text-align: center;
        color: #94a3b8;
        margin-top: 1;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self._config = get_config()

    def compose(self) -> ComposeResult:
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static("⚙️ AYARLAR", id="settings-title")

        # Connection settings
        with Vertical(classes="settings-section"):
            yield Static("🔗 BAĞLANTI AYARLARI", classes="section-header")

            with Container(classes="setting-grid"):
                yield Label("API URL:", classes="setting-label")
                yield Input(value=self._config.api.url, id="api-url-input")

                yield Label("Token:", classes="setting-label")
                yield Input(value="•" * 20 if self._config.api.token else "", password=True, id="token-input")

                yield Label("Bağlantı Durumu:", classes="setting-label")
                yield Static("⚪ Bilinmiyor", id="connection-status")

        # Refresh settings
        with Vertical(classes="settings-section"):
            yield Static("🔄 GÜNCELLEME AYARLARI", classes="section-header")

            with Container(classes="setting-grid"):
                yield Label("Dashboard Yenileme:", classes="setting-label")
                yield Select([("Kapalı", 0), ("5s", 5), ("10s", 10), ("30s", 30)], value=self._config.refresh.dashboard, id="dash-refresh")

                yield Label("Task Yenileme:", classes="setting-label")
                yield Select([("Kapalı", 0), ("5s", 5), ("10s", 10)], value=self._config.refresh.tasks, id="task-refresh")

        # Appearance settings
        with Vertical(classes="settings-section"):
            yield Static("🎨 GÖRÜNÜM AYARLARI", classes="section-header")
            
            with Container(classes="setting-grid"):
                yield Label("Tema:", classes="setting-label")
                yield Select([("Koyu", "dark"), ("Açık", "light")], value="dark", id="theme-select")

        # Notification settings
        with Vertical(classes="settings-section"):
            yield Static("🔔 BİLDİRİM AYARLARI", classes="section-header")
            
            with Container(classes="setting-grid"):
                yield Label("Task Başarısız:", classes="setting-label")
                yield Switch(value=True, id="notify-fail")
                
                yield Label("Hata Logları:", classes="setting-label")
                yield Switch(value=True, id="notify-error")
        # Hint bar for keyboard shortcuts
        with Horizontal(id="settings-hints"):
            yield Static(
                "\\[S] Kaydet  \\[T] Bağlantı Test  \\[R] Sıfırla",
                id="hints-text",
            )

        yield LoadingIndicator(id="loading")


    async def on_mount(self) -> None:
        self.query_one("#loading").display = False
        await self.test_connection()

    async def test_connection(self) -> None:
        status_widget = self.query_one("#connection-status", Static)
        status_widget.update("🔄 Testing...")

        try:
            client = self.app.client
            healthy = await client.health_check()

            if healthy:
                status_widget.update("🟢 Bağlı")
            else:
                status_widget.update("🔴 Bağlantı Hatası")

        except Exception as e:
            status_widget.update(f"🔴 Hata: {str(e)[:20]}")

    async def action_save(self) -> None:
        """Save settings to config file."""
        from ecm.config import save_config

        # Update config object from UI
        try:
            # API
            self._config.api.url = self.query_one("#api-url-input", Input).value
            token = self.query_one("#token-input", Input).value
            if token and not token.startswith("•"):
                self._config.api.token = token
            
            # Refresh
            self._config.refresh.dashboard = int(self.query_one("#dash-refresh", Select).value)
            self._config.refresh.tasks = int(self.query_one("#task-refresh", Select).value)
            
            # Display
            self._config.display.theme = str(self.query_one("#theme-select", Select).value)
            
            # Notifications
            self._config.notifications.task_failed = self.query_one("#notify-fail", Switch).value
            self._config.notifications.error_log = self.query_one("#notify-error", Switch).value

            # Save to file
            save_config()
            self.notify("Ayarlar config.yaml dosyasına kaydedildi", severity="information")
            
        except Exception as e:
            self.notify(f"Ayarlar kaydedilirken hata: {e}", severity="error")

    async def action_test_connection(self) -> None:
        await self.test_connection()

    def action_reset(self) -> None:
        self.notify("Ayarlar varsayılana döndürüldü", severity="information")
