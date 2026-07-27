"""
Data models for Pythagoras Professional - Plate Crack SIF Calculator.
All engineering inputs and results are represented as immutable dataclasses.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional, List, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class SolutionID(str, Enum):
    THROUGH_WALL_MEMBRANE_BENDING           = "through_wall_membrane_bending"
    SURFACE_CRACK_INFINITE_POLYNOMIAL       = "surface_crack_infinite_polynomial"
    SURFACE_CRACK_INFINITE_ARBITRARY        = "surface_crack_infinite_arbitrary"
    SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING = "semi_elliptical_surface_membrane_bending"
    SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL      = "semi_elliptical_surface_polynomial"
    SEMI_ELLIPTICAL_SURFACE_ARBITRARY       = "semi_elliptical_surface_arbitrary"
    EMBEDDED_INFINITE_POLYNOMIAL            = "embedded_infinite_polynomial"
    ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING    = "elliptical_embedded_membrane_bending"
    ELLIPTICAL_EMBEDDED_POLYNOMIAL          = "elliptical_embedded_polynomial"


SOLUTION_DISPLAY_NAMES: dict[str, str] = {
    SolutionID.THROUGH_WALL_MEMBRANE_BENDING:            "Through-Wall Crack – Membrane & Bending",
    SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL:        "Infinite Surface Crack – Polynomial Stress",
    SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY:         "Infinite Surface Crack – Arbitrary Stress",
    SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING: "Semi-Elliptical Surface Crack – Membrane & Bending",
    SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL:       "Semi-Elliptical Surface Crack – Polynomial Stress",
    SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY:        "Semi-Elliptical Surface Crack – Arbitrary Stress",
    SolutionID.EMBEDDED_INFINITE_POLYNOMIAL:             "Infinite Embedded Crack – Polynomial Stress",
    SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING:     "Elliptical Embedded Crack – Membrane & Bending",
    SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL:           "Elliptical Embedded Crack – Polynomial Stress",
}

SOLUTION_ORDER: List[str] = [v.value for v in SolutionID]


class StressType(str, Enum):
    MEMBRANE_BENDING = "membrane_bending"
    POLYNOMIAL       = "polynomial"
    ARBITRARY        = "arbitrary"


class ValidationSeverity(str, Enum):
    ERROR   = "error"
    WARNING = "warning"
    INFO    = "info"


# ---------------------------------------------------------------------------
# Input models
# ---------------------------------------------------------------------------

@dataclass
class ArbitraryStressPoint:
    """A single (depth_ratio x/t, stress MPa) pair for arbitrary stress tables."""
    x_over_t: float   # 0.0 – 1.0
    stress_mpa: float

    def is_valid(self) -> bool:
        return (
            math.isfinite(self.x_over_t)
            and math.isfinite(self.stress_mpa)
            and 0.0 <= self.x_over_t <= 1.0
        )


@dataclass
class CrackInputs:
    """Unified input container for all crack solutions."""

    # --- geometry (mm) ---
    t: Optional[float] = None        # plate thickness
    a: Optional[float] = None        # crack depth (surface/embedded half-height)
    c: Optional[float] = None        # crack half-length (surface) / half-length (embedded)
    W: Optional[float] = None        # plate width (half for through-wall)
    z: Optional[float] = None        # distance from near surface to crack centre (embedded)
    phi: Optional[float] = None      # parametric angle (degrees, 0=deepest, 90=surface)

    # --- membrane/bending stress (MPa) ---
    sigma_m: Optional[float] = None  # membrane stress
    sigma_b: Optional[float] = None  # bending stress

    # --- polynomial stress coefficients (MPa) ---
    sigma_0: Optional[float] = None
    sigma_1: Optional[float] = None
    sigma_2: Optional[float] = None
    sigma_3: Optional[float] = None
    sigma_4: Optional[float] = None

    # --- arbitrary stress table ---
    stress_table: List[ArbitraryStressPoint] = field(default_factory=list)

    # --- solution identifier ---
    solution_id: str = ""

    # --- unit system ---
    units: str = "SI"   # "SI" → mm, MPa, MPa√mm


@dataclass
class ValidationMessage:
    field: str
    severity: ValidationSeverity
    message: str


@dataclass
class ValidationResult:
    messages: List[ValidationMessage] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not any(m.severity == ValidationSeverity.ERROR for m in self.messages)

    @property
    def errors(self) -> List[ValidationMessage]:
        return [m for m in self.messages if m.severity == ValidationSeverity.ERROR]

    @property
    def warnings(self) -> List[ValidationMessage]:
        return [m for m in self.messages if m.severity == ValidationSeverity.WARNING]

    def add_error(self, field: str, message: str) -> None:
        self.messages.append(ValidationMessage(field, ValidationSeverity.ERROR, message))

    def add_warning(self, field: str, message: str) -> None:
        self.messages.append(ValidationMessage(field, ValidationSeverity.WARNING, message))

    def add_info(self, field: str, message: str) -> None:
        self.messages.append(ValidationMessage(field, ValidationSeverity.INFO, message))


# ---------------------------------------------------------------------------
# Result models
# ---------------------------------------------------------------------------

@dataclass
class GeometryRatios:
    """Computed normalized geometry ratios for display."""
    a_over_t: Optional[float] = None
    a_over_c: Optional[float] = None
    a_over_W: Optional[float] = None
    c_over_W: Optional[float] = None
    z_over_t: Optional[float] = None

    def as_display_dict(self) -> dict:
        out = {}
        if self.a_over_t is not None:
            out["a/t"] = f"{self.a_over_t:.4f}"
        if self.a_over_c is not None:
            out["a/c"] = f"{self.a_over_c:.4f}"
        if self.a_over_W is not None:
            out["a/W"] = f"{self.a_over_W:.4f}"
        if self.c_over_W is not None:
            out["c/W"] = f"{self.c_over_W:.4f}"
        if self.z_over_t is not None:
            out["z/t"] = f"{self.z_over_t:.4f}"
        return out


@dataclass
class SIFResult:
    """Result of a KI calculation attempt."""
    solution_id: str
    solution_name: str

    # KI values (None if not calculated)
    KI_mpa_sqrt_mm: Optional[float] = None
    KI_mpa_sqrt_m:  Optional[float] = None

    # Status
    calculated: bool = False
    verified_data_available: bool = False
    status_message: str = ""

    # Metadata
    reference: Optional[str] = None
    geometry_ratios: Optional[GeometryRatios] = None
    calculation_notes: List[str] = field(default_factory=list)
    validation_result: Optional[ValidationResult] = None

    @classmethod
    def not_configured(cls, solution_id: str, solution_name: str,
                       note: str = "") -> "SIFResult":
        msg = note or "Verified equation data has not yet been configured for this solution."
        return cls(
            solution_id=solution_id,
            solution_name=solution_name,
            verified_data_available=False,
            calculated=False,
            status_message=msg,
        )

    @classmethod
    def validation_failed(cls, solution_id: str, solution_name: str,
                          validation: ValidationResult) -> "SIFResult":
        return cls(
            solution_id=solution_id,
            solution_name=solution_name,
            verified_data_available=True,
            calculated=False,
            status_message="Input validation failed – see field errors.",
            validation_result=validation,
        )

    def ki_display_mpa_sqrt_mm(self) -> str:
        if self.KI_mpa_sqrt_mm is None:
            return "—"
        return f"{self.KI_mpa_sqrt_mm:.4g} MPa√mm"

    def ki_display_mpa_sqrt_m(self) -> str:
        if self.KI_mpa_sqrt_m is None:
            return "—"
        return f"{self.KI_mpa_sqrt_m:.4g} MPa√m"


# ---------------------------------------------------------------------------
# Project save/load model
# ---------------------------------------------------------------------------

@dataclass
class ProjectData:
    """Full project state for save/load."""
    version: str = "1.0"
    solution_id: str = ""
    inputs: dict = field(default_factory=dict)
    stress_table: list = field(default_factory=list)
    notes: str = ""
