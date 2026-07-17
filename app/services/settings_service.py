"""Persistent application settings backed by QSettings."""

from __future__ import annotations

from PySide6.QtCore import QByteArray, QSettings


class SettingsService:
    """Read and write application preferences via :class:`QSettings`.

    Settings are stored using the native mechanism for the platform (ini file
    on Linux, registry on Windows).
    """

    def __init__(self) -> None:
        self._qs = QSettings("remotedesk-manager", "RemoteDesk Manager")

    # ------------------------------------------------------------------
    # Window geometry / state
    # ------------------------------------------------------------------

    def get_window_geometry(self) -> QByteArray:
        """Return saved window geometry, or an empty QByteArray."""
        value = self._qs.value("window/geometry")
        if isinstance(value, QByteArray):
            return value
        return QByteArray()

    def set_window_geometry(self, geometry: QByteArray) -> None:
        """Persist window geometry."""
        self._qs.setValue("window/geometry", geometry)

    def get_window_state(self) -> QByteArray:
        """Return saved window state, or an empty QByteArray."""
        value = self._qs.value("window/state")
        if isinstance(value, QByteArray):
            return value
        return QByteArray()

    def set_window_state(self, state: QByteArray) -> None:
        """Persist window state."""
        self._qs.setValue("window/state", state)

    # ------------------------------------------------------------------
    # Connection defaults
    # ------------------------------------------------------------------

    def get_preferred_terminal(self) -> str:
        """Return the preferred terminal emulator name."""
        value = self._qs.value("connection/preferred_terminal", "gnome-terminal")
        return str(value)

    def set_preferred_terminal(self, terminal: str) -> None:
        """Set the preferred terminal emulator name."""
        self._qs.setValue("connection/preferred_terminal", terminal)

    def get_default_fullscreen(self) -> bool:
        """Return whether new connections should default to fullscreen."""
        value = self._qs.value("connection/default_fullscreen", True)
        # QSettings may deserialise booleans as strings
        if isinstance(value, str):
            return value.lower() in ("true", "1", "yes")
        return bool(value)

    def set_default_fullscreen(self, enabled: bool) -> None:
        """Set the default fullscreen preference."""
        self._qs.setValue("connection/default_fullscreen", enabled)

    def get_default_dynamic_resolution(self) -> bool:
        """Return whether new connections should use dynamic resolution."""
        value = self._qs.value("connection/default_dynamic_resolution", True)
        if isinstance(value, str):
            return value.lower() in ("true", "1", "yes")
        return bool(value)

    def set_default_dynamic_resolution(self, enabled: bool) -> None:
        """Set the default dynamic resolution preference."""
        self._qs.setValue("connection/default_dynamic_resolution", enabled)
