"""
Module registry — register analysis modules once; the home dashboard
and navigation are built from this registry automatically.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Type

logger = logging.getLogger(__name__)


@dataclass
class ModuleDescriptor:
    """Describes one analysis module."""
    module_id:    str
    display_name: str
    description:  str
    icon:         str          # emoji or resource path
    version:      str
    active:       bool         # False → show as Coming Soon
    factory:      Optional[Callable] = None   # callable() → QWidget
    category:     str = "Analysis"
    tags:         List[str] = field(default_factory=list)


class ModuleRegistry:
    """Central registry for all analysis modules."""

    def __init__(self) -> None:
        self._modules: Dict[str, ModuleDescriptor] = {}
        self._order:   List[str] = []

    def register(self, descriptor: ModuleDescriptor) -> None:
        if descriptor.module_id in self._modules:
            logger.warning("Module '%s' already registered; overwriting.",
                           descriptor.module_id)
        self._modules[descriptor.module_id] = descriptor
        if descriptor.module_id not in self._order:
            self._order.append(descriptor.module_id)
        logger.debug("Registered module: %s (active=%s)",
                     descriptor.module_id, descriptor.active)

    def get(self, module_id: str) -> Optional[ModuleDescriptor]:
        return self._modules.get(module_id)

    def all(self) -> List[ModuleDescriptor]:
        return [self._modules[k] for k in self._order if k in self._modules]

    def active_modules(self) -> List[ModuleDescriptor]:
        return [m for m in self.all() if m.active]


# ---------------------------------------------------------------------------
# Global registry singleton
# ---------------------------------------------------------------------------
_registry: Optional[ModuleRegistry] = None


def get_registry() -> ModuleRegistry:
    global _registry
    if _registry is None:
        _registry = ModuleRegistry()
    return _registry


def register_module(descriptor: ModuleDescriptor) -> None:
    get_registry().register(descriptor)


# ---------------------------------------------------------------------------
# Register built-in modules
# ---------------------------------------------------------------------------

def register_builtin_modules() -> None:
    """Register all platform modules. Called once at startup."""
    from core.registry import register_module, ModuleDescriptor

    # ── Active ──────────────────────────────────────────────────────────
    try:
        from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
        register_module(ModuleDescriptor(
            module_id    = "plate_crack_sif",
            display_name = "Plate Crack SIF Analysis",
            description  = (
                "Mode-I Stress Intensity Factor (KI) for through-wall, "
                "surface, and embedded cracks under membrane, bending, "
                "polynomial, and arbitrary stress distributions."
            ),
            icon    = "🔬",
            version = "1.0",
            active  = True,
            factory = PlatecrackAnalysisView,
            category = "Fracture Mechanics",
            tags    = ["SIF", "KI", "fracture", "crack", "plate"],
        ))
    except Exception as exc:
        logger.error("Failed to register plate_crack_sif module: %s", exc)

    # ── Coming Soon ──────────────────────────────────────────────────────
    _coming_soon = [
        ("crack_growth",    "Crack Growth Analysis",
         "Fatigue crack growth rate prediction using Paris law and similar models.",
         "📈", "Fatigue & Crack Growth"),
        ("fatigue_life",    "Fatigue Life Analysis",
         "Fatigue life estimation using S-N curves and damage summation.",
         "⏱️", "Fatigue & Crack Growth"),
        ("material_db",     "Material Database",
         "Searchable library of material properties, fracture toughness, and S-N data.",
         "🗄️", "Data"),
        ("results_viewer",  "Results Viewer",
         "Interactive viewer for comparing results across multiple runs and projects.",
         "📊", "Post-Processing"),
        ("report_builder",  "Report Builder",
         "Drag-and-drop report builder with custom templates and branded output.",
         "📄", "Post-Processing"),
    ]
    for mid, name, desc, icon, cat in _coming_soon:
        register_module(ModuleDescriptor(
            module_id    = mid,
            display_name = name,
            description  = desc,
            icon         = icon,
            version      = "—",
            active       = False,
            factory      = None,
            category     = cat,
        ))
