"""System tile widget displaying a single SystemEntry as a card."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.models.system_entry import SystemEntry
from app.ui.styles import BUTTON_STYLE, COLORS, TYPE_BADGE_COLORS


class SystemTile(QFrame):
    """Card widget representing a single remote system entry.

    Signals:
        connect_clicked(int): Emitted with the entry id when Connect is clicked.
        edit_clicked(int): Emitted with the entry id when Edit is clicked.
        delete_clicked(int): Emitted with the entry id when Delete is clicked.
    """

    connect_clicked = Signal(int)
    edit_clicked = Signal(int)
    delete_clicked = Signal(int)

    def __init__(self, entry: SystemEntry, parent: "QWidget | None" = None) -> None:
        super().__init__(parent)
        self._entry_id: int = entry.id
        self._entry = entry
        self.setFixedWidth(300)
        self.setProperty("systemType", entry.system_type)
        self._build_ui(entry)

    def _build_ui(self, entry: SystemEntry) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 14)
        layout.setSpacing(8)

        # --- Header row: type badge + friendly name ---
        header = QHBoxLayout()
        header.setSpacing(10)

        badge_info = TYPE_BADGE_COLORS.get(
            entry.system_type, {"bg": "#6a6a8e", "fg": "#e4e4f0", "label": "???", "glow": "#6a6a8e"}
        )
        badge = QLabel(badge_info["label"])
        badge.setFixedHeight(26)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(
            f"background-color: {badge_info['bg']}; "
            f"color: {badge_info['fg']}; "
            "font-weight: bold; font-size: 10px; "
            "border-radius: 4px; padding: 3px 10px; "
            "letter-spacing: 0.5px;"
        )
        header.addWidget(badge)

        name_label = QLabel(entry.friendly_name)
        name_label.setStyleSheet(
            f"font-size: 15px; font-weight: bold; color: {COLORS['text_primary']}; "
            "border: none; background: transparent;"
        )
        name_label.setWordWrap(True)
        header.addWidget(name_label, 1)
        layout.addLayout(header)

        # --- Separator line ---
        separator = QFrame()
        separator.setFixedHeight(1)
        separator.setStyleSheet(f"background-color: {COLORS['border_subtle']}; border: none;")
        layout.addWidget(separator)

        # --- Details ---
        details_widget = QWidget()
        details_widget.setStyleSheet("background: transparent; border: none;")
        details_layout = QVBoxLayout(details_widget)
        details_layout.setContentsMargins(0, 2, 0, 2)
        details_layout.setSpacing(4)

        host_label = QLabel(f"\u25b8  {entry.hostname}")
        host_label.setStyleSheet(
            f"font-size: 12px; color: {COLORS['text_secondary']}; border: none; background: transparent;"
        )
        host_label.setToolTip("Hostname / IP address")
        details_layout.addWidget(host_label)

        user_label = QLabel(f"\u25b8  {entry.username}")
        user_label.setStyleSheet(
            f"font-size: 12px; color: {COLORS['text_secondary']}; border: none; background: transparent;"
        )
        user_label.setToolTip("Username")
        details_layout.addWidget(user_label)

        port_text = str(entry.port) if entry.port else "default"
        port_label = QLabel(f"\u25b8  Port {port_text}")
        port_label.setStyleSheet(
            f"font-size: 12px; color: {COLORS['text_muted']}; border: none; background: transparent;"
        )
        details_layout.addWidget(port_label)

        if entry.notes:
            notes_text = entry.notes if len(entry.notes) <= 60 else entry.notes[:57] + "..."
            notes_label = QLabel(notes_text)
            notes_label.setStyleSheet(
                f"font-size: 11px; color: {COLORS['text_muted']}; "
                "font-style: italic; border: none; background: transparent; "
                "padding-top: 2px;"
            )
            notes_label.setWordWrap(True)
            details_layout.addWidget(notes_label)

        # --- Tags ---
        tags = entry.get_tags_list()
        if tags:
            tags_layout = QHBoxLayout()
            tags_layout.setContentsMargins(0, 2, 0, 0)
            tags_layout.setSpacing(4)
            for tag in tags[:4]:  # show max 4 tags
                tag_label = QLabel(tag)
                tag_label.setStyleSheet(
                    f"font-size: 10px; color: {COLORS['text_muted']}; "
                    f"background-color: {COLORS['bg_raised']}; "
                    f"border: 1px solid {COLORS['border_subtle']}; "
                    "border-radius: 3px; padding: 1px 6px;"
                )
                tags_layout.addWidget(tag_label)
            tags_layout.addStretch()
            details_layout.addLayout(tags_layout)

        layout.addWidget(details_widget)
        layout.addSpacing(4)

        # --- Buttons ---
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        connect_btn = QPushButton("\u25b6  Connect")
        connect_btn.setObjectName("connectButton")
        connect_btn.setStyleSheet(BUTTON_STYLE)
        connect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        connect_btn.setToolTip(f"Connect to {entry.friendly_name}")
        connect_btn.clicked.connect(lambda: self.connect_clicked.emit(self._entry_id))
        btn_layout.addWidget(connect_btn, 1)

        edit_btn = QPushButton("\u270e Edit")
        edit_btn.setStyleSheet(BUTTON_STYLE)
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setToolTip("Edit system configuration")
        edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self._entry_id))
        btn_layout.addWidget(edit_btn)

        delete_btn = QPushButton("\u2715")
        delete_btn.setObjectName("deleteButton")
        delete_btn.setStyleSheet(BUTTON_STYLE)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setToolTip("Delete this system")
        delete_btn.setFixedWidth(36)
        delete_btn.clicked.connect(lambda: self.delete_clicked.emit(self._entry_id))
        btn_layout.addWidget(delete_btn)

        layout.addLayout(btn_layout)
