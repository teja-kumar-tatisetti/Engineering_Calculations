# Screenshot Capture Guide

## Required Screenshots for UI Verification

### 1. Home Screen (`screenshot_01_home.png`)

**How to capture:**
1. Launch application: `python app.py`
2. Wait for main window to appear
3. Capture the home dashboard

**Expected content:**
- Application title "Pythagoras Professional" in header (navy blue #0A2463)
- Subtitle "Stress Intensity Factor Analysis Suite"
- Left sidebar with navigation buttons (Home, Settings, Help, About)
- Main content area showing "Home — Engineering Analysis Workspace"
- Module card for "Plate Crack SIF Analysis" with:
  - Icon/visual
  - Title and description
  - "Open Module" button (primary blue)
  - Status badge showing "Verified"
- Clean, professional layout with proper spacing
- Light color scheme with navy, teal, and white

### 2. Input Screen - Solution Selected (`screenshot_02_input_selected.png`)

**How to capture:**
1. From Home, click "Open Module" on Plate Crack SIF Analysis card
2. Wait for Input screen to load
3. Select "Through-Wall Crack — Membrane + Bending" from solution dropdown
4. Capture before entering any values

**Expected content:**
- Three-step workflow bar at top showing: Input (active) → Run → Results
- Status badge showing "Draft"
- Solution dropdown with "Through-Wall Crack" selected
- Left panel with tabs: Geometry, Crack Dimensions, Loading, Stress Profile, Validation
- Input fields visible: t (Thickness), W (Width), a (Crack Depth)
- Right panel with live graphical model showing:
  - Placeholder or initial diagram
  - Gray/neutral colors indicating no data
  - Fit View and Reset View buttons
  - Save Image button
- Bottom buttons: Back, Validate, Run Analysis (disabled)

### 3. Input Screen - Live Updates (`screenshot_03_input_live_updates.png`)

**How to capture:**
1. From Input screen with solution selected
2. Enter values:
   - t = 50 mm
   - W = 200 mm
   - a = 20 mm
   - sigma_m = 100 MPa
   - sigma_b = 30 MPa
3. Observe diagram updating in real-time
4. Capture with all values entered and diagram showing geometry

**Expected content:**
- Same layout as screenshot 2
- Input fields populated with values
- Live model diagram showing:
  - Drawn geometry with actual dimensions
  - Crack visualization (red)
  - Dimension labels
  - Scale indicators
  - Professional engineering drawing style
- Status badge may show "Ready" (green)
- Validation tab may show green checkmarks
- Run Analysis button should be enabled

### 4. Invalid State (`screenshot_04_invalid_state.png`)

**How to capture:**
1. From Input screen with valid values
2. Change 'a' field to 60 mm (a > t, which is invalid)
3. Wait for validation to trigger
4. Capture showing error state

**Expected content:**
- Input field 'a' highlighted in red or with error indicator
- Error message below field: "Crack depth 'a' cannot exceed plate thickness 't'"
- Status badge showing "Input Invalid" (amber/warning color)
- Live model diagram showing:
  - Visual cue for invalid geometry (red border, amber background, or warning icon)
  - Geometry may be drawn in red/warning colors
- Validation tab showing red X marks for failed checks
- Run Analysis button disabled
- Workflow bar showing Input step in warning state

### 5. Completed Results (`screenshot_05_results_completed.png`)

**How to capture:**
1. From Input screen, fix invalid value (set a = 20)
2. Click "Validate" button (wait for validation to pass)
3. Click "Run Analysis" button
4. Wait for analysis to complete (~2 seconds)
5. Results screen should auto-display
6. Capture the full results dashboard

**Expected content:**
- Workflow bar showing Results step active (green)
- Status badge showing "Completed" (green)
- KI Result Strip at top (80px height) with:
  - Large KI values in both units:
    - KI = X.XX MPa√mm
    - KI = Y.YY MPa√m
  - Status badge "Completed"
  - Timestamp
- 2-column grid of professional plots:
  - Top-left: Geometry diagram
  - Top-right: Stress distribution
  - Middle-left: KI along crack front
  - Middle-right: Sensitivity analysis
  - Bottom: Summary table with parameters
- Each plot card has:
  - Title
  - Clean matplotlib figure with professional styling
  - "Enlarge" button (optional, depends on hover)
- Right panel with:
  - Output Files card:
    - "Open Report" button
    - "Export CSV" button
    - "Open Folder" button
    - "Copy Results" button
  - Warnings card (if any warnings present)
- All plots should show real calculated data, not placeholders
- Professional engineering color scheme (navy, teal, gray)

## Manual Capture Process

### Using Windows Snipping Tool:
1. Press `Win + Shift + S` to open Snipping Tool
2. Select rectangular snip
3. Capture the entire application window
4. Save as `screenshot_0X_<name>.png` in project root

### Using Alt+PrtScn:
1. Make sure the application window is active and in focus
2. Press `Alt + PrtScn` to capture active window
3. Open Paint or image editor
4. Paste and save as PNG

### Recommended Screenshot Dimensions:
- Capture full application window including title bar
- Minimum resolution: 1280x720
- Preferred resolution: 1920x1080
- Format: PNG for lossless quality

## Notes

- Screenshots must show real application state, not mockups
- All UI elements must be rendered and visible
- Text must be crisp and readable
- Colors should match the design system (Navy #0A2463, Teal #00A8A8)
- If application fails to launch or render, document the error

## Verification Checklist

After capturing all screenshots, verify:
- [ ] All 5 screenshots captured and saved
- [ ] File names match the convention (screenshot_01_home.png, etc.)
- [ ] Images are clear and readable
- [ ] All requested UI states are visible
- [ ] Real data is shown (not placeholders) in results screenshot
- [ ] Professional styling is evident (not default Qt widgets)
- [ ] Screenshots demonstrate the live model updating
- [ ] Invalid state clearly shows error indicators
