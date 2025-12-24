"""Tags screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, LoadingIndicator, Static

from ecm.api import PaperlessClient


class TagsScreen(Screen):
    """Tag management screen."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("r", "refresh", "Yenile"),
        Binding("s", "sort", "Sırala"),
    ]

    DEFAULT_CSS = """
    TagsScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
    }

    #tags-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    #stats-section {
        layout: grid;
        grid-size: 3;
        grid-gutter: 1;
        height: 5;
        margin-bottom: 1;
        background: #1e3a47;
    }

    .tag-stat {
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

    #tags-list {
        height: 1fr;
        background: #1e3a47;
    }

    .section-header {
        text-style: bold;
        color: #28aae2;
        margin-bottom: 1;
    }

    #tags-table {
        background: #2d4a5a;
        height: 1fr;
    }

    #loading {
        display: none;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self._sort_by = "document_count"

    @property
    def client(self) -> PaperlessClient:
        return self.app.client

    def compose(self) -> ComposeResult:
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static("🏷️ TAG YÖNETİMİ", id="tags-title")

        with Container(id="stats-section"):
            with Vertical(classes="tag-stat"):
                yield Static("Toplam Tag", classes="stat-label")
                yield Static("-", id="total-tags", classes="stat-value")

            with Vertical(classes="tag-stat"):
                yield Static("En Çok Kullanılan", classes="stat-label")
                yield Static("-", id="most-used", classes="stat-value")

            with Vertical(classes="tag-stat"):
                yield Static("Ortalama Kullanım", classes="stat-label")
                yield Static("-", id="avg-usage", classes="stat-value")

        with Vertical(id="tags-list"):
            yield Static("🏷️ TAG LİSTESİ", classes="section-header")
            yield DataTable(id="tags-table")

        yield LoadingIndicator(id="loading")

    async def on_mount(self) -> None:
        table = self.query_one("#tags-table", DataTable)
        table.add_columns("ID", "🏷️", "Tag", "Renk", "Doküman", "Kullanım", "Trend")
        table.cursor_type = "row"

        self.query_one("#loading").display = False
        await self.refresh_data()

    async def refresh_data(self) -> None:
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True

        try:
            tags = await self.client.get_tags()

            total_tags = len(tags)
            total_docs = sum(t.get("document_count", 0) for t in tags)
            avg_usage = total_docs / total_tags if total_tags > 0 else 0
            most_used = tags[0].get("name", "-") if tags else "-"

            self.query_one("#total-tags", Static).update(f"[bold cyan]{total_tags}[/]")
            self.query_one("#most-used", Static).update(f"[bold cyan]{most_used}[/]")
            self.query_one("#avg-usage", Static).update(f"[bold cyan]{avg_usage:.1f}[/]")

            table = self.query_one("#tags-table", DataTable)
            table.clear()

            max_count = max((t.get("document_count", 0) for t in tags), default=1)

            for tag in tags:
                tag_id = str(tag.get("id", ""))
                color = tag.get("color", "#a6cee3")
                
                # Use Rich style for true color display
                # Format: [color]●[/]
                if not color.startswith("#"):
                    color = f"#{color}"
                color_emoji = f"[{color}]●[/]"

                name = tag.get("name", "-")[:15]
                count = tag.get("document_count", 0)
                bar_len = int(count / max_count * 8) if max_count > 0 else 0
                bar = "█" * bar_len
                trend = "→"  # Would need historical data for real trends

                table.add_row(tag_id, color_emoji, name, color[:7], str(count), bar, trend)

        except Exception as e:
            self.notify(f"Etiketler yüklenirken hata: {e}", severity="error")
        finally:
            loading.display = False

    async def action_refresh(self) -> None:
        await self.refresh_data()

    def action_sort(self) -> None:
        self._sort_by = "name" if self._sort_by == "document_count" else "document_count"
        self.notify(f"Sıralama: {self._sort_by}", severity="information")
