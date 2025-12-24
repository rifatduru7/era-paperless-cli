"""CLI commands for Era Cloud DMS Monitor."""

from __future__ import annotations

from typing import Annotated, Optional

import typer
from rich.console import Console

from ecm import __version__

app = typer.Typer(
    name="ecm",
    help="Era Cloud DMS Monitor - Paperless-ngx izleme için etkileşimli komut satırı aracı",
    add_completion=False,
)
console = Console()


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        console.print(f"[bold cyan]Era Cloud DMS Monitor[/] v{__version__}")
        raise typer.Exit()


@app.command()
def main(
    screen: Annotated[
        Optional[str],
        typer.Option(
            "--screen",
            "-s",
            help="Belirli bir ekranla başlat (dashboard, documents, tasks, logs, statistics, search, tags, settings)",
        ),
    ] = None,
    config: Annotated[
        Optional[str],
        typer.Option(
            "--config",
            "-c",
            help="Konfigürasyon dosyası yolu",
        ),
    ] = None,
    debug: Annotated[
        bool,
        typer.Option(
            "--debug",
            "-d",
            help="Hata ayıklama modunu aç",
        ),
    ] = False,
    version: Annotated[
        Optional[bool],
        typer.Option(
            "--version",
            "-v",
            callback=version_callback,
            is_eager=True,
            help="Versiyonu göster ve çık",
        ),
    ] = None,
) -> None:
    """Start Era Cloud DMS Monitor TUI application.

    Examples:
        ecm                     # Start with dashboard
        ecm --screen tasks      # Start with tasks screen
        ecm --debug             # Enable debug mode
        ecm --config ./my.yaml  # Use custom config file
    """
    from ecm.config import load_config, set_config

    # Load configuration
    config_path = config if config else None
    cfg = load_config(config_path)
    set_config(cfg)

    # Set debug logging if requested
    if debug:
        import logging

        logging.basicConfig(level=logging.DEBUG)
        console.print("[yellow]Debug mode enabled[/]")

    # Validate API configuration
    if not cfg.api.token:
        console.print(
            "[bold red]Hata:[/] API token konfigüre edilmemiş.\n"
            "Lütfen .env dosyasında veya config.yaml içinde PAPERLESS_API_TOKEN ayarını yapın."
        )
        raise typer.Exit(1)

    # Import and run TUI app
    from ecm.ui.app import EraCloudMonitorApp

    initial = screen if screen else "dashboard"
    tui_app = EraCloudMonitorApp(initial_screen=initial)
    tui_app.run()


if __name__ == "__main__":
    app()
