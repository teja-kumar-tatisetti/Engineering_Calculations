"""
Headless startup verification -- imports all modules, runs engine,
validates samples, checks project save/load. No GUI window opened.
"""
import sys, os, traceback
# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("\n-- Pythagoras Professional -- Startup Verification --\n")

errors = []
passed = []

def check(label, fn):
    try:
        fn()
        passed.append(label)
        print(f"  PASS  {label}")
    except Exception as exc:
        errors.append((label, traceback.format_exc()))
        print(f"  FAIL  {label}: {exc}")

# Core imports
check("core.logger import",         lambda: __import__("core.logger"))
check("core.settings import",       lambda: __import__("core.settings"))
check("core.theme import",          lambda: __import__("core.theme"))
check("core.registry import",       lambda: __import__("core.registry"))

# Calculations
check("calculations.models import", lambda: __import__("calculations.models"))
check("calculations.validator import", lambda: __import__("calculations.validator"))
check("calculations.engine import", lambda: __import__("calculations.engine"))

# Common
check("common.project import",      lambda: __import__("common.project"))
check("common.exports import",      lambda: __import__("common.exports"))

# Modules
check("plate_crack.plotting import",lambda: __import__("modules.plate_crack.plotting"))
check("sample_cases import",        lambda: __import__("modules.plate_crack.sample_cases"))

# Engine: no fabrication when inputs are empty (missing required fields)
def _engine_all():
    from calculations.engine import SIFEngine
    from calculations.models import CrackInputs, SolutionID
    eng = SIFEngine()
    for sid in SolutionID:
        # Empty inputs — must either fail validation or return not_configured
        r = eng.calculate(CrackInputs(solution_id=sid))
        # If not calculated, KI must never be set (no fabrication)
        if not r.calculated:
            assert r.KI_mpa_sqrt_mm is None, f"Fabricated KI for {sid}!"
            assert r.KI_mpa_sqrt_m  is None
check("Engine: no fabricated KI on empty inputs", _engine_all)

# Validator: NaN/Inf handled
def _validator_edge():
    from calculations.models import CrackInputs, SolutionID
    from calculations.validator import validate_inputs
    for bad in [float("nan"), float("inf"), float("-inf")]:
        inp = CrackInputs(solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
                          t=bad, a=10.0, W=100.0, sigma_m=100.0, sigma_b=30.0)
        r = validate_inputs(inp)
        assert not r.is_valid
check("Validator: NaN/Inf edge cases", _validator_edge)

# Project: save/load/corrupt
def _project_roundtrip():
    import tempfile, json
    from common.project import Project
    with tempfile.TemporaryDirectory() as td:
        p = Project("Verify")
        p.solution_id = "through_wall_membrane_bending"
        p.inputs = {"t":"25","a":"10","W":"100","sigma_m":"150","sigma_b":"50"}
        path = p.save(os.path.join(td, "verify.ppro"))
        p2 = Project.load(path)
        assert p2.name == "Verify"
        assert p2.solution_id == "through_wall_membrane_bending"
        # Corrupt file
        try:
            bad = os.path.join(td, "bad.ppro")
            with open(bad,"w") as f: f.write("{NOT VALID}")
            Project.load(bad)
            raise AssertionError("Should have raised")
        except json.JSONDecodeError:
            pass  # expected
check("Project: save/load/corrupt", _project_roundtrip)

# Logo file exists
def _logo_exists():
    logo = os.path.join(os.path.dirname(__file__), "assets","pythagoras_logo.png")
    assert os.path.isfile(logo), f"Logo missing: {logo}"
    icon = os.path.join(os.path.dirname(__file__), "assets","pythagoras_icon.png")
    assert os.path.isfile(icon), f"Icon missing: {icon}"
check("Logo and icon files exist", _logo_exists)

# Plots (headless Agg backend)
def _plots():
    import matplotlib
    matplotlib.use("Agg")
    from calculations.models import CrackInputs, SolutionID, SIFResult
    from modules.plate_crack.plotting import (
        geometry_figure, stress_figure, ki_front_figure,
        sensitivity_figure, summary_table_figure,
    )
    inp = CrackInputs(solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
                      t=25.0, a=10.0, W=100.0, sigma_m=150.0, sigma_b=50.0)
    result = SIFResult.not_configured(inp.solution_id, "Test")
    import matplotlib.pyplot as plt
    for fn, args in [
        (geometry_figure,    (inp,)),
        (stress_figure,      (inp,)),
        (ki_front_figure,    (inp, result)),
        (sensitivity_figure, (inp, result, "a")),
        (summary_table_figure,(result,)),
    ]:
        fig = fn(*args)
        assert isinstance(fig, plt.Figure)
    plt.close("all")
check("All 5 plot types return Figure", _plots)

# Exports (headless)
def _exports():
    import tempfile
    from common.project import Project, RunRecord
    from common.exports import export_csv, export_html_report
    run = RunRecord("r1","2024-01-01T00:00:00","plate_crack_sif",
                    "s","Sol",{"t":"25"},"SI",
                    {"KI_mpa_sqrt_mm":None,"status_message":"Not configured"},
                    "valid",[],"unverified","1.0.0")
    p = Project("Export Test")
    with tempfile.TemporaryDirectory() as td:
        ok, msg = export_csv([run], os.path.join(td,"out.csv"))
        assert ok, msg
        ok2, msg2 = export_html_report(p, run, td, os.path.join(td,"report.html"))
        assert ok2, msg2
check("CSV + HTML export", _exports)

# Registry
def _registry():
    from core.registry import register_builtin_modules, get_registry
    register_builtin_modules()
    reg = get_registry()
    modules = reg.all()
    assert len(modules) >= 6
    active = reg.active_modules()
    assert any(m.module_id == "plate_crack_sif" for m in active)
check("Module registry", _registry)

# ── Summary ────────────────────────────────────────────────────────────────
print(f"\n{'-'*50}")
print(f"  Passed : {len(passed)}/{len(passed)+len(errors)}")
if errors:
    print(f"  Failed : {len(errors)}")
    for label, tb in errors:
        print(f"\n  FAIL: {label}\n{tb}")
    sys.exit(1)
else:
    print("  All checks passed. Application is ready.")
    sys.exit(0)
