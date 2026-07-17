"""Terminal emulator detection and SSH command building."""

import shutil

TERMINAL_PREFERENCE: list[str] = [
    "gnome-terminal",
    "konsole",
    "xfce4-terminal",
    "xterm",
]


def find_terminal() -> str | None:
    """Return the first available terminal emulator from the preference list."""
    for term in TERMINAL_PREFERENCE:
        if shutil.which(term) is not None:
            return term
    return None


def build_terminal_ssh_command(
    terminal: str, user: str, host: str, port: int
) -> list[str]:
    """Build a command list to launch an SSH session in the given terminal.

    Args:
        terminal: Name of the terminal emulator binary.
        user: Remote username.
        host: Remote hostname or IP.
        port: SSH port number.

    Returns:
        A list of strings suitable for subprocess.Popen / subprocess.run.
    """
    ssh_parts = ["ssh", "-l", user, "-p", str(port), host]

    if terminal == "gnome-terminal":
        return ["gnome-terminal", "--"] + ssh_parts
    elif terminal == "konsole":
        return ["konsole", "-e"] + ssh_parts
    elif terminal == "xfce4-terminal":
        # xfce4-terminal -e expects a single string argument
        ssh_cmd_str = f"ssh -l {user} -p {port} {host}"
        return ["xfce4-terminal", "-e", ssh_cmd_str]
    elif terminal == "xterm":
        return ["xterm", "-e"] + ssh_parts
    else:
        # Generic fallback: try -e
        return [terminal, "-e"] + ssh_parts
