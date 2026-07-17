"""Detection and version parsing for FreeRDP binaries."""

from __future__ import annotations

import re
import shutil
import subprocess


class FreerdpDetector:
    """Detects the installed FreeRDP binary and its major version.

    Results are cached after the first call to :meth:`detect`.
    """

    def __init__(self) -> None:
        self._binary: str | None = None
        self._version: int | None = None
        self._detected: bool = False

    def detect(self) -> tuple[str | None, int | None]:
        """Find the FreeRDP binary and determine its major version.

        Checks for ``xfreerdp3`` first, then ``xfreerdp``.  If found, runs
        ``<binary> --version`` and parses the major version number from the
        output.

        Returns:
            A tuple of (binary_path, major_version).  Both elements are
            ``None`` when no binary is found.
        """
        if self._detected:
            return self._binary, self._version

        for candidate in ("xfreerdp3", "xfreerdp"):
            path = shutil.which(candidate)
            if path is not None:
                self._binary = path
                self._version = self._parse_version(path)
                break

        self._detected = True
        return self._binary, self._version

    def get_binary(self) -> str | None:
        """Return the cached binary path (runs detection if needed)."""
        if not self._detected:
            self.detect()
        return self._binary

    def get_version(self) -> int | None:
        """Return the cached major version number (runs detection if needed)."""
        if not self._detected:
            self.detect()
        return self._version

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_version(binary_path: str) -> int | None:
        """Run ``<binary> --version`` and extract the major version number."""
        try:
            result = subprocess.run(
                [binary_path, "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            output = result.stdout + result.stderr
            # Match patterns like "2.6.1" or "3.0.0-beta"
            match = re.search(r"(\d+)\.\d+", output)
            if match:
                return int(match.group(1))
        except (subprocess.SubprocessError, OSError):
            pass
        return None
