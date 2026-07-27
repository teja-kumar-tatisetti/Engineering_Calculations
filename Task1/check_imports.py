"""Quick import check for all modules."""
import sys, os, traceback
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib; matplotlib.use("Agg")

MODULES = [
    "core.theme", "core.registry", "core.settings", "core.logger",
    "common.project", "common.dialogs", "common.exports",
    "calculations.models", "calculations.validator",
    "calculations.engine", "calculations.solvers",
    "modules.plate_crack.plotting", "modules.plate_crack.sample_cases",
    "modules.plate_crack.views.input_view",
    "modules.plate_crack.views.results_view",
    "modules.plate_crack.views.analysis_view",
    "main_window",
]

errors = []
for mod in MODULES:
    try:
        __import__(mod)
        print(f"  OK    {mod}", flush=True)
    except Exception as e:
        errors.append((mod, str(e)))
        print(f"  FAIL  {mod} : {e}", flush=True)
        traceback.print_exc()

print(f"\nResult: {len(MODULES)-len(errors)}/{len(MODULES)} OK", flush=True)
if errors:
    print("Failed:", [e[0] for e in errors], flush=True)
    sys.exit(1)
sys.exit(0)
