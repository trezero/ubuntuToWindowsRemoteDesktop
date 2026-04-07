"""Input validation helpers for system entry fields."""

import re


def validate_hostname(value: str) -> str | None:
    """Validate a hostname or IP address.

    Returns an error message string, or None if valid.
    """
    if not value or not value.strip():
        return "Hostname cannot be empty."
    stripped = value.strip()
    if " " in stripped:
        return "Hostname must not contain spaces."
    # Allow alphanumeric, dots, hyphens, colons (IPv6)
    if not re.match(r"^[a-zA-Z0-9.\-:]+$", stripped):
        return "Hostname contains invalid characters."
    return None


def validate_port(value: str) -> str | None:
    """Validate a port number string.

    Returns an error message string, or None if valid.
    """
    if not value or not value.strip():
        return "Port cannot be empty."
    stripped = value.strip()
    if not stripped.isdigit():
        return "Port must be a numeric value."
    port_num = int(stripped)
    if port_num < 1 or port_num > 65535:
        return "Port must be between 1 and 65535."
    return None


def validate_friendly_name(value: str) -> str | None:
    """Validate a friendly display name.

    Returns an error message string, or None if valid.
    """
    if not value or not value.strip():
        return "Friendly name cannot be empty."
    return None


def validate_username(value: str) -> str | None:
    """Validate a username.

    Returns an error message string, or None if valid.
    """
    if not value or not value.strip():
        return "Username cannot be empty."
    return None
