"""
Live Graphical Model System
Dynamic crack geometry visualization using QGraphicsView/QGraphicsScene.
Updates in real-time as user changes inputs (debounced).
Shows dimension arrows, labels, normalized ratios, validation state colors.
"""
from __future__ import annotations
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass

from PySide6.QtCore import Qt, QRectF, QPointF, QTimer, Signal, QLineF
from PySide6.QtGui import (
    QPen, QBrush, QColor, QPainter, QFont, QPainterPath,
    QLinearGradient, QPolygonF
)
from PySide6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsItem,
    QGraphicsLineItem, QGraphicsEllipseItem, QGraphicsPathItem,
    QGraphicsTextItem, QGraphicsPolygonItem,
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QToolButton, QFrame
)

from calculations.models import SolutionID, CrackInputs, ValidationResult
from core.theme import Colors as C, Typography as T, Spacing as S, Radius as R

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════════════
# GEOMETRY DATA MODEL
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class GeometryData:
    """Processed geometry data for rendering."""
    solution_id: str
    t: float = 0.0           # plate thickness
    a: float = 0.0           # crack depth
    c: float = 0.0           # crack half-length
    W: float = 0.0           # plate width
    z: float = 0.0           # embedded crack center depth
    phi: float = 0.0         # angle
    
    # Normalized ratios
    a_over_t: Optional[float] = None
    a_over_c: Optional[float] = None
    c_over_W: Optional[float] = None
    z_over_t: Optional[float] = None
    
    # Validation state for each ratio
    ratio_states: Dict[str, str] = None  # 'valid', 'warning', 'invalid'
    
    def __post_init__(self):
        if self.ratio_states is None:
            self.ratio_states = {}


# ══════════════════════════════════════════════════════════════════════════════
# DIMENSION ARROW
# ══════════════════════════════════════════════════════════════════════════════

class DimensionArrow(QGraphicsItem):
    """
    Dimension arrow with label.
    Shows dimension value and validation state color.
    """
    
    def __init__(self, p1: QPointF, p2: QPointF, label: str, 
                 value_text: str, is_valid: bool = True):
        super().__init__()
        self.p1 = p1
        self.p2 = p2
        self.label = label
        self.value_text = value_text
        self.is_valid = is_valid
        self.setZValue(100)  # Always on top
    
    def boundingRect(self) -> QRectF:
        x1, y1 = self.p1.x(), self.p1.y()
        x2, y2 = self.p2.x(), self.p2.y()
        return QRectF(
            min(x1, x2) - 50, min(y1, y2) - 50,
            abs(x2 - x1) + 100, abs(y2 - y1) + 100
        )
    
    def paint(self, painter: QPainter, option, widget=None):
        # Color based on validation state
        color = C.TEXT_PRIMARY if self.is_valid else C.ERROR
        
        pen = QPen(QColor(color), 1.5)
        pen.setStyle(Qt.PenStyle.SolidLine)
        painter.setPen(pen)
        
        # Draw main line
        line = QLineF(self.p1, self.p2)
        painter.drawLine(line)
        
        # Draw arrowheads at both ends
        arrow_size = 8
        angle = line.angle()
        
        # Arrowhead 1
        p1_arrow = QPolygonF([
            self.p1,
            self.p1 + QPointF(
                arrow_size * (angle + 150) / 57.3,
                -arrow_size * (angle + 150) / 57.3
            ),
            self.p1 + QPointF(
                arrow_size * (angle - 150) / 57.3,
                -arrow_size * (angle - 150) / 57.3
            )
        ])
        painter.drawPolygon(p1_arrow)
        
        # Arrowhead 2  
        p2_arrow = QPolygonF([
            self.p2,
            self.p2 + QPointF(
                arrow_size * (angle - 30) / 57.3,
                -arrow_size * (angle - 30) / 57.3
            ),
            self.p2 + QPointF(
                arrow_size * (angle + 30) / 57.3,
                -arrow_size * (angle + 30) / 57.3
            )
        ])
        painter.drawPolygon(p2_arrow)
        
        # Draw label at midpoint
        mid = QPointF((self.p1.x() + self.p2.x()) / 2, 
                      (self.p1.y() + self.p2.y()) / 2)
        
        painter.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_SMALL, T.WEIGHT_SEMIBOLD))
        text = f"{self.label} = {self.value_text}"
        
        # Background for text
        text_rect = painter.boundingRect(QRectF(), Qt.AlignmentFlag.AlignLeft, text)
        text_rect.moveCenter(mid)
        text_rect.adjust(-4, -2, 4, 2)
        
        painter.fillRect(text_rect, QBrush(QColor(C.BG_SURFACE)))
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text)


# ══════════════════════════════════════════════════════════════════════════════
# LIVE MODEL WIDGET
# ══════════════════════════════════════════════════════════════════════════════

class LiveModelWidget(QWidget):
    """
    Live geometry model widget with debounced updates.
    
    Shows:
    - Dynamic crack geometry based on solution type
    - Dimension arrows with labels
    - Normalized ratios overlay (color-coded by validation state)
    - View controls (fit, reset, save)
    - "Schematic, not to scale" label
    """
    
    save_requested = Signal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._geometry_data: Optional[GeometryData] = None
        self._update_timer = QTimer()
        self._update_timer.setSingleShot(True)
        self._update_timer.timeout.connect(self._render_geometry)
        
        self._build_ui()
    
    def _build_ui(self) -> None:
        """Build widget UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(S.SM)
        
        # Title bar with controls
        title_bar = QWidget()
        title_bar.setStyleSheet(
            f"background:{C.BG_SURFACE}; border-bottom:1px solid {C.BORDER_SOFT};"
        )
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(S.LG, S.SM, S.LG, S.SM)
        
        title_lbl = QLabel("Live Geometry Preview")
        title_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H4, T.WEIGHT_SEMIBOLD))
        title_lbl.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        title_layout.addWidget(title_lbl)
        title_layout.addStretch()
        
        # View controls
        fit_btn = QToolButton()
        fit_btn.setText("⊡")
        fit_btn.setToolTip("Fit view")
        fit_btn.setFixedSize(28, 28)
        fit_btn.clicked.connect(self._fit_view)
        title_layout.addWidget(fit_btn)
        
        reset_btn = QToolButton()
        reset_btn.setText("↻")
        reset_btn.setToolTip("Reset view")
        reset_btn.setFixedSize(28, 28)
        reset_btn.clicked.connect(self._reset_view)
        title_layout.addWidget(reset_btn)
        
        save_btn = QToolButton()
        save_btn.setText("💾")
        save_btn.setToolTip("Save diagram")
        save_btn.setFixedSize(28, 28)
        save_btn.clicked.connect(self.save_requested.emit)
        title_layout.addWidget(save_btn)
        
        layout.addWidget(title_bar)
        
        # Graphics view
        self._scene = QGraphicsScene()
        self._view = QGraphicsView(self._scene)
        self._view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._view.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self._view.setStyleSheet(
            f"background:{C.BG_APP}; border:1px solid {C.BORDER_SOFT};"
        )
        self._view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        layout.addWidget(self._view, 1)
        
        # Bottom info bar
        info_bar = QWidget()
        info_bar.setFixedHeight(28)
        info_bar.setStyleSheet(
            f"background:{C.BG_SURFACE}; border-top:1px solid {C.BORDER_SOFT};"
        )
        info_layout = QHBoxLayout(info_bar)
        info_layout.setContentsMargins(S.LG, 0, S.LG, 0)
        
        self._info_label = QLabel("Schematic, not to scale")
        self._info_label.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_TINY))
        self._info_label.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
        info_layout.addWidget(self._info_label)
        info_layout.addStretch()
        
        # Ratio overlay (will be populated dynamically)
        self._ratio_container = QHBoxLayout()
        self._ratio_container.setSpacing(S.MD)
        info_layout.addLayout(self._ratio_container)
        
        layout.addWidget(info_bar)
        
        # Initial empty state
        self._show_empty_state()
    
    # ── Public API ────────────────────────────────────────────────────────────
    
    def update_geometry(self, inputs: CrackInputs, 
                       validation_result: Optional[ValidationResult] = None) -> None:
        """
        Update geometry with debouncing (300ms delay).
        
        Args:
            inputs: Current crack inputs
            validation_result: Optional validation result for color coding
        """
        # Process inputs into geometry data
        geo = GeometryData(
            solution_id=inputs.solution_id,
            t=inputs.t or 0.0,
            a=inputs.a or 0.0,
            c=inputs.c or 0.0,
            W=inputs.W or 0.0,
            z=inputs.z or 0.0,
            phi=inputs.phi or 0.0,
        )
        
        # Calculate normalized ratios
        if geo.t > 0:
            geo.a_over_t = geo.a / geo.t if geo.a > 0 else None
            if geo.z > 0:
                geo.z_over_t = geo.z / geo.t
        
        if geo.c > 0:
            geo.a_over_c = geo.a / geo.c if geo.a > 0 else None
            if geo.W > 0:
                geo.c_over_W = geo.c / geo.W
        
        # Determine validation state for each ratio
        geo.ratio_states = self._get_ratio_validation_states(geo, validation_result)
        
        self._geometry_data = geo
        
        # Debounce: restart timer on each update
        self._update_timer.stop()
        self._update_timer.start(300)  # 300ms debounce
    
    def clear(self) -> None:
        """Clear geometry and show empty state."""
        self._geometry_data = None
        self._show_empty_state()
    
    # ── Private Helpers ───────────────────────────────────────────────────────
    
    def _show_empty_state(self) -> None:
        """Show empty state placeholder."""
        self._scene.clear()
        
        text = self._scene.addText(
            "Select a solution and enter\ngeometry to see live preview",
            QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY)
        )
        text.setDefaultTextColor(QColor(C.TEXT_SECONDARY))
        
        # Center text
        rect = text.boundingRect()
        text.setPos(-rect.width() / 2, -rect.height() / 2)
        
        self._view.setSceneRect(-200, -200, 400, 400)
    
    def _render_geometry(self) -> None:
        """Render geometry based on current data."""
        if not self._geometry_data:
            self._show_empty_state()
            return
        
        self._scene.clear()
        geo = self._geometry_data
        
        # Dispatch to solution-specific renderer
        if geo.solution_id == SolutionID.THROUGH_WALL_MEMBRANE_BENDING:
            self._render_through_wall(geo)
        elif geo.solution_id in (
            SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
            SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY
        ):
            self._render_infinite_surface(geo)
        elif geo.solution_id in (
            SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
            SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL,
            SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY
        ):
            self._render_semi_elliptical_surface(geo)
        elif geo.solution_id == SolutionID.EMBEDDED_INFINITE_POLYNOMIAL:
            self._render_infinite_embedded(geo)
        elif geo.solution_id in (
            SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING,
            SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL
        ):
            self._render_elliptical_embedded(geo)
        else:
            self._show_empty_state()
            return
        
        # Update ratio overlay
        self._update_ratio_overlay(geo)
        
        # Fit view
        self._fit_view()
    
    def _render_through_wall(self, geo: GeometryData) -> None:
        """Render through-wall crack geometry."""
        # Plate outline
        plate_height = max(geo.t, 10) * 3
        plate_width = max(geo.W, plate_height * 1.5)
        
        plate = self._scene.addRect(
            -plate_width/2, -plate_height/2,
            plate_width, plate_height,
            QPen(QColor(C.TEXT_PRIMARY), 2),
            QBrush(QColor(C.BG_SURFACE))
        )
        
        # Through-wall crack (vertical red line)
        crack_length = plate_height * 0.8
        crack = self._scene.addLine(
            0, -crack_length/2, 0, crack_length/2,
            QPen(QColor(C.ERROR), 3, Qt.PenStyle.SolidLine)
        )
        
        # Dimension arrows
        # t (plate thickness - horizontal at top)
        t_valid = geo.ratio_states.get("t", "valid") == "valid"
        t_arrow = DimensionArrow(
            QPointF(-plate_width/2, -plate_height/2 - 40),
            QPointF(plate_width/2, -plate_height/2 - 40),
            "t", f"{geo.t:.1f} mm", t_valid
        )
        self._scene.addItem(t_arrow)
        
        # W (plate width - vertical on right)
        w_valid = geo.ratio_states.get("W", "valid") == "valid"
        w_arrow = DimensionArrow(
            QPointF(plate_width/2 + 40, -plate_height/2),
            QPointF(plate_width/2 + 40, plate_height/2),
            "W", f"{geo.W:.1f} mm", w_valid
        )
        self._scene.addItem(w_arrow)
        
        # a (crack depth - shown as full height since through-wall)
        a_valid = geo.ratio_states.get("a", "valid") == "valid"
        a_arrow = DimensionArrow(
            QPointF(-20, -crack_length/2),
            QPointF(-20, crack_length/2),
            "a", f"{geo.a:.1f} mm", a_valid
        )
        self._scene.addItem(a_arrow)
    
    def _render_infinite_surface(self, geo: GeometryData) -> None:
        """Render infinite surface crack."""
        plate_height = max(geo.t, 10) * 4
        plate_width = plate_height * 2
        
        # Plate (semi-infinite, show part of it)
        plate = self._scene.addRect(
            -plate_width/2, 0,
            plate_width, plate_height,
            QPen(QColor(C.TEXT_PRIMARY), 2),
            QBrush(QColor(C.BG_SURFACE))
        )
        
        # Surface crack (red arc)
        crack_depth = min(geo.a, geo.t) if geo.t > 0 else geo.a
        scale = plate_height / max(geo.t, 1) if geo.t > 0 else 1
        
        crack_path = QPainterPath()
        crack_path.moveTo(-plate_width/3, 0)
        crack_path.quadTo(0, crack_depth * scale * 0.8, plate_width/3, 0)
        
        crack_item = self._scene.addPath(
            crack_path,
            QPen(QColor(C.ERROR), 3, Qt.PenStyle.SolidLine)
        )
        
        # Dimensions
        t_valid = geo.ratio_states.get("t", "valid") == "valid"
        t_arrow = DimensionArrow(
            QPointF(plate_width/2 + 30, 0),
            QPointF(plate_width/2 + 30, plate_height),
            "t", f"{geo.t:.1f} mm", t_valid
        )
        self._scene.addItem(t_arrow)
        
        a_valid = geo.ratio_states.get("a", "valid") == "valid"
        a_arrow = DimensionArrow(
            QPointF(-30, 0),
            QPointF(-30, crack_depth * scale),
            "a", f"{geo.a:.1f} mm", a_valid
        )
        self._scene.addItem(a_arrow)
    
    def _render_semi_elliptical_surface(self, geo: GeometryData) -> None:
        """Render semi-elliptical surface crack."""
        # Simplified rendering - full implementation would be more complex
        plate_height = max(geo.t, 10) * 4
        plate_width = max(geo.W, plate_height * 1.5)
        
        plate = self._scene.addRect(
            -plate_width/2, 0,
            plate_width, plate_height,
            QPen(QColor(C.TEXT_PRIMARY), 2),
            QBrush(QColor(C.BG_SURFACE))
        )
        
        # Semi-elliptical crack
        a_scale = min(geo.a / max(geo.t, 1), 0.9) * plate_height if geo.t > 0 else geo.a
        c_scale = min(geo.c / max(geo.W/2, 1), 0.8) * (plate_width/2) if geo.W > 0 else geo.c * 2
        
        ellipse = self._scene.addEllipse(
            -c_scale, 0,
            c_scale * 2, a_scale * 2,
            QPen(QColor(C.ERROR), 3),
            QBrush(Qt.BrushStyle.NoBrush)
        )
        
        # Dimensions
        self._scene.addItem(DimensionArrow(
            QPointF(plate_width/2 + 30, 0),
            QPointF(plate_width/2 + 30, plate_height),
            "t", f"{geo.t:.1f} mm",
            geo.ratio_states.get("t", "valid") == "valid"
        ))
        
        self._scene.addItem(DimensionArrow(
            QPointF(-plate_width/2, -30),
            QPointF(plate_width/2, -30),
            "W", f"{geo.W:.1f} mm",
            geo.ratio_states.get("W", "valid") == "valid"
        ))
        
        self._scene.addItem(DimensionArrow(
            QPointF(-c_scale - 30, 0),
            QPointF(-c_scale - 30, a_scale * 2),
            "a", f"{geo.a:.1f} mm",
            geo.ratio_states.get("a", "valid") == "valid"
        ))
        
        self._scene.addItem(DimensionArrow(
            QPointF(-c_scale, a_scale * 2 + 30),
            QPointF(0, a_scale * 2 + 30),
            "c", f"{geo.c:.1f} mm",
            geo.ratio_states.get("c", "valid") == "valid"
        ))
    
    def _render_infinite_embedded(self, geo: GeometryData) -> None:
        """Render infinite embedded crack."""
        self._show_empty_state()  # Placeholder for now
    
    def _render_elliptical_embedded(self, geo: GeometryData) -> None:
        """Render elliptical embedded crack."""
        self._show_empty_state()  # Placeholder for now
    
    def _update_ratio_overlay(self, geo: GeometryData) -> None:
        """Update normalized ratio overlay badges."""
        # Clear existing ratio labels
        while self._ratio_container.count():
            item = self._ratio_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add ratio badges
        ratios = []
        if geo.a_over_t is not None:
            ratios.append(("a/t", f"{geo.a_over_t:.3f}", geo.ratio_states.get("a/t", "valid")))
        if geo.a_over_c is not None:
            ratios.append(("a/c", f"{geo.a_over_c:.3f}", geo.ratio_states.get("a/c", "valid")))
        if geo.c_over_W is not None:
            ratios.append(("c/W", f"{geo.c_over_W:.3f}", geo.ratio_states.get("c/W", "valid")))
        if geo.z_over_t is not None:
            ratios.append(("z/t", f"{geo.z_over_t:.3f}", geo.ratio_states.get("z/t", "valid")))
        
        for ratio_name, ratio_val, state in ratios:
            badge = QLabel(f"{ratio_name} = {ratio_val}")
            badge.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_TINY, T.WEIGHT_SEMIBOLD))
            badge.setFixedHeight(22)
            badge.setStyleSheet(
                f"padding: 2px 8px; border-radius: {R.ROUND}px; "
                + self._get_ratio_badge_style(state)
            )
            self._ratio_container.addWidget(badge)
    
    def _get_ratio_badge_style(self, state: str) -> str:
        """Get CSS style for ratio badge based on validation state."""
        if state == "valid":
            return f"background:{C.SUCCESS_BG}; color:{C.SUCCESS};"
        elif state == "warning":
            return f"background:{C.WARNING_BG}; color:{C.WARNING};"
        else:  # invalid
            return f"background:{C.ERROR_BG}; color:{C.ERROR};"
    
    def _get_ratio_validation_states(
        self, geo: GeometryData, 
        validation_result: Optional[ValidationResult]
    ) -> Dict[str, str]:
        """Extract validation states for geometry ratios."""
        states = {}
        
        if not validation_result:
            # Default all to valid if no validation result
            for key in ["t", "a", "c", "W", "z", "a/t", "a/c", "c/W", "z/t"]:
                states[key] = "valid"
            return states
        
        # Map validation messages to ratio states
        for msg in validation_result.warnings + validation_result.errors:
            field = msg.field.lower()
            severity = "invalid" if msg in validation_result.errors else "warning"
            
            if "a/t" in msg.message.lower() or field == "a" or field == "t":
                states["a/t"] = severity
                states["a"] = severity
                states["t"] = severity
            if "a/c" in msg.message.lower() or (field == "a" and "c" in msg.message.lower()):
                states["a/c"] = severity
                states["a"] = severity
                states["c"] = severity
            if "c/w" in msg.message.lower() or (field == "c" and "w" in msg.message.lower()):
                states["c/W"] = severity
                states["c"] = severity
                states["W"] = severity
            if "z/t" in msg.message.lower():
                states["z/t"] = severity
                states["z"] = severity
        
        # Fill in missing with "valid"
        for key in ["t", "a", "c", "W", "z", "a/t", "a/c", "c/W", "z/t"]:
            if key not in states:
                states[key] = "valid"
        
        return states
    
    def _fit_view(self) -> None:
        """Fit view to scene contents."""
        self._view.fitInView(self._scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
        self._view.scale(0.9, 0.9)  # Add 10% padding
    
    def _reset_view(self) -> None:
        """Reset view transform."""
        self._view.resetTransform()
        self._fit_view()
