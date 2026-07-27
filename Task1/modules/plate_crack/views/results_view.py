"""
Results view — professional dashboard with plot cards, KI results,
output files panel, and compact warnings.
"""
from __future__ import annotations
import logging
import os
from datetime import datetime
from typing import List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QCursor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QGroupBox, QScrollArea, QFrame,
    QSplitter, QSizePolicy, QTextEdit,
)

from calculations.models import SIFResult, CrackInputs
from common.dialogs import PlotEnlargeDialog, show_error
from core.theme import C
P = C  # legacy alias

logger = logging.getLogger(__name__)

try:
    import matplotlib
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    _MPL_OK = True
except Exception as _e:
    logger.error("matplotlib unavailable: %s", _e)
    _MPL_OK = False


# ── Plot card ─────────────────────────────────────────────────────────────────

class _PlotCard(QFrame):
    clicked = Signal(object, str)

    def __init__(self, title: str, description: str,
                 figure=None, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._title  = title
        self._figure = figure
        self._description = description
        self.setObjectName("plotCard")
        self.setStyleSheet(
            f"#plotCard {{ background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            "border-radius:10px; }}"
        )
        self.setMinimumSize(320, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(12, 10, 12, 10)
        self._layout.setSpacing(6)
        self._build_header()
        self._canvas_widget = None
        self._set_figure(figure)

    def _build_header(self) -> None:
        row = QHBoxLayout()
        row.setSpacing(6)
        t = QLabel(self._title)
        t.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        t.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        row.addWidget(t)
        row.addStretch()
        zoom = QPushButton("\u26f6")   # ⛶ expand icon
        zoom.setToolTip("Enlarge plot")
        zoom.setFixedSize(26, 26)
        zoom.setStyleSheet(
            f"QPushButton{{background:transparent; border:1px solid {C.BORDER_SOFT};"
            f"border-radius:5px; color:{C.TEXT_SECONDARY}; font-size:13px;}}"
            f"QPushButton:hover{{background:{C.BG_HOVER}; color:{C.TEXT_PRIMARY};}}"
        )
        zoom.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        zoom.clicked.connect(lambda: self.clicked.emit(self._figure, self._title))
        row.addWidget(zoom)
        self._layout.addLayout(row)

    def _set_figure(self, figure) -> None:
        # Remove old canvas
        if self._canvas_widget is not None:
            self._layout.removeWidget(self._canvas_widget)
            self._canvas_widget.deleteLater()
            self._canvas_widget = None

        if _MPL_OK and figure is not None:
            try:
                canvas = FigureCanvas(figure)
                canvas.setMinimumHeight(180)
                canvas.setSizePolicy(QSizePolicy.Policy.Expanding,
                                     QSizePolicy.Policy.Expanding)
                self._layout.addWidget(canvas, 1)
                self._canvas_widget = canvas
                self._figure = figure
                return
            except Exception as exc:
                logger.error("PlotCard canvas error: %s", exc)

        # Placeholder
        ph = QLabel("Run analysis to generate this plot.")
        ph.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ph.setFont(QFont("Segoe UI", 12))
        ph.setStyleSheet(
            f"color:{C.TEXT_SECONDARY}; background:{C.BG_APP};"
            "border-radius:6px; padding:24px; font-size:13px;"
        )
        ph.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._layout.addWidget(ph, 1)
        self._canvas_widget = ph
        self._figure = figure

    def update_figure(self, figure) -> None:
        try:
            self._set_figure(figure)
        except Exception as exc:
            logger.exception("Error updating plot card '%s': %s", self._title, exc)


# ── Results view ──────────────────────────────────────────────────────────────

class ResultsView(QWidget):
    export_csv_requested    = Signal()
    export_report_requested = Signal()
    open_folder_requested   = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._plot_cards: List[_PlotCard] = []
        self._current_result: Optional[SIFResult] = None
        self._output_dir: Optional[str] = None
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        # ── KI result strip ───────────────────────────────────────────────
        strip = QWidget()
        strip.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            "border-radius:10px;"
        )
        strip.setFixedHeight(80)
        sl = QHBoxLayout(strip)
        sl.setContentsMargins(20, 0, 20, 0)
        sl.setSpacing(16)

        # Status badge
        self._status_badge = QLabel("No results yet")
        self._status_badge.setObjectName("statusDraft")
        self._status_badge.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        sl.addWidget(self._status_badge)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.Shape.VLine)
        div.setStyleSheet(f"color:{C.BORDER_SOFT};")
        sl.addWidget(div)

        # KI values
        ki_col = QVBoxLayout()
        ki_col.setSpacing(2)
        self._ki_mm_lbl = QLabel("KI = —")
        self._ki_mm_lbl.setFont(QFont("Segoe UI", 17, QFont.Weight.Bold))
        self._ki_mm_lbl.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        self._ki_m_lbl = QLabel("—")
        self._ki_m_lbl.setFont(QFont("Segoe UI", 12))
        self._ki_m_lbl.setStyleSheet(f"color:{C.TEAL}; background:transparent;")
        ki_col.addWidget(self._ki_mm_lbl)
        ki_col.addWidget(self._ki_m_lbl)
        sl.addLayout(ki_col)
        sl.addStretch()

        self._run_time_lbl = QLabel("")
        self._run_time_lbl.setFont(QFont("Segoe UI", 11))
        self._run_time_lbl.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
        sl.addWidget(self._run_time_lbl)

        root.addWidget(strip)

        # ── Main splitter ─────────────────────────────────────────────────
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("QSplitter::handle{background:#E2E8F0;}")

        # Plot grid
        plot_scroll = QScrollArea()
        plot_scroll.setWidgetResizable(True)
        plot_scroll.setFrameShape(QFrame.Shape.NoFrame)
        plot_scroll.setStyleSheet("background:transparent; border:none;")

        self._plot_container = QWidget()
        self._plot_container.setStyleSheet(f"background:{C.BG_APP};")
        self._plot_grid = QGridLayout(self._plot_container)
        self._plot_grid.setContentsMargins(0, 0, 8, 0)
        self._plot_grid.setSpacing(12)
        plot_scroll.setWidget(self._plot_container)
        splitter.addWidget(plot_scroll)

        # Right panel
        right = QWidget()
        right.setStyleSheet(f"background:{C.BG_APP};")
        right.setMaximumWidth(260)
        right.setMinimumWidth(220)
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 0, 0, 0)
        rl.setSpacing(12)

        # Output files card
        of_card = QWidget()
        of_card.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT}; border-radius:10px;"
        )
        of_lay = QVBoxLayout(of_card)
        of_lay.setContentsMargins(14, 12, 14, 12)
        of_lay.setSpacing(8)

        of_title = QLabel("Output Files")
        of_title.setFont(QFont("Segoe UI", 13, QFont.Weight.DemiBold))
        of_title.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        of_lay.addWidget(of_title)

        self._run_date_lbl = QLabel("—")
        self._run_date_lbl.setFont(QFont("Segoe UI", 11))
        self._run_date_lbl.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
        of_lay.addWidget(self._run_date_lbl)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color:{C.BORDER_SOFT};")
        of_lay.addWidget(sep)

        # Secondary-style action buttons
        _sec_style = (
            f"QPushButton{{background:transparent; color:{C.BLUE};"
            f"border:1px solid {C.BLUE}; border-radius:6px;"
            "padding:5px 10px; font-size:13px; font-weight:500; text-align:left;}}"
            f"QPushButton:hover{{background:{C.BLUE_LIGHT};}}"
            f"QPushButton:disabled{{border-color:{C.BORDER_SOFT}; color:{C.TEXT_DISABLED};}}"
        )

        for txt, sig in [
            ("Open Report",          "export_report_requested"),
            ("Export CSV",           "export_csv_requested"),
        ]:
            b = QPushButton(txt)
            b.setFixedHeight(34)
            b.setStyleSheet(_sec_style)
            b.clicked.connect(lambda checked, s=sig: getattr(self, s).emit())
            of_lay.addWidget(b)

        self._open_folder_btn = QPushButton("Open Output Folder")
        self._open_folder_btn.setFixedHeight(34)
        self._open_folder_btn.setStyleSheet(_sec_style)
        self._open_folder_btn.clicked.connect(
            lambda: self.open_folder_requested.emit(self._output_dir or ""))
        of_lay.addWidget(self._open_folder_btn)

        copy_btn = QPushButton("Copy Results")
        copy_btn.setFixedHeight(34)
        copy_btn.setStyleSheet(_sec_style)
        copy_btn.clicked.connect(self._copy_results)
        of_lay.addWidget(copy_btn)

        rl.addWidget(of_card)

        # Warnings card
        warn_card = QWidget()
        warn_card.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT}; border-radius:10px;"
        )
        wl = QVBoxLayout(warn_card)
        wl.setContentsMargins(14, 12, 14, 12)
        wl.setSpacing(6)

        wt = QLabel("Warnings & Notes")
        wt.setFont(QFont("Segoe UI", 13, QFont.Weight.DemiBold))
        wt.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        wl.addWidget(wt)

        self._warn_display = QTextEdit()
        self._warn_display.setReadOnly(True)
        self._warn_display.setFont(QFont("Segoe UI", 12))
        self._warn_display.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:none; color:{C.TEXT_PRIMARY};"
        )
        self._warn_display.setMinimumHeight(80)
        wl.addWidget(self._warn_display)
        rl.addWidget(warn_card)
        rl.addStretch()

        splitter.addWidget(right)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        root.addWidget(splitter, 1)

        self._init_plot_cards()

    def _init_plot_cards(self) -> None:
        defs = [
            ("Geometry Schematic",   "Crack geometry with labelled dimensions."),
            ("Stress Distribution",  "Applied stress through plate thickness."),
            ("KI Along Crack Front", "KI variation at parametric angle \u03c6."),
            ("KI Sensitivity",       "KI sensitivity to crack depth a."),
            ("Results Summary",      "Key inputs and results in tabular form."),
        ]
        for i, (title, desc) in enumerate(defs):
            card = _PlotCard(title, desc, figure=None)
            card.clicked.connect(self._on_card_clicked)
            row, col = divmod(i, 2)
            self._plot_grid.addWidget(card, row, col)
            self._plot_cards.append(card)
        self._plot_grid.setColumnStretch(0, 1)
        self._plot_grid.setColumnStretch(1, 1)

    # ── Public API ────────────────────────────────────────────────────────────

    def display_result(self, result: SIFResult, inputs: CrackInputs,
                       plots: dict, output_dir: Optional[str] = None) -> None:
        try:
            self._current_result = result
            self._output_dir = output_dir
            self._update_strip(result)
            self._update_cards(plots)
            self._update_warnings(result)
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._run_date_lbl.setText(ts)
            self._run_time_lbl.setText(ts)
        except Exception as exc:
            logger.exception("Error displaying result: %s", exc)
            show_error(self, "Display Error",
                       "An error occurred while displaying results.", exc)

    def clear(self) -> None:
        try:
            self._status_badge.setText("No results yet")
            self._status_badge.setObjectName("statusDraft")
            self._ki_mm_lbl.setText("KI = —")
            self._ki_m_lbl.setText("—")
            self._run_date_lbl.setText("—")
            self._run_time_lbl.setText("")
            self._warn_display.clear()
            for card in self._plot_cards:
                card.update_figure(None)
            self._refresh_badge()
        except Exception as exc:
            logger.exception("Error clearing results: %s", exc)

    def get_current_result(self) -> Optional[SIFResult]:
        return self._current_result

    # ── Private helpers ───────────────────────────────────────────────────────

    def _update_strip(self, result: SIFResult) -> None:
        if result.calculated:
            self._status_badge.setText("Completed")
            self._status_badge.setObjectName("statusCompleted")
            self._ki_mm_lbl.setText(f"KI = {result.ki_display_mpa_sqrt_mm()}")
            self._ki_m_lbl.setText(result.ki_display_mpa_sqrt_m())
        elif not result.verified_data_available:
            self._status_badge.setText("Data Not Configured")
            self._status_badge.setObjectName("statusWarning")
            self._ki_mm_lbl.setText("KI = — (verified data not installed)")
            self._ki_m_lbl.setText("—")
        else:
            self._status_badge.setText("Calculation Error")
            self._status_badge.setObjectName("statusError")
            self._ki_mm_lbl.setText("KI = —")
            self._ki_m_lbl.setText("—")
        self._refresh_badge()

    def _refresh_badge(self) -> None:
        self._status_badge.style().unpolish(self._status_badge)
        self._status_badge.style().polish(self._status_badge)

    def _update_cards(self, plots: dict) -> None:
        keys = ["geometry", "stress", "ki_front", "sensitivity", "summary"]
        for card, key in zip(self._plot_cards, keys):
            try:
                card.update_figure(plots.get(key))
            except Exception as exc:
                logger.error("Error updating card '%s': %s", key, exc)

    def _update_warnings(self, result: SIFResult) -> None:
        parts = []
        if not result.verified_data_available:
            parts.append(
                f'<p style="color:{C.WARNING}; font-weight:600; margin:0 0 4px 0;">'
                f'{result.status_message}</p>'
            )
        if result.validation_result:
            for m in result.validation_result.warnings:
                parts.append(
                    f'<p style="color:{C.WARNING}; margin:0 0 2px 0;">'
                    f'&#9888; [{m.field}] {m.message}</p>'
                )
        for note in result.calculation_notes:
            col = C.ERROR if "OUT OF RANGE" in note else C.TEXT_SECONDARY
            parts.append(f'<p style="color:{col}; margin:0 0 2px 0;">{note}</p>')

        # Task 4: KPSCL2 approximation badge — shown whenever this solution is used
        from calculations.models import SolutionID
        if result.solution_id == SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY:
            parts.insert(0,
                f'<p style="background:{C.WARNING_BG}; color:{C.WARNING}; '
                f'border:1px solid {C.WARNING_BORDER}; border-radius:4px; '
                f'padding:4px 8px; margin:0 0 6px 0; font-weight:600;">'
                f'&#9888; APPROXIMATION: This solver uses the simplified leading-term '
                f'Bueckner weight function, not the full weight function from '
                f'&#167;9B.14.3. Results are indicative only &mdash; '
                f'do not use for final assessment without independent verification.'
                f'</p>'
            )

        if not parts:
            parts.append(
                f'<p style="color:{C.SUCCESS}; margin:0;">&#10003; No warnings.</p>'
            )
        self._warn_display.setHtml(
            f'<div style="font-family:Segoe UI; font-size:12px; padding:2px;">'
            + "".join(parts) + "</div>"
        )

    def _on_card_clicked(self, figure, title: str) -> None:
        try:
            if figure is None:
                return
            dlg = PlotEnlargeDialog(self, figure, title)
            dlg.exec()
        except Exception as exc:
            logger.exception("Error opening enlarged plot: %s", exc)
            show_error(self, "Plot Error", "Could not open enlarged plot.", exc)

    def _copy_results(self) -> None:
        try:
            from PySide6.QtWidgets import QApplication
            r = self._current_result
            if not r:
                return
            lines = [
                "Pythagoras Professional — Results",
                f"Solution:     {r.solution_name}",
                f"KI (MPa\u221amm): {r.ki_display_mpa_sqrt_mm()}",
                f"KI (MPa\u221am):  {r.ki_display_mpa_sqrt_m()}",
                f"Status:       {r.status_message}",
            ]
            if r.reference:
                lines.append(f"Reference:    {r.reference}")
            if r.geometry_ratios:
                for k, v in r.geometry_ratios.as_display_dict().items():
                    lines.append(f"{k}: {v}")
            QApplication.clipboard().setText("\n".join(lines))
        except Exception as exc:
            logger.exception("Copy results error: %s", exc)
