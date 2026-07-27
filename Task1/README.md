# Pythagoras Professional

**API 579-1 Plate Crack Stress Intensity Factor (SIF) Calculator**

A professional-grade desktop application for calculating stress intensity factors (K_I) in cracked plates according to ASME API 579-1 / ASME FFS-1 Annex 9B.

---

## Features

### Implemented Solutions (API 579-1 Annex 9B.3)

- **KPTC**: Through-thickness crack in infinite plate (§9B.11)
- **KPSCL1**: Semi-elliptical surface crack, deepest point (Newman-Raju) (§9B.12.1)
- **KPSCL2**: Semi-elliptical surface crack, deepest point (Bueckner-weight-function) (§9B.14.3)
- **KPSCE1**: Semi-elliptical surface crack, surface point (§9B.12.2)
- **KPSCE2**: Semi-elliptical surface crack, general point (§9B.12.3)
- **KPSCE3**: Semi-elliptical surface crack, surface point (weight-function method) (§9B.14.4)
- **KPECL**: Embedded elliptical crack, deepest point (§9B.13)
- **KPECE1**: Embedded elliptical crack, surface point (§9B.13)
- **KPECE2**: Embedded elliptical crack, general point (§9B.13) *(requires Table 9B.5 data)*

### Stress Distribution Support

- Membrane stress (σ_m)
- Bending stress (σ_b)
- Arbitrary through-thickness polynomial (σ₀ + σ₁ξ + σ₂ξ² + σ₃ξ³ + σ₄ξ⁴)
- User-defined tabular stress profile (linear interpolation)

### User Interface

- **Dark/Light Theme** with professional styling
- **Real-time validation** of geometry constraints (a/t, a/c, W/a limits per solution)
- **Live visualization** of crack geometry with annotated dimensions
- **Tabular and graphical results** display
- **Project save/load** (JSON format)
- **PDF export** of complete analysis reports
- **Workflow indicators** (Draft → Valid → Complete)

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/teja-kumar-tatisetti/Engineering_Calculations.git
   cd Engineering_Calculations
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Dependencies

- **PySide6** (6.5.0+) — Qt-based GUI framework
- **matplotlib** (3.7.0+) — Plotting and visualization
- **numpy** (1.24.0+) — Numerical computations
- **scipy** (1.10.0+) — Scientific interpolation routines

---

## Usage

### Launch the Application

```bash
python app.py
```

### Workflow

1. **Select Solution** — Choose the appropriate crack geometry from the dropdown (e.g., KPSCL1 for semi-elliptical surface crack)
2. **Enter Geometry** — Input plate thickness (t), crack depth (a), crack half-length (c), plate width (W), etc.
3. **Define Stress Distribution** — Enter membrane/bending stress or define a custom polynomial/tabular profile
4. **Validate** — Real-time validation checks geometry constraints; "Valid" indicator turns green when ready
5. **Run Analysis** — Click "Run Analysis" to compute K_I
6. **Review Results** — View tabulated results and plot K_I vs crack front position (if applicable)
7. **Export** — Save project as JSON or export full report as PDF

---

## Project Structure

```
Task1/
├── app.py                       # Application entry point
├── main_window.py               # Main window shell
├── requirements.txt             # Python dependencies
├── calculations/                # Core SIF calculation engine
│   ├── engine.py                # Main calculation orchestrator
│   ├── models.py                # Data models (CrackInputs, Solution, etc.)
│   ├── solvers.py               # 9 solution implementations (solve_KPTC, solve_KPSCL1, ...)
│   └── validator.py             # Geometry constraint validation
├── modules/                     # Analysis modules (plate_crack)
│   └── plate_crack/
│       ├── views/               # UI views (input, analysis, results)
│       ├── live_model.py        # Real-time crack visualization
│       ├── plotting.py          # Results plotting (K_I vs position)
│       └── sample_cases.py      # Pre-configured test cases
├── common/                      # Shared UI components
│   ├── components.py            # Reusable widgets (FieldRow, StatusBadge, etc.)
│   ├── dialogs.py               # Standard dialogs (error, info, PDF export)
│   ├── exports.py               # PDF report generation
│   ├── project.py               # Project save/load logic
│   └── workflow_bar.py          # Workflow state indicator
├── core/                        # Application core
│   ├── logger.py                # Logging setup
│   ├── registry.py              # Module registration system
│   ├── settings.py              # User preferences (theme, autosave)
│   └── theme.py                 # Dark/light theme stylesheets
├── assets/                      # Application icons and logos
├── data/                        # Reference data (verified solution examples)
├── tests/                       # Test suite
│   └── test_numerical_accuracy.py  # 20 solver verification tests
└── logs/                        # Application logs (app.log)
```

---

## Technical Details

### Calculation Backend

- **Language**: Pure Python 3.8+
- **Architecture**: Modular solver functions with shared validation and interpolation utilities
- **Numerical Methods**:
  - 2D bilinear/bicubic interpolation for tabulated influence coefficients (Tables 9B.2, 9B.3, 9B.4)
  - Weight-function integration for arbitrary stress distributions
  - Polynomial stress representation with closed-form integrals

### API Contract

**Request** (from UI):
```python
CrackInputs(
    solution_id: str,              # e.g., "KPSCL1"
    t: float,                       # Plate thickness [mm]
    a: float,                       # Crack depth [mm]
    c: Optional[float],             # Crack half-length [mm]
    W: Optional[float],             # Plate width [mm]
    z: Optional[float],             # Through-thickness position [mm]
    phi: Optional[float],           # Parametric angle [degrees]
    sigma_m: float,                 # Membrane stress [MPa]
    sigma_b: float,                 # Bending stress [MPa]
    stress_poly: Optional[List[float]],     # [σ₀, σ₁, σ₂, σ₃, σ₄]
    stress_table: Optional[List[ArbitraryStressPoint]],  # [(x, stress), ...]
)
```

**Response**:
```python
SolutionResult(
    success: bool,
    solution_id: str,
    K_I: float,                     # Stress intensity factor [MPa√mm]
    metadata: dict,                 # Intermediate values (G₀, G₁, Q, f_w, etc.)
    warnings: List[str],            # User-facing warnings
    errors: List[str],              # Validation/calculation errors
    debug: dict,                    # Internal diagnostics
)
```

### Known Limitations

1. **KPSCL2 Approximation**: Uses only the leading Bueckner weight-function term (conservative, ~57% error vs full Newman-Raju). A warning badge is displayed in results.
2. **KPECE2 Incomplete**: Requires Table 9B.5 data for arbitrary a/c values (not yet available in codebase).
3. **Test Coverage**: Current tests verify self-consistency; independent validation against API 579-1 Annex 9C worked examples is pending.

---

## Testing

### Run Test Suite

```bash
python -m pytest tests/ -v
```

### Current Test Status

- **20/20 tests PASS** (self-consistency checks)
- Solvers tested: KPTC, KPSCL1, KPSCE1, KPSCE2, KPSCE3, KPECL, KPECE1
- Known approximation: KPSCL2 (57.1% deviation from full method — flagged as expected)

---

## Contributing

This is a professional engineering tool. All contributions must:

1. Follow API 579-1 / ASME FFS-1 standards exactly
2. Include hand-calculated verification or reference to published examples
3. Provide full unit test coverage
4. Document all assumptions and approximations clearly

---

## License

Proprietary — Engineering Consultant Services

---

## References

- ASME API 579-1 / ASME FFS-1 *Fitness-For-Service*, 3rd Edition (2016), Annex 9B & 9C
- Newman, J. C., & Raju, I. S. (1981). "An Empirical Stress-Intensity Factor Equation for the Surface Crack." *Engineering Fracture Mechanics*, 15(1-2), 185-192.
- Anderson, T. L. (2005). *Fracture Mechanics: Fundamentals and Applications*, 3rd Edition. CRC Press.

---

## Contact

For technical support or consulting inquiries:
- GitHub: https://github.com/teja-kumar-tatisetti
- Project: https://github.com/teja-kumar-tatisetti/Engineering_Calculations

---

**Status**: Beta — Core functionality complete, numerical verification ongoing.
