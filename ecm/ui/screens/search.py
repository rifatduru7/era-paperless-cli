"""Search screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Input, Label, LoadingIndicator, Select, Static

from ecm.api import PaperlessClient
from ecm.utils import format_date, truncate_text


class SearchScreen(Screen):
    """Advanced search screen."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("enter", "search", "Ara"),
        Binding("r", "reset", "Sıfırla"),
    ]

    DEFAULT_CSS = """
    SearchScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
    }

    #search-title {
        text-align: center;
        text-style: bold;
        color: #28aae2;
        height: 1;
        background: #1e3a47;
        margin-bottom: 1;
    }

    #search-form {
        height: auto;
        padding: 1;
        background: #2d4a5a;
        margin-bottom: 1;
        layout: vertical;
    }

    .form-row {
        height: 3;
        margin-bottom: 1;
    }

    .form-grid-4 {
        layout: grid;
        grid-size: 4;
        grid-gutter: 1;
        height: 5;
        margin-bottom: 1;
    }

    .form-group {
        height: 100%;
    }

    .form-label {
        color: #94a3b8;
        height: 1;
    }

    #query-input {
        width: 1fr;
    }

    #results-section {
        height: 1fr;
        padding: 0 1;
        background: #1e3a47;
    }

    .section-header {
        text-style: bold;
        color: #28aae2;
        margin-bottom: 1;
    }

    #results-table {
        background: #2d4a5a;
        height: 1fr;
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
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static("🔍 GELİŞMİŞ ARAMA", id="search-title")

        # Search Form
        with Vertical(id="search-form"):
            # Query Row
            with Vertical(classes="form-row"):
                yield Label("🔍 Arama Sorgusu:", classes="form-label")
                yield Input(placeholder="Arama...", id="query-input")

            # Filters Grid
            with Container(classes="form-grid-4"):
                with Vertical(classes="form-group"):
                    yield Label("📋 Tip:", classes="form-label")
                    yield Select([("Tümü", "")], value="", id="type-select")

                with Vertical(classes="form-group"):
                    yield Label("🏢 Correspondent:", classes="form-label")
                    yield Select([("Tümü", "")], value="", id="corr-select")
                
                with Vertical(classes="form-group"):
                    yield Label("🏷️ Tag:", classes="form-label")
                    yield Select([("Tümü", "")], value="", id="tag-select")

                with Vertical(classes="form-group"):
                    yield Label("📅 Yıl:", classes="form-label")
                    yield Input(placeholder="YYYY", id="year-input")

        with Vertical(id="results-section"):
            yield Static("📊 SONUÇLAR", classes="section-header")
            yield DataTable(id="results-table")

        yield LoadingIndicator(id="loading")

    async def on_mount(self) -> None:
        table = self.query_one("#results-table", DataTable)
        table.add_columns("ID", "Başlık", "Tip", "Tarih", "Skor")
        table.cursor_type = "row"

        self.query_one("#loading").display = False

        # Load document types for filter
        try:
            doc_types = await self.client.get_document_types()
            type_select = self.query_one("#type-select", Select)
            options = [("Tümü", "")]
            options.extend((dt.get("name", "-"), str(dt.get("id", ""))) for dt in doc_types)
            type_select.set_options(options)
        except Exception:
            pass

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "query-input":
            await self.do_search()

    async def do_search(self) -> None:
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True

        try:
            query = self.query_one("#query-input", Input).value
            doc_type = self.query_one("#type-select", Select).value

            if not query:
                self.notify("Lütfen bir arama terimi girin", severity="warning")
                return

            params = {"query": query}
            if doc_type:
                params["document_type"] = int(doc_type)

            data = await self.client.get_documents(**params)

            table = self.query_one("#results-table", DataTable)
            table.clear()

            title_widget = self.query_one("#results-section Static", Static)
            title_widget.update(f"📊 SONUÇLAR ({data.get('count', 0)} doküman)")

            for doc in data.get("results", []):
                doc_id = str(doc.get("id", ""))
                title = truncate_text(doc.get("title", ""), 40)
                doc_type_name = doc.get("document_type__name", "-") or "-"
                added = format_date(doc.get("added"))
                score = "-"  # API might return relevance score
                table.add_row(doc_id, title, doc_type_name, added, score)

        except Exception as e:
            self.notify(f"Arama hatası: {e}", severity="error")
        finally:
            loading.display = False

    async def action_search(self) -> None:
        await self.do_search()

    def action_reset(self) -> None:
        self.query_one("#query-input", Input).value = ""
        table = self.query_one("#results-table", DataTable)
        table.clear()
