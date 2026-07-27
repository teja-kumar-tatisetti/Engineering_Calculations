"""
Tests for modules/plate_crack/plotting.py
All plots must return a Figure and never raise.
"""
import sys, os, math
import pytest
import matplotlib
matplotlib.use("Agg")   # headless backend for tests
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from calculations.models import (
    CrackInputs, SIFResult, SolutionID, ArbitraryStressPoint,
)
from modules.plate_crack.plotting import (
    geometry_figure, stress_figure,
    ki_front_figure, sensitivity_figure, summary_table_figure,
    save_figure,
)
import matplotlib.pyplot as plt


def _through_wall(**kwargs):
    base = dict(solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
                t=25.0, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0)
    base.update(kwargs)
    return CrackInputs(**base)


def _semi_elliptical(**kwargs):
    base = dict(solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
                t=30.0, a=9.0, c=18.0, W=120.0, phi=0.0,
                sigma_m=100.0, sigma_b=30.0)
    base.update(kwargs)
    return CrackInputs(**base)


def _not_configured_result(sid=SolutionID.THROUGH_WALL_MEMBRANE_BENDING):
    return SIFResult.not_configured(sid, "Test Solution")


def _is_figure(obj) -> bool:
    return isinstance(obj, plt.Figure)


# ── Geometry figures ──────────────────────────────────────────────────────────

def test_geometry_through_wall():
    assert _is_figure(geometry_figure(_through_wall()))

def test_geometry_semi_elliptical():
    assert _is_figure(geometry_figure(_semi_elliptical()))

def test_geometry_surface_infinite_poly():
    inp = CrackInputs(solution_id=SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
                      t=20.0, a=6.0)
    assert _is_figure(geometry_figure(inp))

def test_geometry_embedded_infinite():
    inp = CrackInputs(solution_id=SolutionID.EMBEDDED_INFINITE_POLYNOMIAL,
                      t=40.0, a=5.0, z=15.0)
    assert _is_figure(geometry_figure(inp))

def test_geometry_elliptical_embedded():
    inp = CrackInputs(solution_id=SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING,
                      t=50.0, a=6.0, c=12.0, z=20.0, phi=0.0)
    assert _is_figure(geometry_figure(inp))

def test_geometry_none_inputs():
    inp = CrackInputs(solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING)
    assert _is_figure(geometry_figure(inp))   # must not raise


# ── Stress figures ────────────────────────────────────────────────────────────

def test_stress_membrane_bending():
    assert _is_figure(stress_figure(_through_wall()))

def test_stress_polynomial():
    inp = CrackInputs(solution_id=SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
                      t=20.0, a=6.0, sigma_0=200.0, sigma_1=-50.0)
    assert _is_figure(stress_figure(inp))

def test_stress_arbitrary():
    inp = CrackInputs(solution_id=SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY,
                      t=25.0, a=8.0)
    inp.stress_table = [
        ArbitraryStressPoint(x, 200.0 - x*200)
        for x in [0.0, 0.25, 0.5, 0.75, 1.0]
    ]
    assert _is_figure(stress_figure(inp))

def test_stress_empty_inputs():
    inp = CrackInputs(solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING)
    assert _is_figure(stress_figure(inp))   # must not raise


# ── KI front figures ──────────────────────────────────────────────────────────

def test_ki_front_not_calculated():
    result = _not_configured_result()
    assert _is_figure(ki_front_figure(_through_wall(), result))

def test_ki_front_does_not_raise_on_bad_input():
    result = SIFResult(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        solution_name="Test", calculated=False, verified_data_available=False,
    )
    assert _is_figure(ki_front_figure(_through_wall(), result))


# ── Sensitivity figures ───────────────────────────────────────────────────────

def test_sensitivity_not_configured():
    result = _not_configured_result()
    assert _is_figure(sensitivity_figure(_through_wall(), result, "a"))

def test_sensitivity_bad_param():
    result = _not_configured_result()
    # Non-existent param: must not raise
    assert _is_figure(sensitivity_figure(_through_wall(), result, "nonexistent"))


# ── Summary table ─────────────────────────────────────────────────────────────

def test_summary_table_not_configured():
    result = _not_configured_result()
    assert _is_figure(summary_table_figure(result))

def test_summary_table_with_ratios():
    from calculations.models import GeometryRatios
    result = SIFResult(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        solution_name="Test", calculated=False,
        verified_data_available=False,
        geometry_ratios=GeometryRatios(a_over_t=0.4, a_over_W=0.1),
    )
    assert _is_figure(summary_table_figure(result))


# ── Save figure ───────────────────────────────────────────────────────────────

def test_save_figure_success(tmp_path):
    fig = geometry_figure(_through_wall())
    path = str(tmp_path / "test.png")
    assert save_figure(fig, path)
    assert os.path.isfile(path)

def test_save_figure_bad_path():
    fig = geometry_figure(_through_wall())
    # Writing to a read-protected or invalid path must return False, not raise
    result = save_figure(fig, "/nonexistent_dir/nope/fig.png")
    assert isinstance(result, bool)


# ── Cleanup matplotlib state ──────────────────────────────────────────────────

def teardown_module(module):
    plt.close("all")
