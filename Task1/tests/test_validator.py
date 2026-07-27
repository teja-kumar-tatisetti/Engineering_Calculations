"""
Tests for calculations/validator.py
"""
import math
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from calculations.models import CrackInputs, ArbitraryStressPoint, SolutionID
from calculations.validator import validate_inputs


def make_through_wall(**kwargs):
    base = dict(solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
                t=25.0, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0)
    base.update(kwargs)
    return CrackInputs(**base)


def make_semi_elliptical(**kwargs):
    base = dict(solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
                t=30.0, a=9.0, c=18.0, W=120.0, phi=0.0,
                sigma_m=100.0, sigma_b=30.0)
    base.update(kwargs)
    return CrackInputs(**base)


# ── Valid inputs pass ────────────────────────────────────────────────────────

def test_through_wall_valid():
    result = validate_inputs(make_through_wall())
    assert result.is_valid, [m.message for m in result.errors]


def test_semi_elliptical_valid():
    result = validate_inputs(make_semi_elliptical())
    assert result.is_valid


# ── Missing required fields ──────────────────────────────────────────────────

def test_missing_t():
    inp = make_through_wall(t=None)
    result = validate_inputs(inp)
    assert not result.is_valid
    fields = [m.field for m in result.errors]
    assert "t" in fields


def test_missing_a():
    inp = make_through_wall(a=None)
    result = validate_inputs(inp)
    assert not result.is_valid


def test_missing_sigma_m():
    inp = make_through_wall(sigma_m=None)
    result = validate_inputs(inp)
    assert not result.is_valid


# ── Negative / zero dimensions ───────────────────────────────────────────────

def test_zero_t():
    inp = make_through_wall(t=0.0)
    result = validate_inputs(inp)
    assert not result.is_valid


def test_negative_a():
    inp = make_through_wall(a=-5.0)
    result = validate_inputs(inp)
    assert not result.is_valid


# ── NaN and Infinity ─────────────────────────────────────────────────────────

def test_nan_t():
    inp = make_through_wall(t=float("nan"))
    result = validate_inputs(inp)
    assert not result.is_valid


def test_inf_a():
    inp = make_through_wall(a=float("inf"))
    result = validate_inputs(inp)
    assert not result.is_valid


def test_neg_inf_sigma():
    inp = make_through_wall(sigma_m=float("-inf"))
    result = validate_inputs(inp)
    assert not result.is_valid


# ── Cross-field checks ───────────────────────────────────────────────────────

def test_a_greater_than_t():
    """For surface/embedded cracks, a > t must be an error.
    NOTE: KPTC uses 'a' as crack half-length c (not depth), so this check
    does NOT apply to KPTC. Use KPSCE1 (semi-elliptical surface crack) here."""
    from calculations.models import SolutionID
    inp = CrackInputs(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=25.0, a=30.0, c=60.0, W=200.0, phi=0.0,
        sigma_m=100.0, sigma_b=30.0,
    )
    result = validate_inputs(inp)
    assert not result.is_valid


def test_a_equals_t():
    """a == t is also invalid for surface cracks."""
    from calculations.models import SolutionID
    inp = CrackInputs(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=25.0, a=25.0, c=50.0, W=200.0, phi=0.0,
        sigma_m=100.0, sigma_b=30.0,
    )
    result = validate_inputs(inp)
    assert not result.is_valid


def test_c_exceeds_half_W():
    inp = make_semi_elliptical(c=70.0, W=100.0)
    result = validate_inputs(inp)
    assert not result.is_valid


def test_a_over_t_warning():
    """a/t = 0.85 → warning but still valid, for surface cracks (not KPTC)."""
    from calculations.models import SolutionID
    inp = CrackInputs(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=25.0, a=21.25, c=42.5, W=200.0, phi=0.0,
        sigma_m=100.0, sigma_b=30.0,
    )
    result = validate_inputs(inp)
    assert result.is_valid
    assert any("a/t" in m.message or "0.8" in m.message for m in result.warnings)


# ── Phi angle ────────────────────────────────────────────────────────────────

def test_phi_out_of_range():
    inp = make_semi_elliptical(phi=400.0)
    result = validate_inputs(inp)
    assert not result.is_valid


def test_phi_valid_boundary():
    inp = make_semi_elliptical(phi=0.0)
    assert validate_inputs(inp).is_valid
    inp2 = make_semi_elliptical(phi=360.0)
    assert validate_inputs(inp2).is_valid


# ── Embedded crack cross-field ───────────────────────────────────────────────

def test_embedded_z_too_large():
    inp = CrackInputs(
        solution_id=SolutionID.EMBEDDED_INFINITE_POLYNOMIAL,
        t=40.0, a=8.0, z=35.0,
        sigma_0=100.0,
    )
    result = validate_inputs(inp)
    assert not result.is_valid


# ── Arbitrary stress table ───────────────────────────────────────────────────

def _make_arb(**kwargs):
    base = dict(solution_id=SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY,
                t=25.0, a=8.0)
    base.update(kwargs)
    return CrackInputs(**base)


def test_stress_table_too_few_rows():
    inp = _make_arb()
    inp.stress_table = [ArbitraryStressPoint(0.0, 200.0)]
    result = validate_inputs(inp)
    assert not result.is_valid


def test_stress_table_invalid_x():
    inp = _make_arb()
    inp.stress_table = [
        ArbitraryStressPoint(0.0, 200.0),
        ArbitraryStressPoint(1.5, 100.0),   # x > 1
    ]
    result = validate_inputs(inp)
    assert not result.is_valid


def test_stress_table_nan_stress():
    inp = _make_arb()
    inp.stress_table = [
        ArbitraryStressPoint(0.0, float("nan")),
        ArbitraryStressPoint(1.0, 0.0),
    ]
    result = validate_inputs(inp)
    assert not result.is_valid


def test_stress_table_valid():
    inp = _make_arb()
    inp.stress_table = [
        ArbitraryStressPoint(x, 200.0 - x * 200)
        for x in [0.0, 0.25, 0.5, 0.75, 1.0]
    ]
    result = validate_inputs(inp)
    assert result.is_valid
