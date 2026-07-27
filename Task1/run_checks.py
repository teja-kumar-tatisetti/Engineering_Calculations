"""
Headless verification of all critical components.
Run: python run_checks.py
"""
import sys, os, traceback, importlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

passed = []
failed = []

def chk(label, fn):
    try:
        fn()
        passed.append(label)
        print(f"  PASS  {label}", flush=True)
    except Exception as exc:
        failed.append(label)
        print(f"  FAIL  {label}: {exc}", flush=True)
        traceback.print_exc()

print("\n-- Pythagoras Professional -- Run Checks --\n", flush=True)

# ── 1. Core imports ───────────────────────────────────────────────────────────
for mod in ["core.logger","core.settings","core.theme","core.registry"]:
    chk(mod, lambda m=mod: importlib.import_module(m))

# ── 2. Calculation layer ──────────────────────────────────────────────────────
for mod in ["calculations.models","calculations.validator",
            "calculations.engine","calculations.solvers"]:
    chk(mod, lambda m=mod: importlib.import_module(m))

# ── 3. Common layer ───────────────────────────────────────────────────────────
for mod in ["common.project","common.exports"]:
    chk(mod, lambda m=mod: importlib.import_module(m))

# ── 4. Module layer (use importlib to avoid dotted-name issues) ───────────────
def _import_plotting():
    import matplotlib
    matplotlib.use("Agg")   # headless for this check script
    importlib.import_module("modules.plate_crack.plotting")

chk("modules.plate_crack.plotting",    _import_plotting)
chk("modules.plate_crack.sample_cases",
    lambda: importlib.import_module("modules.plate_crack.sample_cases"))

# ── 5. Engine: no fabricated KI on empty inputs ───────────────────────────────
def _engine_no_fab():
    from calculations.engine import SIFEngine
    from calculations.models import CrackInputs, SolutionID
    eng = SIFEngine()
    for sid in SolutionID:
        r = eng.calculate(CrackInputs(solution_id=sid))
        if not r.calculated:
            assert r.KI_mpa_sqrt_mm is None, f"Fabricated KI for {sid}"
chk("Engine: no fabricated KI on empty inputs", _engine_no_fab)

# ── 6. Engine: KPTC returns real KI ──────────────────────────────────────────
def _engine_kptc():
    from calculations.engine import SIFEngine
    from calculations.models import CrackInputs, SolutionID
    eng = SIFEngine()
    r = eng.calculate(CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=25.0, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0,
    ))
    assert r.calculated, f"KPTC not calculated: {r.status_message}"
    assert r.KI_mpa_sqrt_mm > 0, f"KI not positive: {r.KI_mpa_sqrt_mm}"
chk("Engine: KPTC computes real KI", _engine_kptc)

# ── 7. Engine: KPSCE1 returns real KI ────────────────────────────────────────
def _engine_kpsce1():
    from calculations.engine import SIFEngine
    from calculations.models import CrackInputs, SolutionID
    eng = SIFEngine()
    r = eng.calculate(CrackInputs(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=30.0, a=9.0, c=18.0, W=120.0, phi=90.0,
        sigma_m=100.0, sigma_b=0.0,
    ))
    assert r.calculated, f"KPSCE1 not calculated: {r.status_message}"
    assert r.KI_mpa_sqrt_mm > 0
chk("Engine: KPSCE1 computes real KI", _engine_kpsce1)

# ── 8. Engine: KPSCL1 polynomial returns real KI ─────────────────────────────
def _engine_kpscl1():
    from calculations.engine import SIFEngine
    from calculations.models import CrackInputs, SolutionID
    eng = SIFEngine()
    r = eng.calculate(CrackInputs(
        solution_id=SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
        t=50.0, a=10.0,
        sigma_0=100.0, sigma_1=0.0, sigma_2=0.0, sigma_3=0.0, sigma_4=0.0,
    ))
    assert r.calculated, f"KPSCL1 not calculated: {r.status_message}"
    assert r.KI_mpa_sqrt_mm > 0
chk("Engine: KPSCL1 computes real KI", _engine_kpscl1)

# ── 9. Validator: NaN/Inf edge cases ─────────────────────────────────────────
def _validator_nan():
    from calculations.models import CrackInputs, SolutionID
    from calculations.validator import validate_inputs
    for bad in [float("nan"), float("inf"), float("-inf")]:
        inp = CrackInputs(
            solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
            t=bad, a=9.0, c=18.0, W=120.0, phi=0.0,
            sigma_m=100.0, sigma_b=0.0,
        )
        assert not validate_inputs(inp).is_valid, f"Expected invalid for t={bad}"
chk("Validator: NaN/Inf edge cases", _validator_nan)

# ── 10. Project: save / load / corrupt JSON ───────────────────────────────────
def _project():
    import tempfile, json
    from common.project import Project
    with tempfile.TemporaryDirectory() as td:
        p = Project("Verify")
        p.solution_id = "through_wall_membrane_bending"
        p.inputs = {"t": "25", "a": "10", "W": "100"}
        path = p.save(os.path.join(td, "verify.ppro"))
        p2 = Project.load(path)
        assert p2.name == "Verify"
        assert p2.solution_id == "through_wall_membrane_bending"
        bad = os.path.join(td, "bad.ppro")
        with open(bad, "w") as f:
            f.write("{NOT VALID JSON}")
        try:
            Project.load(bad)
            raise AssertionError("Should have raised JSONDecodeError")
        except json.JSONDecodeError:
            pass   # expected
chk("Project: save/load/corrupt JSON", _project)

# ── 11. Logo files ────────────────────────────────────────────────────────────
def _logos():
    here = os.path.dirname(os.path.abspath(__file__))
    logo = os.path.join(here, "assets", "pythagoras_logo.png")
    icon = os.path.join(here, "assets", "pythagoras_icon.png")
    assert os.path.isfile(logo), f"Missing logo: {logo}"
    assert os.path.isfile(icon), f"Missing icon: {icon}"
chk("Logo and icon files exist", _logos)

# ── 12. All 5 plot types (headless Agg) ──────────────────────────────────────
def _plots():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from calculations.models import CrackInputs, SolutionID, SIFResult
    from modules.plate_crack.plotting import (
        geometry_figure, stress_figure, ki_front_figure,
        sensitivity_figure, summary_table_figure,
    )
    inp = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=25.0, a=10.0, W=100.0, sigma_m=150.0, sigma_b=50.0,
    )
    result = SIFResult.not_configured(inp.solution_id, "Test")
    for fn, args in [
        (geometry_figure,      (inp,)),
        (stress_figure,        (inp,)),
        (ki_front_figure,      (inp, result)),
        (sensitivity_figure,   (inp, result, "a")),
        (summary_table_figure, (result,)),
    ]:
        fig = fn(*args)
        assert isinstance(fig, plt.Figure), f"{fn.__name__} did not return Figure"
    plt.close("all")
chk("All 5 plot types return Figure", _plots)

# ── 13. CSV + HTML export ─────────────────────────────────────────────────────
def _exports():
    import tempfile
    from common.project import Project, RunRecord
    from common.exports import export_csv, export_html_report
    run = RunRecord(
        "r1", "2024-01-01T00:00:00", "plate_crack_sif",
        "sol", "Solution A", {"t": "25", "a": "10"}, "SI",
        {"KI_mpa_sqrt_mm": None, "KI_mpa_sqrt_m": None, "status_message": "Not configured"},
        "valid", [], "unverified", "1.0.0",
    )
    p = Project("Export Test")
    with tempfile.TemporaryDirectory() as td:
        ok, msg = export_csv([run], os.path.join(td, "out.csv"))
        assert ok, f"CSV failed: {msg}"
        ok2, msg2 = export_html_report(p, run, td, os.path.join(td, "report.html"))
        assert ok2, f"HTML failed: {msg2}"
chk("CSV + HTML export", _exports)

# ── 14. Module registry ───────────────────────────────────────────────────────
def _registry():
    from core.registry import register_builtin_modules, get_registry
    register_builtin_modules()
    reg = get_registry()
    assert len(reg.all()) >= 6, f"Expected >=6 modules, got {len(reg.all())}"
    active = reg.active_modules()
    assert any(m.module_id == "plate_crack_sif" for m in active)
chk("Module registry", _registry)

# ── 15. KPTC regression value ────────────────────────────────────────────────
def _kptc_regression():
    import math
    from calculations.solvers import solve_KPTC
    # Hand-traced: sigma_m=200, sigma_b=0, t=10, c=25, W=100
    # KI = 200 * sqrt(pi*25) * sqrt(sec(pi*25/200))
    psi = 10.0 / (25.0 * math.sqrt(10.0))
    num = 0.302327 + 70.50193*psi + 110.305*psi**2
    den = 1.0 + 110.960*psi + 98.7089*psi**2 + 0.753594*psi**3
    Mb  = num / den
    fw  = math.sqrt(1.0 / math.cos(math.pi*25.0/(2.0*100.0)))
    expected = 200.0 * math.sqrt(math.pi*25.0) * fw
    r = solve_KPTC(sigma_m=200.0, sigma_b=0.0, t=10.0, c=25.0, W=100.0)
    diff = abs(r.KI_mpa_sqrt_mm - expected) / expected
    assert diff < 1e-8, f"KPTC regression: {r.KI_mpa_sqrt_mm:.4f} vs {expected:.4f}"
chk("KPTC regression (hand-traced)", _kptc_regression)

# ── 16. KPSCL1 Table 9B.2 coefficient check ───────────────────────────────────
def _kpscl1_table():
    from calculations.solvers import _G_i_KPSCL1
    # G0 at a/t=0.2 must match Table 9B.2: 1.3587
    G0 = _G_i_KPSCL1(0, 0.2)
    assert abs(G0 - 1.358700) / 1.358700 < 5e-4, f"G0(a/t=0.2)={G0:.6f} vs 1.3587"
    G0_06 = _G_i_KPSCL1(0, 0.6)
    assert abs(G0_06 - 4.008200) / 4.008200 < 5e-4
chk("KPSCL1 Table 9B.2 coefficients", _kpscl1_table)

# ── Summary ───────────────────────────────────────────────────────────────────
print(f"\n{'='*52}", flush=True)
print(f"  Passed : {len(passed)}/{len(passed)+len(failed)}", flush=True)
if failed:
    print(f"  FAILED : {', '.join(failed)}", flush=True)
    sys.exit(1)
else:
    print("  All checks passed. Application is ready.", flush=True)
    sys.exit(0)
