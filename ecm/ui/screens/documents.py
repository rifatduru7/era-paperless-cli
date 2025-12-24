"""Documents screen for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import ClassVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Input, Label, LoadingIndicator, Select, Static

from ecm.api import PaperlessClient
from ecm.utils import format_date, format_size, truncate_text


class DocumentsScreen(Screen):
    """Documents list screen with filtering and pagination."""

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("r", "refresh", "Yenile"),
        Binding("enter", "view_detail", "Görüntüle"),
        Binding("d", "download", "İndir"),
        Binding("p", "preview", "Önizle"),
        Binding("f", "toggle_filter", "Filtre"),
        Binding("left", "prev_page", "Önceki"),
        Binding("right", "next_page", "Sonraki"),
    ]

    DEFAULT_CSS = """
    DocumentsScreen {
        layout: vertical;
        background: #1e3a47;
        padding: 0 1;
    }

    #docs-title {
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

    #search-input {
        width: 1fr;
        height: 1;
        background: #1e3a47;
        border: none;
    }

    #sort-select {
        width: 20;
    }

    #docs-table {
        height: 1fr;
        background: #2d4a5a;
        margin-bottom: 1;
    }

    #pagination {
        height: 3;
        background: #2d4a5a;
        padding: 1;
        text-align: center;
        color: #94a3b8;
    }

    #loading {
        display: none;
    }
    """

    def __init__(self) -> None:
        """Initialize documents screen."""
        super().__init__()
        self._page = 1
        self._page_size = 50
        self._total_count = 0
        self._search_query = ""
        self._sort_by = "-added"

    @property
    def client(self) -> PaperlessClient:
        """Get API client from app."""
        return self.app.client

    @property
    def total_pages(self) -> int:
        """Calculate total pages."""
        if self._total_count == 0:
            return 1
        return (self._total_count + self._page_size - 1) // self._page_size

    def compose(self) -> ComposeResult:
        """Compose the documents layout."""
        from ecm.ui.widgets import NavBar
        yield NavBar()
        yield Static(
            f"📄 DOKÜMANLAR (Toplam: -) Sayfa: {self._page}/-",
            id="docs-title",
        )

        with Container(id="filter-bar"):
            with Container(classes="filter-container"):
                yield Label("🔍 Ara:", classes="filter-label")
                yield Input(placeholder="Doküman ara...", id="search-input")

            with Container(classes="filter-container"):
                yield Label("Sırala:", classes="filter-label")
                yield Select(
                    [
                        ("Tarih (Yeni)", "-added"),
                        ("Tarih (Eski)", "added"),
                        ("Başlık (A-Z)", "title"),
                        ("Başlık (Z-A)", "-title"),
                    ],
                    value="-added",
                    id="sort-select",
                )

        yield DataTable(id="docs-table")

        with Horizontal(id="pagination"):
            yield Static(
                "[←] Önceki  [→] Sonraki  [Enter] Detay  [D] İndir  [P] Önizleme",
                id="pagination-info",
            )

        yield LoadingIndicator(id="loading")

    async def on_mount(self) -> None:
        """Handle screen mount."""
        # Setup table
        table = self.query_one("#docs-table", DataTable)
        table.add_columns("ID", "Başlık", "Tip", "Correspondent", "Tarih", "Boyut")
        table.cursor_type = "row"

        # Hide loading initially
        self.query_one("#loading").display = False

        # Load data
        await self.refresh_data()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle search input submission."""
        if event.input.id == "search-input":
            self._search_query = event.value
            self._page = 1
            await self.refresh_data()

    async def on_select_changed(self, event: Select.Changed) -> None:
        """Handle sort selection change."""
        if event.select.id == "sort-select":
            self._sort_by = str(event.value)
            await self.refresh_data()

    async def refresh_data(self) -> None:
        """Refresh documents data."""
        loading = self.query_one("#loading", LoadingIndicator)
        loading.display = True

        try:
            # Get documents
            data = await self.client.get_documents(
                page=self._page,
                page_size=self._page_size,
                ordering=self._sort_by,
                query=self._search_query if self._search_query else None,
            )

            self._total_count = data.get("count", 0)

            # Update title
            title = self.query_one("#docs-title", Static)
            title.update(
                f"📄 DOKÜMANLAR (Toplam: {self._total_count:,}) "
                f"Sayfa: {self._page}/{self.total_pages}"
            )

            # Update table
            table = self.query_one("#docs-table", DataTable)
            table.clear()

            for doc in data.get("results", []):
                doc_id = str(doc.get("id", ""))
                title_text = truncate_text(doc.get("title", ""), 40)
                doc_type = doc.get("document_type__name", "-") or "-"
                correspondent = truncate_text(
                    doc.get("correspondent__name", "") or "-", 20
                )
                added = format_date(doc.get("added"))
                # Size might not be available in list response
                size = format_size(doc.get("file_size")) if doc.get("file_size") else "-"

                table.add_row(doc_id, title_text, doc_type, correspondent, added, size)

        except Exception as e:
            self.notify(f"Belgeler yüklenirken hata: {e}", severity="error")

        finally:
            loading.display = False

    async def action_refresh(self) -> None:
        """Refresh action handler."""
        await self.refresh_data()

    async def action_prev_page(self) -> None:
        """Go to previous page."""
        if self._page > 1:
            self._page -= 1
            await self.refresh_data()

    async def action_next_page(self) -> None:
        """Go to next page."""
        if self._page < self.total_pages:
            self._page += 1
            await self.refresh_data()

    async def action_view_detail(self) -> None:
        """View document details."""
        table = self.query_one("#docs-table", DataTable)
        if table.cursor_row is not None:
            row = table.get_row_at(table.cursor_row)
            if row:
                doc_id = row[0]
                self.notify(f"Belge görüntüleniyor: #{doc_id}", severity="information")
                # TODO: Open detail modal or screen

    async def action_download(self) -> None:
        """Download selected document."""
        table = self.query_one("#docs-table", DataTable)
        if table.cursor_row is not None:
            row = table.get_row_at(table.cursor_row)
            if row:
                doc_id = int(row[0])
                self.notify(f"Belge indiriliyor #{doc_id}...", severity="information")
                
                try:
                    # Create downloads directory
                    import os
                    os.makedirs("downloads", exist_ok=True)
                    
                    # Download
                    content = await self.client.download_document(doc_id)
                    
                    # Save file (using title from row for filename if possible, else ID)
                    # Row: ID, Title, Type, Correspondent, Date, Size
                    title = str(row[1]).replace(" ", "_").replace("/", "-")
                    filename = f"downloads/{doc_id}_{title[:30]}.pdf"
                    
                    with open(filename, "wb") as f:
                        f.write(content)
                        
                    self.notify(f"Şuraya kaydedildi: {filename}", severity="information")
                    
                except Exception as e:
                    self.notify(f"İndirme hatası: {e}", severity="error")

    async def action_preview(self) -> None:
        """Preview selected document."""
        table = self.query_one("#docs-table", DataTable)
        if table.cursor_row is not None:
            row = table.get_row_at(table.cursor_row)
            if row:
                doc_id = int(row[0])
                self.notify(f"Önizleme açılıyor #{doc_id}...", severity="information")
                
                try:
                    import webbrowser
                    url = await self.client.get_document_preview_url(doc_id)
                    webbrowser.open(url)
                except Exception as e:
                    self.notify(f"Önizleme hatası: {e}", severity="error")

    def action_toggle_filter(self) -> None:
        """Toggle filter bar visibility."""
        filter_bar = self.query_one("#filter-bar")
        filter_bar.display = not filter_bar.display
