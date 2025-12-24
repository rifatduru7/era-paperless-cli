"""Statistics screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, LoadingIndicator, Rule, Static

from ecm.api import PaperlessClient


class StatisticsScreen(Screen):
    """Statistics and charts screen."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("r", "refresh", "Yenile"),
        Binding("e", "export", "Dışa Aktar"),
    ]

    DEFAULT_CSS = """
    StatisticsScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
    }

    #stats-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    #type-section {
        height: 15;
        background: #2d4a5a;
        padding: 1;
        margin-bottom: 1;
    }

    #dist-grid {
        layout: grid;
        grid-size: 2;
        grid-gutter: 1;
        height: 1fr;
        margin-bottom: 1;
        background: #1e3a47;
    }

    .dist-container {
        background: #2d4a5a;
        padding: 1;
        height: 100%;
    }

    .section-header {
        text-style: bold;
        color: #28aae2;
        margin-bottom: 1;
    }

    #loading {
        display: none;
    }
    """

    def __init__(self) -> None:
        super().__init__()

    @property
    def client(self) -> PaperlessClient:
        return self.app.client

    def compose(self) -> ComposeResult:
        """Compose the statistics layout."""
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static("📈 İSTATİSTİKLER & ANALİZ", id="stats-title")

        # Document Types Chart
        with Vertical(id="type-section"):
            yield Static("📊 TİP BAZLI DAĞILIM", classes="section-header")
            yield Static("", id="types-chart")

        # Distribution Grid
        with Container(id="dist-grid"):
            with Vertical(classes="dist-container"):
                yield Static("🏷️ ETİKET DAĞILIMI (Top 10)", classes="section-header")
                yield Static("", id="tags-chart")
            
            with Vertical(classes="dist-container"):
                yield Static("🏢 GÖNDEREN DAĞILIMI (Top 10)", classes="section-header")
                yield Static("", id="corr-chart")

        yield LoadingIndicator(id="loading")

    def _make_bar_chart(self, items: list, name_key: str, count_key: str, max_items: int = 10, bar_width: int = 40) -> str:
        """Create ASCII bar chart."""
        if not items:
            return "[dim]Veri yok[/]"

        lines = []
        max_count = max(item.get(count_key, 0) for item in items[:max_items]) or 1

        for item in items[:max_items]:
            name = str(item.get(name_key, "-") or "-")[:20]
            count = item.get(count_key, 0)
            bar_len = int(count / max_count * bar_width)
            bar = "█" * bar_len
            
            # Simple color cycle
            color = "cyan"
            lines.append(f"{name:20} [{color}]{bar}[/] {count}")

        return "\n".join(lines)

    async def on_mount(self) -> None:
        self.query_one("#loading").display = False
        await self.refresh_data()

    async def refresh_data(self) -> None:
        """Refresh statistics data."""
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True

        try:
            stats = await self.client.get_statistics()

            # Update charts
            # Check availability of keys, fallback to empty lists
            doc_types = stats.get("document_types", [])
            types_chart = self._make_bar_chart(doc_types, "name", "document_count", max_items=10, bar_width=60)
            self.query_one("#types-chart", Static).update(types_chart)

            top_tags = stats.get("top_tags", [])
            tags_chart = self._make_bar_chart(top_tags, "name", "document_count")
            self.query_one("#tags-chart", Static).update(tags_chart)

            top_correspondents = stats.get("top_correspondents", [])
            corr_chart = self._make_bar_chart(top_correspondents, "name", "document_count")
            self.query_one("#corr-chart", Static).update(corr_chart)

        except Exception as e:
            self.notify(f"Error loading stats: {e}", severity="error")

        finally:
            loading.display = False

    async def action_refresh(self) -> None:
        await self.refresh_data()

    def action_export(self) -> None:
        self.notify("Dışa aktarma özelliği yakında...", severity="information")
