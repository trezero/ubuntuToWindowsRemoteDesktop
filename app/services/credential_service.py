"""Credential management using the system keyring."""

import keyring
from keyring.errors import PasswordDeleteError

from app.config import KEYRING_SERVICE


class CredentialService:
    """Manages credentials stored in the system keyring."""

    def validate_backend(self) -> tuple[bool, str]:
        """Check the active keyring backend.

        Returns:
            A tuple of (is_secure, backend_name). The backend is considered
            insecure if its type name contains 'Plaintext'.
        """
        backend = keyring.get_keyring()
        backend_name = type(backend).__name__
        is_secure = "Plaintext" not in backend_name
        return is_secure, backend_name

    def get_password(self, system_id: int) -> str | None:
        """Retrieve a stored password for the given system.

        Args:
            system_id: The database ID of the system entry.

        Returns:
            The password string, or None if not found.
        """
        return keyring.get_password(KEYRING_SERVICE, str(system_id))

    def set_password(self, system_id: int, password: str) -> None:
        """Store a password for the given system.

        Args:
            system_id: The database ID of the system entry.
            password: The password to store.
        """
        keyring.set_password(KEYRING_SERVICE, str(system_id), password)

    def delete_password(self, system_id: int) -> None:
        """Delete a stored password for the given system.

        Errors are silently ignored (e.g. if no password was stored).

        Args:
            system_id: The database ID of the system entry.
        """
        try:
            keyring.delete_password(KEYRING_SERVICE, str(system_id))
        except (PasswordDeleteError, Exception):  # noqa: BLE001
            pass
