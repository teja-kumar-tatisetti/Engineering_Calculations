"""
Pythagoras Professional — Main Application Window
Professional engineering workspace with 64px navy header, 240px light sidebar,
and responsive content pages.
"""
from __future__ import annotations
import logging
import os
from typing import Dict, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap, QCursor
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel,
    QMainWindow, QPushButton, QScrollArea,
    QSizePolicy, QStackedWidget,
    QVBoxLayout, QWidget, QTextEdit,
)

from core.registry import get_registry, ModuleDescriptor
from core.settings import get_settings
from core.theme import (
    Colors as C, Typography as T, Spacing as S, Dimensions as D,
    Radius as R, ThemeMode, build_stylesheet, set_mode, get_mode
)
from common.dialogs import AboutDialog, show_info

logger = logging.getLogger(__name__)

_ROOT       = os.path.dirname(os.path.abspath(__file__))
_LOGO_PATH  = os.path.join(_ROOT, "assets", "pythagoras_logo.png")
_ICON_PATH  = os.path.join(_ROOT, "assets", "pythagoras_icon.png")
APP_VERSION = "1.0.0"


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION BUTTON
# ══════════════════════════════════════════════════════════════════════════════

class _NavButton(QPushButton):
    """
    Sidebar navigation button with icon and label.
    Supports active state highlighting and hover effects.
    """
    
    # Monochrome Unicode icons (no emojis)
    _ICONS = {
        "home":     "\u2302",   # ⌂ house
        "projects": "\u25A1",   # □ folder
        "settings": "\u2699",   # ⚙ gear
        "help":     "\u003F",   # ? question mark  
        "about":    "\u24D8",   # ⓘ circled i
    }
    
    # Tooltips for accessibility
    _TOOLTIPS = {
        "home":     "Go to Home dashboard (Alt+H)",
        "projects": "View recent projects",
        "settings": "Open application settings",
        "help":     "View help and documentation (F1)",
        "about":    "About Pythagoras Professional",
    }

    def __init__(self, page_id: str, label: str, parent=None):
        icon = self._ICONS.get(page_id, "")
        super().__init__(f" {icon}   {label}", parent)
        self._page_id = page_id
        self.setFlat(True)
        self.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setProperty("active", "false")
        
        # Accessibility improvements
        tooltip = self._TOOLTIPS.get(page_id, label)
        self.setToolTip(tooltip)
        self.setAccessibleName(label)
        self.setAccessibleDescription(tooltip)

    def set_active(self, active: bool) -> None:
        """Set active state (selected navigation item)."""
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()


# ══════════════════════════════════════════════════════════════════════════════
# MODULE CARD (for Home screen)
# ══════════════════════════════════════════════════════════════════════════════

class _ModuleCard(QFrame):
    """
    Module card for home screen.
    Active modules show "Open Analysis" button; planned modules show "Planned" badge.
    """
    open_requested = Signal(str)

    # Text-based icons for modules
    _MODULE_ICONS = {
        "plate_crack_sif":  "\u29BF",   # ⦿ crack target
        "crack_growth":     "\u2197",   # ↗ growth arrow
        "fatigue_life":     "\u29D7",   # ⧗ hourglass
        "material_db":      "\u22D9",   # ⋙ database
        "results_viewer":   "\u25A6",   # ▦ grid
        "report_builder":   "\u2399",   # ⎙ document
    }

    def __init__(self, descriptor: ModuleDescriptor, parent=None):
        super().__init__(parent)
        self._descriptor = descriptor
        self._active = descriptor.active
        self.setObjectName("cardInteractive" if self._active else "cardPlanned")
        self.setFixedHeight(190)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        if self._active:
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            self.setToolTip(f"Click to open {descriptor.display_name}")
        else:
            self.setToolTip(f"{descriptor.display_name} — Coming in future release")
        
        # Accessibility
        self.setAccessibleName(descriptor.display_name)
        self.setAccessibleDescription(descriptor.description)
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(S.XL, S.LG, S.XL, S.LG)
        layout.setSpacing(S.SM)

        # Top row: icon + badge
        top_row = QHBoxLayout()
        icon_char = self._MODULE_ICONS.get(self._descriptor.module_id, "\u25CB")
        icon_lbl = QLabel(icon_char)
        icon_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), 24))
        if self._active:
            icon_lbl.setStyleSheet(f"color:{C.BLUE}; background:transparent;")
        else:
            icon_lbl.setStyleSheet(f"color:{C.TEXT_DISABLED}; background:transparent;")
        top_row.addWidget(icon_lbl)
        top_row.addStretch()

        if not self._active:
            badge = QLabel("Planned")
            badge.setObjectName("badgePlanned")
            top_row.addWidget(badge)

        layout.addLayout(top_row)
        layout.addSpacing(S.SM)

        # Title
        title = QLabel(self._descriptor.display_name)
        title.setObjectName("cardTitle")
        title.setWordWrap(True)
        if not self._active:
            title.setStyleSheet(f"color:{C.TEXT_SECONDARY};")
        layout.addWidget(title)
        layout.addSpacing(S.XS)

        # Description
        desc = QLabel(self._descriptor.description)
        desc.setObjectName("smallText")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        layout.addStretch()

        # Action button (active modules only)
        if self._active:
            btn = QPushButton("Open Analysis")
            btn.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_SEMIBOLD))
            btn.setFixedHeight(D.BTN_HEIGHT_MD)
            btn.setToolTip(f"Open {self._descriptor.display_name}")
            btn.clicked.connect(lambda: self.open_requested.emit(self._descriptor.module_id))
            layout.addWidget(btn)

    def mousePressEvent(self, event) -> None:
        """Click anywhere on active card to open."""
        if self._active and event.button() == Qt.MouseButton.LeftButton:
            self.open_requested.emit(self._descriptor.module_id)
        super().mousePressEvent(event)



# ══════════════════════════════════════════════════════════════════════════════
# MAIN WINDOW
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    """
    Main application window.
    
    Structure:
    - 64px navy header with logo, title, version, workspace chip
    - 240px light sidebar with Home/Projects/Settings/Help/About navigation
    - Stacked content area (Home, Settings, Help, About, Module views)
    - 28px status bar
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pythagoras Professional — Plate Crack SIF Analysis")
        self.setMinimumSize(1120, 740)
        self.resize(1360, 860)
        
        self._nav_buttons: Dict[str, _NavButton] = {}
        self._module_widgets: Dict[str, QWidget] = {}
        self._current_page = "home"
        
        self._build_ui()
        self._apply_theme()
        self._setup_global_shortcuts()
        self._navigate("home")
    
    def _setup_global_shortcuts(self) -> None:
        """Setup global keyboard shortcuts for accessibility."""
        from PySide6.QtGui import QShortcut, QKeySequence
        
        # Navigation shortcuts
        QShortcut(QKeySequence("Alt+H"), self, lambda: self._navigate("home"))
        QShortcut(QKeySequence("F1"), self, lambda: self._navigate("help"))
        QShortcut(QKeySequence("Alt+S"), self, lambda: self._navigate("settings"))
        QShortcut(QKeySequence("Alt+A"), self, lambda: self._navigate("about"))
        
        # Application shortcuts
        QShortcut(QKeySequence("Ctrl+Q"), self, self.close)

    # ── UI Construction ───────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        """Build the complete UI structure."""
        root_widget = QWidget()
        self.setCentralWidget(root_widget)
        root_layout = QVBoxLayout(root_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Header (full-width)
        root_layout.addWidget(self._build_header())

        # Body: sidebar + content stack
        body_layout = QHBoxLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        body_layout.addWidget(self._build_sidebar())
        
        self._stack = QStackedWidget()
        body_layout.addWidget(self._stack, 1)
        root_layout.addLayout(body_layout, 1)

        # Status bar
        self.statusBar().showMessage(
            f"Pythagoras Professional v{APP_VERSION}  |  Ready"
        )

        # Build content pages
        self._pages: Dict[str, QWidget] = {
            "home":     self._build_home_page(),
            "settings": self._build_settings_page(),
            "help":     self._build_help_page(),
            "about":    self._build_about_page(),
        }
        for page in self._pages.values():
            self._stack.addWidget(page)

    def _build_header(self) -> QWidget:
        """Build 64px navy header with logo, title, version, workspace chip."""
        header = QWidget()
        header.setObjectName("appHeader")
        header.setFixedHeight(D.HEADER_HEIGHT)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(S.XL, 0, S.XL, 0)
        layout.setSpacing(S.MD)

        # Logo (proportional, no stretching)
        logo_loaded = False
        for path in [_LOGO_PATH, _ICON_PATH]:
            if os.path.isfile(path):
                try:
                    pix = QPixmap(path).scaled(
                        140, 48,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                    logo_lbl = QLabel()
                    logo_lbl.setPixmap(pix)
                    logo_lbl.setStyleSheet("background:transparent;")
                    logo_lbl.setFixedHeight(48)
                    layout.addWidget(logo_lbl)
                    logo_loaded = True
                    break
                except Exception as exc:
                    logger.warning(f"Logo load failed ({path}): {exc}")

        if not logo_loaded:
            fallback = QLabel("PYTHAGORAS")
            fallback.setFont(QFont(T.FONT_FAMILY.strip('"'), 15, T.WEIGHT_BOLD))
            fallback.setStyleSheet(f"color:{C.TEXT_WHITE}; background:transparent;")
            layout.addWidget(fallback)

        layout.addSpacing(S.LG)

        # Title + version column
        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        
        title_lbl = QLabel("Pythagoras Professional")
        title_lbl.setObjectName("headerTitle")
        title_col.addWidget(title_lbl)
        
        version_lbl = QLabel(f"v{APP_VERSION}")
        version_lbl.setObjectName("headerVersion")
        title_col.addWidget(version_lbl)
        
        layout.addLayout(title_col)
        layout.addStretch()

        # Workspace chip (right side)
        chip = QLabel("Plate Crack Analysis Workspace")
        chip.setObjectName("headerChip")
        layout.addWidget(chip)

        return header

    def _build_sidebar(self) -> QWidget:
        """Build 240px light sidebar with navigation."""
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Brand strip (top)
        brand = QWidget()
        brand.setObjectName("sidebarBrand")
        brand.setFixedHeight(52)
        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(S.LG, 0, S.LG, 0)
        
        app_name = QLabel("Engineering Workspace")
        app_name.setObjectName("sidebarAppName")
        brand_layout.addWidget(app_name)
        
        layout.addWidget(brand)

        # Navigation section
        nav_container = QWidget()
        nav_container.setObjectName("sidebarNav")
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(S.SM, S.MD, S.SM, S.MD)
        nav_layout.setSpacing(2)

        nav_items = [
            ("home",     "Home"),
            ("projects", "Projects"),
            ("settings", "Settings"),
            ("help",     "Help"),
            ("about",    "About"),
        ]
        
        for page_id, label in nav_items:
            btn = _NavButton(page_id, label)
            btn.clicked.connect(lambda checked, pid=page_id: self._navigate(pid))
            nav_layout.addWidget(btn)
            self._nav_buttons[page_id] = btn

        nav_layout.addStretch()
        layout.addWidget(nav_container, 1)

        return sidebar


    # ── Content Pages ─────────────────────────────────────────────────────────

    def _build_home_page(self) -> QWidget:
        """
        Build Home screen: Analysis Workspace dashboard.
        
        - Page heading + action buttons
        - Compact recent projects list
        - Responsive module grid (3 columns)
        """
        page = QWidget()
        outer_layout = QVBoxLayout(page)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(S.X3L, S.X3L, S.X3L, S.X3L)
        content_layout.setSpacing(0)

        # ── Heading + Action Buttons ──────────────────────────────────────────
        heading_row = QHBoxLayout()
        
        heading_col = QVBoxLayout()
        heading_col.setSpacing(S.SM)
        
        h1 = QLabel("Analysis Workspace")
        h1.setObjectName("pageHeading")
        heading_col.addWidget(h1)
        
        h2 = QLabel("Create a project or open a plate crack analysis.")
        h2.setObjectName("secondaryText")
        heading_col.addWidget(h2)
        
        heading_row.addLayout(heading_col)
        heading_row.addStretch()

        # Action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(S.MD)

        new_btn = QPushButton("New Analysis")
        new_btn.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_SEMIBOLD))
        new_btn.setFixedHeight(D.BTN_HEIGHT_LG)
        new_btn.setMinimumWidth(140)
        new_btn.setToolTip("Create a new Plate Crack SIF analysis (Ctrl+N from module)")
        new_btn.clicked.connect(lambda: self._open_module("plate_crack_sif"))
        btn_row.addWidget(new_btn)

        open_btn = QPushButton("Open Project")
        open_btn.setProperty("variant", "secondary")
        open_btn.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_MEDIUM))
        open_btn.setFixedHeight(D.BTN_HEIGHT_LG)
        open_btn.setMinimumWidth(130)
        open_btn.setToolTip("Open an existing project file (Ctrl+O from module)")
        open_btn.clicked.connect(self._open_project_dialog)
        btn_row.addWidget(open_btn)

        heading_row.addLayout(btn_row)
        content_layout.addLayout(heading_row)
        content_layout.addSpacing(S.X3L)

        # ── Recent Projects ───────────────────────────────────────────────────
        recent_heading = QLabel("Recent Projects")
        recent_heading.setObjectName("sectionHeading")
        content_layout.addWidget(recent_heading)
        content_layout.addSpacing(S.MD)

        recents = get_settings().recent_projects[:5]
        if recents:
            for proj_path in recents:
                row_widget = self._build_recent_project_row(proj_path)
                content_layout.addWidget(row_widget)
                content_layout.addSpacing(S.SM)
        else:
            empty_widget = QWidget()
            empty_widget.setFixedHeight(64)
            empty_widget.setStyleSheet(
                f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
                f"border-radius:{R.LG}px;"
            )
            empty_layout = QHBoxLayout(empty_widget)
            empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            empty_icon = QLabel("\u25A1")  # □
            empty_icon.setFont(QFont(T.FONT_FAMILY.strip('"'), 18))
            empty_icon.setStyleSheet(f"color:{C.TEXT_DISABLED}; background:transparent;")
            empty_layout.addWidget(empty_icon)
            
            empty_text = QLabel("No recent projects yet.")
            empty_text.setObjectName("secondaryText")
            empty_layout.addWidget(empty_text)
            
            content_layout.addWidget(empty_widget)

        content_layout.addSpacing(S.X3L)

        # ── Analysis Modules ──────────────────────────────────────────────────
        modules_heading = QLabel("Analysis Modules")
        modules_heading.setObjectName("sectionHeading")
        content_layout.addWidget(modules_heading)
        content_layout.addSpacing(S.XS)
        
        modules_sub = QLabel(
            "Select a module to begin a new analysis or open an existing project."
        )
        modules_sub.setObjectName("secondaryText")
        content_layout.addWidget(modules_sub)
        content_layout.addSpacing(S.LG)

        # Module grid (3 columns)
        grid = QGridLayout()
        grid.setSpacing(S.LG)
        grid.setContentsMargins(0, 0, 0, 0)
        
        registry = get_registry()
        for i, descriptor in enumerate(registry.all()):
            card = _ModuleCard(descriptor)
            card.open_requested.connect(self._open_module)
            row, col = divmod(i, 3)
            grid.addWidget(card, row, col)
        
        for col in range(3):
            grid.setColumnStretch(col, 1)

        content_layout.addLayout(grid)
        content_layout.addStretch()

        scroll.setWidget(content)
        outer_layout.addWidget(scroll, 1)
        return page

    def _build_recent_project_row(self, project_path: str) -> QWidget:
        """Build a single recent project row (clickable)."""
        row = QWidget()
        row.setFixedHeight(44)
        row.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            f"border-radius:{R.LG}px;"
        )
        row.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QHBoxLayout(row)
        layout.setContentsMargins(S.LG, 0, S.LG, 0)
        
        icon = QLabel("\u2399")  # ⎙ document
        icon.setFont(QFont(T.FONT_FAMILY.strip('"'), 14))
        icon.setStyleSheet(f"color:{C.TEXT_SECONDARY}; background:transparent;")
        layout.addWidget(icon)
        layout.addSpacing(S.MD)
        
        name_lbl = QLabel(os.path.basename(project_path))
        name_lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_MEDIUM))
        name_lbl.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        layout.addWidget(name_lbl)
        layout.addStretch()
        
        path_lbl = QLabel(os.path.dirname(project_path))
        path_lbl.setObjectName("smallText")
        layout.addWidget(path_lbl)
        
        row.mousePressEvent = (
            lambda e, p=project_path: self._open_recent(p)
            if e.button() == Qt.MouseButton.LeftButton else None
        )
        
        return row

    def _build_settings_page(self) -> QWidget:
        """Build Settings page."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(S.X4L, S.X3L, S.X4L, S.X3L)
        layout.setSpacing(S.XL)

        heading = QLabel("Settings")
        heading.setObjectName("pageHeading")
        layout.addWidget(heading)

        # Settings card
        card = QWidget()
        card.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            f"border-radius:{R.XXL}px;"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(S.XXL, S.XL, S.XXL, S.XL)
        card_layout.setSpacing(S.LG)

        settings = get_settings()
        for label_text, value_text in [
            ("Theme",            settings.theme),
            ("Unit System",      settings.unit_system),
            ("Recent Projects",  str(len(settings.recent_projects))),
            ("Last Folder",      settings.last_folder or "(none)"),
        ]:
            row = QHBoxLayout()
            
            lbl = QLabel(label_text)
            lbl.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY, T.WEIGHT_MEDIUM))
            lbl.setFixedWidth(160)
            lbl.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
            row.addWidget(lbl)
            
            val = QLabel(value_text)
            val.setObjectName("secondaryText")
            row.addWidget(val)
            row.addStretch()
            
            card_layout.addLayout(row)

        # Divider
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color:{C.BORDER_SOFT};")
        card_layout.addWidget(sep)

        # Theme toggle button
        theme_btn = QPushButton("Toggle Dark / Light Theme")
        theme_btn.setProperty("variant", "secondary")
        theme_btn.setFixedWidth(240)
        theme_btn.setFixedHeight(D.BTN_HEIGHT_MD)
        theme_btn.clicked.connect(self._toggle_theme)
        card_layout.addWidget(theme_btn)

        # Preferences note
        pref_note = QLabel(
            "Preferences are stored at: ~/.pythagoras_professional/settings.json"
        )
        pref_note.setObjectName("smallText")
        pref_note.setWordWrap(True)
        card_layout.addWidget(pref_note)

        layout.addWidget(card)
        layout.addStretch()
        return page

    def _build_help_page(self) -> QWidget:
        """Build Help & Documentation page."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(S.X4L, S.X3L, S.X4L, S.X3L)
        layout.setSpacing(S.XL)

        heading = QLabel("Help & Documentation")
        heading.setObjectName("pageHeading")
        layout.addWidget(heading)

        card = QWidget()
        card.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            f"border-radius:{R.XXL}px;"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(S.XXL, S.XL, S.XXL, S.XL)

        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_BODY))
        text_edit.setHtml(f"""
        <h3 style="color:{C.NAVY};">Getting Started</h3>
        <p>1. Click <b>New Analysis</b> or <b>Plate Crack SIF Analysis</b> on the Home screen.</p>
        <p>2. Select a crack solution from the Input tab dropdown.</p>
        <p>3. Enter geometry and stress parameters (mm, MPa).</p>
        <p>4. Click <b>Validate</b> to check inputs, then <b>Run</b> (Ctrl+R).</p>
        <p>5. Results appear on the Results tab with plots and export options.</p>

        <h3 style="color:{C.NAVY}; margin-top:16px;">Keyboard Shortcuts</h3>
        <table cellspacing="6">
          <tr><td><b>Ctrl+N</b></td><td>New project</td></tr>
          <tr><td><b>Ctrl+O</b></td><td>Open project</td></tr>
          <tr><td><b>Ctrl+S</b></td><td>Save</td></tr>
          <tr><td><b>Ctrl+R</b></td><td>Run analysis</td></tr>
          <tr><td><b>Ctrl+E</b></td><td>Export CSV</td></tr>
          <tr><td><b>F1</b></td><td>Help</td></tr>
        </table>

        <h3 style="color:{C.NAVY}; margin-top:16px;">Engineering Responsibility</h3>
        <p>All calculated results must be independently reviewed and verified by the
        responsible engineer before use in any engineering decision. This software
        implements verified equations from API 579-1/ASME FFS-1 2021; the engineer
        is responsible for confirming applicability to their specific case.</p>
        """)
        card_layout.addWidget(text_edit)

        layout.addWidget(card, 1)
        return page

    def _build_about_page(self) -> QWidget:
        """Build About page."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(S.X4L, S.X3L, S.X4L, S.X3L)
        layout.setSpacing(S.XL)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        card = QWidget()
        card.setMaximumWidth(560)
        card.setStyleSheet(
            f"background:{C.BG_SURFACE}; border:1px solid {C.BORDER_SOFT};"
            f"border-radius:{R.XXL}px;"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(S.X3L, S.XXL, S.X3L, S.XXL)
        card_layout.setSpacing(S.MD)

        # Logo (if available)
        if os.path.isfile(_LOGO_PATH):
            try:
                pix = QPixmap(_LOGO_PATH).scaled(
                    200, 56, Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                logo_lbl = QLabel()
                logo_lbl.setPixmap(pix)
                logo_lbl.setStyleSheet("background:transparent;")
                card_layout.addWidget(logo_lbl)
            except Exception:
                pass

        title = QLabel("Pythagoras Professional")
        title.setFont(QFont(T.FONT_FAMILY.strip('"'), T.SIZE_H2, T.WEIGHT_BOLD))
        title.setStyleSheet(f"color:{C.TEXT_PRIMARY}; background:transparent;")
        card_layout.addWidget(title)

        subtitle = QLabel("Engineering Consultant Services")
        subtitle.setObjectName("secondaryText")
        card_layout.addWidget(subtitle)

        version = QLabel(f"Version {APP_VERSION}  |  Plate Crack SIF Analysis")
        version.setObjectName("secondaryText")
        card_layout.addWidget(version)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color:{C.BORDER_SOFT};")
        card_layout.addWidget(sep)

        note = QLabel(
            "Implements K<sub>I</sub> solutions from API 579-1/ASME FFS-1 2021 Annex 9B.\n\n"
            "All results must be independently reviewed and verified by the responsible "
            "engineer before use in any engineering decision.\n\n"
            "Verified solutions: KPTC, KPSCL1, KPSCL2, KPSCE1, KPSCE2, KPSCE3, "
            "KPECL, KPECE1, KPECE2."
        )
        note.setObjectName("bodyText")
        note.setWordWrap(True)
        card_layout.addWidget(note)

        layout.addWidget(card)
        return page


    # ── Navigation & Module Management ────────────────────────────────────────

    def _navigate(self, page_id: str) -> None:
        """Navigate to a page by ID."""
        try:
            # Update sidebar button states
            for pid, btn in self._nav_buttons.items():
                btn.set_active(pid == page_id)

            # Special handling for About (show dialog instead of page)
            if page_id == "about":
                try:
                    dlg = AboutDialog(self)
                    dlg.exec()
                except Exception as exc:
                    logger.exception(f"About dialog error: {exc}")
                return

            # Projects navigates to home (projects list is on home)
            if page_id == "projects":
                page_id = "home"

            # Show the requested page
            if page_id in self._pages:
                self._stack.setCurrentWidget(self._pages[page_id])
            elif page_id in self._module_widgets:
                self._stack.setCurrentWidget(self._module_widgets[page_id])

            self._current_page = page_id

        except Exception as exc:
            logger.exception(f"Navigation error to {page_id}: {exc}")

    def _open_module(self, module_id: str) -> None:
        """Open an analysis module."""
        try:
            registry = get_registry()
            descriptor = registry.get(module_id)
            
            if descriptor is None or not descriptor.active:
                show_info(self, "Module Unavailable",
                          "This module is not yet available.")
                return

            # Create module widget if not already created
            if module_id not in self._module_widgets:
                if descriptor.factory is None:
                    show_info(self, "Module Unavailable",
                              "This module is not yet available.")
                    return
                
                widget = descriptor.factory()
                
                # Connect signals if available
                if hasattr(widget, "request_home"):
                    widget.request_home.connect(lambda: self._navigate("home"))
                if hasattr(widget, "project_saved"):
                    widget.project_saved.connect(
                        lambda p: self.statusBar().showMessage(f"Saved: {p}", 4000))
                
                self._module_widgets[module_id] = widget
                self._stack.addWidget(widget)

            # Show the module
            self._stack.setCurrentWidget(self._module_widgets[module_id])
            
            # Clear sidebar selection (module has own navigation)
            for btn in self._nav_buttons.values():
                btn.set_active(False)
            
            self.statusBar().showMessage(
                f"Module: {descriptor.display_name}  |  Pythagoras Professional v{APP_VERSION}"
            )

        except Exception as exc:
            logger.exception(f"Error opening module {module_id}: {exc}")
            from common.dialogs import show_error
            show_error(self, "Module Error",
                       f"Could not open module '{module_id}'.", exc)

    def _open_project_dialog(self) -> None:
        """Open the 'Open Project' dialog from the active module."""
        try:
            self._open_module("plate_crack_sif")
            widget = self._module_widgets.get("plate_crack_sif")
            if widget and hasattr(widget, "_open_project"):
                widget._open_project()
        except Exception as exc:
            logger.exception(f"Open project dialog error: {exc}")

    def _open_recent(self, project_path: str) -> None:
        """Open a recent project."""
        try:
            self._open_module("plate_crack_sif")
            widget = self._module_widgets.get("plate_crack_sif")
            if widget and hasattr(widget, "load_project"):
                widget.load_project(project_path)
        except Exception as exc:
            logger.exception(f"Open recent error: {exc}")
            from common.dialogs import show_error
            show_error(self, "Open Recent",
                       f"Could not open:\n{project_path}", exc)

    # ── Theme Management ──────────────────────────────────────────────────────

    def _apply_theme(self) -> None:
        """Apply current theme to the application."""
        try:
            settings = get_settings()
            mode = ThemeMode.DARK if settings.theme == "dark" else ThemeMode.LIGHT
            set_mode(mode)
            
            from PySide6.QtWidgets import QApplication
            QApplication.instance().setStyleSheet(build_stylesheet(mode))
            
        except Exception as exc:
            logger.exception(f"Theme apply error: {exc}")

    def _toggle_theme(self) -> None:
        """Toggle between light and dark theme."""
        try:
            settings = get_settings()
            settings.theme = "dark" if settings.theme == "light" else "light"
            settings.save()
            self._apply_theme()
        except Exception as exc:
            logger.exception(f"Theme toggle error: {exc}")

    # ── Close Guard ───────────────────────────────────────────────────────────

    def closeEvent(self, event) -> None:
        """Handle window close event (check for unsaved changes)."""
        try:
            # Check all module widgets for unsaved changes
            for widget in self._module_widgets.values():
                if hasattr(widget, "_project") and widget._project:
                    if widget._project.is_dirty:
                        from common.dialogs import confirm_discard_changes
                        if not confirm_discard_changes(self):
                            event.ignore()
                            return
                        break
            
            # Save settings
            get_settings().save()
            event.accept()
            
        except Exception as exc:
            logger.exception(f"Close event error: {exc}")
            event.accept()
