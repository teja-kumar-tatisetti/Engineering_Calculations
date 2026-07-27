"""
Input View - Redesigned
Tabbed left panel (Geometry/Crack/Loading/Profile/Validation) with live model on right.
Integrates WorkflowBar, LiveModelWidget, and contextual validation.
"""
from __future__ import annotations
import logging
from typing import Dict, List, Optional, Callable

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont, QDoubleValidator
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QComboBox, QPushButton,
    QGroupBox, QScrollArea, QFrame, QTableWidget,
    QTableWidgetItem, QHeaderView, QSplitter,
    QTextEdit, QTabWidget, QSizePolicy,
)

from calculations.models import (
    CrackInputs, ArbitraryStressPoint,
    SolutionID, SOLUTION_DISPLAY_NAMES, SOLUTION_ORDER,
    ValidationResult, ValidationSeverity,
)
from calculations.validator import validate_inputs
from common.workflow_bar import WorkflowBar, WorkflowState
from modules.plate_crack.live_model import LiveModelWidget
from core.theme import (
    Colors as C, Typography as T, Spacing as S, 
    Dimensions as D, Radius as R
)

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════════════
# FIELD MAPPINGS
# ══════════════════════════════════════════════════════════════════════════════

# Solution → required fields
_FIELDS: Dict[str, List[str]] = {
    SolutionID.THROUGH_WALL_MEMBRANE_BENDING: 
        ["t", "a", "W", "sigma_m", "sigma_b"],
    SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL:
        ["t", "a", "sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"],
    SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY:
        ["t", "a", "_table"],
    SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING:
        ["t", "a", "c", "W", "phi", "sigma_m", "sigma_b"],
    SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL:
        ["t", "a", "c", "W", "phi", "sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"],
    SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY:
        ["t", "a", "c", "W", "phi", "_table"],
    SolutionID.EMBEDDED_INFINITE_POLYNOMIAL:
        ["t", "a", "z", "sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"],
    SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING:
        ["t", "a", "c", "z", "W", "phi", "sigma_m", "sigma_b"],
    SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL:
        ["t", "a", "c", "z", "W", "phi", "sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"],
}

# Field labels with symbols
_LABELS: Dict[str, str] = {
    "t":       "t — Plate Thickness",
    "a":       "a — Crack Depth",
    "c":       "c — Crack Half-Length",
    "W":       "W — Plate Width",
    "z":       "z — Crack Center Depth",
    "phi":     "φ — Parametric Angle",
    "sigma_m": "σₘ — Membrane Stress",
    "sigma_b": "σb — Bending Stress",
    "sigma_0": "σ₀ — Constant Term",
    "sigma_1": "σ₁ — Linear",
    "sigma_2": "σ₂ — Quadratic",
    "sigma_3": "σ₃ — Cubic",
    "sigma_4": "σ₄ — Quartic",
}

# Field units
_UNITS: Dict[str, str] = {
    "t": "mm", "a": "mm", "c": "mm", "W": "mm", "z": "mm",
    "phi": "°",
    "sigma_m": "MPa", "sigma_b": "MPa",
    "sigma_0": "MPa", "sigma_1": "MPa", "sigma_2": "MPa",
    "sigma_3": "MPa", "sigma_4": "MPa",
}

# Field tooltips
_TOOLTIPS: Dict[str, str] = {
    "t":       "Plate thickness (mm). Must be positive.",
    "a":       "Crack depth from nearest surface (mm). Must satisfy 0 < a < t.",
    "c":       "Crack half-length along surface (mm). Must be positive.",
    "W":       "Full plate width (mm). Half-width is W/2.",
    "z":       "Distance from near surface to crack center (mm). For embedded cracks.",
    "phi":     "Parametric angle (degrees). 0° = deepest point, 90° = surface.",
    "sigma_m": "Uniform membrane stress (MPa). Can be positive or negative.",
    "sigma_b": "Bending stress at surface (MPa). Can be positive or negative.",
    "sigma_0": "Constant term of polynomial: σ(x) = σ₀ + σ₁(x/t) + ... (MPa)",
    "sigma_1": "Linear coefficient (MPa).",
    "sigma_2": "Quadratic coefficient (MPa).",
    "sigma_3": "Cubic coefficient (MPa).",
    "sigma_4": "Quartic coefficient (MPa).",
}

# Field categorization
_GEO_FIELDS    = {"t", "a", "c", "W", "z"}
_CRACK_FIELDS  = {"phi"}
_STRESS_MB     = {"sigma_m", "sigma_b"}
_STRESS_POLY   = {"sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"}


# ══════════════════════════════════════════════════════════════════════════════
# COMPACT FIELD ROW
# ══════════════════════════════════════════════════════════════════════════════

class _FieldRow(QWidget):
    """
    Compact input field row: label | input | unit
    Shows inline validation error below when invalid.
    """
    value_changed = Signal(str, str)  # field_name, value
    
    def __init__(self, field_name: str, parent=None):
        super().__init__(parent)
        self._field_name = field_name
        self._build()
    
    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(S.XS)
        
        # Top row: label | input | unit
        row = QHBoxLayout()
        row.setSpacing(S.SM)
        
        # Label
        label_text = _LABELS.get(self._field_name, self._field_name)
        self._label = QLabel(label_text)
        self._label.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_MEDIUM))
        self._label.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        self._label.setFixedWidth(160)
        row.addWidget(self._label)
        
        # Input
        self._input = QLineEdit()
        self._input.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        self._input.setPlaceholderText("0.0")
        self._input.setToolTip(_TOOLTIPS.get(self._field_name, ""))
        self._input.setValidator(QDoubleValidator(-1e9, 1e9, 6))
        self._input.textChanged.connect(
            lambda text: self.value_changed.emit(self._field_name, text)
        )
        row.addWidget(self._input, 1)
        
        # Unit
        unit_text = _UNITS.get(self._field_name, "")
        if unit_text:
            unit_lbl = QLabel(unit_text)
            unit_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_SMALL))
            unit_lbl.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
            unit_lbl.setFixedWidth(40)
            row.addWidget(unit_lbl)
        
        layout.addLayout(row)
        
        # Error message (hidden by default)
        self._error_label = QLabel()
        self._error_label.setObjectName("errorText")
        self._error_label.setWordWrap(True)
        self._error_label.setVisible(False)
        layout.addWidget(self._error_label)
    
    def get_value(self) -> str:
        """Get current input value."""
        return self._input.text().strip()
    
    def set_value(self, value: str) -> None:
        """Set input value."""
        self._input.setText(value)
    
    def set_error(self, error_msg: Optional[str]) -> None:
        """Set validation error (None to clear)."""
        if error_msg:
            self._input.setProperty("invalid", "true")
            self._input.style().unpolish(self._input)
            self._input.style().polish(self._input)
            self._error_label.setText(f"⚠ {error_msg}")
            self._error_label.setVisible(True)
        else:
            self._input.setProperty("invalid", "false")
            self._input.style().unpolish(self._input)
            self._input.style().polish(self._input)
            self._error_label.setVisible(False)
    
    def clear_value(self) -> None:
        """Clear input and error."""
        self._input.clear()
        self.set_error(None)



# ══════════════════════════════════════════════════════════════════════════════
# INPUT VIEW
# ══════════════════════════════════════════════════════════════════════════════

class InputView(QWidget):
    """
    Redesigned input view with tabbed left panel and live model on right.
    
    Structure:
    - WorkflowBar (top, 60px)
    - Horizontal splitter (40% | 60%)
      - Left: Tabbed panel (Geometry/Crack/Loading/Profile/Validation)
      - Right: LiveModelWidget
    - Bottom: Validate + Run buttons
    
    Signals:
    - inputs_changed: Emitted when any input changes
    - solution_changed(str): Emitted when solution changes
    - validate_requested: Emitted when Validate button clicked
    - run_requested: Emitted when Run button clicked
    """
    
    inputs_changed      = Signal()
    solution_changed    = Signal(str)
    validate_requested  = Signal()
    run_requested       = Signal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._field_rows: Dict[str, _FieldRow] = {}
        self._table_rows: List[tuple] = []  # For arbitrary stress table
        self._current_solution = SOLUTION_ORDER[0]
        self._validation_result: Optional[ValidationResult] = None
        self._update_timer = QTimer()
        self._update_timer.setSingleShot(True)
        self._update_timer.timeout.connect(self._debounced_update)
        self._build_ui()
    
    def _build_ui(self) -> None:
        """Build complete UI."""
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        
        # WorkflowBar (top)
        self._workflow_bar = WorkflowBar()
        root_layout.addWidget(self._workflow_bar)
        
        # Main content area
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(S.LG, S.LG, S.LG, S.LG)
        content_layout.setSpacing(S.MD)
        
        # Splitter: left panel | live model
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_left_panel())
        splitter.addWidget(self._build_right_panel())
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 6)
        content_layout.addWidget(splitter, 1)
        
        # Bottom action buttons
        content_layout.addWidget(self._build_action_buttons())
        
        root_layout.addWidget(content, 1)
    
    def _build_left_panel(self) -> QWidget:
        """Build left panel with tabs."""
        panel = QWidget()
        panel.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            f"border-radius:{R.XL}px;"
        )
        panel.setMinimumWidth(320)
        panel.setMaximumWidth(500)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(S.MD, S.MD, S.MD, S.MD)
        layout.setSpacing(S.MD)
        
        # Solution selector (above tabs)
        sol_label = QLabel("Analysis Solution")
        sol_label.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H4, T.WEIGHT_SEMIBOLD))
        sol_label.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        layout.addWidget(sol_label)
        
        self._solution_combo = QComboBox()
        for sid in SOLUTION_ORDER:
            self._solution_combo.addItem(SOLUTION_DISPLAY_NAMES[sid], sid)
        self._solution_combo.currentIndexChanged.connect(self._on_solution_changed)
        layout.addWidget(self._solution_combo)
        
        # Unit system display
        units_row = QHBoxLayout()
        units_label = QLabel("Units:")
        units_label.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_SMALL, T.WEIGHT_MEDIUM))
        units_label.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
        units_row.addWidget(units_label)
        
        units_value = QLabel("SI — mm | MPa | MPa√mm")
        units_value.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_SMALL, T.WEIGHT_SEMIBOLD))
        units_value.setStyleSheet(f"color:{C.TEAL}; background:transparent;")
        units_row.addWidget(units_value)
        units_row.addStretch()
        layout.addLayout(units_row)
        
        # Tabs
        self._tabs = QTabWidget()
        self._tabs.addTab(self._build_geometry_tab(), "Geometry")
        self._tabs.addTab(self._build_crack_tab(), "Crack")
        self._tabs.addTab(self._build_loading_tab(), "Loading")
        self._tabs.addTab(self._build_profile_tab(), "Stress Profile")
        self._tabs.addTab(self._build_validation_tab(), "Validation")
        layout.addWidget(self._tabs, 1)
        
        return panel
    
    def _build_geometry_tab(self) -> QWidget:
        """Build Geometry tab (t, a, c, W, z)."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(S.SM, S.MD, S.SM, S.MD)
        layout.setSpacing(S.MD)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(S.SM)
        
        # All geometry fields
        for field in ["t", "a", "c", "W", "z"]:
            row = _FieldRow(field)
            row.value_changed.connect(self._on_field_changed)
            self._field_rows[field] = row
            scroll_layout.addWidget(row)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        return tab
    
    def _build_crack_tab(self) -> QWidget:
        """Build Crack tab (phi, crack-specific parameters)."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(S.SM, S.MD, S.SM, S.MD)
        layout.setSpacing(S.MD)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(S.SM)
        
        # Phi field
        row = _FieldRow("phi")
        row.value_changed.connect(self._on_field_changed)
        self._field_rows["phi"] = row
        scroll_layout.addWidget(row)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        return tab
    
    def _build_loading_tab(self) -> QWidget:
        """Build Loading tab (sigma_m, sigma_b)."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(S.SM, S.MD, S.SM, S.MD)
        layout.setSpacing(S.MD)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(S.SM)
        
        # Membrane and bending stress
        for field in ["sigma_m", "sigma_b"]:
            row = _FieldRow(field)
            row.value_changed.connect(self._on_field_changed)
            self._field_rows[field] = row
            scroll_layout.addWidget(row)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        return tab
    
    def _build_profile_tab(self) -> QWidget:
        """Build Stress Profile tab (polynomial or arbitrary table)."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(S.SM, S.MD, S.SM, S.MD)
        layout.setSpacing(S.MD)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(S.SM)
        
        # Polynomial coefficients
        for field in ["sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"]:
            row = _FieldRow(field)
            row.value_changed.connect(self._on_field_changed)
            self._field_rows[field] = row
            scroll_layout.addWidget(row)
        
        # Arbitrary stress table (placeholder for now)
        self._stress_table = QTableWidget(0, 2)
        self._stress_table.setHorizontalHeaderLabels(["x/t", "σ(x) [MPa]"])
        self._stress_table.horizontalHeader().setStretchLastSection(True)
        self._stress_table.setMinimumHeight(200)
        self._stress_table.setVisible(False)  # Hidden unless arbitrary solution
        scroll_layout.addWidget(self._stress_table)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        return tab
    
    def _build_validation_tab(self) -> QWidget:
        """Build Validation tab (compact validation summary)."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(S.SM, S.MD, S.SM, S.MD)
        layout.setSpacing(S.MD)
        
        self._validation_display = QTextEdit()
        self._validation_display.setReadOnly(True)
        self._validation_display.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        self._validation_display.setHtml(
            f'<p style="color:{C.TEXT_SECONDARY};">Enter geometry and stress inputs, '
            'then click <b>Validate</b> to check constraints.</p>'
        )
        layout.addWidget(self._validation_display)
        
        return tab
    
    def _build_right_panel(self) -> QWidget:
        """Build right panel (LiveModelWidget)."""
        self._live_model = LiveModelWidget()
        return self._live_model
    
    def _build_action_buttons(self) -> QWidget:
        """Build bottom action button row."""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(S.MD)
        
        # Load Sample dropdown (placeholder)
        sample_combo = QComboBox()
        sample_combo.addItem("Load Sample Case...")
        sample_combo.addItem("KPTC - Through Wall")
        sample_combo.addItem("KPSCE1 - Semi-Elliptical")
        sample_combo.setFixedWidth(200)
        layout.addWidget(sample_combo)
        
        layout.addStretch()
        
        # Validate button
        validate_btn = QPushButton("Validate")
        validate_btn.setProperty("variant", "secondary")
        validate_btn.setFixedHeight(D.BTN_HEIGHT_LG)
        validate_btn.setFixedWidth(120)
        validate_btn.clicked.connect(self._on_validate_clicked)
        layout.addWidget(validate_btn)
        
        # Run button
        self._run_btn = QPushButton("Run Analysis")
        self._run_btn.setFixedHeight(D.BTN_HEIGHT_LG)
        self._run_btn.setFixedWidth(140)
        self._run_btn.setEnabled(False)
        self._run_btn.clicked.connect(self._on_run_clicked)
        layout.addWidget(self._run_btn)
        
        return widget

    
    # ── Event Handlers ────────────────────────────────────────────────────────
    
    def _on_solution_changed(self, _idx: int) -> None:
        """Handle solution selection change."""
        try:
            self._current_solution = self._solution_combo.currentData()
            self._refresh_field_visibility()
            self.solution_changed.emit(self._current_solution)
            self.inputs_changed.emit()
            self._trigger_debounced_update()
        except Exception as exc:
            logger.exception(f"Solution change error: {exc}")
    
    def _on_field_changed(self, field_name: str, value: str) -> None:
        """Handle field value change."""
        self.inputs_changed.emit()
        self._trigger_debounced_update()
    
    def _on_validate_clicked(self) -> None:
        """Handle Validate button click."""
        self.validate_requested.emit()
        self._run_validation()
    
    def _on_run_clicked(self) -> None:
        """Handle Run button click."""
        # Validate first
        self._run_validation()
        if self._validation_result and not self._validation_result.errors:
            self.run_requested.emit()
    
    def _trigger_debounced_update(self) -> None:
        """Trigger debounced live model update."""
        self._update_timer.stop()
        self._update_timer.start(300)  # 300ms debounce
    
    def _debounced_update(self) -> None:
        """Update live model and validation (debounced)."""
        try:
            inputs = self.get_inputs()
            
            # Run validation
            self._validation_result = validate_inputs(inputs)
            
            # Update workflow state
            if not inputs.t and not inputs.a:
                self._workflow_bar.set_state(WorkflowState.DRAFT)
            elif self._validation_result.errors:
                self._workflow_bar.set_state(WorkflowState.INPUT_INVALID)
            else:
                self._workflow_bar.set_state(WorkflowState.READY)
            
            # Update live model
            self._live_model.update_geometry(inputs, self._validation_result)
            
            # Show inline validation errors
            self._show_inline_errors()
            
        except Exception as exc:
            logger.exception(f"Debounced update error: {exc}")
    
    def _run_validation(self) -> None:
        """Run validation and update display."""
        try:
            inputs = self.get_inputs()
            self._validation_result = validate_inputs(inputs)
            
            # Update workflow state
            if self._validation_result.errors:
                self._workflow_bar.set_state(WorkflowState.INPUT_INVALID)
                self._run_btn.setEnabled(False)
            else:
                self._workflow_bar.set_state(WorkflowState.READY)
                self._run_btn.setEnabled(True)
            
            # Update validation tab
            self._update_validation_display()
            
            # Show inline errors
            self._show_inline_errors()
            
            # Update live model colors
            self._live_model.update_geometry(inputs, self._validation_result)
            
        except Exception as exc:
            logger.exception(f"Validation error: {exc}")
    
    def _show_inline_errors(self) -> None:
        """Show inline validation errors on fields."""
        # Clear all errors first
        for row in self._field_rows.values():
            row.set_error(None)
        
        if not self._validation_result:
            return
        
        # Map validation messages to fields
        for msg in self._validation_result.errors + self._validation_result.warnings:
            field = msg.field.lower()
            if field in self._field_rows:
                # Only show errors, not warnings
                if msg in self._validation_result.errors:
                    self._field_rows[field].set_error(msg.message)
    
    def _update_validation_display(self) -> None:
        """Update validation tab display."""
        if not self._validation_result:
            self._validation_display.setHtml(
                f'<p style="color:{C.TEXT_SECONDARY};">No validation run yet.</p>'
            )
            return
        
        html_parts = []
        
        # Summary
        if not self._validation_result.errors and not self._validation_result.warnings:
            html_parts.append(
                f'<p style="color:{C.SUCCESS}; font-weight:600;">✓ All inputs valid</p>'
            )
        else:
            if self._validation_result.errors:
                html_parts.append(
                    f'<p style="color:{C.ERROR}; font-weight:600;">'
                    f'{len(self._validation_result.errors)} error(s)</p>'
                )
            if self._validation_result.warnings:
                html_parts.append(
                    f'<p style="color:{C.WARNING}; font-weight:600;">'
                    f'{len(self._validation_result.warnings)} warning(s)</p>'
                )
        
        # Errors
        for msg in self._validation_result.errors:
            html_parts.append(
                f'<p style="color:{C.ERROR}; margin:4px 0;">'
                f'<b>[{msg.field}]</b> {msg.message}</p>'
            )
        
        # Warnings
        for msg in self._validation_result.warnings:
            html_parts.append(
                f'<p style="color:{C.WARNING}; margin:4px 0;">'
                f'<b>[{msg.field}]</b> {msg.message}</p>'
            )
        
        self._validation_display.setHtml(''.join(html_parts))
    
    def _refresh_field_visibility(self) -> None:
        """Show/hide fields based on current solution."""
        required_fields = _FIELDS.get(self._current_solution, [])
        
        # Hide all fields first
        for field, row in self._field_rows.items():
            row.setVisible(False)
        
        # Show required fields
        for field in required_fields:
            if field in self._field_rows:
                self._field_rows[field].setVisible(True)
        
        # Handle special case: arbitrary stress table
        has_table = "_table" in required_fields
        self._stress_table.setVisible(has_table)
    
    # ── Public API ────────────────────────────────────────────────────────────
    
    def get_inputs(self) -> CrackInputs:
        """
        Get current input values as CrackInputs object.
        
        Returns:
            CrackInputs with all current field values
        """
        def _get_float(field: str) -> Optional[float]:
            if field in self._field_rows:
                val = self._field_rows[field].get_value()
                if val:
                    try:
                        return float(val)
                    except ValueError:
                        return None
            return None
        
        # Get arbitrary stress table if applicable
        arbitrary_stress = None
        if self._stress_table.isVisible() and self._stress_table.rowCount() > 0:
            arbitrary_stress = []
            for i in range(self._stress_table.rowCount()):
                try:
                    x_item = self._stress_table.item(i, 0)
                    s_item = self._stress_table.item(i, 1)
                    if x_item and s_item:
                        x = float(x_item.text())
                        s = float(s_item.text())
                        arbitrary_stress.append(ArbitraryStressPoint(x, s))
                except (ValueError, AttributeError):
                    pass
        
        return CrackInputs(
            solution_id=self._current_solution,
            t=_get_float("t"),
            a=_get_float("a"),
            c=_get_float("c"),
            W=_get_float("W"),
            z=_get_float("z"),
            phi=_get_float("phi"),
            sigma_m=_get_float("sigma_m"),
            sigma_b=_get_float("sigma_b"),
            sigma_0=_get_float("sigma_0"),
            sigma_1=_get_float("sigma_1"),
            sigma_2=_get_float("sigma_2"),
            sigma_3=_get_float("sigma_3"),
            sigma_4=_get_float("sigma_4"),
            arbitrary_stress=arbitrary_stress,
        )
    
    def set_inputs(self, inputs: CrackInputs) -> None:
        """
        Set input values from CrackInputs object.
        
        Args:
            inputs: CrackInputs to populate fields with
        """
        try:
            # Set solution
            idx = self._solution_combo.findData(inputs.solution_id)
            if idx >= 0:
                self._solution_combo.setCurrentIndex(idx)
            
            # Set field values
            for field in ["t", "a", "c", "W", "z", "phi",
                         "sigma_m", "sigma_b",
                         "sigma_0", "sigma_1", "sigma_2", "sigma_3", "sigma_4"]:
                value = getattr(inputs, field, None)
                if value is not None and field in self._field_rows:
                    self._field_rows[field].set_value(str(value))
            
            # Set arbitrary stress table if applicable
            if inputs.arbitrary_stress:
                self._stress_table.setRowCount(len(inputs.arbitrary_stress))
                for i, point in enumerate(inputs.arbitrary_stress):
                    self._stress_table.setItem(i, 0, QTableWidgetItem(str(point.x)))
                    self._stress_table.setItem(i, 1, QTableWidgetItem(str(point.stress)))
            
            # Trigger update
            self._trigger_debounced_update()
            
        except Exception as exc:
            logger.exception(f"Set inputs error: {exc}")
    
    def clear(self) -> None:
        """Clear all inputs."""
        for row in self._field_rows.values():
            row.clear_value()
        
        self._stress_table.setRowCount(0)
        self._validation_result = None
        self._workflow_bar.set_state(WorkflowState.DRAFT)
        self._run_btn.setEnabled(False)
        self._live_model.clear()
        self._validation_display.setHtml(
            f'<p style="color:{C.TEXT_SECONDARY};">Enter geometry and stress inputs.</p>'
        )
    
    def set_workflow_state(self, state: WorkflowState) -> None:
        """Set workflow bar state."""
        self._workflow_bar.set_state(state)
    
    def get_validation_result(self) -> Optional[ValidationResult]:
        """Get current validation result."""
        return self._validation_result
