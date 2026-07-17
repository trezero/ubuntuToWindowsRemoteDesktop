"""Main application window for RemoteDesk Manager."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

from PySide6.QtCore import QProcess, QThread, Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from app.config import APP_NAME
from app.models.system_entry import SystemEntry
from app.ui.about_dialog import AboutDialog
from app.ui.add_edit_dialog import AddEditDialog
from app.ui.flow_layout import FlowLayout
from app.ui.message_helpers import (
    ask_confirm,
    show_error,
)
from app.ui.missing_tools_dialog import MissingToolsDialog
from app.ui.styles import BUTTON_STYLE, CARD_STYLE, COLORS, MAIN_STYLE, SEARCH_BAR_STYLE
from app.ui.system_tile import SystemTile
from app.utils.screen_info import get_screen_resolution

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from app.services.connection_service import ConnectionService
    from app.services.credential_service import CredentialService
    from app.services.dependency_service import DependencyService
    from app.services.freerdp_detector import FreerdpDetector
    from app.services.settings_service import SettingsService
    from app.services.vnc_setup_service import VncProbeResult, VncSetupService


# ---------------------------------------------------------------------------
# Background workers
# ---------------------------------------------------------------------------

class _VncProbeWorker(QThread):
    """SSH into the remote host and check VNC readiness without blocking the UI."""

    done: Signal = Signal(object)  # emits VncProbeResult

    def __init__(
        self,
        service: VncSetupService,
        hostname: str,
        username: str,
        password: str,
        vnc_port: int,
    ) -> None:
        super().__init__()
        self._service = service
        self._hostname = hostname
        self._username = username
        self._password = password
        self._vnc_port = vnc_port

    def run(self) -> None:
        result = self._service.probe(
            self._hostname, self._username, self._password, self._vnc_port
        )
        self.done.emit(result)


class _VncSetupWorker(QThread):
    """Install/start x11vnc on the remote host without blocking the UI."""

    done: Signal = Signal(bool, str)  # (success, message)

    def __init__(
        self,
        service: VncSetupService,
        hostname: str,
        username: str,
        password: str,
        vnc_port: int,
        install: bool,
    ) -> None:
        super().__init__()
        self._service = service
        self._hostname = hostname
        self._username = username
        self._password = password
        self._vnc_port = vnc_port
        self._install = install

    def run(self) -> None:
        if self._install:
            ok, msg = self._service.install_and_start_vnc(
                self._hostname, self._username, self._password, self._vnc_port
            )
        else:
            ok, msg = self._service.start_vnc(
                self._hostname, self._username, self._password, self._vnc_port
            )
        self.done.emit(ok, msg)


class MainWindow(QMainWindow):
    """Primary application window containing the system tile grid."""

    def __init__(
        self,
        credential_service: CredentialService,
        connection_service: ConnectionService,
        freerdp_detector: FreerdpDetector,
        dependency_service: DependencyService,
        settings_service: SettingsService,
        vnc_setup_service: VncSetupService,
        db_session: Session,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._cred_svc = credential_service
        self._conn_svc = connection_service
        self._freerdp = freerdp_detector
        self._dep_svc = dependency_service
        self._settings = settings_service
        self._vnc_setup = vnc_setup_service
        self._db = db_session

        self._tiles: list[SystemTile] = []
        self._processes: list[QProcess] = []

        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(800, 520)
        self.setStyleSheet(MAIN_STYLE + CARD_STYLE + BUTTON_STYLE + SEARCH_BAR_STYLE)

        self._build_menu_bar()
        self._build_toolbar()
        self._build_central()
        self._build_status_bar()

        self._restore_geometry()
        self.refresh_tiles()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_menu_bar(self) -> None:
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("&File")
        quit_action = QAction("&Quit", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        help_menu = menu_bar.addMenu("&Help")
        about_action = QAction("&About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        # App branding in toolbar
        brand_label = QLabel(f"  \u25c8 {APP_NAME}")
        brand_label.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {COLORS['accent']}; "
            "border: none; background: transparent; padding-right: 16px;"
        )
        toolbar.addWidget(brand_label)

        toolbar.addSeparator()

        add_btn = QPushButton("\u002b  Add System")
        add_btn.setObjectName("addButton")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.on_add_system)
        toolbar.addWidget(add_btn)

        # Spacer to push search to the right
        spacer = QWidget()
        spacer.setStyleSheet("background: transparent; border: none;")
        spacer.setSizePolicy(
            spacer.sizePolicy().horizontalPolicy().Expanding,
            spacer.sizePolicy().verticalPolicy().Preferred,
        )
        toolbar.addWidget(spacer)

        self._search_edit = QLineEdit()
        self._search_edit.setObjectName("searchBar")
        self._search_edit.setPlaceholderText("\U0001f50d  Search systems...")
        self._search_edit.setClearButtonEnabled(True)
        self._search_edit.textChanged.connect(self.on_search)
        toolbar.addWidget(self._search_edit)

    def _build_central(self) -> None:
        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        # Page 0: empty state
        self._empty_widget = QWidget()
        self._empty_widget.setStyleSheet(f"background-color: {COLORS['bg_base']};")
        empty_layout = QVBoxLayout(self._empty_widget)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.setSpacing(16)

        # Empty state icon
        icon_label = QLabel("\u2601")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(
            f"font-size: 64px; color: {COLORS['border_default']}; "
            "border: none; background: transparent;"
        )
        empty_layout.addWidget(icon_label)

        welcome = QLabel("No systems configured yet")
        welcome.setStyleSheet(
            f"font-size: 20px; color: {COLORS['text_muted']}; font-weight: 300; "
            "border: none; background: transparent;"
        )
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(welcome)

        subtitle = QLabel("Add your first remote system to get started")
        subtitle.setStyleSheet(
            f"font-size: 13px; color: {COLORS['text_muted']}; "
            "border: none; background: transparent;"
        )
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(subtitle)

        empty_layout.addSpacing(8)

        first_btn = QPushButton("\u002b  Add Your First System")
        first_btn.setObjectName("addButton")
        first_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        first_btn.clicked.connect(self.on_add_system)
        first_btn.setFixedWidth(240)
        first_btn.setStyleSheet(
            BUTTON_STYLE + f"""
            QPushButton#addButton {{
                padding: 10px 24px;
                font-size: 14px;
            }}
            """
        )
        empty_layout.addWidget(first_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self._stack.addWidget(self._empty_widget)  # index 0

        # Page 1: tile grid in scroll area
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._tile_container = QWidget()
        self._tile_container.setStyleSheet(f"background-color: {COLORS['bg_base']};")
        self._flow_layout = FlowLayout(self._tile_container, h_spacing=16, v_spacing=16)
        self._flow_layout.setContentsMargins(20, 20, 20, 20)
        self._tile_container.setLayout(self._flow_layout)

        self._scroll_area.setWidget(self._tile_container)
        self._stack.addWidget(self._scroll_area)  # index 1

    def _build_status_bar(self) -> None:
        self.statusBar().showMessage("\u25cf  Ready")

    # ------------------------------------------------------------------
    # Tile management
    # ------------------------------------------------------------------

    def refresh_tiles(self) -> None:
        """Reload all system entries from the database and rebuild tiles."""
        # Clear existing tiles
        while self._flow_layout.count():
            item = self._flow_layout.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()
        self._tiles.clear()

        entries: list[SystemEntry] = (
            self._db.query(SystemEntry).order_by(SystemEntry.friendly_name).all()
        )

        if not entries:
            self._stack.setCurrentIndex(0)
            return

        self._stack.setCurrentIndex(1)

        for entry in entries:
            tile = SystemTile(entry)
            tile.connect_clicked.connect(self.on_connect)
            tile.edit_clicked.connect(self.on_edit_system)
            tile.delete_clicked.connect(self.on_delete_system)
            self._flow_layout.addWidget(tile)
            self._tiles.append(tile)

        # Update status bar count
        count = len(entries)
        self.statusBar().showMessage(f"\u25cf  {count} system{'s' if count != 1 else ''} configured")

        # Apply current search filter
        self.on_search(self._search_edit.text())

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def on_add_system(self) -> None:
        """Open the Add System dialog and persist the new entry."""
        dlg = AddEditDialog(parent=self, credential_service=self._cred_svc)
        if dlg.exec() != AddEditDialog.DialogCode.Accepted:
            return

        data = dlg.get_entry_data()
        entry = SystemEntry(
            friendly_name=data["friendly_name"],
            system_type=data["system_type"],
            hostname=data["hostname"],
            port=data["port"],
            username=data["username"],
            notes=data["notes"],
        )
        entry.set_tags_list(data["tags_list"])
        entry.set_display_prefs(data["display_prefs"])
        entry.set_advanced_flags_dict(data["advanced_flags"])

        self._db.add(entry)
        self._db.commit()

        pw = dlg.get_password()
        if pw:
            self._cred_svc.set_password(entry.id, pw)

        self.refresh_tiles()
        self.statusBar().showMessage(f"\u2713  Added '{entry.friendly_name}'", 4000)

    def on_edit_system(self, system_id: int) -> None:
        """Open the Edit System dialog for an existing entry."""
        entry = self._db.query(SystemEntry).get(system_id)
        if entry is None:
            show_error(self, "Error", "System entry not found.")
            return

        dlg = AddEditDialog(
            parent=self, entry=entry, credential_service=self._cred_svc
        )
        if dlg.exec() != AddEditDialog.DialogCode.Accepted:
            return

        data = dlg.get_entry_data()
        entry.friendly_name = data["friendly_name"]
        entry.system_type = data["system_type"]
        entry.hostname = data["hostname"]
        entry.port = data["port"]
        entry.username = data["username"]
        entry.notes = data["notes"]
        entry.set_tags_list(data["tags_list"])
        entry.set_display_prefs(data["display_prefs"])
        entry.set_advanced_flags_dict(data["advanced_flags"])

        self._db.commit()

        pw = dlg.get_password()
        if pw:
            self._cred_svc.set_password(entry.id, pw)

        self.refresh_tiles()
        self.statusBar().showMessage(f"\u2713  Updated '{entry.friendly_name}'", 4000)

    def on_delete_system(self, system_id: int) -> None:
        """Delete a system entry after user confirmation."""
        entry = self._db.query(SystemEntry).get(system_id)
        if entry is None:
            return

        if not ask_confirm(
            self,
            "Delete System",
            f"Are you sure you want to delete '{entry.friendly_name}'?",
        ):
            return

        name = entry.friendly_name
        self._cred_svc.delete_password(system_id)
        self._db.delete(entry)
        self._db.commit()

        self.refresh_tiles()
        self.statusBar().showMessage(f"\u2713  Deleted '{name}'", 4000)

    def on_connect(self, system_id: int) -> None:
        """Initiate a connection to the specified system."""
        entry = self._db.query(SystemEntry).get(system_id)
        if entry is None:
            show_error(self, "Error", "System entry not found.")
            return

        # Check local dependencies; offer to install if anything is missing.
        missing = self._dep_svc.get_missing_for_connection(entry.system_type)
        if missing:
            dlg = MissingToolsDialog(self, missing)
            if dlg.exec() != QDialog.DialogCode.Accepted:
                return
            # User installed the tools — re-check before proceeding.
            still_missing = self._dep_svc.get_missing_for_connection(entry.system_type)
            if still_missing:
                dlg2 = MissingToolsDialog(self, still_missing)
                dlg2.exec()
                return

        self.statusBar().showMessage(f"\u25b6  Connecting to {entry.friendly_name}...")

        if entry.system_type == "windows":
            self._connect_rdp(entry)
        elif entry.system_type == "linux":
            self._connect_ssh(entry)
        elif entry.system_type in ("linux_vnc", "macos"):
            self._connect_vnc(entry)

    def _connect_rdp(self, entry: SystemEntry) -> None:
        password = self._cred_svc.get_password(entry.id) or ""
        try:
            w, h = get_screen_resolution(self._get_qapp())
            cmd = self._conn_svc.build_rdp_command(entry, password, w, h)
        except RuntimeError as exc:
            show_error(self, "Connection Error", str(exc))
            return

        proc = QProcess(self)
        proc.setProgram(cmd[0])
        proc.setArguments(cmd[1:])

        # Monitor for early failure
        entry_name = entry.friendly_name

        def _on_finished(exit_code: int, _status: QProcess.ExitStatus) -> None:
            if exit_code != 0:
                stderr = proc.readAllStandardError().data().decode(errors="replace")
                # Normal user-initiated disconnect — not a real error
                if "DISCONNECT_BY_USER" not in stderr:
                    show_error(
                        self,
                        "Connection Failed",
                        f"Connection to '{entry_name}' failed (exit code {exit_code}).\n\n{stderr}",
                    )
            self._processes.remove(proc)
            proc.deleteLater()

        proc.finished.connect(_on_finished)
        proc.start()
        self._processes.append(proc)

    def _connect_vnc(self, entry: SystemEntry) -> None:
        """Gate VNC connections through a remote readiness probe."""
        password = self._cred_svc.get_password(entry.id) or ""
        vnc_port = entry.port if entry.port else 5900

        self.statusBar().showMessage(
            f"\u23f3  Checking VNC on {entry.hostname}..."
        )

        # Snapshot the values needed by the worker thread before handing off.
        worker = _VncProbeWorker(
            self._vnc_setup, entry.hostname, entry.username, password, vnc_port
        )

        def _on_probe_done(result: "VncProbeResult") -> None:
            self._on_vnc_probe_done(entry, password, vnc_port, result)

        worker.done.connect(_on_probe_done)
        # Keep a reference so the thread is not garbage-collected mid-run.
        self._processes.append(worker)  # type: ignore[arg-type]
        worker.finished.connect(lambda: self._processes.remove(worker))  # type: ignore[arg-type]
        worker.start()

    def _on_vnc_probe_done(
        self,
        entry: SystemEntry,
        password: str,
        vnc_port: int,
        result: "VncProbeResult",
    ) -> None:
        from PySide6.QtWidgets import QMessageBox

        # ----- SSH probe failed (network / auth) -------------------------
        if not result.reachable:
            msg = (
                f"Could not reach {entry.hostname} via SSH to check VNC status.\n\n"
                f"Reason: {result.error or 'unknown'}\n\n"
                "Connect anyway?"
            )
            choice = QMessageBox.question(
                self,
                "VNC Pre-check Failed",
                msg,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if choice == QMessageBox.StandardButton.Yes:
                self._launch_vnc_process(entry, password)
            else:
                self.statusBar().showMessage("\u25cf  Ready")
            return

        # ----- VNC already running — connect immediately -----------------
        if result.vnc_listening:
            self.statusBar().showMessage(
                f"\u25b6  Connecting to {entry.friendly_name}..."
            )
            self._launch_vnc_process(entry, password)
            return

        # ----- x11vnc installed but not running --------------------------
        if result.x11vnc_installed:
            choice = QMessageBox.question(
                self,
                "VNC Server Not Running",
                f"x11vnc is installed on {entry.hostname} but is not currently running.\n\n"
                f"Start x11vnc on port {vnc_port} now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if choice != QMessageBox.StandardButton.Yes:
                self.statusBar().showMessage("\u25cf  Ready")
                return
            self._run_vnc_setup(entry, password, vnc_port, install=False)
            return

        # ----- x11vnc not installed --------------------------------------
        choice = QMessageBox.question(
            self,
            "VNC Server Not Installed",
            f"x11vnc was not found on {entry.hostname}.\n\n"
            f"Install x11vnc and start it on port {vnc_port}?\n"
            "(This will run: sudo apt-get install -y x11vnc)",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if choice != QMessageBox.StandardButton.Yes:
            self.statusBar().showMessage("\u25cf  Ready")
            return
        self._run_vnc_setup(entry, password, vnc_port, install=True)

    def _run_vnc_setup(
        self,
        entry: SystemEntry,
        password: str,
        vnc_port: int,
        install: bool,
    ) -> None:
        action = "Installing and starting" if install else "Starting"
        self.statusBar().showMessage(
            f"\u23f3  {action} VNC on {entry.hostname}..."
        )

        worker = _VncSetupWorker(
            self._vnc_setup, entry.hostname, entry.username, password, vnc_port, install
        )

        def _on_setup_done(success: bool, message: str) -> None:
            if success:
                self.statusBar().showMessage(
                    f"\u25b6  Connecting to {entry.friendly_name}..."
                )
                self._launch_vnc_process(entry, password)
            else:
                show_error(
                    self,
                    "VNC Setup Failed",
                    f"Could not set up VNC on {entry.hostname}:\n\n{message}",
                )
                self.statusBar().showMessage("\u25cf  Ready")

        worker.done.connect(_on_setup_done)
        self._processes.append(worker)  # type: ignore[arg-type]
        worker.finished.connect(lambda: self._processes.remove(worker))  # type: ignore[arg-type]
        worker.start()

    def _launch_vnc_process(self, entry: SystemEntry, password: str) -> None:
        """Actually spawn the VNC viewer subprocess via QProcess."""
        try:
            cmd = self._conn_svc.build_vnc_command(entry, password or None)
        except RuntimeError as exc:
            show_error(self, "Connection Error", str(exc))
            return

        proc = QProcess(self)
        proc.setProgram(cmd[0])
        proc.setArguments(cmd[1:])

        entry_name = entry.friendly_name

        def _on_finished(exit_code: int, _status: QProcess.ExitStatus) -> None:
            if exit_code != 0:
                stderr = proc.readAllStandardError().data().decode(errors="replace")
                show_error(
                    self,
                    "Connection Failed",
                    f"VNC connection to '{entry_name}' failed (exit code {exit_code}).\n\n{stderr}",
                )
            self._processes.remove(proc)
            proc.deleteLater()

        proc.finished.connect(_on_finished)
        proc.start()
        self._processes.append(proc)

    def _connect_ssh(self, entry: SystemEntry) -> None:
        try:
            cmd = self._conn_svc.build_ssh_command(entry)
        except RuntimeError as exc:
            show_error(self, "Connection Error", str(exc))
            return

        try:
            subprocess.Popen(cmd, start_new_session=True)  # noqa: S603
        except OSError as exc:
            show_error(self, "Connection Error", f"Failed to launch SSH:\n{exc}")

    def on_search(self, text: str) -> None:
        """Filter tiles by the search text (case-insensitive)."""
        query = text.strip().lower()
        for tile in self._tiles:
            if not query:
                tile.setVisible(True)
                continue
            entry = tile._entry
            searchable = " ".join(
                [
                    entry.friendly_name or "",
                    entry.hostname or "",
                    entry.system_type or "",
                    " ".join(entry.get_tags_list()),
                ]
            ).lower()
            tile.setVisible(query in searchable)

    # ------------------------------------------------------------------
    # About
    # ------------------------------------------------------------------

    def _show_about(self) -> None:
        version = self._freerdp.get_version()
        dlg = AboutDialog(parent=self, freerdp_version=version)
        dlg.exec()

    # ------------------------------------------------------------------
    # Geometry save/restore
    # ------------------------------------------------------------------

    def _restore_geometry(self) -> None:
        geo = self._settings.get_window_geometry()
        if geo:
            self.restoreGeometry(geo)
        state = self._settings.get_window_state()
        if state:
            self.restoreState(state)

    def closeEvent(self, event: "QCloseEvent") -> None:  # noqa: N802
        self._settings.set_window_geometry(self.saveGeometry())
        self._settings.set_window_state(self.saveState())
        super().closeEvent(event)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _get_qapp() -> "QApplication":
        from PySide6.QtWidgets import QApplication

        return QApplication.instance()  # type: ignore[return-value]
