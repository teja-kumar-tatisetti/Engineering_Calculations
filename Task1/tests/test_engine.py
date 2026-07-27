"""
Tests for calculations/engine.py
"""
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from calculations.engine import SIFEngine, get_engine
from calculations.models import CrackInputs, SolutionID


def _engine():
    return SIFEngine()


# ── Solutions now verified — test that verified solutions return real KI ──────

def test_verified_solutions_return_calculated():
    """KPTC is now verified; it must return calculated=True with valid inputs."""
    engine = _engine()
    inp = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=25.0, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0,
    )
    result = engine.calculate(inp)
    assert result.calculated
    assert result.KI_mpa_sqrt_mm is not None
    assert result.KI_mpa_sqrt_mm > 0


def test_all_solutions_missing_inputs_do_not_crash():
    """Solutions with missing required inputs must return a graceful error, not crash."""
    engine = _engine()
    for sid in SolutionID:
        inp = CrackInputs(solution_id=sid)  # all fields None
        result = engine.calculate(inp)
        # Must not raise — result is either not_configured or validation_failed
        assert result is not None
        # KI must never be set when inputs are missing
        if not result.calculated:
            assert result.KI_mpa_sqrt_mm is None


# ── Verified solutions compute real KI; no fabrication ───────────────────────

def test_no_fabricated_ki_on_missing_data():
    """KPSCE1 is verified but this test uses valid inputs so KI IS expected.
    Keep the guard: the engine must never return a non-None KI when calculated=False."""
    engine = _engine()
    inp = CrackInputs(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=30.0, a=9.0, c=18.0, W=120.0, phi=0.0,
        sigma_m=100.0, sigma_b=30.0,
    )
    result = engine.calculate(inp)
    # KPSCE1 is now verified and has valid inputs → it SHOULD calculate
    assert result.calculated
    assert result.KI_mpa_sqrt_mm is not None
    # Invariant: if not calculated, KI must be None (no fabrication)
    # This invariant is tested by test_all_solutions_missing_inputs_do_not_crash


# ── Engine handles invalid inputs gracefully ─────────────────────────────────

def test_engine_nan_input_does_not_crash():
    engine = _engine()
    inp = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=float("nan"), a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0,
    )
    result = engine.calculate(inp)
    assert result is not None   # must not raise


def test_engine_inf_input_does_not_crash():
    engine = _engine()
    inp = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=float("inf"), a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0,
    )
    result = engine.calculate(inp)
    assert result is not None


# ── Geometry ratios ───────────────────────────────────────────────────────────

def test_compute_ratios_through_wall():
    engine = _engine()
    inp = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=25.0, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0,
    )
    ratios = engine._compute_ratios(inp)
    assert abs(ratios.a_over_t - 0.4) < 1e-9
    assert abs(ratios.a_over_W - 0.1) < 1e-9


def test_compute_ratios_semi_elliptical():
    engine = _engine()
    inp = CrackInputs(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=30.0, a=9.0, c=18.0, W=120.0,
    )
    ratios = engine._compute_ratios(inp)
    assert abs(ratios.a_over_c - 0.5)  < 1e-9
    assert abs(ratios.c_over_W - 0.15) < 1e-9


# ── Unit conversion ───────────────────────────────────────────────────────────

def test_ki_unit_conversion():
    import math
    val_mm = 1000.0
    val_m  = SIFEngine.convert_ki_mm_to_m(val_mm)
    assert abs(val_m - 1000.0 * math.sqrt(0.001)) < 1e-9


# ── Singleton ────────────────────────────────────────────────────────────────

def test_get_engine_singleton():
    e1 = get_engine()
    e2 = get_engine()
    assert e1 is e2


# ── Data file missing ─────────────────────────────────────────────────────────

def test_engine_with_missing_data_file(tmp_path, monkeypatch):
    import calculations.engine as eng_mod
    monkeypatch.setattr(eng_mod, "_DATA_FILE", str(tmp_path / "missing.json"))
    engine = SIFEngine()
    assert engine.get_data_load_error() is not None
    inp = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=25.0, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0,
    )
    result = engine.calculate(inp)
    assert not result.calculated


# ── Corrupt data file ─────────────────────────────────────────────────────────

def test_engine_with_corrupt_data_file(tmp_path, monkeypatch):
    import calculations.engine as eng_mod
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{not valid json!!!", encoding="utf-8")
    monkeypatch.setattr(eng_mod, "_DATA_FILE", str(bad_file))
    engine = SIFEngine()
    assert engine.get_data_load_error() is not None
