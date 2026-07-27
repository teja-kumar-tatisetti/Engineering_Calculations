"""
Pythagoras Professional — Plate Crack SIF Calculator
Entry point with top-level exception handling.

Run with:
    python app.py
"""
from __future__ import annotations
import logging
import os
import sys
import traceback

# ── Bootstrap logging before any imports that use it ────────────────────────
os.makedirs(os.path.join(os.path.dirname(__file__), "logs"), exist_ok=True)
from core.logger import setup_logging
setup_logging()
logger = logging.getLogger(__name__)


def _fatal_dialog(message: str, detail: str = "") -> None:
    """Show a startup-fatal error even without a running QApplication."""
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
        app = QApplication.instance() or QApplication(sys.argv)
        box = QMessageBox()
        box.setWindowTitle("Pythagoras Professional — Startup Error")
        box.setIcon(QMessageBox.Icon.Critical)
        box.setText(message)
        if detail:
            box.setDetailedText(detail)
        box.exec()
    except Exception:
        print(f"FATAL: {message}", file=sys.stderr)
        if detail:
            print(detail, file=sys.stderr)


def main() -> int:
    try:
        # ── PySide6 import check ─────────────────────────────────────────
        try:
            from PySide6.QtWidgets import QApplication
            from PySide6.QtCore import Qt
        except ImportError as exc:
            _fatal_dialog(
                "PySide6 is not installed.\n\n"
                "Install it with:\n    pip install PySide6",
                str(exc),
            )
            return 1

        # ── Set matplotlib Qt backend BEFORE any plotting import ─────────
        try:
            import matplotlib
            matplotlib.use("QtAgg")
        except Exception as exc:
            logger.warning("Could not set matplotlib QtAgg backend: %s", exc)

        # ── Create QApplication ──────────────────────────────────────────
        app = QApplication(sys.argv)
        app.setApplicationName("Pythagoras Professional")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("Engineering Consultant Services")

        # ── High-DPI ─────────────────────────────────────────────────────
        try:
            # Must be set before QApplication is created in Qt6; harmless here
            os.environ.setdefault("QT_SCALE_FACTOR", "1")
        except Exception:
            pass

        # ── Load settings ────────────────────────────────────────────────
        try:
            from core.settings import get_settings
            settings = get_settings()
        except Exception as exc:
            logger.exception("Settings load failed: %s", exc)
            settings = None

        # ── Apply stylesheet ─────────────────────────────────────────────
        try:
            from core.theme import build_stylesheet, ThemeMode, set_mode
            mode = ThemeMode.DARK if (
                settings and settings.theme == "dark"
            ) else ThemeMode.LIGHT
            set_mode(mode)
            app.setStyleSheet(build_stylesheet(mode))
        except Exception as exc:
            logger.warning("Stylesheet failed to apply: %s", exc)

        # ── Register modules ─────────────────────────────────────────────
        try:
            from core.registry import register_builtin_modules
            register_builtin_modules()
        except Exception as exc:
            logger.exception("Module registration failed: %s", exc)
            _fatal_dialog(
                "Failed to register analysis modules.\n"
                "The application may not function correctly.",
                traceback.format_exc(),
            )

        # ── Create main window ────────────────────────────────────────────
        try:
            from main_window import MainWindow
            window = MainWindow()
        except Exception as exc:
            logger.exception("Main window creation failed: %s", exc)
            _fatal_dialog(
                "An unexpected error occurred during startup.\n\n"
                "An unexpected error occurred. Your application is still safe.\n"
                "Please check the input or restart the app.",
                traceback.format_exc(),
            )
            return 1

        # ── Install global exception hook ─────────────────────────────────
        def _excepthook(exc_type, exc_value, exc_tb):
            if issubclass(exc_type, KeyboardInterrupt):
                sys.__excepthook__(exc_type, exc_value, exc_tb)
                return
            detail = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
            logger.error("Unhandled exception:\n%s", detail)
            try:
                from common.dialogs import ErrorDialog
                dlg = ErrorDialog(
                    None,
                    "Unexpected Error",
                    "An unexpected error occurred. Your application is still safe.\n"
                    "Please check the input or restart the app.",
                    detail,
                    "error",
                )
                dlg.exec()
            except Exception:
                print(f"UNHANDLED EXCEPTION:\n{detail}", file=sys.stderr)

        sys.excepthook = _excepthook

        window.show()
        logger.info("Pythagoras Professional started successfully.")
        return app.exec()

    except Exception as exc:
        detail = traceback.format_exc()
        logger.exception("Fatal startup error: %s", exc)
        _fatal_dialog(
            "A fatal error occurred during startup.\n\n"
            "An unexpected error occurred. Your application is still safe.\n"
            "Please check logs/app.log for details.",
            detail,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
