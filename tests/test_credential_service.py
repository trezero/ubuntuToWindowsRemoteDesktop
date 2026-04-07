"""Tests for app.services.credential_service.CredentialService."""

from unittest.mock import MagicMock, patch

from app.services.credential_service import CredentialService


KEYRING_SERVICE = "remotedesk-manager"


class TestValidateBackend:
    @patch("app.services.credential_service.keyring")
    def test_validate_backend_secure(self, mock_keyring):
        backend = MagicMock()
        type(backend).__name__ = "SecretServiceKeyring"
        mock_keyring.get_keyring.return_value = backend

        svc = CredentialService()
        is_secure, name = svc.validate_backend()

        assert is_secure is True
        assert name == "SecretServiceKeyring"

    @patch("app.services.credential_service.keyring")
    def test_validate_backend_insecure(self, mock_keyring):
        backend = MagicMock()
        type(backend).__name__ = "PlaintextKeyring"
        mock_keyring.get_keyring.return_value = backend

        svc = CredentialService()
        is_secure, name = svc.validate_backend()

        assert is_secure is False
        assert name == "PlaintextKeyring"


class TestPasswordOperations:
    @patch("app.services.credential_service.keyring")
    def test_set_and_get_password(self, mock_keyring):
        mock_keyring.get_password.return_value = "my_secret"

        svc = CredentialService()
        svc.set_password(42, "my_secret")
        result = svc.get_password(42)

        mock_keyring.set_password.assert_called_once_with(
            KEYRING_SERVICE, "42", "my_secret"
        )
        mock_keyring.get_password.assert_called_once_with(
            KEYRING_SERVICE, "42"
        )
        assert result == "my_secret"

    @patch("app.services.credential_service.keyring")
    def test_delete_password(self, mock_keyring):
        svc = CredentialService()
        svc.delete_password(42)

        mock_keyring.delete_password.assert_called_once_with(
            KEYRING_SERVICE, "42"
        )

    @patch("app.services.credential_service.keyring")
    def test_delete_password_not_found(self, mock_keyring):
        from keyring.errors import PasswordDeleteError

        mock_keyring.delete_password.side_effect = PasswordDeleteError("not found")

        svc = CredentialService()
        # Should not raise
        svc.delete_password(99)
