"""
Pythagoras Professional — Comprehensive Design System
Color tokens, typography scale, spacing, elevation, and complete QSS stylesheet.
"""
from __future__ import annotations
from enum import Enum
from typing import Dict, Any


# ══════════════════════════════════════════════════════════════════════════════
# COLOR TOKENS
# ══════════════════════════════════════════════════════════════════════════════

class Colors:
    """Design system color palette."""
    
    # ── Header & Navigation ───────────────────────────────────────────────────
    NAVY          = "#0B2341"
    NAVY_HOVER    = "#122B52"
    
    # ── Primary Actions ───────────────────────────────────────────────────────
    BLUE          = "#2563EB"
    BLUE_HOVER    = "#1D4ED8"
    BLUE_PRESSED  = "#1E40AF"
    BLUE_LIGHT    = "#DBEAFE"
    BLUE_PALE     = "#EFF6FF"
    
    # ── Accent ────────────────────────────────────────────────────────────────
    TEAL          = "#00A6A6"
    TEAL_HOVER    = "#008C8C"
    TEAL_LIGHT    = "#CCEDED"
    
    # ── Backgrounds ───────────────────────────────────────────────────────────
    BG_APP        = "#F6F8FB"      # Main application background
    BG_SURFACE    = "#FFFFFF"      # Cards, panels, elevated surfaces
    BG_HOVER      = "#F1F5F9"      # Hover state backgrounds
    BG_SELECTED   = "#EAF2FF"      # Selected/active navigation
    BG_INPUT      = "#FFFFFF"      # Input field backgrounds
    
    # ── Borders ───────────────────────────────────────────────────────────────
    BORDER_SOFT   = "#E2E8F0"      # Default borders
    BORDER_MED    = "#CBD5E1"      # Medium emphasis borders
    BORDER_FOCUS  = "#2563EB"      # Focus state borders
    BORDER_ERROR  = "#DC2626"      # Error state borders
    
    # ── Text ──────────────────────────────────────────────────────────────────
    TEXT_PRIMARY  = "#172033"      # Main content text
    TEXT_SECONDARY= "#64748B"      # Secondary/muted text
    TEXT_DISABLED = "#94A3B8"      # Disabled state text
    TEXT_WHITE    = "#FFFFFF"      # Text on dark backgrounds
    TEXT_LINK     = "#2563EB"      # Link/interactive text
    
    # ── Status Colors ─────────────────────────────────────────────────────────
    SUCCESS       = "#16A34A"
    SUCCESS_BG    = "#DCFCE7"
    SUCCESS_BORDER= "#86EFAC"
    
    WARNING       = "#D97706"
    WARNING_BG    = "#FEF9C3"
    WARNING_BORDER= "#FDE047"
    
    ERROR         = "#DC2626"
    ERROR_BG      = "#FEE2E2"
    ERROR_BORDER  = "#FCA5A5"
    
    INFO          = "#0369A1"
    INFO_BG       = "#E0F2FE"
    INFO_BORDER   = "#7DD3FC"


# Alias for backwards compatibility
C = Colors
Palette = Colors


# ══════════════════════════════════════════════════════════════════════════════
# TYPOGRAPHY SCALE
# ══════════════════════════════════════════════════════════════════════════════

class Typography:
    """Typography scale and font definitions."""
    
    FONT_FAMILY   = '"Segoe UI", "Aptos", system-ui, sans-serif'
    FONT_MONO     = '"Consolas", "Courier New", monospace'
    
    # Font sizes (pixels)
    SIZE_DISPLAY  = 32   # Large headings
    SIZE_H1       = 26   # Page titles
    SIZE_H2       = 20   # Section headings
    SIZE_H3       = 16   # Subsection headings
    SIZE_H4       = 14   # Card titles, labels
    SIZE_BODY     = 14   # Body text
    SIZE_SMALL    = 12   # Small text, captions
    SIZE_TINY     = 11   # Micro text, footnotes
    
    # Font weights
    WEIGHT_REGULAR = 400
    WEIGHT_MEDIUM  = 500
    WEIGHT_SEMIBOLD= 600
    WEIGHT_BOLD    = 700
    
    # Line heights (relative)
    LEADING_TIGHT  = 1.2
    LEADING_NORMAL = 1.5
    LEADING_RELAXED= 1.75


# ══════════════════════════════════════════════════════════════════════════════
# SPACING SCALE
# ══════════════════════════════════════════════════════════════════════════════

class Spacing:
    """Consistent spacing scale (pixels)."""
    
    XXS = 2
    XS  = 4
    SM  = 8
    MD  = 12
    LG  = 16
    XL  = 20
    XXL = 24
    X3L = 32
    X4L = 40
    X5L = 48


# ══════════════════════════════════════════════════════════════════════════════
# ELEVATION / SHADOWS
# ══════════════════════════════════════════════════════════════════════════════

class Elevation:
    """Shadow definitions for elevation levels."""
    
    NONE   = "none"
    LOW    = "0 1px 3px rgba(0, 0, 0, 0.12), 0 1px 2px rgba(0, 0, 0, 0.08)"
    MEDIUM = "0 4px 6px rgba(0, 0, 0, 0.07), 0 2px 4px rgba(0, 0, 0, 0.06)"
    HIGH   = "0 10px 15px rgba(0, 0, 0, 0.10), 0 4px 6px rgba(0, 0, 0, 0.05)"


# ══════════════════════════════════════════════════════════════════════════════
# BORDER RADIUS
# ══════════════════════════════════════════════════════════════════════════════

class Radius:
    """Border radius values (pixels)."""
    
    NONE   = 0
    SM     = 4
    MD     = 6
    LG     = 8
    XL     = 10
    XXL    = 12
    ROUND  = 999  # Fully rounded (pills)


# ══════════════════════════════════════════════════════════════════════════════
# THEME MODE
# ══════════════════════════════════════════════════════════════════════════════

class ThemeMode(str, Enum):
    LIGHT = "light"
    DARK  = "dark"


_current_mode = ThemeMode.LIGHT


def set_mode(mode: ThemeMode) -> None:
    """Set current theme mode."""
    global _current_mode
    _current_mode = mode


def get_mode() -> ThemeMode:
    """Get current theme mode."""
    return _current_mode



# ══════════════════════════════════════════════════════════════════════════════
# COMPONENT DIMENSIONS
# ══════════════════════════════════════════════════════════════════════════════

class Dimensions:
    """Standard component dimensions."""
    
    # Header & Navigation
    HEADER_HEIGHT    = 64
    SIDEBAR_WIDTH    = 240
    STATUSBAR_HEIGHT = 28
    
    # Interactive Elements
    BTN_HEIGHT_SM    = 32
    BTN_HEIGHT_MD    = 36
    BTN_HEIGHT_LG    = 40
    INPUT_HEIGHT     = 36
    
    # Workflow Bar
    WORKFLOW_HEIGHT  = 60


# ══════════════════════════════════════════════════════════════════════════════
# MASTER STYLESHEET BUILDER
# ══════════════════════════════════════════════════════════════════════════════

def build_stylesheet(mode: ThemeMode = ThemeMode.LIGHT) -> str:
    """
    Build complete application QSS stylesheet.
    
    Args:
        mode: Theme mode (light or dark)
        
    Returns:
        Complete QSS stylesheet string
    """
    c = Colors
    
    # Dark mode color overrides (for future implementation)
    if mode == ThemeMode.DARK:
        bg_app = "#0F1623"
        bg_surface = "#1A2235"
        bg_hover = "#1E2A40"
        bg_selected = "#1E3A6E"
        bg_input = "#1A2235"
        border = "#2D3A52"
        text_primary = "#E2E8F0"
        text_secondary = "#94A3B8"
        text_disabled = "#475569"
    else:
        bg_app = c.BG_APP
        bg_surface = c.BG_SURFACE
        bg_hover = c.BG_HOVER
        bg_selected = c.BG_SELECTED
        bg_input = c.BG_INPUT
        border = c.BORDER_SOFT
        text_primary = c.TEXT_PRIMARY
        text_secondary = c.TEXT_SECONDARY
        text_disabled = c.TEXT_DISABLED

    return f"""
/* ══════════════════════════════════════════════════════════════════════════════
   PYTHAGORAS PROFESSIONAL — MASTER STYLESHEET
   ══════════════════════════════════════════════════════════════════════════════ */

/* ── RESET ─────────────────────────────────────────────────────────────────── */
* {{
    font-family: {Typography.FONT_FAMILY};
    font-size: {Typography.SIZE_BODY}px;
    color: {text_primary};
    box-sizing: border-box;
}}

QMainWindow, QDialog, QWidget {{
    background-color: {bg_app};
}}

/* ── HEADER BAR ────────────────────────────────────────────────────────────── */
#appHeader {{
    background-color: {c.NAVY};
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    min-height: {Dimensions.HEADER_HEIGHT}px;
    max-height: {Dimensions.HEADER_HEIGHT}px;
}}

#headerTitle {{
    color: {c.TEXT_WHITE};
    font-size: {Typography.SIZE_H3}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    background: transparent;
}}

#headerVersion {{
    color: rgba(255, 255, 255, 0.55);
    font-size: {Typography.SIZE_TINY}px;
    background-color: rgba(255, 255, 255, 0.10);
    border-radius: {Radius.ROUND}px;
    padding: 2px 8px;
}}

#headerChip {{
    color: rgba(255, 255, 255, 0.70);
    font-size: {Typography.SIZE_H4}px;
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: {Radius.MD}px;
    padding: 6px 14px;
}}

/* ── SIDEBAR ───────────────────────────────────────────────────────────────── */
#sidebar {{
    background-color: {bg_surface};
    border-right: 1px solid {border};
    min-width: {Dimensions.SIDEBAR_WIDTH}px;
    max-width: {Dimensions.SIDEBAR_WIDTH}px;
}}

#sidebarBrand {{
    background-color: {bg_surface};
    border-bottom: 1px solid {border};
}}

#sidebarAppName {{
    color: {text_primary};
    font-size: {Typography.SIZE_H4}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    background: transparent;
}}

#sidebarNav {{
    background: transparent;
}}

#sidebarNav QPushButton {{
    background-color: transparent;
    color: {text_secondary};
    border: none;
    text-align: left;
    padding: {Spacing.SM}px {Spacing.LG}px;
    font-size: {Typography.SIZE_BODY}px;
    font-weight: {Typography.WEIGHT_REGULAR};
    border-radius: {Radius.LG}px;
    margin: 1px {Spacing.SM}px;
    min-height: {Dimensions.BTN_HEIGHT_MD}px;
}}

#sidebarNav QPushButton:hover {{
    background-color: {bg_hover};
    color: {text_primary};
}}

#sidebarNav QPushButton[active="true"] {{
    background-color: {bg_selected};
    color: {c.BLUE};
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

#sidebarNav QPushButton:disabled {{
    color: {text_disabled};
}}

/* ── BUTTONS ───────────────────────────────────────────────────────────────── */

/* Primary Button */
QPushButton {{
    background-color: {c.BLUE};
    color: {c.TEXT_WHITE};
    border: none;
    border-radius: {Radius.MD}px;
    padding: {Spacing.SM}px {Spacing.XL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    font-size: {Typography.SIZE_BODY}px;
    min-height: {Dimensions.BTN_HEIGHT_MD}px;
}}

QPushButton:hover {{
    background-color: {c.BLUE_HOVER};
}}

QPushButton:pressed {{
    background-color: {c.BLUE_PRESSED};
}}

QPushButton:disabled {{
    background-color: {border};
    color: {text_disabled};
}}

/* Focus states for accessibility */
QPushButton:focus {{
    outline: 2px solid {c.BLUE};
    outline-offset: 2px;
}}

QPushButton#secondaryBtn:focus,
QPushButton[variant="secondary"]:focus {{
    outline: 2px solid {c.BLUE};
    outline-offset: 2px;
}}

QPushButton#ghostBtn:focus,
QPushButton[variant="ghost"]:focus {{
    outline: 2px solid {c.BLUE_LIGHT};
    outline-offset: 2px;
}}

/* Secondary Button */
QPushButton#secondaryBtn,
QPushButton[variant="secondary"] {{
    background-color: transparent;
    color: {c.BLUE};
    border: 1.5px solid {c.BLUE};
}}

QPushButton#secondaryBtn:hover,
QPushButton[variant="secondary"]:hover {{
    background-color: {c.BLUE_LIGHT};
}}

QPushButton#secondaryBtn:pressed,
QPushButton[variant="secondary"]:pressed {{
    background-color: {c.BLUE_PALE};
}}

/* Ghost Button */
QPushButton#ghostBtn,
QPushButton[variant="ghost"] {{
    background-color: transparent;
    color: {text_secondary};
    border: 1px solid {border};
}}

QPushButton#ghostBtn:hover,
QPushButton[variant="ghost"]:hover {{
    background-color: {bg_hover};
    color: {text_primary};
    border-color: {c.BORDER_MED};
}}

/* Small Icon Button */
QPushButton#iconBtn,
QPushButton[variant="icon"] {{
    background-color: transparent;
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    padding: {Spacing.XS}px {Spacing.SM}px;
    font-size: {Typography.SIZE_SMALL}px;
    min-height: {Dimensions.BTN_HEIGHT_SM}px;
    color: {text_secondary};
}}

QPushButton#iconBtn:hover,
QPushButton[variant="icon"]:hover {{
    background-color: {bg_hover};
    color: {text_primary};
}}

/* Danger Button */
QPushButton#dangerBtn,
QPushButton[variant="danger"] {{
    background-color: {c.ERROR};
    color: white;
}}

QPushButton#dangerBtn:hover,
QPushButton[variant="danger"]:hover {{
    background-color: #B91C1C;
}}

/* Success Button */
QPushButton#successBtn,
QPushButton[variant="success"] {{
    background-color: {c.SUCCESS};
    color: white;
}}

QPushButton#successBtn:hover,
QPushButton[variant="success"]:hover {{
    background-color: #15803D;
}}

/* ── INPUT FIELDS ──────────────────────────────────────────────────────────── */
QLineEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {bg_input};
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    padding: {Spacing.SM}px {Spacing.MD}px;
    color: {text_primary};
    font-size: {Typography.SIZE_BODY}px;
    selection-background-color: {c.BLUE_LIGHT};
    selection-color: {c.BLUE};
    min-height: {Dimensions.INPUT_HEIGHT}px;
}}

QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1.5px solid {c.BORDER_FOCUS};
    outline: none;
}}

QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{
    background-color: {bg_hover};
    color: {text_disabled};
    border-color: {border};
}}

QLineEdit[invalid="true"] {{
    border: 1.5px solid {c.BORDER_ERROR};
    background-color: {c.ERROR_BG};
}}

/* Spin Box Buttons */
QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    background-color: transparent;
    border: none;
    width: 20px;
}}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
    background-color: {bg_hover};
}}

/* ── COMBO BOX ─────────────────────────────────────────────────────────────── */
QComboBox {{
    background-color: {bg_input};
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    padding: {Spacing.SM}px {Spacing.MD}px;
    color: {text_primary};
    font-size: {Typography.SIZE_BODY}px;
    min-height: {Dimensions.INPUT_HEIGHT}px;
}}

QComboBox:focus {{
    border: 1.5px solid {c.BORDER_FOCUS};
}}

QComboBox:disabled {{
    background-color: {bg_hover};
    color: {text_disabled};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid {text_secondary};
    margin-right: 8px;
}}

QComboBox QAbstractItemView {{
    background-color: {bg_surface};
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    selection-background-color: {c.BLUE_LIGHT};
    selection-color: {c.BLUE};
    padding: {Spacing.XS}px;
    outline: none;
}}

/* ── TEXT EDIT / PLAIN TEXT ───────────────────────────────────────────────── */
QTextEdit, QPlainTextEdit {{
    background-color: {bg_input};
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    padding: {Spacing.MD}px;
    color: {text_primary};
    font-size: {Typography.SIZE_BODY}px;
    selection-background-color: {c.BLUE_LIGHT};
}}

QTextEdit:focus, QPlainTextEdit:focus {{
    border: 1.5px solid {c.BORDER_FOCUS};
}}

/* ── GROUP BOX ─────────────────────────────────────────────────────────────── */
QGroupBox {{
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    font-size: {Typography.SIZE_H4}px;
    border: 1px solid {border};
    border-radius: {Radius.LG}px;
    margin-top: {Spacing.LG}px;
    padding-top: {Spacing.MD}px;
    background-color: {bg_surface};
    color: {text_primary};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 {Spacing.SM}px;
    color: {text_primary};
    background-color: {bg_surface};
    font-size: {Typography.SIZE_H4}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

/* ── TABS ──────────────────────────────────────────────────────────────────── */
QTabWidget::pane {{
    border: 1px solid {border};
    border-radius: 0 0 {Radius.LG}px {Radius.LG}px;
    background-color: {bg_surface};
    top: -1px;
}}

QTabBar {{
    background-color: transparent;
}}

QTabBar::tab {{
    background-color: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    padding: {Spacing.MD}px {Spacing.XXL}px;
    margin-right: 0;
    font-size: {Typography.SIZE_BODY}px;
    font-weight: {Typography.WEIGHT_MEDIUM};
    color: {text_secondary};
    min-width: 100px;
}}

QTabBar::tab:selected {{
    border-bottom: 2px solid {c.BLUE};
    color: {c.BLUE};
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    background-color: {bg_surface};
}}

QTabBar::tab:hover:!selected {{
    color: {text_primary};
    background-color: {bg_hover};
}}

/* ── TABLES ────────────────────────────────────────────────────────────────── */
QTableWidget, QTableView {{
    background-color: {bg_surface};
    gridline-color: {border};
    alternate-background-color: {bg_app};
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    selection-background-color: {c.BLUE_LIGHT};
    selection-color: {c.BLUE};
    font-size: {Typography.SIZE_H4}px;
}}

QHeaderView::section {{
    background-color: {bg_app};
    color: {text_secondary};
    padding: 7px {Spacing.MD}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    font-size: {Typography.SIZE_SMALL}px;
    border: none;
    border-bottom: 1px solid {border};
    border-right: 1px solid {border};
}}

QHeaderView::section:last {{
    border-right: none;
}}

/* ── CARDS ─────────────────────────────────────────────────────────────────── */
#card, .card {{
    background-color: {bg_surface};
    border: 1px solid {border};
    border-radius: {Radius.XL}px;
}}

#card:hover, .card:hover {{
    border-color: {c.BORDER_MED};
}}

#cardInteractive {{
    background-color: {bg_surface};
    border: 1px solid {border};
    border-radius: {Radius.XL}px;
}}

#cardInteractive:hover {{
    border-color: {c.BLUE};
    background-color: {c.BLUE_PALE};
}}

#cardPlanned {{
    background-color: {bg_app};
    border: 1px solid {border};
    border-radius: {Radius.XL}px;
}}

/* ── BADGES / PILLS ────────────────────────────────────────────────────────── */
QLabel#badgeDraft {{
    background-color: {bg_hover};
    color: {text_secondary};
    border: 1px solid {border};
    border-radius: {Radius.ROUND}px;
    padding: 3px 10px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#badgePlanned {{
    background-color: {bg_hover};
    color: {text_secondary};
    border: 1px solid {border};
    border-radius: {Radius.ROUND}px;
    padding: 2px 8px;
    font-size: {Typography.SIZE_TINY}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

/* Status badges */
QLabel#statusDraft {{
    background: {bg_hover};
    color: {text_secondary};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#statusInvalid {{
    background: {c.WARNING_BG};
    color: {c.WARNING};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#statusReady {{
    background: {c.INFO_BG};
    color: {c.INFO};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#statusRunning {{
    background: {c.BLUE_LIGHT};
    color: {c.BLUE};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#statusCompleted {{
    background: {c.SUCCESS_BG};
    color: {c.SUCCESS};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#statusWarning {{
    background: {c.WARNING_BG};
    color: {c.WARNING};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

QLabel#statusError {{
    background: {c.ERROR_BG};
    color: {c.ERROR};
    border-radius: {Radius.ROUND}px;
    padding: 4px 12px;
    font-size: {Typography.SIZE_SMALL}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
}}

/* ── SCROLL BARS ───────────────────────────────────────────────────────────── */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: {border};
    border-radius: {Radius.SM}px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: {c.BORDER_MED};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    margin: 0;
}}

QScrollBar::handle:horizontal {{
    background: {border};
    border-radius: {Radius.SM}px;
    min-width: 24px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {c.BORDER_MED};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

/* ── MENU BAR & MENUS ──────────────────────────────────────────────────────── */
QMenuBar {{
    background-color: {bg_surface};
    border-bottom: 1px solid {border};
    padding: 0 {Spacing.XS}px;
    font-size: {Typography.SIZE_H4}px;
}}

QMenuBar::item {{
    padding: {Spacing.SM}px {Spacing.MD}px;
    background-color: transparent;
    border-radius: {Radius.SM}px;
    color: {text_primary};
}}

QMenuBar::item:selected {{
    background-color: {bg_hover};
}}

QMenu {{
    background-color: {bg_surface};
    border: 1px solid {border};
    border-radius: {Radius.LG}px;
    padding: {Spacing.XS}px 0;
    font-size: {Typography.SIZE_H4}px;
}}

QMenu::item {{
    padding: 7px 24px 7px {Spacing.LG}px;
    color: {text_primary};
    border-radius: {Radius.SM}px;
    margin: 1px {Spacing.XS}px;
}}

QMenu::item:selected {{
    background-color: {bg_hover};
    color: {text_primary};
}}

QMenu::separator {{
    height: 1px;
    background: {border};
    margin: {Spacing.XS}px {Spacing.SM}px;
}}

/* ── STATUS BAR ────────────────────────────────────────────────────────────── */
QStatusBar {{
    background-color: {bg_surface};
    border-top: 1px solid {border};
    color: {text_secondary};
    font-size: {Typography.SIZE_SMALL}px;
    padding: 0 {Spacing.MD}px;
    min-height: {Dimensions.STATUSBAR_HEIGHT}px;
}}

/* ── SPLITTER ──────────────────────────────────────────────────────────────── */
QSplitter::handle {{
    background-color: {border};
}}

QSplitter::handle:horizontal {{
    width: 1px;
}}

QSplitter::handle:vertical {{
    height: 1px;
}}

/* ── SCROLL AREA ───────────────────────────────────────────────────────────── */
QScrollArea {{
    border: none;
    background-color: transparent;
}}

/* ── FRAMES ────────────────────────────────────────────────────────────────── */
QFrame[frameShape="4"] {{  /* HLine */
    color: {border};
}}

QFrame[frameShape="5"] {{  /* VLine */
    color: {border};
}}

/* ── LABELS / TYPOGRAPHY ───────────────────────────────────────────────────── */
QLabel {{
    background-color: transparent;
    color: {text_primary};
}}

QLabel#pageHeading {{
    font-size: {Typography.SIZE_H1}px;
    font-weight: {Typography.WEIGHT_BOLD};
    color: {text_primary};
}}

QLabel#sectionHeading {{
    font-size: {Typography.SIZE_H2}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    color: {text_primary};
}}

QLabel#subsectionHeading {{
    font-size: {Typography.SIZE_H3}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    color: {text_primary};
}}

QLabel#cardTitle {{
    font-size: {Typography.SIZE_H4}px;
    font-weight: {Typography.WEIGHT_SEMIBOLD};
    color: {text_primary};
}}

QLabel#bodyText {{
    font-size: {Typography.SIZE_BODY}px;
    color: {text_primary};
}}

QLabel#secondaryText {{
    font-size: {Typography.SIZE_BODY}px;
    color: {text_secondary};
}}

QLabel#smallText {{
    font-size: {Typography.SIZE_SMALL}px;
    color: {text_secondary};
}}

QLabel#errorText {{
    font-size: {Typography.SIZE_SMALL}px;
    color: {c.ERROR};
}}

QLabel#warningText {{
    font-size: {Typography.SIZE_SMALL}px;
    color: {c.WARNING};
}}

QLabel#successText {{
    font-size: {Typography.SIZE_SMALL}px;
    color: {c.SUCCESS};
}}

/* ── PROGRESS BAR ──────────────────────────────────────────────────────────── */
QProgressBar {{
    border: 1px solid {border};
    border-radius: {Radius.MD}px;
    text-align: center;
    background-color: {bg_hover};
    height: 8px;
    font-size: 0px;
}}

QProgressBar::chunk {{
    background-color: {c.BLUE};
    border-radius: {Radius.SM}px;
}}

/* ── TOOLTIP ───────────────────────────────────────────────────────────────── */
QToolTip {{
    background-color: {c.TEXT_PRIMARY};
    color: {c.TEXT_WHITE};
    border: none;
    border-radius: {Radius.MD}px;
    padding: {Spacing.SM}px {Spacing.MD}px;
    font-size: {Typography.SIZE_SMALL}px;
}}

/* ── TOOLBAR ───────────────────────────────────────────────────────────────── */
QToolBar {{
    background-color: {bg_surface};
    border-bottom: 1px solid {border};
    spacing: 2px;
    padding: {Spacing.XS}px {Spacing.MD}px;
    min-height: 44px;
    max-height: 44px;
}}

QToolButton {{
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: {Radius.MD}px;
    padding: {Spacing.XS}px {Spacing.MD}px;
    font-size: {Typography.SIZE_H4}px;
    color: {text_primary};
    min-height: 30px;
}}

QToolButton:hover {{
    background-color: {bg_hover};
    border-color: {border};
}}

QToolButton:pressed, QToolButton:checked {{
    background-color: {c.BLUE_LIGHT};
    color: {c.BLUE};
    border-color: {c.BLUE};
}}

/* ══════════════════════════════════════════════════════════════════════════════
   END STYLESHEET
   ══════════════════════════════════════════════════════════════════════════════ */
"""
