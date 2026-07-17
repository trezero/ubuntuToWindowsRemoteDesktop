"""Screen resolution detection utilities."""

import re
import subprocess


def get_screen_resolution(app: "QApplication") -> tuple[int, int]:
    """Return the primary screen resolution as (width, height).

    Uses PySide6 QScreen and devicePixelRatio. Falls back to parsing
    xrandr output when the Qt value is unreliable (0x0).
    """
    from PySide6.QtWidgets import QApplication  # noqa: F811

    screen = app.primaryScreen()
    if screen is not None:
        geometry = screen.size()
        ratio = screen.devicePixelRatio()
        width = int(geometry.width() * ratio)
        height = int(geometry.height() * ratio)
        if width > 0 and height > 0:
            return (width, height)

    # Fallback: parse xrandr output
    return _xrandr_fallback()


def _xrandr_fallback() -> tuple[int, int]:
    """Parse xrandr output to find the current screen resolution."""
    try:
        result = subprocess.run(
            ["xrandr", "--current"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            # Look for a line like "   1920x1080     60.00*+"
            for line in result.stdout.splitlines():
                match = re.search(r"(\d+)x(\d+)\s+.*\*", line)
                if match:
                    return (int(match.group(1)), int(match.group(2)))
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Ultimate fallback
    return (1920, 1080)
