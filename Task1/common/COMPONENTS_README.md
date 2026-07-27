# Reusable UI Components Library

Professional, accessible components for Pythagoras Professional modules.

## Overview

The `common/components.py` module provides a set of reusable UI components that follow the design system defined in `core/theme.py`. All components are professionally styled, accessible, and ready for use in current and future analysis modules.

## Components

### 1. FieldRow

**Purpose:** Compact input field with label, input, and unit in a single row.

**Features:**
- Horizontal layout: Label (30%) | Input (50%) | Unit (20%)
- Inline validation with red border and error tooltips
- Built-in QDoubleValidator for numeric inputs
- Emits `value_changed` signal
- Accessibility tooltips

**Usage:**
```python
from common.components import FieldRow

# Create field
thickness_field = FieldRow(
    label="Thickness",
    field_name="t",
    unit="mm",
    tooltip="Plate thickness in millimeters"
)

# Connect signal
thickness_field.value_changed.connect(self._on_thickness_changed)

# Get/set values
thickness_field.set_value(25.0)
value = thickness_field.get_value()  # Returns float or None

# Validation
thickness_field.set_error("Value must be positive")
thickness_field.clear_error()

# Enable/disable
thickness_field.set_enabled(False)
```

**When to use:** Input forms, parameter entry screens, any numeric input with units.

---

### 2. InfoCard

**Purpose:** Surface-styled card container with optional title and flexible content area.

**Features:**
- Surface background (BG_SURFACE) with subtle border
- Optional title with horizontal separator
- Flexible content layout
- Rounded corners (RADIUS_LG)

**Usage:**
```python
from common.components import InfoCard

# Create card
output_card = InfoCard("Output Files")

# Get content layout and add widgets
layout = output_card.get_content_layout()
layout.addWidget(QPushButton("Export CSV"))
layout.addWidget(QPushButton("Export Report"))
layout.addWidget(QPushButton("Open Folder"))

# Update title
output_card.set_title("Exports & Reports")
```

**When to use:** Grouping related controls, side panels, information displays.

---

### 3. PlotCard

**Purpose:** Professional card for embedding matplotlib figures with enlarge functionality.

**Features:**
- Matplotlib FigureCanvas integration
- Title with enlarge button (⛶)
- Placeholder when no figure available
- Emits `clicked` signal for plot enlargement
- Minimum size: 320×260px

**Usage:**
```python
from common.components import PlotCard

# Create plot card
plot_card = PlotCard(
    title="Stress Distribution",
    description="Applied stress through plate thickness",
    figure=None  # Initial placeholder
)

# Connect enlarge signal
plot_card.clicked.connect(self._enlarge_plot)

# Update with matplotlib figure
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [4, 5, 6])
plot_card.update_figure(fig)

# Get current figure
current_fig = plot_card.get_figure()
```

**When to use:** Results displays, visualization grids, any matplotlib plot embedding.

---

### 4. StatusBadge

**Purpose:** Color-coded status indicator for workflow states.

**Features:**
- Predefined states: draft, ready, running, completed, warning, error
- Automatic color coding via theme stylesheet
- Font: SIZE_BODY, WEIGHT_SEMIBOLD

**States:**
| State       | Color  | Use Case                          |
|-------------|--------|-----------------------------------|
| `draft`     | Grey   | Initial/empty state               |
| `ready`     | Blue   | Ready to proceed                  |
| `running`   | Blue   | Operation in progress             |
| `completed` | Green  | Successfully finished             |
| `warning`   | Amber  | Completed with warnings           |
| `error`     | Red    | Failed/error state                |

**Usage:**
```python
from common.components import StatusBadge

# Create badge
status = StatusBadge("Draft", "draft")

# Update state
status.set_state("ready", "Ready to Run")
status.set_state("running", "Analyzing...")
status.set_state("completed", "Analysis Complete")

# Get current state
current = status.get_state()  # Returns "completed"
```

**When to use:** Workflow indicators, operation status, validation results.

---

### 5. SectionHeader

**Purpose:** Visual section divider with title and optional subtitle.

**Features:**
- Large title (SIZE_H3, WEIGHT_SEMIBOLD)
- Optional subtitle in secondary text color
- Consistent spacing

**Usage:**
```python
from common.components import SectionHeader

# With subtitle
header = SectionHeader(
    title="Geometry Parameters",
    subtitle="Enter plate and crack dimensions in millimeters"
)

# Title only
header = SectionHeader("Loading Conditions")
```

**When to use:** Form sections, content organization, page headers.

---

## Design System Integration

All components follow the design system defined in `core/theme.py`:

### Colors
- `C.TEXT_PRIMARY` — Primary text
- `C.TEXT_SECONDARY` — Secondary/muted text
- `C.BG_SURFACE` — Card backgrounds
- `C.BG_PAGE` — Page backgrounds
- `C.BORDER` — Borders and separators
- `C.BLUE` — Primary interactive color
- `C.SUCCESS`, `C.WARNING`, `C.ERROR` — State colors

### Typography
- `T.FONT_FAMILY` — "Segoe UI"
- `T.SIZE_H3`, `T.SIZE_H4`, `T.SIZE_BODY`, `T.SIZE_SMALL` — Font sizes
- `T.WEIGHT_SEMIBOLD`, `T.WEIGHT_MEDIUM`, `T.WEIGHT_REGULAR` — Font weights

### Spacing
- `S.XS` (4px), `S.SM` (8px), `S.MD` (12px), `S.LG` (16px), `S.XL` (20px)

### Dimensions
- `D.BTN_HEIGHT_SM` (32px), `D.BTN_HEIGHT_MD` (38px), `D.BTN_HEIGHT_LG` (44px)

### Radius
- `R.SM` (4px), `R.MD` (6px), `R.LG` (10px)

---

## Accessibility Features

All components include:
- **Keyboard navigation:** Tab order, focus states
- **Tooltips:** Hover help text for inputs and buttons
- **Focus indicators:** 2px blue outline (via theme)
- **Screen reader support:** Accessible names and descriptions where applicable
- **Error states:** Clear visual and text feedback

---

## Example: Building an Input Form

```python
from PySide6.QtWidgets import QWidget, QVBoxLayout
from common.components import SectionHeader, FieldRow, InfoCard, StatusBadge

class MyInputForm(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        # Section header
        layout.addWidget(SectionHeader(
            "Geometry",
            "Enter dimensions in millimeters"
        ))
        
        # Input fields
        self.thickness = FieldRow("Thickness", "t", "mm", "Plate thickness")
        self.width = FieldRow("Width", "W", "mm", "Plate width")
        layout.addWidget(self.thickness)
        layout.addWidget(self.width)
        
        # Status indicator
        self.status = StatusBadge("Draft", "draft")
        layout.addWidget(self.status)
        
        # Info card
        help_card = InfoCard("Help")
        help_layout = help_card.get_content_layout()
        help_layout.addWidget(QLabel("Enter positive values"))
        layout.addWidget(help_card)
```

---

## Testing Components

Import test:
```bash
python -c "from common.components import FieldRow, InfoCard, PlotCard, StatusBadge, SectionHeader; print('✓ All components imported')"
```

---

## Future Additions

Planned components for future releases:
- `ProgressBar` — Determinate/indeterminate progress
- `DataTable` — Sortable, filterable table widget
- `ChipGroup` — Multi-select tag chips
- `DateTimePicker` — Professional date/time selection
- `FileDropZone` — Drag-and-drop file upload area

---

## Contributing

When adding new components:
1. Follow the design system (colors, typography, spacing)
2. Add docstrings with usage examples
3. Include accessibility features (tooltips, keyboard nav)
4. Emit signals for state changes
5. Update this README with usage examples
6. Write import tests

---

**Version:** 1.0.0  
**Last Updated:** 2026-07-26  
**Maintainer:** Pythagoras Professional Team
