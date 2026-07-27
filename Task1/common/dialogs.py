"""
Reusable professional dialogs for Pythagoras Professional.
All dialogs are self-contained and never raise unhandled exceptions.
"""
from __future__ import annotations
import logging
import os
import traceback
from typing import Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
    QMessageBox, QPushButton, QScrollArea, QSizePolicy,
    QTextEdit, QVBoxLayout, QWidget, QFrame,
)

from core.theme import C as P

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Generic error dialog with optional Details expander
# ---------------------------------------------------------------------------

class ErrorDialog(QDialog):
    """
    Friendly error dialog.
    Shows a short message; a 'Details' button expands a technical pane.
    Never shows raw traceback by default.
    """
    def __init__(self, parent: Optional[QWidget], title: str,
                 message: str, detail: str = "",
                 severity: str = "error"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(440)
        self.setModal(True)
        self._detail = detail
        self._detail_visible = False
        self._build(message, detail, severity)

    def _build(self, message: str, detail: str, severity: str) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        # Icon + message row
        row = QHBoxLayout()
        icon_map = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}
        icon_lbl = QLabel(icon_map.get(severity, "❌"))
        icon_lbl.setFont(QFont("Segoe UI", 24))
        row.addWidget(icon_lbl)
        row.addSpacing(10)

        msg_lbl = QLabel(message)
        msg_lbl.setWordWrap(True)
        msg_lbl.setFont(QFont("Segoe UI", 12))
        row.addWidget(msg_lbl, 1)
        layout.addLayout(row)

        # Detail pane (hidden initially)
        self._detail_widget = QWidget()
        detail_layout = QVBoxLayout(self._detail_widget)
        detail_layout.setContentsMargins(0, 0, 0, 0)
        detail_lbl = QLabel("Technical Details:")
        detail_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        detail_layout.addWidget(detail_lbl)
        self._detail_text = QTextEdit()
        self._detail_text.setReadOnly(True)
        self._detail_text.setPlainText(detail)
        self._detail_text.setFont(QFont("Consolas", 9))
        self._detail_text.setFixedHeight(160)
        detail_layout.addWidget(self._detail_text)
        self._detail_widget.setVisible(False)
        layout.addWidget(self._detail_widget)

        # Buttons
        btn_row = QHBoxLayout()
        if detail:
            self._detail_btn = QPushButton("▶ Details")
            self._detail_btn.setObjectName("secondaryBtn")
            self._detail_btn.setFixedWidth(100)
            self._detail_btn.clicked.connect(self._toggle_detail)
            btn_row.addWidget(self._detail_btn)
        btn_row.addStretch()
        ok_btn = QPushButton("OK")
        ok_btn.setFixedWidth(90)
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        btn_row.addWidget(ok_btn)
        layout.addLayout(btn_row)

    def _toggle_detail(self) -> None:
        self._detail_visible = not self._detail_visible
        self._detail_widget.setVisible(self._detail_visible)
        self._detail_btn.setText(
            "▼ Details" if self._detail_visible else "▶ Details"
        )
        self.adjustSize()


def show_error(parent, title: str, message: str, exc: Exception = None) -> None:
    detail = traceback.format_exc() if exc else ""
    try:
        dlg = ErrorDialog(parent, title, message, detail, "error")
        dlg.exec()
    except Exception:
        # Ultimate fallback
        QMessageBox.critical(parent, title, message)


def show_warning(parent, title: str, message: str) -> None:
    try:
        dlg = ErrorDialog(parent, title, message, "", "warning")
        dlg.exec()
    except Exception:
        QMessageBox.warning(parent, title, message)


def show_info(parent, title: str, message: str) -> None:
    try:
        dlg = ErrorDialog(parent, title, message, "", "info")
        dlg.exec()
    except Exception:
        QMessageBox.information(parent, title, message)


# ---------------------------------------------------------------------------
# Confirmation dialog
# ---------------------------------------------------------------------------

def confirm(parent, title: str, message: str,
            ok_label: str = "OK", cancel_label: str = "Cancel") -> bool:
    try:
        dlg = QMessageBox(parent)
        dlg.setWindowTitle(title)
        dlg.setText(message)
        dlg.setIcon(QMessageBox.Icon.Question)
        dlg.setStandardButtons(
            QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel
        )
        dlg.button(QMessageBox.StandardButton.Ok).setText(ok_label)
        dlg.button(QMessageBox.StandardButton.Cancel).setText(cancel_label)
        return dlg.exec() == QMessageBox.StandardButton.Ok
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Unsaved changes guard
# ---------------------------------------------------------------------------

def confirm_discard_changes(parent) -> bool:
    """Return True if the user confirms discarding unsaved changes."""
    return confirm(
        parent,
        "Unsaved Changes",
        "This project has unsaved changes.\n\nDiscard changes and continue?",
        ok_label="Discard Changes",
        cancel_label="Go Back",
    )


# ---------------------------------------------------------------------------
# Full-screen plot dialog
# ---------------------------------------------------------------------------

class PlotEnlargeDialog(QDialog):
    """
    Full-screen dialog to display an enlarged matplotlib figure.
    Provides zoom, pan, reset, save image, and copy-image buttons.
    """
    def __init__(self, parent, figure, title: str = "Plot"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(900, 650)
        self.setModal(True)
        self._fig = figure
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Toolbar + canvas
        try:
            import matplotlib
            matplotlib.use("Qt5Agg")
            from matplotlib.backends.backend_qt5agg import (
                FigureCanvasQTAgg as FigureCanvas,
                NavigationToolbar2QT as NavigationToolbar,
            )
            canvas = FigureCanvas(self._fig)
            toolbar = NavigationToolbar(canvas, self)
            layout.addWidget(toolbar)
            layout.addWidget(canvas)
        except Exception as exc:
            logger.error("PlotEnlargeDialog: cannot embed canvas: %s", exc)
            layout.addWidget(QLabel(f"Plot unavailable:\n{exc}"))

        # Close button
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setFixedWidth(100)
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)


# ---------------------------------------------------------------------------
# About dialog
# ---------------------------------------------------------------------------

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About Pythagoras Professional")
        self.setFixedSize(480, 320)
        self.setModal(True)
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 20)
        layout.setSpacing(10)

        title = QLabel("Pythagoras Professional")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {P.NAVY};")
        layout.addWidget(title)

        layout.addWidget(QLabel("Engineering Consultant Services"))
        layout.addWidget(QLabel("Plate Crack SIF Calculator  |  v1.0.0"))

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {P.MID_GRAY};")
        layout.addWidget(sep)

        layout.addWidget(QLabel(
            "⚠  Educational use only.\n"
            "All results must be independently verified by a qualified\n"
            "engineer before use in any engineering decision.\n"
            "This tool does not constitute a certified fitness-for-service\n"
            "assessment."
        ))

        layout.addStretch()
        ok_btn = QPushButton("OK")
        ok_btn.setFixedWidth(90)
        ok_btn.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(ok_btn)
        layout.addLayout(row)
