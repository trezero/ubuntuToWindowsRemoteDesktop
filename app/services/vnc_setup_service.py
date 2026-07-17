"""Remote VNC server probing and automated setup via SSH (paramiko)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class VncProbeResult:
    """Result of a remote VNC readiness check."""

    reachable: bool = False
    x11vnc_installed: bool = False
    vnc_listening: bool = False
    error: str | None = None


class VncSetupService:
    """Checks and configures x11vnc on a remote Linux host over SSH.

    All methods SSH on port 22.  The VNC port checked/started is the
    entry's configured port (default 5900).
    """

    SSH_PORT: int = 22
    PROBE_TIMEOUT: int = 8
    SETUP_TIMEOUT: int = 120  # apt-get can be slow

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def probe(
        self,
        hostname: str,
        username: str,
        password: str,
        vnc_port: int = 5900,
    ) -> VncProbeResult:
        """SSH into *hostname* and determine whether VNC is ready.

        Returns a :class:`VncProbeResult` regardless of success; the
        ``error`` field is set on any exception.
        """
        try:
            import paramiko  # noqa: PLC0415
        except ImportError:
            return VncProbeResult(
                error="paramiko is not installed. Run: pip install paramiko"
            )

        result = VncProbeResult()
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            client.connect(
                hostname,
                port=self.SSH_PORT,
                username=username,
                password=password,
                timeout=self.PROBE_TIMEOUT,
                allow_agent=True,
                look_for_keys=True,
                auth_timeout=self.PROBE_TIMEOUT,
            )
            result.reachable = True

            # Check whether x11vnc binary exists
            _, stdout, _ = client.exec_command(
                "which x11vnc >/dev/null 2>&1 && echo ok || echo missing"
            )
            result.x11vnc_installed = stdout.read().decode().strip() == "ok"

            # Check whether any process is listening on the VNC port
            _, stdout, _ = client.exec_command(
                f"ss -tlnp 2>/dev/null | grep -q ':{vnc_port}' && echo listening || echo not"
            )
            result.vnc_listening = stdout.read().decode().strip() == "listening"

        except Exception as exc:  # noqa: BLE001
            result.error = str(exc)
        finally:
            client.close()

        return result

    def start_vnc(
        self,
        hostname: str,
        username: str,
        password: str,
        vnc_port: int = 5900,
    ) -> tuple[bool, str]:
        """Start x11vnc on the remote host (assumes it is already installed).

        Returns ``(success, message)``.
        """
        return self._run_setup(hostname, username, password, vnc_port, install=False)

    def install_and_start_vnc(
        self,
        hostname: str,
        username: str,
        password: str,
        vnc_port: int = 5900,
    ) -> tuple[bool, str]:
        """Install x11vnc via apt-get and then start it.

        Returns ``(success, message)``.
        """
        return self._run_setup(hostname, username, password, vnc_port, install=True)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_setup(
        self,
        hostname: str,
        username: str,
        password: str,
        vnc_port: int,
        install: bool,
    ) -> tuple[bool, str]:
        try:
            import paramiko  # noqa: PLC0415
        except ImportError:
            return False, "paramiko is not installed. Run: pip install paramiko"

        log_lines: list[str] = []
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            client.connect(
                hostname,
                port=self.SSH_PORT,
                username=username,
                password=password,
                timeout=self.PROBE_TIMEOUT,
                allow_agent=True,
                look_for_keys=True,
                auth_timeout=self.PROBE_TIMEOUT,
            )

            if install:
                stdin, stdout, stderr = client.exec_command(
                    "sudo -S apt-get install -y x11vnc 2>&1",
                    timeout=self.SETUP_TIMEOUT,
                )
                stdin.write(password + "\n")
                stdin.flush()
                out = stdout.read().decode(errors="replace")
                log_lines.append(out)

                if stdout.channel.recv_exit_status() != 0:
                    return False, f"apt-get failed:\n{out}"

            # Kill any stale x11vnc process, then start fresh
            client.exec_command("pkill -f x11vnc 2>/dev/null; sleep 1")

            # -find auto-detects the active X11 display (:0, :1, etc.)
            start_cmd = (
                f"nohup x11vnc -find -forever -shared "
                f"-rfbport {vnc_port} -nopw -bg "
                f">/tmp/x11vnc.log 2>&1 &"
            )
            _, stdout, stderr = client.exec_command(start_cmd, timeout=10)
            stdout.channel.recv_exit_status()

            # Give x11vnc a moment to bind the port
            import time  # noqa: PLC0415
            time.sleep(2)

            _, stdout, _ = client.exec_command(
                f"ss -tlnp 2>/dev/null | grep -q ':{vnc_port}' && echo ok || echo failed"
            )
            success = stdout.read().decode().strip() == "ok"

            msg = "VNC server started successfully." if success else (
                "x11vnc was launched but the port does not appear to be listening yet. "
                "Check /tmp/x11vnc.log on the remote host for details."
            )
            return success, msg

        except Exception as exc:  # noqa: BLE001
            return False, str(exc)
        finally:
            client.close()
