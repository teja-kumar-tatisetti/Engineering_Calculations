"""
Input validation for Pythagoras Professional - Plate Crack SIF Calculator.
All validation logic is fully separated from GUI code.
"""
from __future__ import annotations

import math
from typing import Optional, List

from calculations.models import (
    CrackInputs, ValidationResult, SolutionID, ArbitraryStressPoint,
)


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _check_positive_finite(value: Optional[float], field_name: str,
                            result: ValidationResult) -> bool:
    """Return True if value is a finite positive number; add error otherwise."""
    if value is None:
        result.add_error(field_name, f"{field_name} is required.")
        return False
    if not math.isfinite(value):
        result.add_error(field_name, f"{field_name} must be a finite number (got NaN or Inf).")
        return False
    if value <= 0.0:
        result.add_error(field_name, f"{field_name} must be greater than zero (got {value}).")
        return False
    return True


def _check_finite_optional(value: Optional[float], field_name: str,
                            result: ValidationResult) -> bool:
    """Return True if value is finite (may be zero or negative for stress); add error otherwise."""
    if value is None:
        result.add_error(field_name, f"{field_name} is required.")
        return False
    if not math.isfinite(value):
        result.add_error(field_name, f"{field_name} must be a finite number (got NaN or Inf).")
        return False
    return True


def parse_float(text: str, field_name: str,
                result: ValidationResult) -> Optional[float]:
    """Parse a string to float, adding a field-level error on failure."""
    if text is None or str(text).strip() == "":
        result.add_error(field_name, f"{field_name} is required.")
        return None
    try:
        val = float(str(text).strip())
    except (ValueError, TypeError):
        result.add_error(field_name,
                         f"{field_name} must be a number (got \"{text}\").")
        return None
    return val


# ---------------------------------------------------------------------------
# Per-solution required-field definitions
# ---------------------------------------------------------------------------

_SOLUTION_REQUIRED_FIELDS: dict[str, List[str]] = {
    SolutionID.THROUGH_WALL_MEMBRANE_BENDING: [
        "t", "a", "W", "sigma_m", "sigma_b"
    ],
    SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL: [
        "t", "a", "sigma_0"
    ],
    SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY: [
        "t", "a"
    ],
    SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING: [
        "t", "a", "c", "W", "phi", "sigma_m", "sigma_b"
    ],
    SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL: [
        "t", "a", "c", "W", "phi", "sigma_0"
    ],
    SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY: [
        "t", "a", "c", "W", "phi"
    ],
    SolutionID.EMBEDDED_INFINITE_POLYNOMIAL: [
        "t", "a", "z", "sigma_0"
    ],
    SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING: [
        "t", "a", "c", "z", "W", "phi", "sigma_m", "sigma_b"
    ],
    SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL: [
        "t", "a", "c", "z", "W", "phi", "sigma_0"
    ],
}

# Fields that must be positive dimensions (not stress)
_DIMENSION_FIELDS = {"t", "a", "c", "W"}

# Fields that are angles (degrees, must be 0–360)
_ANGLE_FIELDS = {"phi"}

# Fields that are stresses (finite, any sign)
_STRESS_FIELDS = {"sigma_m", "sigma_b", "sigma_0", "sigma_1", "sigma_2",
                  "sigma_3", "sigma_4"}

# Fields that are depths (must be positive, z > 0 and < t)
_DEPTH_FIELDS = {"z"}


# ---------------------------------------------------------------------------
# Main validator
# ---------------------------------------------------------------------------

class InputValidator:
    """Validates CrackInputs for a given solution and returns ValidationResult."""

    def validate(self, inputs: CrackInputs) -> ValidationResult:
        result = ValidationResult()
        sid = inputs.solution_id

        try:
            required = _SOLUTION_REQUIRED_FIELDS.get(sid, [])

            for field in required:
                value = getattr(inputs, field, None)

                if field in _DIMENSION_FIELDS:
                    _check_positive_finite(value, field, result)

                elif field in _ANGLE_FIELDS:
                    if not _check_finite_optional(value, field, result):
                        pass
                    elif not (0.0 <= value <= 360.0):
                        result.add_error(field,
                                         f"phi must be between 0° and 360° (got {value}).")

                elif field in _STRESS_FIELDS:
                    _check_finite_optional(value, field, result)

                elif field in _DEPTH_FIELDS:
                    _check_positive_finite(value, field, result)

            # --- cross-field geometry checks ---
            self._cross_validate(inputs, result)

            # --- arbitrary stress table check ---
            if sid in (
                SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY,
                SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY,
            ):
                self._validate_stress_table(inputs.stress_table, result)

        except Exception as exc:
            result.add_error("validation",
                             f"Unexpected validation error: {exc}")

        return result

    # ------------------------------------------------------------------
    def _cross_validate(self, inputs: CrackInputs,
                        result: ValidationResult) -> None:
        sid = inputs.solution_id

        # For KPTC, the 'a' field is re-used as crack half-length c,
        # not crack depth. The a < t depth check does NOT apply.
        # The geometry limit c/W < 1 is checked inside solve_KPTC itself.
        is_through_wall = (sid == SolutionID.THROUGH_WALL_MEMBRANE_BENDING)

        # a < t  (depth check — skip for through-wall where a = crack half-length c)
        if not is_through_wall:
            if inputs.a is not None and inputs.t is not None:
                if math.isfinite(inputs.a) and math.isfinite(inputs.t):
                    if inputs.a >= inputs.t:
                        result.add_error(
                            "a",
                            f"Crack depth a ({inputs.a} mm) must be less than "
                            f"plate thickness t ({inputs.t} mm)."
                        )
                    elif inputs.a / inputs.t > 0.8:
                        result.add_warning(
                            "a",
                            f"a/t = {inputs.a/inputs.t:.3f} is large (> 0.8). "
                            "Check applicability of the solution."
                        )

        # a <= c  (semi-elliptical / elliptical)
        if inputs.a is not None and inputs.c is not None:
            if math.isfinite(inputs.a) and math.isfinite(inputs.c):
                if inputs.a > inputs.c:
                    result.add_warning(
                        "a_c",
                        f"a ({inputs.a}) > c ({inputs.c}); "
                        "typically a ≤ c for surface cracks."
                    )

        # c <= W/2  (finite width)
        if inputs.c is not None and inputs.W is not None:
            if math.isfinite(inputs.c) and math.isfinite(inputs.W):
                if inputs.c > inputs.W / 2.0:
                    result.add_error(
                        "c",
                        f"Crack half-length c ({inputs.c} mm) exceeds "
                        f"plate half-width W/2 ({inputs.W/2:.3f} mm)."
                    )

        # embedded: a + z < t (crack must be inside plate)
        if sid in (
            SolutionID.EMBEDDED_INFINITE_POLYNOMIAL,
            SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING,
            SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL,
        ):
            if all(v is not None for v in (inputs.a, inputs.z, inputs.t)):
                if all(math.isfinite(v) for v in (inputs.a, inputs.z, inputs.t)):
                    if inputs.a + inputs.z >= inputs.t:
                        result.add_error(
                            "z",
                            f"Embedded crack: a + z ({inputs.a + inputs.z:.3f}) "
                            f"must be less than t ({inputs.t} mm)."
                        )
                    if inputs.z - inputs.a <= 0.0:
                        result.add_error(
                            "z",
                            f"Embedded crack: z ({inputs.z}) must be greater "
                            f"than a ({inputs.a}) (crack must not break the surface)."
                        )

    # ------------------------------------------------------------------
    def _validate_stress_table(self, table: List[ArbitraryStressPoint],
                                result: ValidationResult) -> None:
        if not table or len(table) < 2:
            result.add_error(
                "stress_table",
                "Arbitrary stress profile requires at least 2 data points."
            )
            return

        for i, pt in enumerate(table):
            if not math.isfinite(pt.x_over_t):
                result.add_error(
                    "stress_table",
                    f"Row {i+1}: x/t value is not a finite number."
                )
            elif not (0.0 <= pt.x_over_t <= 1.0):
                result.add_error(
                    "stress_table",
                    f"Row {i+1}: x/t = {pt.x_over_t:.4f} must be between 0 and 1."
                )
            if not math.isfinite(pt.stress_mpa):
                result.add_error(
                    "stress_table",
                    f"Row {i+1}: stress value is not a finite number."
                )

        # Check monotone x/t
        xs = [pt.x_over_t for pt in table]
        if xs != sorted(xs):
            result.add_warning(
                "stress_table",
                "Stress table x/t values are not in ascending order; "
                "they will be sorted before integration."
            )

        # Check coverage
        if xs[0] > 0.0 or xs[-1] < 1.0:
            result.add_warning(
                "stress_table",
                "Stress table does not span x/t = 0 to 1; "
                "extrapolation may introduce error."
            )


# ---------------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------------

def validate_inputs(inputs: CrackInputs) -> ValidationResult:
    """Module-level convenience wrapper."""
    return InputValidator().validate(inputs)
