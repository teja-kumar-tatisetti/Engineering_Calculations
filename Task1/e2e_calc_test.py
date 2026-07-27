"""
End-to-end calculation test: exercises the full engine pipeline
(JSON load -> validate -> dispatch -> result) for three solutions,
including KPSCL2 to verify the warning flag is set on result.
Writes output to e2e_output.txt.
"""
import sys, os
sys.path.insert(0, r"D:\Python_Intership\Task1")

from calculations.engine import get_engine
from calculations.models import CrackInputs, SolutionID, ArbitraryStressPoint

engine = get_engine()
lines = []

def pr(*args):
    line = " ".join(str(a) for a in args)
    lines.append(line)
    print(line)

pr("=" * 70)
pr("END-TO-END ENGINE TEST — Pythagoras Professional")
pr("=" * 70)

# ── Case 1: KPTC ─────────────────────────────────────────────────────────
pr("\n[CASE 1] KPTC — Through-Wall Crack")
pr("  Inputs: t=25mm, a(=c)=50mm, W=200mm, sigma_m=100 MPa, sigma_b=0")
inp1 = CrackInputs(
    solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
    t=25.0, a=50.0, W=200.0, sigma_m=100.0, sigma_b=0.0
)
r1 = engine.calculate(inp1)
pr(f"  calculated:          {r1.calculated}")
pr(f"  status_message:      {r1.status_message}")
pr(f"  KI (MPa*sqrt(mm)):   {r1.KI_mpa_sqrt_mm:.4f}")
pr(f"  KI (MPa*sqrt(m)):    {r1.KI_mpa_sqrt_m:.6f}")
pr(f"  reference:           {r1.reference}")
pr(f"  notes:")
for n in r1.calculation_notes:
    pr(f"    {n}")

# ── Case 2: KPSCE1 ───────────────────────────────────────────────────────
pr("\n[CASE 2] KPSCE1 — Semi-Elliptical Surface Crack, phi=90")
pr("  Inputs: t=25mm, a=5mm, c=20mm, W=100mm, phi=90, sigma_m=100, sigma_b=50")
inp2 = CrackInputs(
    solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
    t=25.0, a=5.0, c=20.0, W=100.0, phi=90.0,
    sigma_m=100.0, sigma_b=50.0
)
r2 = engine.calculate(inp2)
pr(f"  calculated:          {r2.calculated}")
pr(f"  status_message:      {r2.status_message}")
pr(f"  KI (MPa*sqrt(mm)):   {r2.KI_mpa_sqrt_mm:.4f}")
pr(f"  KI (MPa*sqrt(m)):    {r2.KI_mpa_sqrt_m:.6f}")
pr(f"  notes:")
for n in r2.calculation_notes:
    pr(f"    {n}")

# ── Case 3: KPSCL2 — arbitrary stress ────────────────────────────────────
pr("\n[CASE 3] KPSCL2 — Arbitrary Stress (triggers approximation warning)")
pr("  Inputs: t=25mm, a=10mm, stress_table=[(0,100),(0.5,150),(1.0,80)]")
inp3 = CrackInputs(
    solution_id=SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY,
    t=25.0, a=10.0,
    stress_table=[
        ArbitraryStressPoint(0.0,  100.0),
        ArbitraryStressPoint(0.5,  150.0),
        ArbitraryStressPoint(1.0,   80.0),
    ]
)
r3 = engine.calculate(inp3)
pr(f"  calculated:          {r3.calculated}")
pr(f"  status_message:      {r3.status_message}")
pr(f"  KI (MPa*sqrt(mm)):   {r3.KI_mpa_sqrt_mm:.4f}")
pr(f"  solution_id:         {r3.solution_id}")
pr(f"  (UI would show APPROXIMATION badge for this solution_id)")
pr(f"  notes:")
for n in r3.calculation_notes:
    pr(f"    {n}")

# ── Case 4: Validation failure ───────────────────────────────────────────
pr("\n[CASE 4] Validation failure — a >= t")
inp4 = CrackInputs(
    solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
    t=20.0, a=25.0, c=10.0, W=100.0, phi=90.0,
    sigma_m=100.0, sigma_b=0.0
)
r4 = engine.calculate(inp4)
pr(f"  calculated:          {r4.calculated}")
pr(f"  status_message:      {r4.status_message}")
pr(f"  errors:")
if r4.validation_result:
    for e in r4.validation_result.errors:
        pr(f"    [{e.field}] {e.message}")

# ── Data file status ──────────────────────────────────────────────────────
pr("\n[ENGINE STATE]")
pr(f"  Data load error:     {engine.get_data_load_error() or 'None (loaded OK)'}")
pr(f"  Solution verified flags:")
for sid in SolutionID:
    pr(f"    {sid.value:<45} verified={engine.is_solution_verified(sid)}")

pr("\n" + "=" * 70)
pr("All 4 cases completed without exception.")
pr("=" * 70)

with open(r"D:\Python_Intership\Task1\e2e_output.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("\nWritten to e2e_output.txt")
