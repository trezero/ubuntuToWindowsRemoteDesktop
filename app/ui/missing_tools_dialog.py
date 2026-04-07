"""Dialog that lists missing local tools and offers to install them automatically."""

from __future__ import annotations

import re
import shutil

from PySide6.QtCore import QProcess, Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.ui.styles import COLORS, DIALOG_STYLE


def _extract_packages(apt_cmd: str) -> list[str]:
    """Pull bare package names out of an apt install command string.

    Handles commands like:
      'sudo apt install freerdp2-x11'
      'sudo apt install remmina  # or: sudo apt install tigervnc-viewer'
    Returns the first package on each apt-install segment.
    """
    packages: list[str] = []
    for segment in apt_cmd.split("#"):
        m = re.search(r"apt(?:-get)?\s+install\s+(?:-y\s+)?(\S+)", segment)
        if m:
            packages.append(m.group(1))
    return packages


class MissingToolsDialog(QDialog):
    """Shows which local tools are absent and offers to install them via apt.

    After a successful install the dialog's result code is
    ``QDialog.DialogCode.Accepted``, signalling the caller to retry the
    connection.  On cancel or install failure the result is
    ``QDialog.DialogCode.Rejected``.
    """

    def __init__(
        self,
        parent: QWidget | None,
        missing: list[tuple[str, str]],
    ) -> None:
        super().__init__(parent)
        self._missing = missing
        self._packages: list[str] = []
        for _tool, apt_cmd in missing:
            self._packages.extend(_extract_packages(apt_cmd))

        self.setWindowTitle("Missing Dependencies")
        self.setModal(True)
        self.setMinimumWidth(520)
        self.setStyleSheet(DIALOG_STYLE)

        self._proc: QProcess | None = None
        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)

        header = QLabel("\u26a0  Missing Local Dependencies")
        header.setStyleSheet(
            f"font-size: 15px; font-weight: bold; color: {COLORS['danger']}; "
            "padding-bottom: 2px; border: none;"
        )
        layout.addWidget(header)

        sep = QWidget()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {COLORS['border_subtle']};")
        layout.addWidget(sep)

        intro = QLabel(
            "The following tools must be installed on <b>this machine</b> "
            "before the connection can proceed:"
        )
        intro.setWordWrap(True)
        intro.setStyleSheet(f"color: {COLORS['text_primary']}; border: none;")
        layout.addWidget(intro)

        for tool, apt_cmd in self._missing:
            row = QLabel(f"  \u2022  <b>{tool}</b> &nbsp;&nbsp; <code>{apt_cmd}</code>")
            row.setWordWrap(True)
            row.setStyleSheet(
                f"color: {COLORS['text_muted']}; font-size: 12px; border: none;"
            )
            layout.addWidget(row)

        # Output area — hidden until install starts
        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setFixedHeight(160)
        self._output.setStyleSheet(
            f"background-color: {COLORS['bg_raised']}; "
            f"color: {COLORS['text_primary']}; "
            "font-family: monospace; font-size: 11px; "
            f"border: 1px solid {COLORS['border_subtle']}; border-radius: 4px;"
        )
        self._output.setVisible(False)
        layout.addWidget(self._output)

        # Status label
        self._status_label = QLabel("")
        self._status_label.setWordWrap(True)
        self._status_label.setVisible(False)
        self._status_label.setStyleSheet(f"color: {COLORS['text_muted']}; border: none; font-size: 12px;")
        layout.addWidget(self._status_label)

        # Buttons
        self._install_btn = QPushButton("\u2b07  Install Now")
        self._install_btn.setDefault(True)
        self._install_btn.clicked.connect(self._on_install)
        if not self._packages:
            self._install_btn.setEnabled(False)

        self._retry_btn = QPushButton("\u25b6  Retry Connection")
        self._retry_btn.setVisible(False)
        self._retry_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        btn_box = QDialogButtonBox()
        btn_box.addButton(self._install_btn, QDialogButtonBox.ButtonRole.ActionRole)
        btn_box.addButton(self._retry_btn, QDialogButtonBox.ButtonRole.AcceptRole)
        btn_box.addButton(cancel_btn, QDialogButtonBox.ButtonRole.RejectRole)
        layout.addWidget(btn_box)

    # ------------------------------------------------------------------
    # Install logic
    # ------------------------------------------------------------------

    def _on_install(self) -> None:
        self._install_btn.setEnabled(False)
        self._output.setVisible(True)
        self._status_label.setVisible(True)
        self._output.clear()

        # Prefer pkexec (graphical PolicyKit agent) — available on all modern
        # Ubuntu/GNOME desktops.  Fall back to running apt-get in a terminal
        # if pkexec is absent.
        if shutil.which("pkexec"):
            self._run_with_pkexec()
        else:
            self._run_in_terminal()

    def _run_with_pkexec(self) -> None:
        self._status_label.setText(
            "\u23f3  Installing via pkexec (a graphical password prompt will appear)…"
        )

        self._proc = QProcess(self)
        self._proc.setProgram("pkexec")
        self._proc.setArguments(["apt-get", "install", "-y"] + self._packages)
        self._proc.readyReadStandardOutput.connect(self._on_stdout)
        self._proc.readyReadStandardError.connect(self._on_stderr)
        self._proc.finished.connect(self._on_finished)
        self._proc.start()

    def _run_in_terminal(self) -> None:
        """Open a terminal and run sudo apt-get install there."""
        pkg_str = " ".join(self._packages)
        apt_cmd = f"sudo apt-get install -y {pkg_str}"

        terminal = None
        terminal_args: list[str] = []

        if shutil.which("gnome-terminal"):
            terminal = "gnome-terminal"
            terminal_args = ["--", "bash", "-c", f"{apt_cmd}; echo; read -p 'Done — press Enter to close.' _"]
        elif shutil.which("xfce4-terminal"):
            terminal = "xfce4-terminal"
            terminal_args = ["-e", f"bash -c '{apt_cmd}; echo; read -p Done _'"]
        elif shutil.which("konsole"):
            terminal = "konsole"
            terminal_args = ["-e", "bash", "-c", f"{apt_cmd}; echo; read -p 'Done — press Enter to close.' _"]
        elif shutil.which("xterm"):
            terminal = "xterm"
            terminal_args = ["-e", "bash", "-c", f"{apt_cmd}; echo; read -p 'Done.' _"]

        if terminal is None:
            self._status_label.setStyleSheet(
                f"color: {COLORS['danger']}; border: none; font-size: 12px;"
            )
            self._status_label.setText(
                "\u274c  No terminal or pkexec found. "
                "Please run the commands above manually, then retry."
            )
            self._install_btn.setEnabled(True)
            return

        self._status_label.setText(
            "\u23f3  A terminal window has opened. "
            "Complete the installation there, then click Retry Connection."
        )

        self._proc = QProcess(self)
        self._proc.setProgram(terminal)
        self._proc.setArguments(terminal_args)
        self._proc.finished.connect(self._on_terminal_closed)
        self._proc.start()

    # ------------------------------------------------------------------
    # QProcess callbacks
    # ------------------------------------------------------------------

    def _on_stdout(self) -> None:
        if self._proc:
            data = self._proc.readAllStandardOutput().data().decode(errors="replace")
            self._output.appendPlainText(data.rstrip())

    def _on_stderr(self) -> None:
        if self._proc:
            data = self._proc.readAllStandardError().data().decode(errors="replace")
            self._output.appendPlainText(data.rstrip())

    def _on_finished(self, exit_code: int, _status: QProcess.ExitStatus) -> None:
        if exit_code == 0:
            self._status_label.setStyleSheet(
                f"color: {COLORS['success']}; border: none; font-size: 12px;"
            )
            self._status_label.setText(
                "\u2713  Installation complete. Click Retry Connection to continue."
            )
            self._retry_btn.setVisible(True)
            self._retry_btn.setDefault(True)
        else:
            self._status_label.setStyleSheet(
                f"color: {COLORS['danger']}; border: none; font-size: 12px;"
            )
            self._status_label.setText(
                f"\u274c  Installation failed (exit code {exit_code}). "
                "Check the output above for details."
            )
            self._install_btn.setEnabled(True)

    def _on_terminal_closed(self, _exit_code: int, _status: QProcess.ExitStatus) -> None:
        self._status_label.setText(
            "Terminal closed. Click Retry Connection if installation succeeded."
        )
        self._retry_btn.setVisible(True)
        self._retry_btn.setDefault(True)
        self._install_btn.setEnabled(True)
