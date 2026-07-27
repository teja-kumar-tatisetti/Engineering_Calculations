# API 579-1/ASME FFS-1 (2021) — Annex 9B.3
## Stress Intensity Factor Solutions for Plates: A Technical Walkthrough

> **Note on sourcing:** API 579-1/ASME FFS-1 is a copyrighted, licensed standard (each page is
> stamped "Copyright American Petroleum Institute... No reproduction or networking permitted
> without license from Accuris"). This document does not reproduce the standard's text. It
> re-derives and re-explains the equations of Section 9B.3 in plain notation, checked directly
> against the equations as printed on pages 9B-4 through 9B-14 of your uploaded copy, so you get
> an accurate technical reference without a verbatim copy.

---

## 1. Where 9B.3 sits in the bigger picture

Annex 9B is a **compendium of stress intensity factor (SIF) solutions** — closed-form or
semi-empirical equations for K₁ (Mode I stress intensity factor) for common crack/component
geometries. It supports **Part 9** of the standard, which is the crack-like flaw (fracture
mechanics) assessment procedure. In a Part 9 assessment you compute K₁ for a postulated or
detected crack and compare it against the material's fracture toughness (or use it as the driving
force ΔK in a fatigue crack growth calculation).

Every solution in Annex 9B is tagged with an identifier of the form **KP-xx**:
- **K** = stress intensity factor
- **P** = Plate (Section 9B.3), later sections cover **C** = Cylinder, **S** = Sphere, elbows,
  nozzles, ring-stiffened cylinders, bolts, fillet welds, etc.
- The suffix encodes crack shape/extent (TC, SCL, SCE, ECL, ECE, etc.)

A matching **reference stress** solution (RP-xx) exists for each KP-xx — used for the companion
plastic-collapse/reference-stress route in a Fitness-For-Service assessment (Failure Assessment
Diagram approach), though that's outside 9B.3 itself.

## 2. The organizing logic of Section 9B.3

Section 9B.3 covers **flat plates only** (cylinders/spheres are 9B.5/9B.6, using very similar math
with curvature corrections). Its nine subsections are built from **three independent choices**:

| Axis | Options |
|---|---|
| **Crack location/extent** | Through-wall (full-thickness) · Surface (semi-elliptical, partial-depth) · Embedded (fully internal, elliptical) |
| **Crack length** | Infinite length (2-D, plane-strain slice) · Finite (semi-elliptical or elliptical, needs a 3-D shape correction) |
| **Applied stress representation** | Membrane + linear bending · 4th-order polynomial through the wall · Fully arbitrary distribution (via weight/Green's function) |

That gives the 9 subsections:

| § | ID | Crack type | Stress representation |
|---|---|---|---|
| 9B.3.1 | **KPTC** | Through-wall, finite length 2c | Membrane + bending |
| 9B.3.2 | **KPSCL1** | Surface, infinite length | 4th-order polynomial |
| 9B.3.3 | **KPSCL2** | Surface, infinite length | Arbitrary (weight function) |
| 9B.3.4 | **KPSCE1** | Surface, semi-elliptical | Membrane + bending |
| 9B.3.5 | **KPSCE2** | Surface, semi-elliptical | 4th-order polynomial |
| 9B.3.6 | **KPSCE3** | Surface, semi-elliptical | Arbitrary (weight function) |
| 9B.3.7 | **KPECL** | Embedded, infinite length | 4th-order polynomial |
| 9B.3.8 | **KPECE1** | Embedded, elliptical | Membrane + bending |
| 9B.3.9 | **KPECE2** | Embedded, elliptical | 4th-order polynomial |

**The big idea:** rather than solving fracture mechanics equations from scratch for every real
stress field a plant engineer encounters (which could be almost anything after FEA, weld residual
stress analysis, thermal transients, etc.), the Annex fits *any* through-wall stress profile into
one of a few standard mathematical forms (linear, 4th-order polynomial, or "whatever you have" via
a weight function), and then multiplies each stress term by a **pre-computed geometric influence
coefficient** (Gᵢ, Mₘ, M_b, H...). Those coefficients were generated once, offline, by fitting
large 3-D finite-element datasets (the standard explicitly references ASME Section XI, Division 1
data, and other benchmarked solutions) or by classical closed-form functions. You never re-run an
FEA — you just plug your stress numbers into an algebraic formula.

## 3. Foundational building block: the stress representations (§9B.2.2, used throughout 9B.3)

Two representations recur in almost every subsection below.

**Membrane + bending (linear through wall):**
Any through-wall stress can be split into a constant (membrane) part and a linear (bending) part —
ordinary strength-of-materials stress components:
```
σm = (1/t)∫σ dx           σb = (6/t²)∫σ(t/2 − x) dx
```

**4th-order polynomial fit:**
```
σ(x) = σ0 + σ1(x/t) + σ2(x/t)² + σ3(x/t)³ + σ4(x/t)⁴
```
with equivalent membrane/bending stresses:
```
σm = σ0 + σ1/2 + σ2/3 + σ3/4 + σ4/5
σb = −σ1/2 − σ2/2 − 9σ3/20 − 6σ4/15
```
This polynomial is the workhorse of the whole Annex — it lets a complex, non-linear through-wall
stress gradient (e.g., from FEA of a weld toe, or a thermal transient) be represented compactly by
five numbers (σ0…σ4), each of which then gets its own influence coefficient (G0…G4).

---

## 4. Subsection-by-subsection breakdown

### 9B.3.1 — KPTC: Through-wall crack, membrane + bending stress

**Geometry:** a crack that fully penetrates the plate thickness, total length 2c, centered in a
plate of width W.

```
K_I = [(σm + p) + Mb·σb] · √(πc) · fw
```
- `σm`, `σb` — membrane and bending stress (from strength-of-materials, or from 9B.2.2.5)
- `p` — internal pressure acting on the crack faces (if applicable)
- `fw = [sec(πc/2W)]^0.5` — the classical **finite-width correction** (Irwin/Feddersen secant
  formula) — it accounts for the fact that a crack in a *finite* plate sees higher stress
  concentration as the crack tips approach the free edges, compared to an infinite plate.
- `Mb` — a bending-stress multiplier, an empirical rational-polynomial fit in a single
  non-dimensional parameter ψ = (t/c)·10⁻²:
```
Mb = (0.302327 + 70.50193ψ + 110.305ψ²) / (1.0 + 110.960ψ + 98.7089ψ² + 0.753594ψ³)
```
Validity: 0 < c/W < 1.0.

**Physical idea:** a through-crack under bending doesn't see the full bending stress at its tip the
way a membrane stress is seen — Mb corrects for that, and it depends on how "deep" the crack is
relative to the plate thickness (via ψ).

### 9B.3.2 — KPSCL1: Surface crack, infinite length, 4th-order polynomial stress

**Geometry:** a surface (part-through) crack of depth *a*, but treated as infinitely long (a 2-D,
plane-strain idealization) — appropriate for very long, shallow surface flaws.

```
K_I = [G0(σ0+p) + G1σ1(a/t) + G2σ2(a/t)² + G3σ3(a/t)³ + G4σ4(a/t)⁴] · √(πa)
```
The influence coefficients G0–G4 are geometry functions of a/t only. The standard gives them two
ways: (1) a lookup table (**Table 9B.2**) at discrete a/t values with linear interpolation, or (2)
a closed polynomial fit:
```
Gᵢ = C0 + C1(a/t)² + C2(a/t)⁴ + C3(a/t)⁶ + C4(a/t)⁸
```
with constants C0–C4 (also in Table 9B.2) fitted per coefficient. Validity: 0 < a/t ≤ 0.8.

### 9B.3.3 — KPSCL2: Surface crack, infinite length, arbitrary stress distribution

Instead of forcing your stress field into a 4th-order polynomial, you can use the **weight
function method** directly:
```
K_I = [∫₀ᵃ h(x,a)·σ(x) dx] · fw
```
`h(x,a)` is a *weight function* (also called a Green's function for the crack) — a purely
geometric kernel that, once known for a given crack/body geometry, lets you compute K₁ for *any*
stress distribution σ(x) by integration, without solving a new boundary-value problem each time.
This is the general Bueckner–Rice weight-function concept, and it is the most flexible — but also
most computationally involved — of the three stress representations.

### 9B.3.4 — KPSCE1: Surface crack, semi-elliptical, membrane + bending stress

**Geometry:** the classic finite surface crack — semi-elliptical in shape, depth *a*, half-surface
length *c*. This is the single most widely used surface-crack solution in fracture mechanics, and
I can confirm (having checked the exact coefficients) that this is the **Newman & Raju (1981)**
empirical equation — a benchmark result independently published and used across the aerospace,
nuclear, and pressure-vessel industries, not something unique to this standard.

```
K_I = [Mm(σm + p) + Mb·σb] · √(πa/Q)
```
- `Q` — the **flaw shape parameter** (approximates the square of the complete elliptic integral):
```
Q = 1.0 + 1.464(a/c)^1.65     for a/c ≤ 1.0
Q = 1.0 + 1.464(c/a)^1.65     for a/c > 1.0
```
- `Mm` — membrane correction factor, a function of crack aspect ratio (a/c), relative depth (a/t),
  and angular position φ around the crack front:
```
Mm = Ms·(M1 + M2(a/t)² + M3(a/t)⁴)·g·fφ·fw          with Ms = 1.0
```
  M1, M2, M3 are boundary-layer correction polynomials in a/c (different forms for a/c ≤ 1 and
  a/c > 1); `g` and `fφ` are angular back-and front-surface correction functions that let a single
  formula sweep the whole crack front from the deepest point (φ = π/2) to the surface intersection
  (φ = 0); `fw` is again the finite-width correction, here also incorporating √(a/t).
- `Mb = Mm·H` — the bending multiplier is the membrane multiplier scaled by an angular function H:
```
H = H1 + (H2 − H1)·sinᵠ[φ]         H2 = 1 + G1(a/t) + G2(a/t)²
```
  with H1, G1, G2, and the exponent q all given as further empirical polynomials in a/c and a/t
  (with a separate parameter set for a/c ≤ 1.0 vs a/c > 1.0).

**Physical idea:** φ parameterizes position along the elliptical crack front (φ = π/2 is the
deepest point, φ = 0 is where the crack meets the free surface). K₁ varies around this front, and
the H(φ) and fφ(φ) functions are what let one formula describe that whole variation instead of
needing separate solutions for "deepest point" and "surface point" (though the standard *does* also
give simplified, separate closed forms for exactly those two points, φ = 0° and φ = 90°, since
those are usually the two points of engineering interest).

A finite-width correction refinement (`fwm`, `fb`) is also offered as a less-conservative
alternative to the default `fw` for plates that aren't effectively infinite in width.

### 9B.3.5 — KPSCE2: Surface crack, semi-elliptical, 4th-order polynomial stress

Same geometry as 9B.3.4, but stress input is the 5-parameter polynomial:
```
K_I = [G0(σ0+p) + G1σ1(a/t) + G2σ2(a/t)² + G3σ3(a/t)³ + G4σ4(a/t)⁴] · √(πa/Q) · fw
```
G0–G4 are now functions of *both* a/t and a/c, evaluated at the deepest point (φ = 0° in the
standard's convention here) and at the surface point (φ = 90°) using different rational-polynomial
forms — constants tabulated in **Table 9B.3**, fitted (per the standard) to reference data in
ASME Section XI, Division 1 (Tables A-3320-1/-2), to within 3%. For very shallow flaws (a/c < 0.2)
the standard tells you to borrow G0, G1 from the 9B.3.4 (Newman-Raju) solution instead, and get
G2–G4 from the weight-function method of 9B.3.6.

### 9B.3.6 — KPSCE3: Surface crack, semi-elliptical, arbitrary stress distribution

The general weight-function form again, this time for the finite semi-elliptical crack:
```
K_I = [∫₀ᵃ h(x,a)·σ(x) dx] · fw
```
Two specific weight functions are given — one at the deepest point (φ=90°) and one at the free
surface (φ=0°) — each of the same mathematical family:
```
h(x,a) = [2/√(2π(a−x))]·[1 + M1(1−x/a)^0.5 + M2(1−x/a) + M3(1−x/a)^1.5]      (deepest point)
h(x,a) = [2/√(πx)]·[1 + N1(x/a)^0.5 + N2(x/a) + N3(x/a)^1.5]                  (free surface)
```
The M1–M3 and N1–N3 coefficients are themselves built from a cascade of polynomial fits in a/t and
a/c (B0–B2, A0–A2, F0, F1, α, β, γ, δ — all empirical constants from curve-fitting benchmark FE
data). This is essentially the same weight-function philosophy as before, but tuned specifically
to the semi-elliptical geometry so any residual-stress or FEA-derived through-wall profile can be
integrated directly.

### 9B.3.7 — KPECL: Embedded crack, infinite length, 4th-order polynomial stress

**Geometry:** a crack fully buried inside the plate (not touching either surface), infinite in
length, centered at some depth d1 from the near surface.

```
K_I = [G0(...) + G1(...)·(a/t) + G2(...)·(a/t)² + G3(...)·(a/t)³ + G4(σ4)(a/t)⁴] · √(πa)
```
where each bracket is built from the polynomial stress coefficients and their derivatives with
respect to (d1/t) — reflecting that for an embedded crack, the relevant "reference surface" for the
stress polynomial is the crack's own mid-depth line (d1), not the plate surface. Coefficients G0–G4
come from **Table 9B.4**. Validity: 0.1 ≤ d1/t ≤ 0.9 (with a symmetry rule: if d1/t > 0.5, mirror
it via d1/t → 1 − d1/t and reverse the stress field, since the geometry is symmetric about
mid-thickness).

### 9B.3.8 — KPECE1: Embedded crack, elliptical shape, membrane + bending stress

**Geometry:** a fully embedded elliptical crack (depth 2a through-thickness extent, i.e., the crack
is symmetric about its own center, at distances d1 and d2 from the two plate surfaces).

```
K_I = (Mm·σme + Mb·σbe) · √(πa/Q)
```
- `σme`, `σbe` — the local membrane/bending stress *acting at the crack plane*, adjusted for the
  crack's offset from the plate mid-surface using d2 (not simply the plate's own σm, σb).
- `Mm = Hφ·fφ·fw` — again an angular function Hφ that blends three reference solutions (H90, H0,
  H270) computed at the crack's three cardinal angular positions, each built from further empirical
  functions h1, h2, h3 of the aspect ratios α = a/c, β1 = a/d1, β2 = a/d2.
- `Mb` is a separate closed-form empirical function of α, with its own angular blending function fβ
  built from exponential fits (f90, f270).

This is the most parametrically rich solution in the section, because an embedded crack's SIF
depends on its distance from *both* surfaces independently, not just one.

### 9B.3.9 — KPECE2: Embedded crack, elliptical shape, 4th-order polynomial stress

Same geometry as 9B.3.8, but for the polynomial stress input:
```
K_I = [G0(...) + G1(...)(a/t) + G2(...)(a/t)² + G3(...)(a/t)³ + G4(σ4)(a/t)⁴] · √(πa/Q) · fw
```
G0–G4 are given as 6th-order polynomials in a normalized angular variable β = 2φ/π:
```
Gᵢ = Ai,0 + Ai,1β + Ai,2β² + Ai,3β³ + Ai,4β⁴ + Ai,5β⁵ + Ai,6β⁶
```
with the A-matrix of constants tabulated in **Table 9B.5** for two reference depths (d1/t = 0.25
and 0.50) — again with the d1/t > 0.5 mirroring rule from 9B.3.7.

---

## 5. The unifying idea across all nine solutions

Strip away the specific algebra and every one of these nine equations has the **same skeleton**:

```
K_I  =  (geometry/shape function)  ×  (stress term)  ×  √(π × characteristic crack length)  ×  (finite-size correction)
```

The differences between subsections are just *which* stress representation you're plugging in
(linear vs. 5-term polynomial vs. arbitrary integral) and *which* crack shape/extent you have
(through-wall vs. semi-elliptical surface vs. embedded elliptical). Once you recognize that
pattern, the "9 different formulas" collapse into one conceptual recipe:

1. **Characterize your crack geometry** → pick the right subsection (Table 9B.1 is the master
   index that maps geometry sketches to KP-xx identifiers).
2. **Characterize your stress field** → decide whether membrane+bending is good enough, or you
   need the 4th-order polynomial fit (common when using FEA results), or you need the full weight
   function (needed for highly non-linear fields like weld residual stress or thermal shock).
3. **Look up (or compute) the influence coefficients** for your a/t, a/c geometry from the
   relevant table (9B.2–9B.5) — these encode the 3-D elasticity solution so you don't have to solve
   it yourself.
4. **Assemble K_I** from the formula, apply the appropriate width/curvature corrections, and use
   the result in the Part 9 fracture assessment.

This "decompose stress → weight by influence coefficient → sum" approach is the general strategy
behind essentially all engineering SIF handbooks (Tada/Paris/Irwin, Rooke & Cartwright, Newman-Raju,
the ASME Section XI curves) — Annex 9B just packages the plate-specific instances of it, ready to
use without re-deriving anything.

---

## 6. Practical notes

- **Tables 9B.2–9B.5** referenced above are large numeric coefficient tables (located later in the
  Annex, around pages 9B-58 onward in your file) — they are lookup data, not formulas, and are used
  with the equations above via table lookup/interpolation or the associated polynomial curve fits.
- **Table 9B.1** (earlier in the Annex) is the master index tying each KP-xx identifier to a figure
  showing the exact geometry and to its companion reference-stress solution (RP-xx) used elsewhere
  in Part 9.
- Every subsection carries explicit **validity limits** (e.g., 0 < a/t ≤ 0.8, 0 < c/W < 1.0) — these
  bound the range over which the empirical curve fits were validated; extrapolating outside them is
  not recommended by the standard.

If you want, I can go equally deep on a specific subsection (e.g., work a numerical example through
9B.3.4 for a given a, c, t, W, σm, σb), or move on to 9B.4 (plates with holes) next.
