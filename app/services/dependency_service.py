"""Check availability of external tools required for connections."""

from __future__ import annotations

import shutil


# Tools to probe on a full scan
_ALL_TOOLS: list[str] = [
    "xfreerdp",
    "xfreerdp3",
    "ssh",
    "gnome-terminal",
    "konsole",
    "xfce4-terminal",
    "vncviewer",
    "remmina",
]

# Terminal emulators we recognise
_TERMINALS: list[str] = ["gnome-terminal", "konsole", "xfce4-terminal"]


class DependencyService:
    """Checks whether external CLI tools are installed."""

    def check_tool(self, name: str) -> str | None:
        """Return the full path of *name* if it is on ``$PATH``, else ``None``."""
        return shutil.which(name)

    def check_all(self) -> dict[str, str | None]:
        """Probe all known tools and return a mapping of name -> path | None."""
        return {name: shutil.which(name) for name in _ALL_TOOLS}

    def get_missing_for_connection(
        self, system_type: str
    ) -> list[tuple[str, str]]:
        """Return ``(tool, apt_install_command)`` pairs for missing dependencies.

        Args:
            system_type: One of ``"windows"``, ``"linux"``, or ``"macos"``.

        Returns:
            A list of tuples.  Each tuple contains the tool name and the
            ``apt install`` command that would satisfy the dependency.  An empty
            list means all required tools are present.
        """
        missing: list[tuple[str, str]] = []

        if system_type == "windows":
            if not self.check_tool("xfreerdp3") and not self.check_tool("xfreerdp"):
                missing.append(("xfreerdp", "sudo apt install freerdp2-x11"))

        elif system_type == "linux":
            if not self.check_tool("ssh"):
                missing.append(("ssh", "sudo apt install openssh-client"))

            has_terminal = any(self.check_tool(t) for t in _TERMINALS)
            if not has_terminal:
                missing.append(
                    ("gnome-terminal", "sudo apt install gnome-terminal")
                )

        elif system_type in ("linux_vnc", "macos"):
            if not self.check_tool("remmina") and not self.check_tool("vncviewer"):
                missing.append(
                    ("remmina or vncviewer", "sudo apt install remmina  # or: sudo apt install tigervnc-viewer")
                )

        return missing
