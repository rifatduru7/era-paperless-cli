"""Configuration management for Era Cloud DMS Monitor."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field


class APIConfig(BaseModel):
    """API connection configuration."""

    url: str = Field(default="http://localhost:8000/api/")
    token: str = Field(default="")
    timeout: int = Field(default=30)
    verify_ssl: bool = Field(default=True)
    version: int = Field(default=5)


class RefreshConfig(BaseModel):
    """Auto-refresh configuration."""

    dashboard: int = Field(default=5)
    tasks: int = Field(default=5)
    logs: int = Field(default=3)
    auto_scroll: bool = Field(default=True)


class DisplayConfig(BaseModel):
    """Display configuration."""

    theme: str = Field(default="dark")
    color_scheme: str = Field(default="default")
    items_per_page: int = Field(default=50)
    date_format: str = Field(default="%Y-%m-%d %H:%M:%S")
    show_ids: bool = Field(default=True)


class NotificationsConfig(BaseModel):
    """Notifications configuration."""

    task_failed: bool = Field(default=True)
    error_log: bool = Field(default=True)
    daily_report: bool = Field(default=False)
    sound: bool = Field(default=False)


class CacheConfig(BaseModel):
    """Cache configuration."""

    enabled: bool = Field(default=True)
    ttl: int = Field(default=300)
    max_size: int = Field(default=100)


class LoggingConfig(BaseModel):
    """Logging configuration."""

    level: str = Field(default="INFO")
    file: str = Field(default="ecm.log")
    max_size: int = Field(default=10)
    backup_count: int = Field(default=5)


class Config(BaseModel):
    """Main application configuration."""

    api: APIConfig = Field(default_factory=APIConfig)
    refresh: RefreshConfig = Field(default_factory=RefreshConfig)
    display: DisplayConfig = Field(default_factory=DisplayConfig)
    notifications: NotificationsConfig = Field(default_factory=NotificationsConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


# Global config instance
_config: Config | None = None


def load_config(config_path: Path | str | None = None) -> Config:
    """Load configuration from YAML file and environment variables.

    Args:
        config_path: Path to configuration file. If None, uses default paths.

    Returns:
        Config: Loaded configuration object.
    """
    # Load environment variables
    load_dotenv()

    # Determine config file path
    resolved_path: Path | None = None
    if config_path is not None and isinstance(config_path, (str, Path)):
        resolved_path = Path(config_path) if isinstance(config_path, str) else config_path
    else:
        # Look for config in current directory, then home directory
        search_paths = [
            Path.cwd() / "config.yaml",
            Path.home() / ".config" / "ecm" / "config.yaml",
        ]
        for path in search_paths:
            if path.exists():
                resolved_path = path
                break

    # Load YAML config if exists
    config_data: dict[str, Any] = {}
    if resolved_path and resolved_path.exists():
        with open(resolved_path, encoding="utf-8") as f:
            config_data = yaml.safe_load(f) or {}

    # Override with environment variables
    env_overrides = {
        "api": {
            "url": os.getenv("PAPERLESS_API_URL"),
            "token": os.getenv("PAPERLESS_API_TOKEN"),
        },
        "refresh": {
            "dashboard": os.getenv("ECM_REFRESH_INTERVAL"),
        },
        "display": {
            "theme": os.getenv("ECM_THEME"),
        },
        "logging": {
            "level": os.getenv("ECM_LOG_LEVEL"),
        },
    }

    # Merge environment overrides into config_data
    for section, values in env_overrides.items():
        if section not in config_data:
            config_data[section] = {}
        for key, value in values.items():
            if value is not None:
                # Convert to int if necessary
                if key in ("dashboard", "tasks", "logs", "timeout", "ttl", "max_size"):
                    value = int(value)
                config_data[section][key] = value

    return Config(**config_data)


def save_config(config_path: Path | str | None = None) -> None:
    """Save current configuration to file.

    Args:
        config_path: Path to save configuration to.
    """
    global _config
    if _config is None:
        return

    # Determine path
    if config_path:
        path = Path(config_path)
    else:
        path = Path.cwd() / "config.yaml"

    # Convert config to dict
    config_dict = _config.model_dump()

    # Save to YAML
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(config_dict, f, default_flow_style=False)


def get_config() -> Config:
    """Get the global configuration instance.

    Returns:
        Config: Global configuration object.
    """
    global _config
    if _config is None:
        _config = load_config()
    return _config


def set_config(config: Config) -> None:
    """Set the global configuration instance.

    Args:
        config: Configuration object to set as global.
    """
    global _config
    _config = config


def reset_config() -> None:
    """Reset the global configuration instance."""
    global _config
    _config = None
