"""Common navigation bar widget for all screens."""

from __future__ import annotations

from textual.widgets import Static


NAV_TEXT = (
    "\\[1]Panel \\[2]Belge \\[3]İstat \\[4]Görev \\[5]Log \\[6]Ara \\[7]Tag \\[8]Ayar \\[0]Çık\n"
    "\\[R]Yenile \\[H]Yardım \\[Esc]Geri"
)


class NavBar(Static):
    """Navigation bar widget showing keyboard shortcuts."""

    DEFAULT_CSS = """
    NavBar {
        text-align: center;
        color: #94a3b8;
        background: #2d4a5a;
        padding: 0 1;
        height: 2;
        dock: top;
    }
    """

    def __init__(self) -> None:
        super().__init__(NAV_TEXT)
