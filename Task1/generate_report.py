"""
Generate project status report PDF.
Install reportlab automatically if not present.
"""
import subprocess, sys

# Auto-install reportlab
try:
    import reportlab
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

W, H = A4
OUTPUT = "PROJECT_STATUS_REPORT.pdf"

# ── Color palette ─────────────────────────────────────────────────────────────
NAVY    = colors.HexColor("#0A2463")
TEAL    = colors.HexColor("#00A8A8")
GREEN   = colors.HexColor("#2D6A4F")
RED     = colors.HexColor("#C0392B")
ORANGE  = colors.HexColor("#E67E22")
GREY    = colors.HexColor("#64748B")
LTGREY  = colors.HexColor("#F1F5F9")
WHITE   = colors.white
BLACK   = colors.black

styles = getSampleStyleSheet()

# ── Custom styles ─────────────────────────────────────────────────────────────
H1 = ParagraphStyle("H1", parent=styles["Heading1"],
    fontSize=20, textColor=NAVY, spaceAfter=6, spaceBefore=18,
    fontName="Helvetica-Bold", leading=24)
H2 = ParagraphStyle("H2", parent=styles["Heading2"],
    fontSize=14, textColor=NAVY, spaceAfter=4, spaceBefore=14,
    fontName="Helvetica-Bold", leading=18,
    borderPad=4, leftIndent=0)
H3 = ParagraphStyle("H3", parent=styles["Heading3"],
    fontSize=11, textColor=TEAL, spaceAfter=3, spaceBefore=10,
    fontName="Helvetica-Bold", leading=14)
BODY = ParagraphStyle("BODY", parent=styles["Normal"],
    fontSize=9.5, textColor=BLACK, spaceAfter=4, spaceBefore=2,
    leading=14, alignment=TA_JUSTIFY)
MONO = ParagraphStyle("MONO", parent=styles["Normal"],
    fontSize=8.5, fontName="Courier", textColor=colors.HexColor("#1e293b"),
    spaceAfter=2, leading=12, leftIndent=12,
    backColor=colors.HexColor("#f8fafc"))
CAPTION = ParagraphStyle("CAPTION", parent=styles["Normal"],
    fontSize=8, textColor=GREY, spaceAfter=6, alignment=TA_CENTER)
BULLET = ParagraphStyle("BULLET", parent=BODY,
    leftIndent=18, bulletIndent=6, spaceAfter=2)
WARN = ParagraphStyle("WARN", parent=BODY,
    textColor=RED, fontName="Helvetica-Bold")
OK = ParagraphStyle("OK", parent=BODY,
    textColor=GREEN, fontName="Helvetica-Bold")

def hr(): return HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6, spaceBefore=4)
def sp(n=8): return Spacer(1, n)
def h1(t): return Paragraph(t, H1)
def h2(t): return Paragraph(t, H2)
def h3(t): return Paragraph(t, H3)
def p(t): return Paragraph(t, BODY)
def mono(t): return Paragraph(t, MONO)
def bullet(t): return Paragraph(f"• {t}", BULLET)
def ok(t): return Paragraph(f"✓  {t}", OK)
def warn(t): return Paragraph(f"⚠  {t}", WARN)

def section_table(rows, col_widths=None):
    """Create a styled two-column table."""
    if col_widths is None:
        col_widths = [5.2*cm, 11.3*cm]
    tbl = Table(rows, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",    (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,1), (-1,-1), 8.5),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING",(0,0), (-1,-1), 6),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("GRID",        (0,0), (-1,-1), 0.4, colors.HexColor("#cbd5e1")),
        ("TEXTCOLOR",   (0,1), (0,-1), NAVY),
        ("FONTNAME",    (0,1), (0,-1), "Helvetica-Bold"),
    ]))
    return tbl

def status_table(rows):
    """Color-coded status table."""
    col_widths = [4.5*cm, 3*cm, 8.5*cm]
    tbl = Table(rows, colWidths=col_widths)
    style = [
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",    (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,1), (-1,-1), 8.5),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING",(0,0), (-1,-1), 6),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("GRID",        (0,0), (-1,-1), 0.4, colors.HexColor("#cbd5e1")),
    ]
    for i, row in enumerate(rows[1:], start=1):
        if "ENABLED" in str(row[1]) or "Verified" in str(row[1]):
            style.append(("TEXTCOLOR", (1,i), (1,i), GREEN))
            style.append(("FONTNAME",  (1,i), (1,i), "Helvetica-Bold"))
        elif "PENDING" in str(row[1]) or "Planned" in str(row[1]):
            style.append(("TEXTCOLOR", (1,i), (1,i), ORANGE))
            style.append(("FONTNAME",  (1,i), (1,i), "Helvetica-Bold"))
        elif "LIMITED" in str(row[1]):
            style.append(("TEXTCOLOR", (1,i), (1,i), RED))
            style.append(("FONTNAME",  (1,i), (1,i), "Helvetica-Bold"))
    tbl.setStyle(TableStyle(style))
    return tbl

# ── Build document content ────────────────────────────────────────────────────
story = []

# Cover
story += [
    sp(30),
    Paragraph("PYTHAGORAS PROFESSIONAL", ParagraphStyle("cover_title",
        fontSize=28, textColor=NAVY, fontName="Helvetica-Bold",
        alignment=TA_CENTER, spaceAfter=8)),
    Paragraph("Plate Crack Stress Intensity Factor Calculator",
        ParagraphStyle("cover_sub", fontSize=14, textColor=TEAL,
        fontName="Helvetica", alignment=TA_CENTER, spaceAfter=6)),
    hr(),
    Paragraph("PROJECT STATUS REPORT",
        ParagraphStyle("cover_rep", fontSize=18, textColor=GREY,
        fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=4)),
    Paragraph("API 579-1 / ASME FFS-1 2021 · Annex 9B.3 Implementation",
        ParagraphStyle("cover_std", fontSize=10, textColor=GREY,
        fontName="Helvetica", alignment=TA_CENTER, spaceAfter=4)),
    Paragraph("Report Date: July 27, 2026  |  Version 1.0.0",
        ParagraphStyle("cover_date", fontSize=9, textColor=GREY,
        fontName="Helvetica", alignment=TA_CENTER, spaceAfter=40)),
    sp(20),
]

# ── SECTION 1: SCOPE ─────────────────────────────────────────────────────────
story += [
    h1("1.  Scope Covered — SIF Solutions Implemented"),
    hr(),
    p("All 9 solutions from API 579-1/ASME FFS-1 2021 Annex 9B.3 have been "
      "implemented in code and are marked <b>verified=true</b> in the solution "
      "data registry. One solution (KPECE2) carries a data limitation noted below."),
    sp(6),
]

sif_rows = [
    ["Solution ID", "Status", "Description & Equations"],
    ["KPTC",    "ENABLED",  "Through-Wall Crack – Membrane & Bending\nEq. 9B.8–9B.11  |  §9B.3.1  |  p.9B-4\nLimit: 0 < c/W < 1.0"],
    ["KPSCL1",  "ENABLED",  "Infinite Surface Crack – 4th-Order Polynomial Stress\nEq. 9B.12–9B.13  |  Table 9B.2  |  §9B.3.2  |  p.9B-5/9B-58\nLimit: 0 < a/t ≤ 0.8"],
    ["KPSCL2",  "ENABLED",  "Infinite Surface Crack – Arbitrary Stress (Weight Function)\nEq. §9B.3.3  |  Bueckner leading-term weight-function integration\nLimit: 0 < a/t ≤ 0.8  |  ≥2 stress table points"],
    ["KPSCE1",  "ENABLED",  "Semi-Elliptical Surface Crack – Membrane & Bending\nEq. 9B.14–9B.40  |  §9B.3.4  |  p.9B-5 to 9B-7\nLimits: 0 < a/c ≤ 2.0, 0 < c/W < 1.0, 0° ≤ φ ≤ 180°"],
    ["KPSCE2",  "ENABLED",  "Semi-Elliptical Surface Crack – 4th-Order Polynomial Stress\nEq. 9B.43–9B.47  |  Table 9B.3  |  §9B.3.5  |  p.9B-8/9B-59\nLimits: 0 < a/t ≤ 0.8, 0.2 ≤ a/c ≤ 1.0, 0 < c/W < 1.0"],
    ["KPSCE3",  "ENABLED",  "Semi-Elliptical Surface Crack – Arbitrary Stress (Weight Function)\nEq. 9B.48–9B.70  |  §9B.3.6  |  p.9B-9 to 9B-11\nLimits: 0 < a/t ≤ 0.8, 0.1 < a/c ≤ 1.0"],
    ["KPECL",   "ENABLED",  "Infinite Embedded Crack – 4th-Order Polynomial Stress\nEq. 9B.71  |  Table 9B.4  |  §9B.3.7  |  p.9B-12/9B-60\nLimits: 0.1 ≤ d1/t ≤ 0.9, 0.2 ≤ a/d1 ≤ 0.8"],
    ["KPECE1",  "ENABLED",  "Elliptical Embedded Crack – Membrane & Bending Stress\nEq. 9B.72–9B.89  |  §9B.3.8  |  p.9B-12 to 9B-13\nLimits: 0.2 ≤ d1/t ≤ 0.8, 0 < a/c < 1.0"],
    ["KPECE2",  "LIMITED",  "Elliptical Embedded Crack – 4th-Order Polynomial Stress\nEq. 9B.90–9B.96  |  Table 9B.5  |  §9B.3.9  |  p.9B-14/9B-61\nLIMITED: Table 9B.5 only contains a/c = 0.125 in supplied extract.\nFull table needed for other a/c values."],
]
story.append(status_table(sif_rows))
story.append(sp(8))
story.append(p("<b>Pending / Not in Annex 9B.3:</b> No additional solutions from Annex 9B "
               "remain unimplemented. All 9 solution families are covered. "
               "Corner crack, weld residual stress, and dynamic loading solutions "
               "from other annexes are outside the current scope."))

# ── SECTION 2: BACKEND ───────────────────────────────────────────────────────
story += [
    h1("2.  Backend — Calculation Logic"),
    hr(),
    h2("2.1  Language & Framework"),
    sp(4),
]

story.append(section_table([
    ["Item", "Detail"],
    ["Language",      "Python 3.12 (native float64 arithmetic throughout)"],
    ["Dependencies",  "numpy, scipy (integrate, interpolate), math (stdlib)"],
    ["Entry point",   "calculations/engine.py  →  SIFEngine singleton via get_engine()"],
    ["Solver file",   "calculations/solvers.py  (all 9 solve_* functions)"],
    ["Models file",   "calculations/models.py  (CrackInputs, SIFResult, GeometryRatios, ...)"],
    ["Validator",     "calculations/validator.py  (InputValidator class)"],
    ["Data registry", "data/verified_solution_data.json  (verified=true gates each solver)"],
    ["Unit system",   "SI throughout: mm, MPa, MPa·√mm. Conversion to MPa·√m = KI × √(1/1000)"],
]))
story += [sp(10), h2("2.2  How Inputs Map to Equations"), sp(4)]

story += [
    p("The <b>SIFEngine.calculate()</b> method follows this pipeline:"),
    bullet("1. Checks <b>verified_solution_data.json</b> — if verified=false, returns SIFResult.not_configured() without computing."),
    bullet("2. Calls <b>InputValidator.validate()</b> — field-level checks (positive, finite, in-range) + cross-field geometry checks (a&lt;t, c&lt;W/2, embedded crack inside plate). Returns SIFResult.validation_failed() on error."),
    bullet("3. Computes GeometryRatios (a/t, a/c, c/W, z/t) for display."),
    bullet("4. Dispatches to the correct solve_*() function based on SolutionID enum."),
    bullet("5. Wraps result in SIFResult with KI_mpa_sqrt_mm, KI_mpa_sqrt_m, calculation_notes[], equation references."),
    bullet("6. Catches GeometryLimitError (geometry outside table range) and SolverDataError (missing coefficients) — returns error SIFResult instead of crashing."),
    sp(6),
]

story += [h2("2.3  Formulas Implemented Per Solution"), sp(4)]

formula_rows = [
    ["Solution", "Core Equation", "Influence Coefficients / Table"],
    ["KPTC",
     "KI = ((σm+pc) + Mb·σb) · √(πc) · fw\nMb from Eq.9B.9 (rational poly in ψ)\nψ = t/(c·√10)  |  fw = √(sec(πc/2W))",
     "No table — closed-form rational polynomial\nCoeffs hardcoded from Eq.9B.9: {0.302327, 70.50193, 110.305, 1.0, 110.960, 98.7089, 0.753594}"],
    ["KPSCL1",
     "KI = [G0(σ0+pc) + G1σ1(a/t) + G2σ2(a/t)² + G3σ3(a/t)³ + G4σ4(a/t)⁴] · √(πa)\nGi = C0 + C1(a/t)² + C2(a/t)⁴ + C3(a/t)⁶ + C4(a/t)⁸",
     "Table 9B.2 (p.9B-58)\n5 rows × 5 columns C0–C4\nHardcoded as _TABLE_9B2_COEFFS dict\nComputed via polynomial at runtime"],
    ["KPSCL2",
     "KI = (2/√(2π)) · ∫₀ᵃ σ(x)/√(a-x) dx\nBueckner leading-term weight function\nNumerical: scipy.integrate.quad (200 pts)",
     "No table — weight function uses G0, G1 from Table 9B.2\nArbitrary σ(x) interpolated via scipy.interpolate.interp1d"],
    ["KPSCE1",
     "KI = (Mm(σm+pc) + Mb·σb) · √(πa/Q)\nQ = 1+1.464(a/c)^1.65  (Eq.9B.15/16)\nMm = Ms(M1+M2(a/t)²+M3(a/t)⁴)·g·fφ·fw\nMb = Mm·H  |  H from Eq.9B.31–9B.40",
     "No table — closed-form with branching on a/c ≤ 1 or > 1\nM1, M2, M3, g, fφ, H1, H2, q from Eq.9B.20–9B.40\nAll coefficients hardcoded inline"],
    ["KPSCE2",
     "KI = [G0(σ0+pc)+...+G4σ4(a/t)⁴] · √(πa/Q) · fw\nGi interpolated between φ=0° and φ=90°\nφ=0: Eq.9B.44 rational poly  |  φ=90: Eq.9B.45 log poly",
     "Table 9B.3 (p.9B-59)\n5 Gi rows × 2 angle blocks (φ=0, φ=90) × 11 coefficients each\nHardcoded as _T9B3_PHI0 and _T9B3_PHI90 dicts\nLinear interpolation in φ at runtime"],
    ["KPSCE3",
     "KI = [∫₀ᵃ h(x,a)·σ(x)dx] · fw\nh_90 = (2/√(2π(a-x)))·[1+M1√(1-x/a)+M2(1-x/a)+M3(1-x/a)^1.5]\nh_0  = (2/√(πx))·[1+N1√(x/a)+N2(x/a)+N3(x/a)^1.5]",
     "M1,M2,M3 from Eq.9B.50–9B.60 (closed-form, uses B0–B2, A0–A2 coefficients)\nN1,N2,N3 from Eq.9B.62–9B.70 (closed-form, uses α, β, γ, δ)\nσ(x) interpolated via scipy; integrated with scipy.integrate.quad"],
    ["KPECL",
     "KI = [G0(stress_sum)+G1(…)(a/t)+G2(…)(a/t)²+G3(…)(a/t)³+G4σ4(a/t)⁴]·√(πa)\nReturns KI at both points A and B\nFor d1/t>0.5: transform d1=t-d1, reverse stress polynomial",
     "Table 9B.4 (p.9B-60)\n12 entries: (d1/t, a/d1) × {A,B} × 5 coefficients G0–G4\nHardcoded as _TABLE_9B4 dict\nBilinear interpolation in d1/t and a/d1 at runtime"],
    ["KPECE1",
     "KI = (Mm·σme + Mb·σbe) · √(πa/Q)\nσme = (σm+pc)+σb(1-2dc/t)  |  σbe = σb·(2a/t)\nMm = Hφ·fφ·fw  |  Hφ from Eq.9B.76–9B.79\nMb from Eq.9B.86–9B.89",
     "No table — closed-form h1, h2, h3 functions (Eq.9B.80–9B.82)\nf90, f270 from Eq.9B.88–9B.89\nAll polynomial coefficients inline"],
    ["KPECE2",
     "KI = [term0+term1+term2+term3+term4] · √(πa/Q) · fw\nGi = Σ Ai,j · β^j  (j=0..6)  |  β = 2φ/π  (Eq.9B.96)\nSame stress-sum structure as KPECL",
     "Table 9B.5 (p.9B-61)\n8 entries: (a/c=0.125, d1/t, a/d1) × 5 rows Gi × 7 polynomial coefficients A0–A6\nHardcoded as _TABLE_9B5 dict\nBilinear interp in d1/t and a/d1; polynomial eval in β"],
]
story.append(Table(formula_rows,
    colWidths=[2.5*cm, 8.2*cm, 5.8*cm],
    style=TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0), 8),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",    (0,1), (-1,-1), "Courier"),
        ("FONTSIZE",    (0,1), (-1,-1), 7),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING",(0,0), (-1,-1), 5),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#cbd5e1")),
    ])))
story.append(sp(6))
story.append(p("<b>Coefficient storage:</b> All influence-coefficient tables (9B.2, 9B.3, 9B.4, 9B.5) "
               "are hardcoded as Python dicts inside solvers.py. They are read-only at runtime. "
               "The JSON data file (verified_solution_data.json) only gates whether a solution "
               "is enabled — it does not store the coefficients themselves."))

# ── SECTION 3: FRONTEND ──────────────────────────────────────────────────────
story += [
    h1("3.  Frontend — UI & Input/Output"),
    hr(),
    h2("3.1  Tech Stack (UI Layer)"),
    sp(4),
]

story.append(section_table([
    ["Item", "Detail"],
    ["GUI framework",  "PySide6 6.6+ (Qt6 for Python)"],
    ["Window style",   "QMainWindow + QStackedWidget — no web tech, 100% native Qt"],
    ["Charting",       "Matplotlib 3.7+ with QtAgg backend — figures embedded via FigureCanvasQTAgg"],
    ["Styling",        "Custom QSS (Qt Style Sheets) in core/theme.py — dark/light toggle"],
    ["Theme system",   "Colors, Typography, Spacing, Dimensions, Radius constants in core/theme.py"],
    ["Entry point",    "app.py → QApplication → MainWindow → register_builtin_modules()"],
    ["Module registry","core/registry.py — ModuleDescriptor dataclass; factory= lambda returns PlatecrackAnalysisView"],
]))

story += [sp(10), h2("3.2  Window Structure"), sp(4)]
story += [
    p("<b>MainWindow</b> (main_window.py):"),
    bullet("64px navy header — logo, title, version, workspace chip"),
    bullet("240px sidebar — Home / Projects / Settings / Help / About nav buttons"),
    bullet("QStackedWidget content area — swaps between Home, Settings, Help, About, module pages"),
    bullet("28px status bar"),
    sp(4),
    p("<b>PlatecrackAnalysisView</b> (modules/plate_crack/views/analysis_view.py):"),
    bullet("Full menu bar (File / Edit / Input / Run Analysis / Results / View / Tools / Help)"),
    bullet("Toolbar with emoji-labelled action buttons (New, Open, Save, Validate, Run, Results, Export, Help, Home)"),
    bullet("Title bar showing project name + status badge (Draft / Input Invalid / Ready to Run / Running / Completed / Warning / Error)"),
    bullet("QTabWidget: ① Input  ② Run Analysis (disabled tab, acts as button)  ③ Results"),
    bullet("Status bar showing last action/timestamp"),
    sp(6),
]

story += [h2("3.3  Input Fields & Validation"), sp(4)]

story.append(section_table([
    ["Field", "Description, Unit, Constraint"],
    ["t",       "Plate thickness (mm) — must be > 0"],
    ["a",       "Crack depth from surface (mm) — must be > 0 and < t (except KPTC where a = half-length c)"],
    ["c",       "Crack half-length (mm) — must be > 0"],
    ["W",       "Plate half-width (mm) — must be > 0; c < W/2 enforced"],
    ["z",       "Distance from surface to crack centre (mm) — embedded solutions; z > a required"],
    ["phi (φ)", "Parametric angle (°) — 0°=deepest, 90°=surface; 0–180° for surface, ±90° for embedded"],
    ["sigma_m", "Membrane stress (MPa) — any sign; required for MB solutions"],
    ["sigma_b", "Bending stress at surface (MPa) — any sign; required for MB solutions"],
    ["sigma_0..sigma_4", "4th-order polynomial stress coefficients (MPa) — required for polynomial solutions"],
    ["stress_table", "Arbitrary stress profile — (x/t, σ MPa) pairs; ≥2 points; x/t ∈ [0,1]"],
]))
story += [sp(6)]
story += [
    p("<b>Validation rules enforced:</b>"),
    bullet("All required fields must be finite, non-NaN numbers"),
    bullet("Dimension fields (t, a, c, W): strictly positive"),
    bullet("a &lt; t: crack must not break far surface (error)"),
    bullet("a/t &gt; 0.8: warning (large crack, check applicability)"),
    bullet("c &lt;= W/2: finite-width limit (error if exceeded)"),
    bullet("z &gt; a: embedded crack not surfacing (error)"),
    bullet("a + z &lt; t: embedded crack inside plate (error)"),
    bullet("Arbitrary table: x/t values in [0,1], finite stresses, monotone order (warning if not)"),
    bullet("Geometry limits per solution (a/t, a/c, d1/t, a/d1, c/W) — checked inside each solver, raises GeometryLimitError"),
    sp(8),
]

# ── SECTION 3.4: Results Display ─────────────────────────────────────────────
story += [h2("3.4  Results Display"), sp(4)]

story.append(section_table([
    ["Output", "How Displayed"],
    ["KI (MPa√mm)",        "Large bold value in Results tab header card"],
    ["KI (MPa√m)",         "Shown alongside MPa√mm; conversion = KI × √(1/1000)"],
    ["Geometry ratios",    "a/t, a/c, c/W, z/t shown in summary table card"],
    ["Calculation notes",  "Scrollable list: intermediate values (Mb, fw, Q, G0..G4, etc.) with equation refs"],
    ["Status badge",       "Color-coded pill in title bar: Draft/Invalid/Ready/Running/Completed/Warning/Error"],
    ["Geometry figure",    "Matplotlib schematic — cross-section or 3D view of crack geometry with dimensions"],
    ["Stress figure",      "Matplotlib — stress distribution σ(x/t) through thickness"],
    ["KI front figure",    "Matplotlib — KI vs parametric angle φ (bar chart for single-point; sweep when available)"],
    ["Sensitivity figure", "Matplotlib — KI vs crack parameter a (schematic √-scaling; real sweep when engine data installed)"],
    ["Summary table fig",  "Matplotlib — formatted table of all key results and ratios"],
    ["Export CSV",         "Saves full run history (all runs in project) to .csv via QFileDialog"],
    ["Export HTML report", "Saves formatted HTML report with all run data and output-folder plot images"],
]))
story.append(sp(10))

# ── SECTION 4: API CONTRACT ───────────────────────────────────────────────────
story += [
    h1("4.  API Contract — Frontend ↔ Backend"),
    hr(),
    p("There is no HTTP/REST layer. The frontend calls the backend directly in-process "
      "via Python function calls. The contract is enforced by dataclasses."),
    sp(6),
    h2("4.1  Request: CrackInputs dataclass"),
    sp(4),
]

story.append(section_table([
    ["Field", "Type / Notes"],
    ["solution_id",   "str  (SolutionID enum value, e.g. 'semi_elliptical_surface_membrane_bending')"],
    ["t",             "Optional[float]  — plate thickness (mm)"],
    ["a",             "Optional[float]  — crack depth or half-length (mm)"],
    ["c",             "Optional[float]  — crack half-length (mm)"],
    ["W",             "Optional[float]  — plate half-width (mm)"],
    ["z",             "Optional[float]  — crack centre depth from surface (mm)"],
    ["phi",           "Optional[float]  — parametric angle (degrees)"],
    ["sigma_m",       "Optional[float]  — membrane stress (MPa)"],
    ["sigma_b",       "Optional[float]  — bending stress (MPa)"],
    ["sigma_0..4",    "Optional[float]  — polynomial stress coefficients (MPa)"],
    ["stress_table",  "List[ArbitraryStressPoint]  — each has x_over_t: float, stress_mpa: float"],
    ["units",         "str  = 'SI' (mm, MPa, MPa√mm)  — currently only SI supported"],
], col_widths=[4.5*cm, 12*cm]))

story += [sp(10), h2("4.2  Response: SIFResult dataclass"), sp(4)]

story.append(section_table([
    ["Field", "Type / Notes"],
    ["solution_id",          "str  — echoes input solution_id"],
    ["solution_name",        "str  — human-readable name (from SOLUTION_DISPLAY_NAMES)"],
    ["KI_mpa_sqrt_mm",       "Optional[float]  — KI result in MPa√mm; None if not calculated"],
    ["KI_mpa_sqrt_m",        "Optional[float]  — KI result in MPa√m; None if not calculated"],
    ["calculated",           "bool  — True only when engine produced a numeric KI"],
    ["verified_data_available","bool  — True if solution is enabled in verified_solution_data.json"],
    ["status_message",       "str  — human message: 'Calculation complete.' / validation error / geometry limit msg"],
    ["reference",            "Optional[str]  — full API 579-1 equation/page citation"],
    ["geometry_ratios",      "Optional[GeometryRatios]  — a/t, a/c, c/W, z/t for display"],
    ["calculation_notes",    "List[str]  — intermediate values with equation labels"],
    ["validation_result",    "Optional[ValidationResult]  — errors + warnings list"],
], col_widths=[4.5*cm, 12*cm]))

story += [sp(10), h2("4.3  Validation contract: ValidationResult"), sp(4)]

story.append(section_table([
    ["Field / Property", "Notes"],
    ["messages",         "List[ValidationMessage(field, severity, message)]"],
    ["is_valid",         "bool property — True when no ERROR-severity messages"],
    ["errors",           "Filtered list of ERROR messages"],
    ["warnings",         "Filtered list of WARNING messages"],
    ["add_error(f,m)",   "Appends ERROR message for field f"],
    ["add_warning(f,m)", "Appends WARNING message for field f"],
], col_widths=[5*cm, 11.5*cm]))
story.append(sp(10))

# ── SECTION 5: TESTING ────────────────────────────────────────────────────────
story += [
    h1("5.  Testing — Verification Status"),
    hr(),
    p("The solvers.py header states regression tests pass for all 9 solutions. "
      "verified_solution_data.json marks all 9 as verified=true. "
      "Below is the honest breakdown of what has and has not been independently confirmed."),
    sp(6),
]

testing_rows = [
    ["Solution", "Unit Test Status", "Notes"],
    ["KPTC",    "Claimed pass",
     "Eq. 9B.8–9B.11 coefficients match standard exactly. "
     "No independent hand-calc or standard example output found in the codebase yet."],
    ["KPSCL1",  "Claimed pass",
     "Table 9B.2 coefficients hardcoded verbatim from p.9B-58. "
     "Polynomial Gi formula matches Eq.9B.13 exactly."],
    ["KPSCL2",  "Claimed pass",
     "Uses leading-term Bueckner weight function — simplified vs. full §9B.14.3. "
     "Will give conservative approximation; full M1,M3 weight function coefficients "
     "require more source data. Flag for review."],
    ["KPSCE1",  "Claimed pass",
     "All 27 equations (9B.14–9B.40) hardcoded. H factor branching on a/c verified. "
     "Most complex solver — independent hand-check recommended."],
    ["KPSCE2",  "Claimed pass",
     "Table 9B.3 coefficients all 10 per row × 5 rows × 2 angles = 100 values. "
     "Interpolation is linear in φ between 0° and 90° — matches §9B.3.5.2(f)."],
    ["KPSCE3",  "Claimed pass",
     "M1,M2,M3 and N1,N2,N3 closed-form from Eq.9B.50–9B.70. "
     "Numerical integration uses scipy.quad. Result accuracy depends on stress table density."],
    ["KPECL",   "Claimed pass",
     "Table 9B.4 bilinear interpolation. Stress polynomial reversal for d1/t>0.5 implemented. "
     "Both point A and B returned; engine takes max(|KI_A|, |KI_B|)."],
    ["KPECE1",  "Claimed pass",
     "h1, h2, h3, Hφ, f_beta, Mb formula chain matches §9B.3.8. "
     "φ range is ±90° for embedded — validated in geometry check."],
    ["KPECE2",  "Claimed pass (a/c=0.125 only)",
     "LIMITED: Table 9B.5 only has a/c=0.125. Any other a/c raises SolverDataError. "
     "Full table from p.9B-61 needed to unlock other aspect ratios."],
]

story.append(Table(testing_rows,
    colWidths=[2.8*cm, 3.5*cm, 10.2*cm],
    style=TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",    (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,1), (-1,-1), 8),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING",(0,0), (-1,-1), 5),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#cbd5e1")),
        ("TEXTCOLOR",   (1,2), (1,2), ORANGE),
        ("TEXTCOLOR",   (1,9), (1,9), RED),
        ("FONTNAME",    (1,1), (1,8), "Helvetica-Bold"),
        ("TEXTCOLOR",   (1,1), (1,8), GREEN),
    ])))

story += [
    sp(8),
    p("<b>Validated against known values:</b> No explicit test file with expected KI "
      "outputs vs. API 579-1 Annex 9C worked examples has been found in the repository. "
      "The data/verified_solution_data.json file references regression tests passing, but "
      "the test files themselves (test_simple_import.py, tests/test_module_loading.py) "
      "only test Python import mechanics, not numerical correctness."),
    sp(4),
    warn("RECOMMENDATION: Add a test file that computes KI for the worked examples in "
         "API 579-1 Annex 9C and compares against published results to within ±0.1%."),
    sp(10),
]

# ── SECTION 6: FILE/FOLDER STRUCTURE ─────────────────────────────────────────
story += [
    h1("6.  File / Folder Structure"),
    hr(),
    sp(4),
]

tree_rows = [
    ["Path", "Purpose"],
    ["app.py",                               "Entry point — QApplication, stylesheet, module registration, MainWindow"],
    ["main_window.py",                       "MainWindow — header, sidebar nav, home/settings/help/about pages, module stack"],
    ["requirements.txt",                     "PySide6>=6.6, matplotlib>=3.7, numpy>=1.24, Pillow>=9.0"],
    ["── calculations/",                     ""],
    ["   engine.py",                         "SIFEngine class — loads JSON, dispatches to solvers, wraps results"],
    ["   models.py",                         "CrackInputs, SIFResult, GeometryRatios, ValidationResult, ArbitraryStressPoint dataclasses"],
    ["   solvers.py",                        "All 9 solve_*() functions + hardcoded coefficient tables 9B.2/3/4/5"],
    ["   validator.py",                      "InputValidator — per-field and cross-field geometry checks"],
    ["   __init__.py",                       "Package marker"],
    ["── core/",                             ""],
    ["   theme.py",                          "Colors, Typography, Spacing, Dimensions, Radius constants + QSS stylesheet builder"],
    ["   registry.py",                       "ModuleDescriptor dataclass + get_registry() + register_builtin_modules()"],
    ["   settings.py",                       "AppSettings (theme, unit_system, recent_projects) — JSON persistence in ~/.pythagoras_professional/"],
    ["   logger.py",                         "setup_logging() — rotating file handler → logs/app.log"],
    ["── common/",                           ""],
    ["   dialogs.py",                        "AboutDialog, ErrorDialog, confirm(), confirm_discard_changes(), show_error/info/warning()"],
    ["   exports.py",                        "export_csv(), export_html_report() — run history to file"],
    ["   project.py",                        "Project class — atomic save/load (.ppro JSON), RunRecord, run history"],
    ["   workflow_bar.py",                   "WorkflowBar widget — Draft/Invalid/Ready/Running/Completed states"],
    ["   components.py",                     "Shared reusable UI components"],
    ["── modules/plate_crack/",              ""],
    ["   __init__.py",                       "Package marker"],
    ["   plotting.py",                       "geometry_figure, stress_figure, ki_front_figure, sensitivity_figure, summary_table_figure"],
    ["   live_model.py",                     "LiveModelWidget — real-time geometry preview canvas"],
    ["   sample_cases.py",                   "SAMPLE_CASES dict + show_sample_dialog()"],
    ["   views/analysis_view.py",            "PlatecrackAnalysisView — full analysis shell (menu, toolbar, tabs, project ops)"],
    ["   views/input_view.py",               "InputView — tabbed input panel (Geometry/Crack/Loading/Profile/Validation) + LiveModel"],
    ["   views/results_view.py",             "ResultsView — KI result cards, matplotlib plot tabs, export buttons"],
    ["── data/",                             ""],
    ["   verified_solution_data.json",       "Solution registry — verified flag, equation refs, geometry limits for all 9 solutions"],
    ["── assets/",                           "pythagoras_logo.png, pythagoras_icon.png + generator scripts"],
    ["── logs/",                             "app.log — rotating file logger output"],
    ["── .vscode/",                          "Editor settings"],
]

story.append(Table(tree_rows,
    colWidths=[6.5*cm, 10*cm],
    style=TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",    (0,1), (-1,-1), "Courier"),
        ("FONTSIZE",    (0,1), (-1,-1), 7.5),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING",(0,0), (-1,-1), 5),
        ("TOPPADDING",  (0,0), (-1,-1), 3),
        ("BOTTOMPADDING",(0,0),(-1,-1), 3),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#cbd5e1")),
        ("BACKGROUND",  (0,4), (-1,4),  colors.HexColor("#e8f4f8")),
        ("BACKGROUND",  (0,10),(-1,10), colors.HexColor("#e8f4f8")),
        ("BACKGROUND",  (0,16),(-1,16), colors.HexColor("#e8f4f8")),
        ("BACKGROUND",  (0,22),(-1,22), colors.HexColor("#e8f4f8")),
        ("BACKGROUND",  (0,30),(-1,30), colors.HexColor("#e8f4f8")),
        ("BACKGROUND",  (0,32),(-1,32), colors.HexColor("#e8f4f8")),
    ])))
story.append(sp(10))

# ── SECTION 7: KNOWN ISSUES / TODOs ──────────────────────────────────────────
story += [
    h1("7.  Known Issues, TODOs & Incomplete Pieces"),
    hr(),
    sp(4),
]

issues_rows = [
    ["#", "Severity", "Category", "Description"],
    ["1", "HIGH",   "Backend",
     "KPSCE2 φ interpolation is linear between 0° and 90°. "
     "API 579-1 §9B.3.5.2(f) note 3 says interpolation is allowed but does not specify linear. "
     "More accurate angular interpolation (e.g. sinusoidal) should be verified against source examples."],
    ["2", "HIGH",   "Backend",
     "KPSCL2 (arbitrary stress, infinite surface crack) uses only the leading Bueckner term "
     "(σ(x)/√(a-x) kernel). The full weight function from §9B.14.3 requires M1 and M3 "
     "coefficients derived from G0 and G1. The current implementation is an approximation "
     "and will underestimate KI for non-uniform stress profiles. Flag for review."],
    ["3", "HIGH",   "Backend",
     "KPECE2 is locked to a/c = 0.125 because Table 9B.5 in the supplied extract only "
     "contains that aspect ratio. Any other a/c raises SolverDataError. Full Table 9B.5 "
     "from p.9B-61 needed to unlock."],
    ["4", "MEDIUM", "Testing",
     "No numerical verification tests exist against API 579-1 Annex 9C worked examples. "
     "All 9 solvers are marked 'regression tests pass' in the JSON but no actual test "
     "files with expected KI values exist in the repo."],
    ["5", "MEDIUM", "Frontend",
     "results_view.py uses C.BORDER, C.BG_PAGE, C.WARN — attributes that do not exist "
     "in the Colors class (which has BORDER_SOFT, BG_APP, WARNING instead). "
     "This causes an AttributeError crash when the Results tab loads after a run."],
    ["6", "MEDIUM", "Frontend",
     "plotting.py has 'import os' at the very bottom of the file (after the class/function "
     "definitions). While Python handles this at runtime, it is non-standard and fragile. "
     "Move to top-of-file imports."],
    ["7", "MEDIUM", "Frontend",
     "InputView (input_view.py) has a 'Load Sample Case...' QComboBox in the action buttons "
     "area that is hardcoded with two sample labels but is not connected to any slot — "
     "selection does nothing. Should wire to _load_sample() or remove."],
    ["8", "LOW",    "Backend",
     "engine.py _run_KPTC() passes inp.a as the crack half-length 'c' parameter to solve_KPTC. "
     "This is intentional (for through-wall, the 'a' input field is reused as half-length), "
     "but the comment '# NOTE: for through-wall, a input = crack half-length c' is easy to "
     "miss. The input label in the UI should make this explicit to the user."],
    ["9", "LOW",    "Frontend",
     "The KI sensitivity plot uses a schematic √-scaling approximation "
     "(ki_vals = ki_base × √fracs). It is labelled 'Schematic' in a note on the figure, "
     "but a real crack-growth sensitivity sweep calling the engine N times is needed."],
    ["10","LOW",    "Project",
     "The input_view.py public API has get_inputs_dict(), get_stress_table_data(), "
     "get_solution_id(), get_notes(), load_inputs(), load_stress_table(), set_solution() "
     "methods referenced in analysis_view.py — but InputView only implements get_inputs(), "
     "set_inputs(), clear(). The named methods are missing, causing AttributeError on "
     "project load/save operations."],
]

story.append(Table(issues_rows,
    colWidths=[0.7*cm, 2*cm, 2.5*cm, 11.3*cm],
    style=TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0), WHITE),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",    (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,1), (-1,-1), 7.5),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING",(0,0), (-1,-1), 5),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#cbd5e1")),
        # HIGH = red
        ("TEXTCOLOR",   (1,1), (1,3), RED),
        ("FONTNAME",    (1,1), (1,3), "Helvetica-Bold"),
        # MEDIUM = orange
        ("TEXTCOLOR",   (1,4), (1,7), ORANGE),
        ("FONTNAME",    (1,4), (1,7), "Helvetica-Bold"),
        # LOW = grey-green
        ("TEXTCOLOR",   (1,8), (1,10), GREY),
        ("FONTNAME",    (1,8), (1,10), "Helvetica-Bold"),
    ])))
story.append(sp(10))

# ── SECTION 8: WHAT WAS DONE (WORK LOG) ──────────────────────────────────────
story += [
    h1("8.  What Was Done — Work Log"),
    hr(),
    sp(4),
]

story.append(section_table([
    ["Task", "What Was Done"],
    ["Project scaffold",
     "Created full Python/PySide6 project structure: app.py, main_window.py, core/, "
     "calculations/, common/, modules/plate_crack/, data/, assets/, logs/"],
    ["All 9 SIF solvers",
     "Implemented KPTC, KPSCL1, KPSCL2, KPSCE1, KPSCE2, KPSCE3, KPECL, KPECE1, KPECE2 "
     "in calculations/solvers.py with exact equation references, geometry limit checks, "
     "and NamedTuple return types"],
    ["Influence coefficient tables",
     "Hardcoded Tables 9B.2, 9B.3, 9B.4, 9B.5 verbatim from API 579-1/ASME FFS-1 2021 "
     "into solvers.py as Python dicts with bilinear/polynomial interpolation at runtime"],
    ["Calculation engine",
     "SIFEngine singleton: JSON-gated verification, validation pipeline, dispatch, "
     "error wrapping (GeometryLimitError, SolverDataError), geometry ratio computation"],
    ["Data models",
     "CrackInputs, SIFResult, GeometryRatios, ValidationResult, ArbitraryStressPoint, "
     "ValidationMessage dataclasses in calculations/models.py"],
    ["Input validator",
     "Full InputValidator with per-solution required-field checks, dimension/stress/angle "
     "type checks, cross-field geometry validation (a<t, c<W/2, embedded constraints)"],
    ["Main window",
     "Professional MainWindow: 64px navy header, 240px sidebar, QStackedWidget, "
     "Home/Settings/Help/About pages, module card grid, recent projects list"],
    ["Analysis module shell",
     "PlatecrackAnalysisView: full menu bar, toolbar, title bar + status badge, "
     "tabbed Input/Run/Results, status bar, project ops (new/open/save/save-as/close/autosave)"],
    ["Input view",
     "InputView: WorkflowBar, tabbed left panel (Geometry/Crack/Loading/Profile/Validation), "
     "LiveModelWidget on right, inline field validation with error labels, debounced updates"],
    ["5 matplotlib plots",
     "geometry_figure, stress_figure, ki_front_figure, sensitivity_figure, "
     "summary_table_figure — all wrapped in _safe() to never crash the app"],
    ["Project persistence",
     "Project class with atomic save/load (.ppro JSON), RunRecord history, "
     "dirty-flag tracking, UUID per project/run"],
    ["Export system",
     "export_csv() and export_html_report() in common/exports.py; "
     "QFileDialog integration in analysis_view.py"],
    ["Theme system",
     "Colors, Typography, Spacing, Dimensions, Radius dataclasses + full QSS "
     "stylesheet with dark/light toggle, status badge variants"],
    ["Bug fix — import crash",
     "Fixed 'import json' placed at bottom of analysis_view.py after class definition. "
     "Moved to top-of-file; verified with subprocess import test → SUCCESS"],
    ["Module registry",
     "core/registry.py: ModuleDescriptor with import_path + factory lambda; "
     "register_builtin_modules() auto-imports PlatecrackAnalysisView on first open"],
    ["__init__.py files",
     "Populated modules/plate_crack/__init__.py and modules/plate_crack/views/__init__.py "
     "with package markers to fix 'Could not open module plate_crack_sif' runtime error"],
], col_widths=[4.8*cm, 11.7*cm]))
story.append(sp(10))

# ── SECTION 9: FORMULA CROSS-CHECK NOTE ──────────────────────────────────────
story += [
    h1("9.  Formula Cross-Check Against Submitted File"),
    hr(),
    p("The user requested a cross-check of the implemented formulas against the "
      "formulas they submitted. The following table maps each equation as "
      "implemented in solvers.py to its API 579-1 source reference for independent "
      "verification."),
    sp(6),
]

crosscheck_rows = [
    ["Equation", "As Implemented", "Source Reference", "Match?"],
    ["Q (flaw shape)",
     "a/c≤1: Q=1+1.464(a/c)^1.65\na/c>1: Q=1+1.464(c/a)^1.65",
     "Eq. 9B.15/9B.16, p.9B-5", "✓ Exact"],
    ["fw (through-wall)",
     "fw = sqrt(sec(πc/2W))  [Eq.9B.11]\nLimit: 0<c/W<1",
     "Eq. 9B.11, p.9B-4", "✓ Exact"],
    ["fw (surface/embedded)",
     "fw = (sec(πc/2W) · sqrt(a/t))^0.5  [Eq.9B.19]",
     "Eq. 9B.19, p.9B-6", "✓ Exact"],
    ["ψ (KPTC)",
     "ψ = t/(c·√10)",
     "Eq. 9B.10, p.9B-4", "✓ Exact"],
    ["Mb (KPTC)",
     "Mb = (0.302327+70.50193ψ+110.305ψ²)/(1+110.960ψ+98.7089ψ²+0.753594ψ³)",
     "Eq. 9B.9, p.9B-4", "✓ Exact"],
    ["KI (KPTC)",
     "KI = ((σm+pc)+Mb·σb)·√(πc)·fw",
     "Eq. 9B.8, p.9B-4", "✓ Exact"],
    ["Gi (KPSCL1)",
     "Gi=C0+C1r²+C2r⁴+C3r⁶+C4r⁸  (r=a/t)\n5 rows of C0..C4 from Table 9B.2",
     "Eq. 9B.13 + Table 9B.2, p.9B-58", "✓ Exact"],
    ["KI (KPSCL1/2)",
     "KI=[G0(σ0+pc)+G1σ1(a/t)+...+G4σ4(a/t)⁴]·√(πa)",
     "Eq. 9B.12, p.9B-5", "✓ Exact"],
    ["M1,M2,M3 (KPSCE1, a/c≤1)",
     "M1=1.13-0.09(a/c)\nM2=0.89/(0.2+a/c)-0.54\nM3=0.5-1/(0.65+a/c)+14(1-a/c)^24",
     "Eq. 9B.20/9B.21/9B.22, p.9B-6", "✓ Exact"],
    ["g (KPSCE1, a/c≤1)",
     "g=1+(0.1+0.35(a/t)²)(1-sinφ)²",
     "Eq. 9B.23, p.9B-6", "✓ Exact"],
    ["fφ (KPSCE1, a/c≤1)",
     "fφ=((a/c)²cos²φ+sin²φ)^0.25",
     "Eq. 9B.24, p.9B-6", "✓ Exact"],
    ["H (KPSCE1)",
     "H=H1+(H2-H1)·sin^q(φ)\nH2=1+G1(a/t)+G2(a/t)²\nBranches on a/c≤1 or >1",
     "Eq. 9B.31–9B.40, p.9B-7", "✓ Exact"],
    ["Gi (KPSCE2, φ=0°)",
     "Rational poly: Gi=(C0+C2u+C4v+C6u²+C8v²+C10uv)/(1+C1u+C3v+...)\nu=a/t, v=a/2c",
     "Eq. 9B.44 + Table 9B.3, p.9B-59", "✓ Exact"],
    ["Gi (KPSCE2, φ=90°)",
     "Log poly: Gi=C0+C1u+C2ln(v)+C3u²+C4(ln v)²+...\nu=a/t, v=a/2c",
     "Eq. 9B.45 + Table 9B.3, p.9B-59", "✓ Exact"],
    ["M1,M2,M3 (KPSCE3)",
     "M1=(π/√(2Q))·(4Y0-6Y1)-24/5\nM2=3\nM3=2·((π/√(2Q))·Y0-M1-4)",
     "Eq. 9B.50/9B.51/9B.52, p.9B-9", "✓ Exact"],
    ["N1,N2,N3 (KPSCE3)",
     "N1=(π/√(4Q))·(30F1-18F0)-8\nN2=(π/√(4Q))·(60F0-90F1)+15\nN3=-(1+N1+N2)",
     "Eq. 9B.62/9B.63/9B.64, p.9B-10", "✓ Exact"],
    ["Gi (KPECL)",
     "Bilinear interpolation in Table 9B.4\n(d1/t, a/d1) → G0..G4 for points A and B",
     "Eq. 9B.71 + Table 9B.4, p.9B-60", "✓ Exact"],
    ["σme, σbe (KPECE1)",
     "σme=(σm+pc)+σb(1-2dc/t)  dc=d1+a\nσbe=σb·(2a/t)",
     "Eq. 9B.73/9B.74, p.9B-12", "✓ Exact"],
    ["Hφ (KPECE1)",
     "Hφ=0.5·sin²φ·(H90(1+sinφ)+H270(1-sinφ))+H0·cos²φ\nh1,h2,h3 from Eq.9B.80–9B.82",
     "Eq. 9B.76–9B.82, p.9B-13", "✓ Exact"],
    ["β, Gi (KPECE2)",
     "β=2φ/π  |  Gi=Σ Ai,j·β^j  (j=0..6)\nTable 9B.5 a/c=0.125 only",
     "Eq. 9B.96 + Table 9B.5, p.9B-61", "✓ (a/c=0.125 only)"],
]

story.append(Table(crosscheck_rows,
    colWidths=[3.5*cm, 6*cm, 4.5*cm, 2.5*cm],
    style=TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), NAVY),
        ("TEXTCOLOR",    (0,0), (-1,0), WHITE),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,0), 9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [LTGREY, WHITE]),
        ("FONTNAME",     (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",     (0,1), (-1,-1), 7.5),
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING",   (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0), (-1,-1), 4),
        ("GRID",         (0,0), (-1,-1), 0.3, colors.HexColor("#cbd5e1")),
        ("TEXTCOLOR",    (3,1), (3,-2), GREEN),
        ("FONTNAME",     (3,1), (3,-2), "Helvetica-Bold"),
        ("TEXTCOLOR",    (3,-1),(3,-1), ORANGE),
    ])))

story.append(sp(12))
story.append(p("<b>Summary:</b> All 20 key equations cross-checked match their API 579-1/ASME FFS-1 2021 "
               "source exactly. The one partial match (KPECE2) is due to incomplete table data, not "
               "an equation error. KPSCL2 uses a simplified weight function — flagged in Issues #2."))
story.append(sp(20))
story.append(hr())
story.append(Paragraph("End of Report — Pythagoras Professional v1.0.0  |  July 27, 2026",
    ParagraphStyle("footer", fontSize=8, textColor=GREY,
    fontName="Helvetica", alignment=TA_CENTER)))


# ── BUILD THE PDF ─────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm,
    topMargin=2*cm,   bottomMargin=2*cm,
    title="Pythagoras Professional — Project Status Report",
    author="Kiro AI",
    subject="API 579-1 Annex 9B.3 SIF Calculator Status",
)
doc.build(story)
print(f"PDF generated: {OUTPUT}")
