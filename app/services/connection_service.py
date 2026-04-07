"""Build command-line invocations for remote connections."""

from __future__ import annotations

from app.models.system_entry import SystemEntry
from app.services.credential_service import CredentialService
from app.services.freerdp_detector import FreerdpDetector
from app.utils.terminal_launcher import find_terminal, build_terminal_ssh_command


class ConnectionService:
    """Constructs CLI commands for RDP, SSH, and VNC connections."""

    def __init__(
        self,
        freerdp_detector: FreerdpDetector,
        credential_service: CredentialService,
    ) -> None:
        self._freerdp = freerdp_detector
        self._creds = credential_service

    # ------------------------------------------------------------------
    # RDP
    # ------------------------------------------------------------------

    def build_rdp_command(
        self,
        entry: SystemEntry,
        password: str,
        screen_width: int,
        screen_height: int,
    ) -> list[str]:
        """Build an xfreerdp argument list for the given system entry.

        Supports both FreeRDP 2.x and 3.x flag conventions.

        Args:
            entry: The system entry describing the remote host.
            password: The plaintext password for authentication.
            screen_width: Pixel width for the session.
            screen_height: Pixel height for the session.

        Returns:
            A list of strings suitable for :func:`subprocess.Popen`.

        Raises:
            RuntimeError: If no FreeRDP binary is detected.
        """
        binary = self._freerdp.get_binary()
        version = self._freerdp.get_version()

        if binary is None:
            raise RuntimeError(
                "No FreeRDP binary found. Install freerdp2-x11 or freerdp3-x11."
            )

        display_prefs = entry.get_display_prefs()
        advanced = entry.get_advanced_flags_dict()

        # Determine effective resolution
        width = display_prefs.get("width", screen_width)
        height = display_prefs.get("height", screen_height)
        fullscreen = display_prefs.get("fullscreen", True)
        dynamic_resize = display_prefs.get("dynamic_resize", True)
        multi_monitor = display_prefs.get("multi_monitor", False)

        # Build host portion
        host = entry.hostname
        if entry.port:
            host = f"{entry.hostname}:{entry.port}"

        cmd: list[str] = [binary]
        cmd.append(f"/v:{host}")
        cmd.append(f"/u:{entry.username}")
        cmd.append(f"/p:{password}")
        cmd.append(f"/w:{width}")
        cmd.append(f"/h:{height}")

        # Security — NLA implies TLS; comma syntax unsupported in FreeRDP 2.x
        cmd.append("/sec:nla")

        # Certificate handling differs between versions
        if version is not None and version >= 3:
            cmd.append("/cert:ignore")
        else:
            cmd.append("/cert-ignore")

        # Display options
        if dynamic_resize:
            cmd.append("/dynamic-resolution")

        cmd.append("/clipboard")

        if fullscreen:
            cmd.append("/f")

        if multi_monitor:
            cmd.append("/multimon")

        cmd.append("/gfx")

        # Append any user-supplied advanced flags
        extra_flags = advanced.get("extra_flags", "")
        if extra_flags:
            cmd.extend(extra_flags.split())

        return cmd

    # ------------------------------------------------------------------
    # SSH
    # ------------------------------------------------------------------

    def build_ssh_command(self, entry: SystemEntry) -> list[str]:
        """Build a terminal + SSH command for the given system entry.

        Args:
            entry: The system entry describing the remote host.

        Returns:
            A list of strings suitable for :func:`subprocess.Popen`.

        Raises:
            RuntimeError: If no supported terminal emulator is found.
        """
        terminal = find_terminal()
        if terminal is None:
            raise RuntimeError(
                "No supported terminal emulator found. "
                "Install gnome-terminal, konsole, or xfce4-terminal."
            )

        port = entry.port if entry.port else 22
        return build_terminal_ssh_command(terminal, entry.username, entry.hostname, port)

    # ------------------------------------------------------------------
    # VNC
    # ------------------------------------------------------------------

    def build_vnc_command(self, entry: SystemEntry, password: str | None = None) -> list[str]:
        """Build a VNC viewer command for the given system entry.

        Prefers remmina; falls back to vncviewer if remmina is not installed.

        Args:
            entry: The system entry describing the remote host.
            password: Optional plaintext VNC password (used by remmina URI).

        Returns:
            A list of strings suitable for :func:`subprocess.Popen`.

        Raises:
            RuntimeError: If neither remmina nor vncviewer is found.
        """
        import shutil

        port = entry.port if entry.port else 5900
        host = entry.hostname

        if shutil.which("remmina"):
            if password:
                uri = f"vnc://{entry.username}:{password}@{host}:{port}"
            else:
                uri = f"vnc://{entry.username}@{host}:{port}"
            return ["remmina", "-c", uri]

        if shutil.which("vncviewer"):
            return ["vncviewer", f"{host}::{port}"]

        raise RuntimeError(
            "No VNC client found. Install remmina or tigervnc-viewer:\n"
            "  sudo apt install remmina\n"
            "  sudo apt install tigervnc-viewer"
        )
