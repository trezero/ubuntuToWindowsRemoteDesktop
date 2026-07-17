"""Convenience accessors for application filesystem paths."""

from pathlib import Path

from app import config


def get_data_dir() -> Path:
    """Return the XDG data directory for the application."""
    return config.DATA_DIR


def get_config_dir() -> Path:
    """Return the XDG config directory for the application."""
    return config.CONFIG_DIR


def get_db_path() -> Path:
    """Return the path to the SQLite database file."""
    return config.DB_PATH


def get_log_path() -> Path:
    """Return the path to the application log file."""
    return config.LOG_PATH


def ensure_dirs() -> None:
    """Create data and config directories if they do not exist."""
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
