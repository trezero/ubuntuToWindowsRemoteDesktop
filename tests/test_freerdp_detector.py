"""Tests for app.services.freerdp_detector.FreerdpDetector."""

from unittest.mock import MagicMock, patch

from app.services.freerdp_detector import FreerdpDetector


class TestFreerdpDetector:
    @patch("app.services.freerdp_detector.subprocess.run")
    @patch("app.services.freerdp_detector.shutil.which")
    def test_detect_xfreerdp_v2(self, mock_which, mock_run):
        mock_which.side_effect = lambda cmd: (
            "/usr/bin/xfreerdp" if cmd == "xfreerdp" else None
        )
        mock_run.return_value = MagicMock(
            stdout="This is FreeRDP version 2.6.1\n", stderr=""
        )

        detector = FreerdpDetector()
        binary, version = detector.detect()

        assert binary == "/usr/bin/xfreerdp"
        assert version == 2

    @patch("app.services.freerdp_detector.subprocess.run")
    @patch("app.services.freerdp_detector.shutil.which")
    def test_detect_xfreerdp_v3(self, mock_which, mock_run):
        mock_which.side_effect = lambda cmd: (
            "/usr/bin/xfreerdp3" if cmd == "xfreerdp3" else None
        )
        mock_run.return_value = MagicMock(
            stdout="This is FreeRDP version 3.0.0\n", stderr=""
        )

        detector = FreerdpDetector()
        binary, version = detector.detect()

        assert binary == "/usr/bin/xfreerdp3"
        assert version == 3

    @patch("app.services.freerdp_detector.shutil.which", return_value=None)
    def test_detect_none(self, mock_which):
        detector = FreerdpDetector()
        binary, version = detector.detect()

        assert binary is None
        assert version is None

    @patch("app.services.freerdp_detector.subprocess.run")
    @patch("app.services.freerdp_detector.shutil.which")
    def test_caching(self, mock_which, mock_run):
        mock_which.side_effect = lambda cmd: (
            "/usr/bin/xfreerdp" if cmd == "xfreerdp" else None
        )
        mock_run.return_value = MagicMock(
            stdout="FreeRDP version 2.6.1\n", stderr=""
        )

        detector = FreerdpDetector()
        result1 = detector.detect()
        result2 = detector.detect()

        assert result1 == result2
        # subprocess.run should only be called once due to caching
        mock_run.assert_called_once()
