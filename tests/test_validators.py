"""Tests for app.utils.validators."""

import pytest

from app.utils.validators import (
    validate_hostname,
    validate_port,
    validate_friendly_name,
    validate_username,
)


# ── validate_hostname ──────────────────────────────────────────────


class TestValidateHostname:
    @pytest.mark.parametrize("value", [
        "192.168.1.1",
        "10.0.0.1",
        "my-server.example.com",
        "localhost",
        "HOST-NAME",
    ])
    def test_validate_hostname_valid(self, value):
        assert validate_hostname(value) is None

    @pytest.mark.parametrize("value, expected_substr", [
        ("", "empty"),
        ("   ", "empty"),
        ("host name", "spaces"),
        ("host@name", "invalid characters"),
        ("host!name", "invalid characters"),
    ])
    def test_validate_hostname_invalid(self, value, expected_substr):
        result = validate_hostname(value)
        assert result is not None
        assert expected_substr.lower() in result.lower()


# ── validate_port ──────────────────────────────────────────────────


class TestValidatePort:
    @pytest.mark.parametrize("value", [
        "22",
        "3389",
        "65535",
        "1",
    ])
    def test_validate_port_valid(self, value):
        assert validate_port(value) is None

    def test_validate_port_valid_string_22(self):
        assert validate_port("22") is None

    @pytest.mark.parametrize("value, expected_substr", [
        ("0", "between"),
        ("-1", "numeric"),
        ("65536", "between"),
        ("abc", "numeric"),
        ("", "empty"),
    ])
    def test_validate_port_invalid(self, value, expected_substr):
        result = validate_port(value)
        assert result is not None
        assert expected_substr.lower() in result.lower()


# ── validate_friendly_name ─────────────────────────────────────────


class TestValidateFriendlyName:
    @pytest.mark.parametrize("value", [
        "My Server",
        "prod-01",
        "a",
    ])
    def test_validate_friendly_name_valid(self, value):
        assert validate_friendly_name(value) is None

    @pytest.mark.parametrize("value", [
        "",
        "   ",
    ])
    def test_validate_friendly_name_invalid(self, value):
        result = validate_friendly_name(value)
        assert result is not None
        assert "empty" in result.lower()


# ── validate_username ──────────────────────────────────────────────


class TestValidateUsername:
    @pytest.mark.parametrize("value", [
        "admin",
        "user@domain",
        "a",
    ])
    def test_validate_username_valid(self, value):
        assert validate_username(value) is None

    @pytest.mark.parametrize("value", [
        "",
        "   ",
    ])
    def test_validate_username_invalid(self, value):
        result = validate_username(value)
        assert result is not None
        assert "empty" in result.lower()
