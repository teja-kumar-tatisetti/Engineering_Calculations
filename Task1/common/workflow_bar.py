"""
Workflow Progress Bar Component
Three-step visual progress indicator: Input → Run Analysis → Results
with state management (Draft, Invalid, Ready, Running, Completed, Error)
"""
from __future__ import annotations
from enum import Enum
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPainter, QPen, QColor
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
)

from core.theme import (
    Colors as C, Typography as T, Spacing as S, 
    Dimensions as D, Radius as R
)


# ══════════════════════════════════════════════════════════════════════════════
# WORKFLOW STATE
# ══════════════════════════════════════════════════════════════════════════════

class WorkflowState(str, Enum):
    """Analysis workflow states."""
    DRAFT         = "draft"           # Initial state, no inputs yet
    INPUT_INVALID = "input_invalid"   # Required inputs missing or out of range
    READY         = "ready"           # Valid inputs, ready to run
    RUNNING       = "running"         # Analysis in progress
    COMPLETED     = "completed"       # Analysis completed successfully
    ERROR         = "error"           # Unexpected error during analysis


# ══════════════════════════════════════════════════════════════════════════════
# WORKFLOW STEP INDICATOR
# ══════════════════════════════════════════════════════════════════════════════

class _StepIndicator(QWidget):
    """
    Single step indicator: circle number + label + connector line.
    Shows active/completed/inactive states with color coding.
    """
    
    def __init__(self, step_num: int, label: str, is_last: bool = False, parent=None):
        super().__init__(parent)
        self._step_num = step_num
        self._label_text = label
        self._is_last = is_last
        self._active = False
        self._completed = False
        self.setFixedHeight(60)
        self._build()

    def _build(self) -> None:
        """Build step UI: number circle + label."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(S.SM)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Circle with number (custom painted in paintEvent)
        self._circle = QWidget()
        self._circle.setFixedSize(36, 36)
        layout.addWidget(self._circle, 0, Qt.AlignmentFlag.AlignCenter)

        # Label
        self._label = QLabel(self._label_text)
        self._label.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_SMALL, T.WEIGHT_MEDIUM))
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._label)

    def set_state(self, active: bool, completed: bool) -> None:
        """Update visual state."""
        self._active = active
        self._completed = completed
        self.update()

    def paintEvent(self, event) -> None:
        """Custom paint: draw circle with number and connector line."""
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Determine colors based on state
        if self._completed:
            circle_bg = C.SUCCESS
            circle_border = C.SUCCESS
            text_color = C.TEXT_WHITE
            line_color = C.SUCCESS
        elif self._active:
            circle_bg = C.BLUE
            circle_border = C.BLUE
            text_color = C.TEXT_WHITE
            line_color = C.BORDER_MED
        else:
            circle_bg = C.BG_SURFACE
            circle_border = C.BORDER_MED
            text_color = C.TEXT_DISABLED
            line_color = C.BORDER_SOFT

        # Draw circle
        circle_x = (self.width() - 36) // 2
        circle_y = 0
        
        painter.setBrush(QColor(circle_bg))
        painter.setPen(QPen(QColor(circle_border), 2))
        painter.drawEllipse(circle_x, circle_y, 36, 36)

        # Draw number
        painter.setPen(QColor(text_color))
        painter.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H4, T.WEIGHT_SEMIBOLD))
        painter.drawText(circle_x, circle_y, 36, 36, 
                        Qt.AlignmentFlag.AlignCenter, str(self._step_num))

        # Draw connector line to next step (if not last)
        if not self._is_last:
            line_y = circle_y + 18
            line_start_x = circle_x + 36 + 4
            line_end_x = self.width()
            
            painter.setPen(QPen(QColor(line_color), 2))
            painter.drawLine(line_start_x, line_y, line_end_x, line_y)

        # Update label color
        if self._completed or self._active:
            self._label.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        else:
            self._label.setStyleSheet(f"color:{C.TEXT_DISABLED}; background:transparent;")


# ══════════════════════════════════════════════════════════════════════════════
# WORKFLOW BAR
# ══════════════════════════════════════════════════════════════════════════════

class WorkflowBar(QWidget):
    """
    Three-step workflow progress bar with state badge.
    
    Steps:
    1. Input
    2. Run Analysis  
    3. Results
    
    States:
    - Draft: Initial state
    - Input Invalid: Missing/invalid required inputs
    - Ready: Valid inputs, ready to run
    - Running: Analysis in progress
    - Completed: Analysis completed successfully
    - Error: Unexpected error
    
    Signals:
    - state_changed: Emitted when state changes
    """
    
    state_changed = Signal(str)  # WorkflowState value

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._current_state = WorkflowState.DRAFT
        self._current_step = 1  # 1=Input, 2=Run, 3=Results
        self._build()
        self._update_display()

    def _build(self) -> None:
        """Build workflow bar UI."""
        self.setFixedHeight(D.WORKFLOW_HEIGHT)
        self.setStyleSheet(
            f"background:{C.BG_SURFACE}; border-bottom:1px solid {C.BORDER_SOFT};"
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(S.XXL, S.SM, S.XXL, S.SM)
        layout.setSpacing(0)

        # Status badge (left side)
        self._status_badge = QLabel("Draft")
        self._status_badge.setObjectName("statusDraft")
        self._status_badge.setFixedHeight(28)
        layout.addWidget(self._status_badge)

        layout.addSpacing(S.XXL)
        layout.addStretch()

        # Three step indicators (center)
        steps_layout = QHBoxLayout()
        steps_layout.setSpacing(0)

        self._steps = [
            _StepIndicator(1, "Input", False),
            _StepIndicator(2, "Run Analysis", False),
            _StepIndicator(3, "Results", True),
        ]

        for step in self._steps:
            steps_layout.addWidget(step, 1)

        layout.addLayout(steps_layout, 3)
        layout.addStretch()
        layout.addSpacing(S.XXL)

    # ── Public API ────────────────────────────────────────────────────────────

    def set_state(self, state: WorkflowState) -> None:
        """
        Set workflow state and update visual display.
        
        Args:
            state: New workflow state
        """
        if self._current_state == state:
            return

        self._current_state = state
        
        # Map state to step
        if state in (WorkflowState.DRAFT, WorkflowState.INPUT_INVALID, WorkflowState.READY):
            self._current_step = 1
        elif state == WorkflowState.RUNNING:
            self._current_step = 2
        elif state in (WorkflowState.COMPLETED, WorkflowState.ERROR):
            self._current_step = 3

        self._update_display()
        self.state_changed.emit(state.value)

    def get_state(self) -> WorkflowState:
        """Get current workflow state."""
        return self._current_state

    def set_step(self, step: int) -> None:
        """
        Manually set current step (1-3) without changing state.
        Useful for tab navigation.
        
        Args:
            step: Step number (1=Input, 2=Run, 3=Results)
        """
        if 1 <= step <= 3:
            self._current_step = step
            self._update_step_indicators()

    # ── Private Helpers ───────────────────────────────────────────────────────

    def _update_display(self) -> None:
        """Update all visual elements based on current state."""
        self._update_status_badge()
        self._update_step_indicators()

    def _update_status_badge(self) -> None:
        """Update status badge text and color."""
        state = self._current_state

        if state == WorkflowState.DRAFT:
            self._status_badge.setText("Draft")
            self._status_badge.setObjectName("statusDraft")
        elif state == WorkflowState.INPUT_INVALID:
            self._status_badge.setText("Input Invalid")
            self._status_badge.setObjectName("statusInvalid")
        elif state == WorkflowState.READY:
            self._status_badge.setText("Ready to Run")
            self._status_badge.setObjectName("statusReady")
        elif state == WorkflowState.RUNNING:
            self._status_badge.setText("Running")
            self._status_badge.setObjectName("statusRunning")
        elif state == WorkflowState.COMPLETED:
            self._status_badge.setText("Completed")
            self._status_badge.setObjectName("statusCompleted")
        elif state == WorkflowState.ERROR:
            self._status_badge.setText("Error")
            self._status_badge.setObjectName("statusError")

        # Force style refresh
        self._status_badge.style().unpolish(self._status_badge)
        self._status_badge.style().polish(self._status_badge)
        self._status_badge.update()

    def _update_step_indicators(self) -> None:
        """Update step indicator states based on current step."""
        for i, step_widget in enumerate(self._steps, start=1):
            active = (i == self._current_step)
            completed = (i < self._current_step)
            step_widget.set_state(active, completed)
