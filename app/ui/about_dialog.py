"""About dialog for RemoteDesk Manager."""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)
import PySide6

import app
from app.ui.styles import COLORS, DIALOG_STYLE


class AboutDialog(QDialog):
    """Modal dialog showing application and environment information."""

    def __init__(
        self,
        parent: "QWidget | None" = None,
        freerdp_version: int | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("About RemoteDesk Manager")
        self.setModal(True)
        self.setFixedWidth(420)
        self.setStyleSheet(DIALOG_STYLE)
        self._build_ui(freerdp_version)

    def _build_ui(self, freerdp_version: int | None) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(32, 32, 32, 28)

        # Icon
        icon_label = QLabel("\u25c8")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(
            f"font-size: 48px; color: {COLORS['accent']}; border: none;"
        )
        layout.addWidget(icon_label)

        title = QLabel("RemoteDesk Manager")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"font-size: 22px; font-weight: bold; color: {COLORS['text_primary']}; "
            "border: none;"
        )
        layout.addWidget(title)

        version_label = QLabel(f"v{app.__version__}")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet(
            f"font-size: 14px; color: {COLORS['accent_dim']}; "
            "border: none; font-weight: 500;"
        )
        layout.addWidget(version_label)

        layout.addSpacing(8)

        # Separator
        sep = QWidget()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {COLORS['border_subtle']};")
        layout.addWidget(sep)

        layout.addSpacing(4)

        # Environment info
        info_lines = [
            f"\u25b8  Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            f"\u25b8  PySide6 {PySide6.__version__}",
        ]
        if freerdp_version is not None:
            info_lines.append(f"\u25b8  FreeRDP {freerdp_version}.x")
        else:
            info_lines.append(f"\u25b8  FreeRDP: not detected")

        info_text = "\n".join(info_lines)
        info_label = QLabel(info_text)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet(
            f"font-size: 13px; color: {COLORS['text_secondary']}; "
            "border: none; line-height: 1.6;"
        )
        layout.addWidget(info_label)

        layout.addSpacing(8)

        # Description
        desc = QLabel("Manage and launch remote desktop\nconnections from Ubuntu Linux.")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet(
            f"font-size: 12px; color: {COLORS['text_muted']}; "
            "border: none; font-style: italic;"
        )
        layout.addWidget(desc)

        layout.addSpacing(8)

        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(self.accept)
        layout.addWidget(button_box)
