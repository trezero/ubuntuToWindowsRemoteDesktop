"""Application configuration with XDG-compliant paths and default settings."""

from pathlib import Path

# App metadata
APP_NAME: str = "RemoteDesk Manager"
APP_ID: str = "remotedesk-manager"

# XDG-compliant paths
DATA_DIR: Path = Path.home() / ".local" / "share" / APP_ID
CONFIG_DIR: Path = Path.home() / ".config" / APP_ID
DB_PATH: Path = DATA_DIR / "systems.db"
LOG_PATH: Path = DATA_DIR / "app.log"

# Keyring
KEYRING_SERVICE: str = APP_ID

# Default ports per system type
DEFAULT_PORTS: dict[str, int] = {
    "windows": 3389,
    "linux": 22,
    "linux_vnc": 5900,
    "macos": 5900,
}

# Ensure directories exist on import
DATA_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
