"""
Calculation engine for Pythagoras Professional.
Routes requests to verified solver functions in calculations/solvers.py.
Only solutions marked verified=true in verified_solution_data.json are computed.
"""
from __future__ import annotations

import json
import logging
import math
import os
from typing import Optional, List

from calculations.models import (
    CrackInputs, SIFResult, GeometryRatios, SolutionID,
    SOLUTION_DISPLAY_NAMES,
)
from calculations.validator import validate_inputs
from calculations.solvers import (
    solve_KPTC, solve_KPSCL1, solve_KPSCL2,
    solve_KPSCE1, solve_KPSCE2, solve_KPSCE3,
    solve_KPECL, solve_KPECE1, solve_KPECE2,
    GeometryLimitError, SolverDataError,
)

logger = logging.getLogger(__name__)

_DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "verified_solution_data.json"
)
_MM_TO_M = math.sqrt(1.0 / 1000.0)


class SIFEngine:
    def __init__(self):
        self._solution_data: dict = {}
        self._data_load_error: Optional[str] = None
        self._load_solution_data()

    def _load_solution_data(self) -> None:
        try:
            if not os.path.isfile(_DATA_FILE):
                self._data_load_error = f"Solution data file not found: {_DATA_FILE}"
                logger.warning(self._data_load_error)
                return
            with open(_DATA_FILE, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            if not isinstance(raw, dict) or "solutions" not in raw:
                self._data_load_error = "Solution data file malformed (missing 'solutions' key)."
                logger.error(self._data_load_error)
                return
            self._solution_data = raw["solutions"]
            logger.info("Loaded solution data from %s (%d solutions)",
                        _DATA_FILE, len(self._solution_data))
        except json.JSONDecodeError as exc:
            self._data_load_error = f"JSON parse error: {exc}"
            logger.error(self._data_load_error)
        except OSError as exc:
            self._data_load_error = f"Cannot read solution data file: {exc}"
            logger.error(self._data_load_error)

    def reload_solution_data(self) -> Optional[str]:
        self._solution_data = {}
        self._data_load_error = None
        self._load_solution_data()
        return self._data_load_error

    def is_solution_verified(self, solution_id: str) -> bool:
        entry = self._solution_data.get(solution_id)
        return bool(entry and entry.get("verified", False))

    def get_solution_note(self, solution_id: str) -> str:
        return self._solution_data.get(solution_id, {}).get(
            "verification_note",
            "Verified equation data has not yet been configured for this solution."
        )

    def get_solution_reference(self, solution_id: str) -> Optional[str]:
        return self._solution_data.get(solution_id, {}).get("reference")

    def get_geometry_limits(self, solution_id: str) -> dict:
        return self._solution_data.get(solution_id, {}).get("geometry_limits", {})

    def get_data_load_error(self) -> Optional[str]:
        return self._data_load_error

    # ── Public entry point ────────────────────────────────────────────────────

    def calculate(self, inputs: CrackInputs) -> SIFResult:
        sid  = inputs.solution_id
        name = SOLUTION_DISPLAY_NAMES.get(sid, sid)
        try:
            if not self.is_solution_verified(sid):
                return SIFResult.not_configured(sid, name, self.get_solution_note(sid))

            validation = validate_inputs(inputs)
            if not validation.is_valid:
                return SIFResult.validation_failed(sid, name, validation)

            ratios = self._compute_ratios(inputs)
            result = self._dispatch(inputs, name, ratios)

            if validation.warnings:
                for w in validation.warnings:
                    result.calculation_notes.append(f"Input warning [{w.field}]: {w.message}")
            result.validation_result = validation
            result.reference = self.get_solution_reference(sid)
            return result

        except (GeometryLimitError, SolverDataError) as exc:
            logger.warning("Solver limit/data error for %s: %s", sid, exc)
            return SIFResult(
                solution_id=sid, solution_name=name,
                calculated=False, verified_data_available=True,
                status_message=str(exc),
            )
        except Exception as exc:
            logger.exception("Unexpected error in calculate for %s", sid)
            return SIFResult(
                solution_id=sid, solution_name=name,
                calculated=False, verified_data_available=True,
                status_message=(
                    "An unexpected calculation error occurred. "
                    "Please check inputs and try again."
                ),
            )

    # ── Dispatch ──────────────────────────────────────────────────────────────

    def _dispatch(self, inputs: CrackInputs, name: str,
                  ratios: GeometryRatios) -> SIFResult:
        sid = inputs.solution_id
        if   sid == SolutionID.THROUGH_WALL_MEMBRANE_BENDING:
            return self._run_KPTC(inputs, name, ratios)
        elif sid == SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL:
            return self._run_KPSCL1(inputs, name, ratios)
        elif sid == SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY:
            return self._run_KPSCL2(inputs, name, ratios)
        elif sid == SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING:
            return self._run_KPSCE1(inputs, name, ratios)
        elif sid == SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL:
            return self._run_KPSCE2(inputs, name, ratios)
        elif sid == SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY:
            return self._run_KPSCE3(inputs, name, ratios)
        elif sid == SolutionID.EMBEDDED_INFINITE_POLYNOMIAL:
            return self._run_KPECL(inputs, name, ratios)
        elif sid == SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING:
            return self._run_KPECE1(inputs, name, ratios)
        elif sid == SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL:
            return self._run_KPECE2(inputs, name, ratios)
        return SIFResult.not_configured(sid, name, "No dispatch mapping found.")

    # ── Individual solver wrappers ────────────────────────────────────────────

    def _make_result(self, sid, name, ki_mm, notes, ratios, ref, extra_notes=None):
        r = SIFResult(
            solution_id=sid, solution_name=name,
            KI_mpa_sqrt_mm=ki_mm,
            KI_mpa_sqrt_m=ki_mm * _MM_TO_M,
            calculated=True,
            verified_data_available=True,
            status_message="Calculation complete.",
            reference=ref,
            geometry_ratios=ratios,
            calculation_notes=list(notes or []) + list(extra_notes or []),
        )
        return r

    def _run_KPTC(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        r = solve_KPTC(
            sigma_m=inp.sigma_m, sigma_b=inp.sigma_b,
            t=inp.t, c=inp.a,   # NOTE: for through-wall, 'a' input = crack half-length c
            W=inp.W, pc=0.0,
        )
        notes = [
            f"Eq. 9B.9: Mb = {r.Mb:.6f}",
            f"Eq. 9B.10: ψ = {r.psi:.6f}",
            f"Eq. 9B.11: fw = {r.fw:.6f}",
            f"c/W = {r.c_over_W:.4f}  (limit: 0 < c/W < 1.0)",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPSCL1(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        sigma = [getattr(inp, f"sigma_{i}") or 0.0 for i in range(5)]
        r = solve_KPSCL1(sigma=sigma, a=inp.a, t=inp.t)
        notes = [
            f"a/t = {r.a_over_t:.4f}",
            f"G0={r.G[0]:.4f}, G1={r.G[1]:.4f}, G2={r.G[2]:.4f}, "
            f"G3={r.G[3]:.4f}, G4={r.G[4]:.4f}",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPSCL2(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        profile = [(pt.x_over_t, pt.stress_mpa) for pt in inp.stress_table]
        r = solve_KPSCL2(stress_profile=profile, a=inp.a, t=inp.t)
        notes = [
            f"a/t = {r.a_over_t:.4f}",
            f"Integration points: {len(profile)}",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPSCE1(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        r = solve_KPSCE1(
            sigma_m=inp.sigma_m, sigma_b=inp.sigma_b,
            a=inp.a, c=inp.c, t=inp.t, W=inp.W,
            phi_deg=inp.phi or 0.0,
        )
        notes = [
            f"Q = {r.Q:.6f}",
            f"fw = {r.fw:.6f}",
            f"Mm = {r.Mm:.6f}",
            f"Mb = {r.Mb:.6f}",
            f"H = {r.H:.6f}",
            f"g = {r.g:.6f}",
            f"f_phi = {r.f_phi:.6f}",
            f"a/t={r.a_over_t:.4f}, a/c={r.a_over_c:.4f}, c/W={r.c_over_W:.4f}, phi={r.phi_deg:.2f}°",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPSCE2(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        sigma = [getattr(inp, f"sigma_{i}") or 0.0 for i in range(5)]
        r = solve_KPSCE2(
            sigma=sigma, a=inp.a, c=inp.c, t=inp.t, W=inp.W,
            phi_deg=inp.phi or 0.0,
        )
        notes = [
            f"a/t={r.a_over_t:.4f}, a/c={r.a_over_c:.4f}, phi={r.phi_deg:.2f}°",
            f"G=[{', '.join(f'{g:.4f}' for g in r.G)}]",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPSCE3(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        profile = [(pt.x_over_t, pt.stress_mpa) for pt in inp.stress_table]
        r = solve_KPSCE3(
            stress_profile=profile, a=inp.a, c=inp.c, t=inp.t, W=inp.W,
            phi_deg=inp.phi or 0.0,
        )
        notes = [
            f"a/t={r.a_over_t:.4f}, a/c={r.a_over_c:.4f}, phi={r.phi_deg:.2f}°",
            f"Integration points: {len(profile)}",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPECL(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        sigma = [getattr(inp, f"sigma_{i}") or 0.0 for i in range(5)]
        # For embedded: inp.z = distance from surface to crack CENTRE
        # d1 = z - a  (distance from surface to near crack face)
        d1 = (inp.z or 0.0) - inp.a
        if d1 <= 0:
            raise GeometryLimitError(
                f"KPECL: z must be > a so that d1=z-a > 0 (d1={d1:.3f} mm)."
            )
        r = solve_KPECL(sigma=sigma, a=inp.a, d1=d1, t=inp.t)
        ki_use = max(abs(r.KI_A_mpa_sqrt_mm), abs(r.KI_B_mpa_sqrt_mm))
        notes = [
            f"d1/t={r.d1_over_t:.4f}, a/d1={r.a_over_d1:.4f}",
            f"KI at Point A = {r.KI_A_mpa_sqrt_mm:.4f} MPa√mm",
            f"KI at Point B = {r.KI_B_mpa_sqrt_mm:.4f} MPa√mm",
            f"G_A=[{', '.join(f'{g:.4f}' for g in r.G_A)}]",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, ki_use,
                                 notes, ratios, r.eq_ref)

    def _run_KPECE1(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        d1 = (inp.z or 0.0) - inp.a
        if d1 <= 0:
            raise GeometryLimitError(
                f"KPECE1: z must be > a so that d1=z-a > 0 (d1={d1:.3f} mm)."
            )
        r = solve_KPECE1(
            sigma_m=inp.sigma_m, sigma_b=inp.sigma_b,
            a=inp.a, c=inp.c, d1=d1, t=inp.t, W=inp.W,
            phi_deg=inp.phi or 0.0,
        )
        notes = [
            f"Q = {r.Q:.6f}",
            f"Mm = {r.Mm:.6f}, Mb = {r.Mb:.6f}",
            f"sigma_me = {r.sigma_me:.4f} MPa",
            f"sigma_be = {r.sigma_be:.4f} MPa",
            f"phi = {r.phi_deg:.2f}°",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    def _run_KPECE2(self, inp: CrackInputs, name: str, ratios) -> SIFResult:
        sigma = [getattr(inp, f"sigma_{i}") or 0.0 for i in range(5)]
        d1 = (inp.z or 0.0) - inp.a
        if d1 <= 0:
            raise GeometryLimitError(
                f"KPECE2: z must be > a so that d1=z-a > 0 (d1={d1:.3f} mm)."
            )
        r = solve_KPECE2(
            sigma=sigma, a=inp.a, c=inp.c, d1=d1, t=inp.t, W=inp.W,
            phi_deg=inp.phi or 0.0,
        )
        notes = [
            f"a/c={r.a_over_c:.4f}, d1/t={r.d1_over_t:.4f}, a/d1={r.a_over_d1:.4f}",
            f"phi={r.phi_deg:.2f}°",
            f"G=[{', '.join(f'{g:.4f}' for g in r.G)}]",
            r.eq_ref,
        ]
        return self._make_result(inp.solution_id, name, r.KI_mpa_sqrt_mm,
                                 notes, ratios, r.eq_ref)

    # ── Utility ───────────────────────────────────────────────────────────────

    def _compute_ratios(self, inputs: CrackInputs) -> GeometryRatios:
        ratios = GeometryRatios()
        try:
            if inputs.a and inputs.t:
                ratios.a_over_t = inputs.a / inputs.t
            if inputs.a and inputs.c:
                ratios.a_over_c = inputs.a / inputs.c
            if inputs.a and inputs.W:
                ratios.a_over_W = inputs.a / inputs.W
            if inputs.c and inputs.W:
                ratios.c_over_W = inputs.c / inputs.W
            if inputs.z and inputs.t:
                ratios.z_over_t = inputs.z / inputs.t
        except (TypeError, ZeroDivisionError):
            pass
        return ratios

    @staticmethod
    def convert_ki_mm_to_m(ki_mpa_sqrt_mm: float) -> float:
        return ki_mpa_sqrt_mm * _MM_TO_M


_engine_instance: Optional[SIFEngine] = None

def get_engine() -> SIFEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = SIFEngine()
    return _engine_instance
