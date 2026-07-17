"""Helper functions for common QMessageBox dialogs."""

from PySide6.QtWidgets import QMessageBox, QWidget


def show_error(parent: QWidget | None, title: str, message: str) -> None:
    """Show a critical error dialog."""
    QMessageBox.critical(parent, title, message)


def show_warning(parent: QWidget | None, title: str, message: str) -> None:
    """Show a warning dialog."""
    QMessageBox.warning(parent, title, message)


def show_info(parent: QWidget | None, title: str, message: str) -> None:
    """Show an informational dialog."""
    QMessageBox.information(parent, title, message)


def ask_confirm(parent: QWidget | None, title: str, message: str) -> bool:
    """Show a Yes/No confirmation dialog. Returns True if Yes was clicked."""
    result = QMessageBox.question(
        parent,
        title,
        message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    return result == QMessageBox.StandardButton.Yes


def show_missing_tools(
    parent: QWidget | None, missing: list[tuple[str, str]]
) -> None:
    """Show a dialog listing missing tools and their install commands.

    Args:
        parent: Parent widget.
        missing: List of (tool_name, apt_install_command) tuples.
    """
    lines = ["The following required tools are not installed:\n"]
    for tool_name, apt_cmd in missing:
        lines.append(f"  - {tool_name}")
        lines.append(f"    Install: {apt_cmd}\n")
    lines.append("Please install them and try again.")
    QMessageBox.warning(parent, "Missing Dependencies", "\n".join(lines))
