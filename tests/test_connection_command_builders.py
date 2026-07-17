"""Tests for app.services.connection_service.ConnectionService command builders."""

import json
from unittest.mock import MagicMock, patch

import pytest

from app.models.system_entry import SystemEntry
from app.services.connection_service import ConnectionService


def _make_entry(
    hostname="192.168.1.100",
    port=None,
    username="admin",
    display_prefs=None,
    advanced_flags=None,
):
    """Create a SystemEntry with the given values."""
    entry = SystemEntry()
    entry.hostname = hostname
    entry.port = port
    entry.username = username
    entry.display_preferences = json.dumps(display_prefs) if display_prefs else None
    entry.advanced_flags = json.dumps(advanced_flags) if advanced_flags else None
    return entry


def _make_service(binary="/usr/bin/xfreerdp", version=2):
    """Create a ConnectionService with mocked detector and credential service."""
    detector = MagicMock()
    detector.get_binary.return_value = binary
    detector.get_version.return_value = version
    cred_service = MagicMock()
    return ConnectionService(detector, cred_service)


class TestBuildRdpCommand:
    def test_build_rdp_command_v2(self):
        service = _make_service(version=2)
        entry = _make_entry()
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)

        assert cmd[0] == "/usr/bin/xfreerdp"
        assert "/v:192.168.1.100" in cmd
        assert "/u:admin" in cmd
        assert "/p:secret" in cmd
        assert "/cert-ignore" in cmd
        assert "/cert:ignore" not in cmd
        assert "/sec:nla" in cmd

    def test_build_rdp_command_v3(self):
        service = _make_service(version=3)
        entry = _make_entry()
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)

        assert "/cert:ignore" in cmd
        assert "/cert-ignore" not in cmd

    def test_build_rdp_command_fullscreen(self):
        service = _make_service()
        entry = _make_entry(display_prefs={"fullscreen": True})
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)
        assert "/f" in cmd

    def test_build_rdp_command_no_fullscreen(self):
        service = _make_service()
        entry = _make_entry(display_prefs={"fullscreen": False})
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)
        assert "/f" not in cmd

    def test_build_rdp_command_dynamic_resolution(self):
        service = _make_service()
        entry = _make_entry(display_prefs={"dynamic_resize": True})
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)
        assert "/dynamic-resolution" in cmd

    def test_build_rdp_command_multimon(self):
        service = _make_service()
        entry = _make_entry(display_prefs={"multi_monitor": True})
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)
        assert "/multimon" in cmd

    def test_build_rdp_command_custom_port(self):
        service = _make_service()
        entry = _make_entry(port=3390)
        cmd = service.build_rdp_command(entry, "secret", 1920, 1080)
        assert "/v:192.168.1.100:3390" in cmd


class TestBuildSshCommand:
    @patch("app.services.connection_service.find_terminal", return_value="gnome-terminal")
    @patch("app.services.connection_service.build_terminal_ssh_command")
    def test_build_ssh_command(self, mock_build, mock_find):
        mock_build.return_value = [
            "gnome-terminal", "--", "ssh", "-l", "admin", "-p", "22", "192.168.1.100"
        ]
        service = _make_service()
        entry = _make_entry()
        cmd = service.build_ssh_command(entry)

        assert cmd[0] == "gnome-terminal"
        assert "--" in cmd
        assert "ssh" in cmd
        mock_find.assert_called_once()
        mock_build.assert_called_once_with("gnome-terminal", "admin", "192.168.1.100", 22)


class TestBuildVncCommand:
    def test_build_vnc_command_raises(self):
        service = _make_service()
        entry = _make_entry()
        with pytest.raises(NotImplementedError):
            service.build_vnc_command(entry)
