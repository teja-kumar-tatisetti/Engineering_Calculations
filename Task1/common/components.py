"""
Reusable UI Components Library
Professional, accessible components for future modules
"""
from __future__ import annotations
from typing import Optional, Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QCursor, QDoubleValidator
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, 
    QPushButton, QLineEdit, QFrame, QSizePolicy
)

from core.theme import (
    Colors as C, Typography as T, Spacing as S,
    Dimensions as D, Radius as R
)


# ══════════════════════════════════════════════════════════════════════════════
# FIELD ROW — Compact label | input | unit layout with inline validation
# ══════════════════════════════════════════════════════════════════════════════

class FieldRow(QWidget):
    """
    Professional input field row: Label | Input | Unit
    
    Features:
    - Compact horizontal layout (label 30%, input 50%, unit 20%)
    - Inline validation with red border and error text
    - Optional tooltip for accessibility
    - Emits value_changed signal on text change
    
    Example:
        field = FieldRow("Thickness", "t", "mm", tooltip="Plate thickness")
        field.value_changed.connect(self._on_field_changed)
        field.set_value(25.0)
        value = field.get_value()  # Returns float or None
    """
    value_changed = Signal(str)  # field_name
    
    def __init__(
        self,
        label: str,
        field_name: str,
        unit: str = "",
        tooltip: str = "",
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self._field_name = field_name
        self._label_text = label
        self._unit_text = unit
        self._tooltip = tooltip
        self._error_msg = ""
        self._build()
    
    def _build(self) -> None:
        """Build the field row layout."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(S.SM)
        
        # Label (30% width)
        self._label = QLabel(self._label_text)
        self._label.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        self._label.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        self._label.setMinimumWidth(100)
        self._label.setMaximumWidth(140)
        layout.addWidget(self._label, 3)
        
        # Input field (50% width)
        self._input = QLineEdit()
        self._input.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        self._input.setPlaceholderText("0.0")
        if self._tooltip:
            self._input.setToolTip(self._tooltip)
        self._input.setValidator(QDoubleValidator(-1e9, 1e9, 6))
        self._input.textChanged.connect(lambda: self.value_changed.emit(self._field_name))
        layout.addWidget(self._input, 5)
        
        # Unit label (20% width)
        self._unit_lbl = QLabel(self._unit_text)
        self._unit_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_SMALL))
        self._unit_lbl.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
        self._unit_lbl.setMinimumWidth(40)
        self._unit_lbl.setMaximumWidth(60)
        layout.addWidget(self._unit_lbl, 2)
    
    def get_value(self) -> Optional[float]:
        """Get current value as float, or None if empty/invalid."""
        text = self._input.text().strip()
        if not text:
            return None
        try:
            return float(text)
        except ValueError:
            return None
    
    def set_value(self, value: Optional[float]) -> None:
        """Set field value."""
        if value is None:
            self._input.clear()
        else:
            self._input.setText(str(value))
    
    def set_error(self, error_msg: str) -> None:
        """Show inline validation error."""
        self._error_msg = error_msg
        if error_msg:
            self._input.setProperty("invalid", "true")
            self._input.setToolTip(f"{self._tooltip}\n\n❌ {error_msg}" if self._tooltip else f"❌ {error_msg}")
        else:
            self._input.setProperty("invalid", "false")
            self._input.setToolTip(self._tooltip)
        
        # Force style refresh
        self._input.style().unpolish(self._input)
        self._input.style().polish(self._input)
    
    def clear_error(self) -> None:
        """Clear validation error."""
        self.set_error("")
    
    def get_field_name(self) -> str:
        """Get field identifier."""
        return self._field_name
    
    def set_enabled(self, enabled: bool) -> None:
        """Enable/disable the input field."""
        self._input.setEnabled(enabled)
        self._label.setEnabled(enabled)
        self._unit_lbl.setEnabled(enabled)


# ══════════════════════════════════════════════════════════════════════════════
# INFO CARD — Surface-style card with title and content
# ══════════════════════════════════════════════════════════════════════════════

class InfoCard(QFrame):
    """
    Professional card container with title and content area.
    
    Features:
    - Surface background with subtle border
    - Optional title with custom styling
    - Flexible content area (use get_content_layout() to add widgets)
    - Rounded corners
    
    Example:
        card = InfoCard("Output Files")
        layout = card.get_content_layout()
        layout.addWidget(QPushButton("Export CSV"))
        layout.addWidget(QPushButton("Export Report"))
    """
    
    def __init__(
        self,
        title: str = "",
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self._title_text = title
        self.setStyleSheet(
            f"QFrame {{ background:{C.BG_SURFACE}; border:1px solid {C.BORDER}; "
            f"border-radius:{R.LG}px; }}"
        )
        self._build()
    
    def _build(self) -> None:
        """Build card structure."""
        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(S.LG, S.MD, S.LG, S.MD)
        self._main_layout.setSpacing(S.SM)
        
        # Title (if provided)
        if self._title_text:
            self._title = QLabel(self._title_text)
            self._title.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H4, T.WEIGHT_SEMIBOLD))
            self._title.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
            self._main_layout.addWidget(self._title)
            
            # Separator
            sep = QFrame()
            sep.setFrameShape(QFrame.Shape.HLine)
            sep.setStyleSheet(f"color:{C.BORDER};")
            self._main_layout.addWidget(sep)
        
        # Content layout (public access via get_content_layout())
        self._content_layout = QVBoxLayout()
        self._content_layout.setSpacing(S.SM)
        self._main_layout.addLayout(self._content_layout)
    
    def get_content_layout(self) -> QVBoxLayout:
        """Get the content layout to add widgets."""
        return self._content_layout
    
    def set_title(self, title: str) -> None:
        """Update card title."""
        if hasattr(self, '_title'):
            self._title.setText(title)


# ══════════════════════════════════════════════════════════════════════════════
# PLOT CARD — Embeddable matplotlib plot with enlarge button
# ══════════════════════════════════════════════════════════════════════════════

class PlotCard(QFrame):
    """
    Professional plot card for embedding matplotlib figures.
    
    Features:
    - Surface background with border
    - Title with enlarge button
    - Matplotlib canvas integration
    - Placeholder when no plot available
    - Click to enlarge signal
    
    Example:
        card = PlotCard("Stress Distribution", "Applied stress profile")
        card.clicked.connect(self._enlarge_plot)
        card.update_figure(my_matplotlib_figure)
    """
    clicked = Signal(object, str)  # (figure, title)
    
    def __init__(
        self,
        title: str,
        description: str = "",
        figure=None,
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self._title_text = title
        self._description = description
        self._figure = figure
        
        self.setObjectName("plotCard")
        self.setStyleSheet(
            f"#plotCard {{ background:{C.BG_SURFACE}; border:1px solid {C.BORDER}; "
            f"border-radius:{R.LG}px; }}"
        )
        self.setMinimumSize(320, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(S.MD, S.SM, S.MD, S.SM)
        self._layout.setSpacing(S.XS)
        self._canvas_widget = None
        
        self._build_header()
        self._set_figure(figure)
    
    def _build_header(self) -> None:
        """Build title row with enlarge button."""
        row = QHBoxLayout()
        row.setSpacing(S.XS)
        
        # Title
        title_lbl = QLabel(self._title_text)
        title_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H4, T.WEIGHT_SEMIBOLD))
        title_lbl.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        row.addWidget(title_lbl)
        row.addStretch()
        
        # Enlarge button
        zoom_btn = QPushButton("⛶")  # Expand icon
        zoom_btn.setToolTip("Enlarge plot")
        zoom_btn.setFixedSize(26, 26)
        zoom_btn.setStyleSheet(
            f"QPushButton {{ background:transparent; border:1px solid {C.BORDER}; "
            f"border-radius:{R.SM}px; color:{C.TEXT_SECONDARY}; font-size:13px; }} "
            f"QPushButton:hover {{ background:{C.BG_HOVER}; color:{C.TEXT_PRIMARY}; }}"
        )
        zoom_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        zoom_btn.clicked.connect(lambda: self.clicked.emit(self._figure, self._title_text))
        row.addWidget(zoom_btn)
        
        self._layout.addLayout(row)
    
    def _set_figure(self, figure) -> None:
        """Set or update the matplotlib figure."""
        # Remove old canvas
        if self._canvas_widget is not None:
            self._layout.removeWidget(self._canvas_widget)
            self._canvas_widget.deleteLater()
            self._canvas_widget = None
        
        # Try to create matplotlib canvas
        if figure is not None:
            try:
                from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
                canvas = FigureCanvas(figure)
                canvas.setMinimumHeight(180)
                canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                self._layout.addWidget(canvas, 1)
                self._canvas_widget = canvas
                self._figure = figure
                return
            except Exception:
                pass  # Fall through to placeholder
        
        # Placeholder
        placeholder = QLabel("Run analysis to generate this plot.")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        placeholder.setStyleSheet(
            f"color:{C.TEXT_SECONDARY}; background:{C.BG_PAGE}; "
            f"border-radius:{R.MD}px; padding:{S.XL}px; font-size:13px;"
        )
        placeholder.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._layout.addWidget(placeholder, 1)
        self._canvas_widget = placeholder
        self._figure = None
    
    def update_figure(self, figure) -> None:
        """Update the displayed figure."""
        self._set_figure(figure)
    
    def get_figure(self):
        """Get current matplotlib figure."""
        return self._figure


# ══════════════════════════════════════════════════════════════════════════════
# STATUS BADGE — Colored badge for states (Draft, Ready, Completed, etc.)
# ══════════════════════════════════════════════════════════════════════════════

class StatusBadge(QLabel):
    """
    Professional status badge with color-coded backgrounds.
    
    States:
    - draft: Grey
    - ready: Blue (info)
    - running: Blue (primary)
    - completed: Green (success)
    - warning: Amber
    - error: Red
    
    Example:
        badge = StatusBadge("Ready to Run", "ready")
        badge.set_state("completed", "Analysis Complete")
    """
    
    _STATE_OBJECTS = {
        "draft":     "statusDraft",
        "ready":     "statusReady",
        "running":   "statusRunning",
        "completed": "statusCompleted",
        "warning":   "statusWarning",
        "error":     "statusError",
    }
    
    def __init__(
        self,
        text: str = "",
        state: str = "draft",
        parent: Optional[QWidget] = None
    ):
        super().__init__(text, parent)
        self._current_state = state
        self.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_SEMIBOLD))
        self.set_state(state, text)
    
    def set_state(self, state: str, text: str = "") -> None:
        """Update badge state and optional text."""
        self._current_state = state
        if text:
            self.setText(f"  {text}  ")
        
        obj_name = self._STATE_OBJECTS.get(state, "statusDraft")
        self.setObjectName(obj_name)
        
        # Force style refresh
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()
    
    def get_state(self) -> str:
        """Get current state."""
        return self._current_state


# ══════════════════════════════════════════════════════════════════════════════
# SECTION HEADER — Visual section divider with title
# ══════════════════════════════════════════════════════════════════════════════

class SectionHeader(QWidget):
    """
    Professional section header with title and optional subtitle.
    
    Example:
        header = SectionHeader("Geometry Parameters", "Enter plate and crack dimensions")
    """
    
    def __init__(
        self,
        title: str,
        subtitle: str = "",
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self._build(title, subtitle)
    
    def _build(self, title: str, subtitle: str) -> None:
        """Build header layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(S.XS)
        
        # Title
        title_lbl = QLabel(title)
        title_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H3, T.WEIGHT_SEMIBOLD))
        title_lbl.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        layout.addWidget(title_lbl)
        
        # Subtitle (optional)
        if subtitle:
            sub_lbl = QLabel(subtitle)
            sub_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
            sub_lbl.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
            layout.addWidget(sub_lbl)


# ══════════════════════════════════════════════════════════════════════════════
# EXPORTS
# ══════════════════════════════════════════════════════════════════════════════

__all__ = [
    "FieldRow",
    "InfoCard",
    "PlotCard",
    "StatusBadge",
    "SectionHeader",
]
