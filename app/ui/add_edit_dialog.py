"""Add / Edit dialog for system entries."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.config import DEFAULT_PORTS
from app.models.system_entry import SystemEntry
from app.services.credential_service import CredentialService
from app.ui.styles import COLORS, DIALOG_STYLE
from app.utils.validators import (
    validate_friendly_name,
    validate_hostname,
    validate_port,
    validate_username,
)


class AddEditDialog(QDialog):
    """Dialog for adding or editing a system entry.

    When *entry* is ``None`` the dialog operates in "Add" mode.
    When an existing *entry* is provided it operates in "Edit" mode and
    pre-fills all fields.
    """

    _SYSTEM_TYPES: list[tuple[str, str]] = [
        ("Windows", "windows"),
        ("Linux (SSH)", "linux"),
        ("Linux (VNC)", "linux_vnc"),
        ("macOS", "macos"),
    ]

    def __init__(
        self,
        parent: QWidget | None = None,
        entry: SystemEntry | None = None,
        credential_service: CredentialService | None = None,
    ) -> None:
        super().__init__(parent)
        self._entry = entry
        self._credential_service = credential_service
        self._is_edit = entry is not None

        title = "\u270e  Edit System" if self._is_edit else "\u002b  Add System"
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setStyleSheet(DIALOG_STYLE)

        self._error_labels: dict[str, QLabel] = {}
        self._build_ui()

        if self._is_edit and entry is not None:
            self._populate(entry)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setSpacing(12)
        outer.setContentsMargins(24, 24, 24, 24)

        # Dialog header
        header = QLabel(
            "\u270e  Edit System Configuration" if self._is_edit
            else "\u002b  New System Configuration"
        )
        header.setStyleSheet(
            f"font-size: 16px; font-weight: bold; color: {COLORS['accent']}; "
            "padding-bottom: 4px; border: none;"
        )
        outer.addWidget(header)

        # Separator
        sep = QWidget()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {COLORS['border_subtle']};")
        outer.addWidget(sep)

        outer.addSpacing(4)

        form = QFormLayout()
        form.setSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        # Friendly name
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("e.g. Office Desktop")
        form.addRow("Name:", self._name_edit)
        self._add_error_label(form, "name")

        # System type
        self._type_combo = QComboBox()
        for display, _value in self._SYSTEM_TYPES:
            self._type_combo.addItem(display, _value)
        self._type_combo.currentIndexChanged.connect(self._on_type_changed)
        form.addRow("Type:", self._type_combo)

        # Hostname
        self._host_edit = QLineEdit()
        self._host_edit.setPlaceholderText("hostname or IP address")
        form.addRow("Host:", self._host_edit)
        self._add_error_label(form, "host")

        # Port
        self._port_spin = QSpinBox()
        self._port_spin.setRange(1, 65535)
        self._port_spin.setValue(DEFAULT_PORTS.get("windows", 3389))
        form.addRow("Port:", self._port_spin)

        # Username
        self._user_edit = QLineEdit()
        self._user_edit.setPlaceholderText("remote username")
        form.addRow("User:", self._user_edit)
        self._add_error_label(form, "user")

        # Password
        pw_layout = QHBoxLayout()
        pw_layout.setSpacing(8)
        self._pw_edit = QLineEdit()
        self._pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        if self._is_edit:
            self._pw_edit.setPlaceholderText("Leave blank to keep current")
        pw_layout.addWidget(self._pw_edit, 1)

        self._pw_toggle = QPushButton("\u25c9")
        self._pw_toggle.setToolTip("Toggle password visibility")
        self._pw_toggle.setFixedSize(36, 36)
        self._pw_toggle.setCheckable(True)
        self._pw_toggle.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {COLORS['bg_raised']};
                border: 1px solid {COLORS['border_subtle']};
                border-radius: 6px;
                font-size: 16px;
                color: {COLORS['text_muted']};
            }}
            QPushButton:hover {{
                background-color: {COLORS['bg_hover']};
                color: {COLORS['text_primary']};
            }}
            QPushButton:checked {{
                background-color: {COLORS['accent_deep']};
                border-color: {COLORS['accent_dim']};
                color: {COLORS['text_primary']};
            }}
            """
        )
        self._pw_toggle.toggled.connect(self._toggle_password_visibility)
        pw_layout.addWidget(self._pw_toggle)

        form.addRow("Password:", pw_layout)

        # Notes
        self._notes_edit = QTextEdit()
        self._notes_edit.setFixedHeight(80)
        self._notes_edit.setPlaceholderText("Optional notes")
        form.addRow("Notes:", self._notes_edit)

        # Tags
        self._tags_edit = QLineEdit()
        self._tags_edit.setPlaceholderText("tag1, tag2, tag3")
        form.addRow("Tags:", self._tags_edit)

        outer.addLayout(form)

        # --- Display preferences (Windows only) ---
        self._display_group = QGroupBox("\u2699  Display Preferences")
        dg_layout = QFormLayout(self._display_group)
        dg_layout.setSpacing(8)

        self._fullscreen_cb = QCheckBox("Fullscreen")
        self._fullscreen_cb.setChecked(True)
        dg_layout.addRow(self._fullscreen_cb)

        self._dynamic_res_cb = QCheckBox("Dynamic resolution")
        self._dynamic_res_cb.setChecked(True)
        dg_layout.addRow(self._dynamic_res_cb)

        res_layout = QHBoxLayout()
        res_layout.setSpacing(8)
        self._res_w_spin = QSpinBox()
        self._res_w_spin.setRange(0, 7680)
        self._res_w_spin.setSpecialValueText("auto")
        w_label = QLabel("W:")
        w_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px;")
        res_layout.addWidget(w_label)
        res_layout.addWidget(self._res_w_spin)
        self._res_h_spin = QSpinBox()
        self._res_h_spin.setRange(0, 4320)
        self._res_h_spin.setSpecialValueText("auto")
        h_label = QLabel("H:")
        h_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px;")
        res_layout.addWidget(h_label)
        res_layout.addWidget(self._res_h_spin)
        dg_layout.addRow("Resolution:", res_layout)

        self._multimon_cb = QCheckBox("Multi-monitor")
        dg_layout.addRow(self._multimon_cb)

        outer.addWidget(self._display_group)

        # Advanced flags
        adv_group = QGroupBox("\u2699  Advanced")
        adv_layout = QFormLayout(adv_group)
        self._advanced_edit = QLineEdit()
        self._advanced_edit.setPlaceholderText("Extra xfreerdp/ssh flags")
        adv_layout.addRow("Flags:", self._advanced_edit)
        outer.addWidget(adv_group)

        # Show/hide display prefs based on current type
        self._update_display_prefs_visibility()

        outer.addSpacing(4)

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_save)
        button_box.rejected.connect(self.reject)
        outer.addWidget(button_box)

    def _add_error_label(self, form: QFormLayout, key: str) -> None:
        label = QLabel("")
        label.setStyleSheet(
            f"color: {COLORS['danger']}; font-size: 11px; "
            "padding-left: 2px; border: none;"
        )
        label.setVisible(False)
        self._error_labels[key] = label
        form.addRow("", label)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_type_changed(self, _index: int) -> None:
        system_type = self._type_combo.currentData()
        self._port_spin.setValue(DEFAULT_PORTS.get(system_type, 3389))
        self._update_display_prefs_visibility()

    def _update_display_prefs_visibility(self) -> None:
        is_windows = self._type_combo.currentData() == "windows"
        self._display_group.setVisible(is_windows)

    def _toggle_password_visibility(self, checked: bool) -> None:
        if checked:
            self._pw_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self._pw_toggle.setText("\u25ce")
        else:
            self._pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self._pw_toggle.setText("\u25c9")

    def _on_save(self) -> None:
        if self._validate():
            self.accept()

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _validate(self) -> bool:
        valid = True

        # Name
        err = validate_friendly_name(self._name_edit.text())
        self._show_field_error("name", err)
        if err:
            valid = False

        # Host
        err = validate_hostname(self._host_edit.text())
        self._show_field_error("host", err)
        if err:
            valid = False

        # Port (QSpinBox enforces range, but validate text form)
        err = validate_port(str(self._port_spin.value()))
        if err:
            valid = False

        # Username
        err = validate_username(self._user_edit.text())
        self._show_field_error("user", err)
        if err:
            valid = False

        # Password required only in add mode
        if not self._is_edit and not self._pw_edit.text().strip():
            self._show_field_error("name", None)  # clear unrelated
            # We don't have a dedicated pw error label; reuse save-level check
            pass  # password is optional even on add per common UX

        return valid

    def _show_field_error(self, key: str, message: str | None) -> None:
        label = self._error_labels.get(key)
        if label is None:
            return
        if message:
            label.setText(f"\u26a0  {message}")
            label.setVisible(True)
        else:
            label.setText("")
            label.setVisible(False)

    # ------------------------------------------------------------------
    # Populate in edit mode
    # ------------------------------------------------------------------

    def _populate(self, entry: SystemEntry) -> None:
        self._name_edit.setText(entry.friendly_name)

        # Set combo to the correct system type
        for i in range(self._type_combo.count()):
            if self._type_combo.itemData(i) == entry.system_type:
                self._type_combo.setCurrentIndex(i)
                break

        self._host_edit.setText(entry.hostname)
        self._port_spin.setValue(entry.port if entry.port else DEFAULT_PORTS.get(entry.system_type, 3389))
        self._user_edit.setText(entry.username)
        self._notes_edit.setPlainText(entry.notes or "")
        self._tags_edit.setText(", ".join(entry.get_tags_list()))

        prefs = entry.get_display_prefs()
        self._fullscreen_cb.setChecked(prefs.get("fullscreen", True))
        self._dynamic_res_cb.setChecked(prefs.get("dynamic_resize", True))
        self._res_w_spin.setValue(prefs.get("width", 0))
        self._res_h_spin.setValue(prefs.get("height", 0))
        self._multimon_cb.setChecked(prefs.get("multi_monitor", False))

        flags = entry.get_advanced_flags_dict()
        self._advanced_edit.setText(flags.get("extra_flags", ""))

        self._update_display_prefs_visibility()

    # ------------------------------------------------------------------
    # Public accessors
    # ------------------------------------------------------------------

    def get_entry_data(self) -> dict:
        """Return the form field values as a dictionary."""
        system_type = self._type_combo.currentData()
        tags_raw = self._tags_edit.text().strip()
        tags_list = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []

        display_prefs: dict = {}
        if system_type == "windows":
            display_prefs = {
                "fullscreen": self._fullscreen_cb.isChecked(),
                "dynamic_resize": self._dynamic_res_cb.isChecked(),
                "width": self._res_w_spin.value() if self._res_w_spin.value() > 0 else None,
                "height": self._res_h_spin.value() if self._res_h_spin.value() > 0 else None,
                "multi_monitor": self._multimon_cb.isChecked(),
            }

        advanced_flags: dict = {}
        adv_text = self._advanced_edit.text().strip()
        if adv_text:
            advanced_flags["extra_flags"] = adv_text

        return {
            "friendly_name": self._name_edit.text().strip(),
            "system_type": system_type,
            "hostname": self._host_edit.text().strip(),
            "port": self._port_spin.value(),
            "username": self._user_edit.text().strip(),
            "notes": self._notes_edit.toPlainText().strip() or None,
            "tags_list": tags_list,
            "display_prefs": display_prefs,
            "advanced_flags": advanced_flags,
        }

    def get_password(self) -> str:
        """Return the raw password field value."""
        return self._pw_edit.text()
