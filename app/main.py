"""Entry point for RemoteDesk Manager."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# Ensure the project root is on sys.path so that `app` is importable
# when running as `python app/main.py`.
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from app import __version__
from app.config import APP_NAME, LOG_PATH, DATA_DIR


def _setup_logging() -> None:
    """Configure logging to stderr (INFO) and to a rotating log file (DEBUG)."""
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Console handler — INFO and above
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.INFO)
    console_fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler.setFormatter(console_fmt)
    root_logger.addHandler(console_handler)

    # File handler — DEBUG and above
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)
    root_logger.addHandler(file_handler)


def _parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=APP_NAME)
    parser.add_argument(
        "--version",
        action="version",
        version=f"RemoteDesk Manager v{__version__}",
    )
    return parser.parse_args()


def main() -> None:
    """Application entry point."""
    _parse_args()
    _setup_logging()

    logger = logging.getLogger(__name__)
    logger.info("Starting %s v%s", APP_NAME, __version__)

    # --- Database ----------------------------------------------------------
    from app.db.init_db import init_db

    init_db()
    logger.info("Database initialised")

    # --- Qt Application ----------------------------------------------------
    from PySide6.QtWidgets import QApplication, QMessageBox
    from PySide6.QtGui import QIcon

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setOrganizationName("RemoteDesk")

    # Application icon
    icon_dir = Path(__file__).resolve().parent.parent / "assets"
    icon_svg = icon_dir / "icon.svg"
    icon_png = icon_dir / "icon.png"
    if icon_svg.exists():
        app.setWindowIcon(QIcon(str(icon_svg)))
    elif icon_png.exists():
        app.setWindowIcon(QIcon(str(icon_png)))

    # --- Keyring validation ------------------------------------------------
    from app.services.credential_service import CredentialService

    credential_service = CredentialService()
    is_secure, backend_name = credential_service.validate_backend()
    logger.info("Keyring backend: %s (secure=%s)", backend_name, is_secure)

    if not is_secure:
        QMessageBox.critical(
            None,
            "Insecure Keyring Backend",
            f"The active keyring backend ({backend_name}) stores passwords "
            "in plain text.\n\n"
            "Please install and configure a secure backend such as "
            "gnome-keyring or KWallet before running this application.",
        )
        sys.exit(1)

    # --- FreeRDP detection -------------------------------------------------
    from app.services.freerdp_detector import FreerdpDetector

    freerdp_detector = FreerdpDetector()
    freerdp_path, freerdp_version = freerdp_detector.detect()
    if freerdp_path:
        logger.info(
            "FreeRDP detected: %s (version %s)", freerdp_path, freerdp_version
        )
    else:
        logger.warning("FreeRDP not found — RDP connections will be unavailable")

    # --- Services ----------------------------------------------------------
    from app.services.connection_service import ConnectionService
    from app.services.dependency_service import DependencyService
    from app.services.settings_service import SettingsService
    from app.services.vnc_setup_service import VncSetupService
    from app.db.session import get_session

    connection_service = ConnectionService(freerdp_detector, credential_service)
    dependency_service = DependencyService()
    settings_service = SettingsService()
    vnc_setup_service = VncSetupService()
    db_session = get_session()

    # --- Main window -------------------------------------------------------
    from app.ui.main_window import MainWindow

    window = MainWindow(
        credential_service,
        connection_service,
        freerdp_detector,
        dependency_service,
        settings_service,
        vnc_setup_service,
        db_session,
    )
    window.show()
    logger.info("Main window displayed")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
