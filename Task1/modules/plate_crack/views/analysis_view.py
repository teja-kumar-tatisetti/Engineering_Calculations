"""
Analysis module shell for Plate Crack SIF.
Provides the full workflow: menu bar, toolbar, status badge, tabbed
Input → Run Analysis → Results pages, and all project/export actions.
"""
from __future__ import annotations
import json
import logging
import os
import traceback
from datetime import datetime
from typing import Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QAction, QFont, QKeySequence, QIcon
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QSizePolicy,
    QStackedWidget, QStatusBar, QTabWidget,
    QToolBar, QVBoxLayout, QWidget,
)

from calculations.engine import get_engine
from calculations.models import (
    SOLUTION_DISPLAY_NAMES, CrackInputs, SIFResult,
)
from calculations.validator import validate_inputs
from common.dialogs import (
    AboutDialog, ErrorDialog, confirm, confirm_discard_changes,
    show_error, show_info, show_warning,
)
from common.exports import export_csv, export_html_report
from common.project import Project
from core.settings import get_settings
from core.theme import C
P = C  # legacy alias
from modules.plate_crack.plotting import (
    geometry_figure, ki_front_figure, save_figure,
    sensitivity_figure, stress_figure, summary_table_figure,
)
from modules.plate_crack.views.input_view import InputView
from modules.plate_crack.views.results_view import ResultsView

logger = logging.getLogger(__name__)


# ── Status badge names map ───────────────────────────────────────────────────
_STATUS_OBJECTS = {
    "Draft":         "statusDraft",
    "Input Invalid": "statusInvalid",
    "Ready to Run":  "statusReady",
    "Running…":      "statusRunning",
    "Completed":     "statusCompleted",
    "Warning":       "statusWarning",
    "Error":         "statusError",
}


class PlatecrackAnalysisView(QWidget):
    """
    Self-contained analysis module widget.
    Embedded inside the main window's central stack.
    """
    project_saved   = Signal(str)   # path
    request_home    = Signal()

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._project: Optional[Project] = None
        self._last_result: Optional[SIFResult] = None
        self._output_dir:  Optional[str] = None
        self._autosave_timer = QTimer(self)
        self._autosave_timer.timeout.connect(self._autosave)
        self._build_ui()
        self._new_project()

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Menu bar row
        root.addWidget(self._build_menu_bar())

        # Toolbar
        root.addWidget(self._build_toolbar())

        # Title + status strip
        root.addWidget(self._build_title_bar())

        # Tab pages
        self._tabs = QTabWidget()
        self._tabs.setDocumentMode(True)
        self._input_view   = InputView()
        self._results_view = ResultsView()

        self._tabs.addTab(self._input_view,   "  ① Input  ")
        self._tabs.addTab(QWidget(),           "  ② Run Analysis  ")
        self._tabs.addTab(self._results_view,  "  ③ Results  ")
        self._tabs.setTabEnabled(1, False)   # Run is a button-action, not a tab
        root.addWidget(self._tabs, 1)

        # Status bar
        self._statusbar = QStatusBar()
        self._statusbar.showMessage("Ready  —  Pythagoras Professional")
        root.addWidget(self._statusbar)

        # Wire signals
        self._input_view.inputs_changed.connect(self._on_inputs_changed)
        self._input_view.solution_changed.connect(self._on_solution_changed)
        self._results_view.export_csv_requested.connect(self._export_csv)
        self._results_view.export_report_requested.connect(self._export_report)
        self._results_view.open_folder_requested.connect(self._open_folder)

        # Autosave every N minutes
        interval_ms = get_settings().get("autosave_interval_min", 5) * 60_000
        self._autosave_timer.start(interval_ms)

    # ── Menu bar ─────────────────────────────────────────────────────────────

    def _build_menu_bar(self) -> QWidget:
        from PySide6.QtWidgets import QMenuBar
        bar = QMenuBar()
        bar.setFont(QFont("Segoe UI", 10))

        # File
        fm = bar.addMenu("File")
        self._add_action(fm, "New Project",      self._new_project,    "Ctrl+N")
        self._add_action(fm, "Open Project…",    self._open_project,   "Ctrl+O")
        fm.addSeparator()
        self._add_action(fm, "Save",             self._save_project,   "Ctrl+S")
        self._add_action(fm, "Save As…",         self._save_as)
        fm.addSeparator()
        self._add_action(fm, "Close Project",    self._close_project)
        fm.addSeparator()
        self._add_action(fm, "Exit",             self._exit_app)

        # Edit
        em = bar.addMenu("Edit")
        self._add_action(em, "Reset Inputs",     self._reset_inputs)
        self._add_action(em, "Load Sample…",     self._load_sample)

        # Input
        im = bar.addMenu("Input")
        self._add_action(im, "Go to Input Tab",
                         lambda: self._tabs.setCurrentIndex(0))

        # Run Analysis
        rm = bar.addMenu("Run Analysis")
        self._add_action(rm, "Run",             self._run_analysis,   "Ctrl+R")
        self._add_action(rm, "Validate Inputs", self._validate_only)

        # Results
        res = bar.addMenu("Results")
        self._add_action(res, "View Results",
                         lambda: self._tabs.setCurrentIndex(2))
        self._add_action(res, "Export CSV",     self._export_csv,     "Ctrl+E")
        self._add_action(res, "Export Report",  self._export_report)

        # View
        vm = bar.addMenu("View")
        self._add_action(vm, "Home Dashboard",  self.request_home.emit)

        # Tools
        tm = bar.addMenu("Tools")
        self._add_action(tm, "View Error Log",  self._view_log)
        self._add_action(tm, "Settings",        self._open_settings)

        # Help
        hm = bar.addMenu("Help")
        self._add_action(hm, "Help / Documentation", self._show_help,  "F1")
        self._add_action(hm, "About",           self._show_about)

        wrapper = QWidget()
        wrapper.setLayout(QHBoxLayout())
        wrapper.layout().setContentsMargins(0, 0, 0, 0)
        wrapper.layout().addWidget(bar)
        return wrapper

    def _add_action(self, menu, label: str, slot, shortcut: str = "") -> QAction:
        action = QAction(label, self)
        action.triggered.connect(slot)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        menu.addAction(action)
        return action

    # ── Toolbar ───────────────────────────────────────────────────────────────

    def _build_toolbar(self) -> QToolBar:
        tb = QToolBar("Main Toolbar")
        tb.setMovable(False)
        tb.setFont(QFont("Segoe UI", 9))

        buttons = [
            ("🆕 New",     self._new_project),
            ("📂 Open",    self._open_project),
            ("💾 Save",    self._save_project),
            ("|",          None),
            ("📋 Input",   lambda: self._tabs.setCurrentIndex(0)),
            ("✔ Validate", self._validate_only),
            ("▶ Run",      self._run_analysis),
            ("📊 Results", lambda: self._tabs.setCurrentIndex(2)),
            ("|",          None),
            ("📤 Export",  self._export_csv),
            ("❓ Help",    self._show_help),
            ("🏠 Home",    self.request_home.emit),
        ]
        for label, slot in buttons:
            if label == "|":
                tb.addSeparator()
            else:
                tb.addAction(label, slot)

        return tb

    # ── Title / status bar ────────────────────────────────────────────────────

    def _build_title_bar(self) -> QWidget:
        from core.theme import C
        frame = QWidget()
        frame.setObjectName("appHeader")
        frame.setFixedHeight(52)
        frame.setStyleSheet(
            f"background:{C.NAVY}; border-bottom:1px solid rgba(255,255,255,0.08);"
        )
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(10)

        self._project_title_lbl = QLabel("Plate Crack SIF Analysis  —  Untitled Project")
        self._project_title_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.DemiBold))
        self._project_title_lbl.setStyleSheet("color: white; background:transparent;")
        layout.addWidget(self._project_title_lbl)
        layout.addStretch()

        self._status_badge = QLabel("Draft")
        self._status_badge.setObjectName("statusDraft")
        self._status_badge.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        self._status_badge.setFixedHeight(26)
        layout.addWidget(self._status_badge)

        # Home button
        home_btn = QPushButton("Home")
        home_btn.setFont(QFont("Segoe UI", 12))
        home_btn.setFixedHeight(30)
        home_btn.setStyleSheet(
            "QPushButton{background:rgba(255,255,255,0.10); color:white;"
            " border:1px solid rgba(255,255,255,0.20); border-radius:6px;"
            " padding:0 14px;}"
            "QPushButton:hover{background:rgba(255,255,255,0.18);}"
        )
        home_btn.clicked.connect(self.request_home.emit)
        layout.addWidget(home_btn)
        return frame

    # ── Project operations ────────────────────────────────────────────────────

    def _new_project(self) -> None:
        try:
            if self._project and self._project.is_dirty:
                if not confirm_discard_changes(self):
                    return
            self._project = Project("Untitled Project")
            self._input_view.reset()
            self._results_view.clear()
            self._last_result = None
            self._update_title()
            self._set_status("Draft")
            self._statusbar.showMessage("New project created.")
        except Exception as exc:
            logger.exception("Error creating new project: %s", exc)
            show_error(self, "New Project Error",
                       "Could not create a new project.", exc)

    def _open_project(self) -> None:
        try:
            if self._project and self._project.is_dirty:
                if not confirm_discard_changes(self):
                    return
            folder = get_settings().last_folder or ""
            path, _ = QFileDialog.getOpenFileName(
                self, "Open Project", folder,
                f"Pythagoras Project (*{Project.EXTENSION});;All Files (*)"
            )
            if not path:
                return
            self._load_project_file(path)
        except Exception as exc:
            logger.exception("Error opening project: %s", exc)
            show_error(self, "Open Error",
                       "Could not open project file.", exc)

    def _load_project_file(self, path: str) -> None:
        try:
            project = Project.load(path)
            self._project = project
            get_settings().add_recent_project(path)
            get_settings().last_folder = os.path.dirname(path)
            get_settings().save()
            self._input_view.set_solution(project.solution_id)
            self._input_view.load_inputs(project.inputs)
            self._input_view.load_stress_table(project.stress_table)
            self._results_view.clear()
            self._last_result = None
            self._update_title()
            self._set_status("Draft")
            self._statusbar.showMessage(f"Project loaded: {path}")
        except json.JSONDecodeError as exc:
            show_error(self, "Load Error",
                       "Project file is corrupted or not a valid JSON file.\n"
                       "Current inputs have been preserved.", exc)
        except FileNotFoundError as exc:
            show_error(self, "File Not Found",
                       f"Project file not found:\n{path}", exc)
        except Exception as exc:
            logger.exception("Error loading project: %s", exc)
            show_error(self, "Load Error",
                       "An error occurred while loading the project file.\n"
                       "Current inputs have been preserved.", exc)

    def _save_project(self) -> None:
        try:
            if not self._project:
                return
            if not self._project.file_path:
                self._save_as()
                return
            self._do_save(self._project.file_path)
        except Exception as exc:
            logger.exception("Save error: %s", exc)
            show_error(self, "Save Error", "Could not save project.", exc)

    def _save_as(self) -> None:
        try:
            folder = (os.path.dirname(self._project.file_path)
                      if self._project and self._project.file_path
                      else get_settings().last_folder or "")
            name = (self._project.name if self._project else "project") + Project.EXTENSION
            path, _ = QFileDialog.getSaveFileName(
                self, "Save Project As", os.path.join(folder, name),
                f"Pythagoras Project (*{Project.EXTENSION});;All Files (*)"
            )
            if not path:
                return
            if os.path.exists(path):
                if not confirm(self, "Overwrite File",
                               f"File already exists:\n{path}\n\nOverwrite?",
                               "Overwrite", "Cancel"):
                    return
            self._do_save(path)
        except Exception as exc:
            logger.exception("Save As error: %s", exc)
            show_error(self, "Save As Error", "Could not save project.", exc)

    def _do_save(self, path: str) -> None:
        if not self._project:
            return
        self._project.inputs       = self._input_view.get_inputs_dict()
        self._project.stress_table = self._input_view.get_stress_table_data()
        self._project.solution_id  = self._input_view.get_solution_id()
        self._project.notes        = self._input_view.get_notes()
        saved_path = self._project.save(path)
        get_settings().add_recent_project(saved_path)
        get_settings().last_folder = os.path.dirname(saved_path)
        get_settings().save()
        self._update_title()
        self._statusbar.showMessage(f"Saved: {saved_path}")
        self.project_saved.emit(saved_path)

    def _close_project(self) -> None:
        try:
            if self._project and self._project.is_dirty:
                if not confirm_discard_changes(self):
                    return
            self._new_project()
        except Exception as exc:
            logger.exception("Close project error: %s", exc)

    def _exit_app(self) -> None:
        try:
            from PySide6.QtWidgets import QApplication
            if self._project and self._project.is_dirty:
                if not confirm_discard_changes(self):
                    return
            QApplication.quit()
        except Exception as exc:
            logger.exception("Exit error: %s", exc)

    def _autosave(self) -> None:
        try:
            if self._project and self._project.is_dirty and self._project.file_path:
                self._do_save(self._project.file_path)
                self._statusbar.showMessage("Autosaved.", 3000)
        except Exception as exc:
            logger.warning("Autosave failed: %s", exc)

    # ── Input / validation ────────────────────────────────────────────────────

    def _on_inputs_changed(self) -> None:
        try:
            if self._project:
                self._project.mark_dirty()
            inputs = self._input_view.get_inputs()
            val    = validate_inputs(inputs)
            engine = get_engine()
            verified = engine.is_solution_verified(inputs.solution_id)
            if not val.is_valid:
                self._set_status("Input Invalid")
            elif not verified:
                self._set_status("Warning")
            else:
                self._set_status("Ready to Run")
        except Exception as exc:
            logger.exception("Error in inputs_changed: %s", exc)

    def _on_solution_changed(self, sid: str) -> None:
        try:
            if self._project:
                self._project.solution_id = sid
            self._on_inputs_changed()
        except Exception as exc:
            logger.exception("Solution changed error: %s", exc)

    def _validate_only(self) -> None:
        try:
            inputs = self._input_view.get_inputs()
            val    = validate_inputs(inputs)
            if val.is_valid:
                show_info(self, "Validation", "✔  All inputs are valid.")
            else:
                msgs = "\n".join(f"• [{m.field}] {m.message}" for m in val.errors)
                show_warning(self, "Validation Failed",
                             f"The following errors must be corrected:\n\n{msgs}")
        except Exception as exc:
            logger.exception("Validate-only error: %s", exc)
            show_error(self, "Validation Error",
                       "An error occurred during validation.", exc)

    # ── Run analysis ──────────────────────────────────────────────────────────

    def _run_analysis(self) -> None:
        try:
            inputs = self._input_view.get_inputs()
            val    = validate_inputs(inputs)
            if not val.is_valid:
                msgs = "\n".join(f"• [{m.field}] {m.message}" for m in val.errors)
                show_warning(self, "Cannot Run — Invalid Inputs",
                             f"Fix these errors before running:\n\n{msgs}")
                return

            self._set_status("Running…")
            self._statusbar.showMessage("Running analysis…")
            from PySide6.QtWidgets import QApplication
            QApplication.processEvents()

            engine = get_engine()
            result = engine.calculate(inputs)
            self._last_result = result

            # Build plots
            plots = self._build_plots(inputs, result)

            # Set output dir
            if self._project and self._project.file_path:
                self._output_dir = os.path.join(
                    os.path.dirname(self._project.file_path),
                    "outputs",
                    datetime.now().strftime("%Y%m%d_%H%M%S"),
                )
                os.makedirs(self._output_dir, exist_ok=True)
                self._save_plots(plots, self._output_dir)
            else:
                self._output_dir = None

            # Save run record
            if self._project:
                result_dict = {
                    "KI_mpa_sqrt_mm":  result.KI_mpa_sqrt_mm,
                    "KI_mpa_sqrt_m":   result.KI_mpa_sqrt_m,
                    "status_message":  result.status_message,
                    "calculated":      result.calculated,
                }
                warnings = result.calculation_notes[:]
                if result.validation_result:
                    warnings += [f"[{m.field}] {m.message}"
                                 for m in result.validation_result.warnings]
                self._project.add_run(
                    solution_id    = inputs.solution_id,
                    solution_name  = result.solution_name,
                    inputs         = self._input_view.get_inputs_dict(),
                    result         = result_dict,
                    validation_state = "valid" if val.is_valid else "invalid",
                    warnings       = warnings,
                )
                self._update_title()

            # Show results
            self._results_view.display_result(result, inputs, plots, self._output_dir)
            self._tabs.setCurrentIndex(2)

            status = "Completed" if result.calculated else "Warning"
            self._set_status(status)
            self._statusbar.showMessage(
                f"Analysis complete  —  {result.solution_name}  —  "
                f"{datetime.now().strftime('%H:%M:%S')}"
            )
        except Exception as exc:
            logger.exception("Unexpected error in run_analysis: %s", exc)
            self._set_status("Error")
            show_error(self, "Analysis Error",
                       "An unexpected error occurred during analysis.\n"
                       "Your application is still safe. "
                       "Please check the inputs and try again.", exc)

    def _build_plots(self, inputs: CrackInputs, result: SIFResult) -> dict:
        plots = {}
        try:
            plots["geometry"]    = geometry_figure(inputs)
        except Exception as exc:
            logger.error("Geometry plot error: %s", exc)
        try:
            plots["stress"]      = stress_figure(inputs)
        except Exception as exc:
            logger.error("Stress plot error: %s", exc)
        try:
            plots["ki_front"]    = ki_front_figure(inputs, result)
        except Exception as exc:
            logger.error("KI front plot error: %s", exc)
        try:
            plots["sensitivity"] = sensitivity_figure(inputs, result, "a")
        except Exception as exc:
            logger.error("Sensitivity plot error: %s", exc)
        try:
            plots["summary"]     = summary_table_figure(result)
        except Exception as exc:
            logger.error("Summary table plot error: %s", exc)
        return plots

    def _save_plots(self, plots: dict, output_dir: str) -> None:
        for key, fig in plots.items():
            if fig is not None:
                save_figure(fig, os.path.join(output_dir, f"{key}.png"))

    # ── Export ────────────────────────────────────────────────────────────────

    def _export_csv(self) -> None:
        try:
            if not self._project or not self._project.run_history:
                show_info(self, "Export CSV", "No run history to export.")
                return
            folder = get_settings().last_folder or ""
            path, _ = QFileDialog.getSaveFileName(
                self, "Export CSV", os.path.join(folder, "results.csv"),
                "CSV Files (*.csv);;All Files (*)"
            )
            if not path:
                return
            ok, msg = export_csv(self._project.run_history, path)
            if ok:
                show_info(self, "Export CSV", msg)
            else:
                show_warning(self, "Export CSV Failed", msg)
        except Exception as exc:
            logger.exception("CSV export error: %s", exc)
            show_error(self, "Export Error", "Could not export CSV.", exc)

    def _export_report(self) -> None:
        try:
            if not self._project or not self._project.run_history:
                show_info(self, "Export Report", "Run an analysis first.")
                return
            folder = get_settings().last_folder or ""
            path, _ = QFileDialog.getSaveFileName(
                self, "Export HTML Report",
                os.path.join(folder, "report.html"),
                "HTML Files (*.html);;All Files (*)"
            )
            if not path:
                return
            run = self._project.latest_run()
            plots_dir = self._output_dir or ""
            ok, msg = export_html_report(self._project, run, plots_dir, path)
            if ok:
                show_info(self, "Export Report", msg)
            else:
                show_warning(self, "Export Failed", msg)
        except Exception as exc:
            logger.exception("Report export error: %s", exc)
            show_error(self, "Export Error", "Could not export report.", exc)

    # ── Sample cases ─────────────────────────────────────────────────────────

    def _load_sample(self) -> None:
        try:
            from modules.plate_crack.sample_cases import SAMPLE_CASES, show_sample_dialog
            case = show_sample_dialog(self, SAMPLE_CASES)
            if case:
                from common.dialogs import show_info
                show_info(self, "Sample Case",
                          f"{case['label']}\n\n"
                          "Illustrative only — no verified KI result "
                          "unless calculation data is installed.")
                self._input_view.set_solution(case["solution_id"])
                self._input_view.load_inputs(case["inputs"])
                if case.get("stress_table"):
                    self._input_view.load_stress_table(case["stress_table"])
                if self._project:
                    self._project.mark_dirty()
        except Exception as exc:
            logger.exception("Load sample error: %s", exc)
            show_error(self, "Sample Error", "Could not load sample case.", exc)

    def _reset_inputs(self) -> None:
        try:
            if not confirm(self, "Reset Inputs",
                           "Clear all input fields?", "Reset", "Cancel"):
                return
            self._input_view.reset()
            self._results_view.clear()
            self._last_result = None
            if self._project:
                self._project.mark_dirty()
            self._set_status("Draft")
        except Exception as exc:
            logger.exception("Reset error: %s", exc)

    # ── Utility ───────────────────────────────────────────────────────────────

    def _set_status(self, status: str) -> None:
        try:
            obj_name = _STATUS_OBJECTS.get(status, "statusDraft")
            self._status_badge.setText(f"  {status}  ")
            self._status_badge.setObjectName(obj_name)
            self._status_badge.style().unpolish(self._status_badge)
            self._status_badge.style().polish(self._status_badge)
        except Exception:
            pass

    def _update_title(self) -> None:
        try:
            name = self._project.name if self._project else "Untitled"
            dirty = " *" if (self._project and self._project.is_dirty) else ""
            self._project_title_lbl.setText(
                f"Plate Crack SIF Analysis  —  {name}{dirty}"
            )
        except Exception:
            pass

    def _open_folder(self, path: str) -> None:
        try:
            target = path or os.getcwd()
            if os.path.isdir(target):
                os.startfile(target)
            else:
                show_info(self, "Open Folder",
                          "Output folder not yet created. Run analysis first.")
        except Exception as exc:
            logger.exception("Open folder error: %s", exc)

    def _view_log(self) -> None:
        try:
            from core.logger import get_log_path
            log_path = get_log_path()
            if os.path.isfile(log_path):
                os.startfile(log_path)
            else:
                show_info(self, "Error Log", f"Log file not found:\n{log_path}")
        except Exception as exc:
            logger.exception("View log error: %s", exc)

    def _open_settings(self) -> None:
        show_info(self, "Settings",
                  "Settings panel coming in a future version.\n\n"
                  "Current preferences are stored in:\n"
                  f"{os.path.expanduser('~')}/.pythagoras_professional/settings.json")

    def _show_help(self) -> None:
        show_info(self, "Help",
                  "Pythagoras Professional — Plate Crack SIF Calculator\n\n"
                  "Workflow:\n"
                  "  1. Select a crack solution from the Input tab.\n"
                  "  2. Enter geometry and stress parameters.\n"
                  "  3. Click ▶ Run (Ctrl+R) to compute KI.\n"
                  "  4. View results on the Results tab.\n"
                  "  5. Export CSV or HTML report.\n\n"
                  "Note: KI is computed only when verified equation data\n"
                  "is installed in data/verified_solution_data.json.")

    def _show_about(self) -> None:
        try:
            dlg = AboutDialog(self)
            dlg.exec()
        except Exception as exc:
            logger.exception("About dialog error: %s", exc)

    # ── Public: load project from path (called by main window) ───────────────

    def load_project(self, path: str) -> None:
        self._load_project_file(path)
