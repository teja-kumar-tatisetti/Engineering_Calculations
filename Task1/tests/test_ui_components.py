"""
UI Component Tests
Tests for reusable UI components and new UI features
"""
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from common.components import FieldRow, InfoCard, PlotCard, StatusBadge, SectionHeader
from common.workflow_bar import WorkflowBar, WorkflowState


# ══════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ══════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
def qapp(qapp_args):
    """Create QApplication instance for tests."""
    return QApplication.instance() or QApplication(qapp_args)


@pytest.fixture(scope="session")
def qapp_args():
    """Arguments for QApplication - enables offscreen platform for headless testing."""
    return []


# ══════════════════════════════════════════════════════════════════════════════
# FIELD ROW TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_field_row_creation(qtbot):
    """Test FieldRow component creation."""
    field = FieldRow("Thickness", "t", "mm", "Plate thickness")
    qtbot.addWidget(field)
    assert field.get_field_name() == "t"
    assert field.get_value() is None  # Empty initially


def test_field_row_value_set_get(qtbot):
    """Test FieldRow value setting and retrieval."""
    field = FieldRow("Width", "W", "mm")
    qtbot.addWidget(field)
    
    # Set and get numeric value
    field.set_value(100.0)
    assert field.get_value() == 100.0
    
    # Set None clears field
    field.set_value(None)
    assert field.get_value() is None


def test_field_row_validation(qtbot):
    """Test FieldRow inline validation."""
    field = FieldRow("Depth", "a", "mm")
    qtbot.addWidget(field)
    
    # Initially no error
    field.clear_error()
    assert field._error_msg == ""
    
    # Set error
    field.set_error("Value must be positive")
    assert field._error_msg == "Value must be positive"
    assert field._input.property("invalid") == "true"
    
    # Clear error
    field.clear_error()
    assert field._error_msg == ""
    assert field._input.property("invalid") == "false"


def test_field_row_signal(qtbot):
    """Test FieldRow value_changed signal emission."""
    field = FieldRow("Test", "test_field", "mm")
    qtbot.addWidget(field)
    signal_received = []
    
    field.value_changed.connect(lambda name: signal_received.append(name))
    
    # Type text to trigger signal
    with qtbot.waitSignal(field.value_changed, timeout=1000):
        QTest.keyClicks(field._input, "123")
    
    # Signal should be emitted
    assert len(signal_received) >= 1
    assert signal_received[0] == "test_field"


def test_field_row_enable_disable(qtbot):
    """Test FieldRow enable/disable functionality."""
    field = FieldRow("Value", "val", "mm")
    qtbot.addWidget(field)
    
    # Initially enabled
    assert field._input.isEnabled()
    
    # Disable
    field.set_enabled(False)
    assert not field._input.isEnabled()
    assert not field._label.isEnabled()
    
    # Re-enable
    field.set_enabled(True)
    assert field._input.isEnabled()


# ══════════════════════════════════════════════════════════════════════════════
# INFO CARD TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_info_card_creation(qtbot):
    """Test InfoCard component creation."""
    card = InfoCard("Test Card")
    qtbot.addWidget(card)
    assert card._title_text == "Test Card"
    
    # Should have content layout
    layout = card.get_content_layout()
    assert layout is not None


def test_info_card_title_update(qtbot):
    """Test InfoCard title update."""
    card = InfoCard("Original Title")
    qtbot.addWidget(card)
    card.set_title("Updated Title")
    assert card._title.text() == "Updated Title"


def test_info_card_no_title(qtbot):
    """Test InfoCard creation without title."""
    card = InfoCard()
    qtbot.addWidget(card)
    assert card._title_text == ""
    # Should still have content layout
    assert card.get_content_layout() is not None


# ══════════════════════════════════════════════════════════════════════════════
# PLOT CARD TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_plot_card_creation(qtbot):
    """Test PlotCard component creation."""
    card = PlotCard("Test Plot", "Description")
    qtbot.addWidget(card)
    assert card._title_text == "Test Plot"
    assert card._description == "Description"
    assert card.get_figure() is None  # No figure initially


def test_plot_card_placeholder(qtbot):
    """Test PlotCard shows placeholder when no figure."""
    card = PlotCard("Empty Plot")
    qtbot.addWidget(card)
    assert card._canvas_widget is not None
    # Placeholder should be a QLabel
    from PySide6.QtWidgets import QLabel
    assert isinstance(card._canvas_widget, QLabel)


def test_plot_card_update_figure(qtbot):
    """Test PlotCard figure update."""
    import matplotlib
    matplotlib.use('Agg')  # Use non-GUI backend for testing
    import matplotlib.pyplot as plt
    
    card = PlotCard("Test Plot")
    qtbot.addWidget(card)
    
    # Create simple figure
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.plot([1, 2, 3], [1, 4, 9])
    
    # Update card
    card.update_figure(fig)
    
    # Should now have a figure
    assert card.get_figure() is not None
    plt.close(fig)


def test_plot_card_signal(qtbot):
    """Test PlotCard clicked signal."""
    card = PlotCard("Test Plot")
    qtbot.addWidget(card)
    signal_received = []
    
    card.clicked.connect(lambda fig, title: signal_received.append(title))
    
    # Emit signal directly
    card.clicked.emit(None, "Test Plot")
    
    assert len(signal_received) == 1
    assert signal_received[0] == "Test Plot"


# ══════════════════════════════════════════════════════════════════════════════
# STATUS BADGE TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_status_badge_creation(qtbot):
    """Test StatusBadge component creation."""
    badge = StatusBadge("Draft", "draft")
    qtbot.addWidget(badge)
    assert badge.get_state() == "draft"
    assert "Draft" in badge.text()


def test_status_badge_state_changes(qtbot):
    """Test StatusBadge state transitions."""
    badge = StatusBadge()
    qtbot.addWidget(badge)
    
    # Test all states
    states = ["draft", "ready", "running", "completed", "warning", "error"]
    for state in states:
        badge.set_state(state, f"State: {state}")
        assert badge.get_state() == state
        assert state in badge.text().lower() or "state" in badge.text().lower()


def test_status_badge_styling(qtbot):
    """Test StatusBadge applies correct objectName for styling."""
    badge = StatusBadge()
    qtbot.addWidget(badge)
    
    badge.set_state("completed")
    assert badge.objectName() == "statusCompleted"
    
    badge.set_state("error")
    assert badge.objectName() == "statusError"
    
    badge.set_state("ready")
    assert badge.objectName() == "statusReady"


# ══════════════════════════════════════════════════════════════════════════════
# SECTION HEADER TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_section_header_with_subtitle(qtbot):
    """Test SectionHeader with subtitle."""
    header = SectionHeader("Main Title", "Subtitle text")
    qtbot.addWidget(header)
    # Component should be created without errors
    assert header is not None


def test_section_header_without_subtitle(qtbot):
    """Test SectionHeader without subtitle."""
    header = SectionHeader("Only Title")
    qtbot.addWidget(header)
    # Should work fine without subtitle
    assert header is not None


# ══════════════════════════════════════════════════════════════════════════════
# WORKFLOW BAR TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_workflow_bar_creation(qtbot):
    """Test WorkflowBar component creation."""
    bar = WorkflowBar()
    qtbot.addWidget(bar)
    assert bar.get_state() == WorkflowState.DRAFT
    assert bar.get_current_step() == 1


def test_workflow_bar_state_transitions(qtbot):
    """Test WorkflowBar state changes."""
    bar = WorkflowBar()
    qtbot.addWidget(bar)
    
    # Draft -> Ready
    bar.set_state(WorkflowState.READY)
    assert bar.get_state() == WorkflowState.READY
    
    # Ready -> Running
    bar.set_state(WorkflowState.RUNNING)
    assert bar.get_state() == WorkflowState.RUNNING
    
    # Running -> Completed
    bar.set_state(WorkflowState.COMPLETED)
    assert bar.get_state() == WorkflowState.COMPLETED


def test_workflow_bar_step_progression(qtbot):
    """Test WorkflowBar step indicator progression."""
    bar = WorkflowBar()
    qtbot.addWidget(bar)
    
    # Start at step 1 (Input)
    assert bar.get_current_step() == 1
    
    # Move to step 2 (Run)
    bar.set_current_step(2)
    assert bar.get_current_step() == 2
    
    # Move to step 3 (Results)
    bar.set_current_step(3)
    assert bar.get_current_step() == 3


def test_workflow_bar_invalid_state(qtbot):
    """Test WorkflowBar handles INPUT_INVALID state."""
    bar = WorkflowBar()
    qtbot.addWidget(bar)
    
    bar.set_state(WorkflowState.INPUT_INVALID)
    assert bar.get_state() == WorkflowState.INPUT_INVALID
    # Should show warning badge color


def test_workflow_bar_error_state(qtbot):
    """Test WorkflowBar handles ERROR state."""
    bar = WorkflowBar()
    qtbot.addWidget(bar)
    
    bar.set_state(WorkflowState.ERROR)
    assert bar.get_state() == WorkflowState.ERROR
    # Should show error badge color


def test_workflow_bar_signal(qtbot):
    """Test WorkflowBar state_changed signal."""
    bar = WorkflowBar()
    qtbot.addWidget(bar)
    signal_received = []
    
    bar.state_changed.connect(lambda state: signal_received.append(state))
    
    with qtbot.waitSignal(bar.state_changed, timeout=1000):
        bar.set_state(WorkflowState.READY)
    
    assert len(signal_received) == 1
    assert signal_received[0] == WorkflowState.READY


# ══════════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_component_integration_form(qtbot):
    """Test multiple components working together in a form."""
    from PySide6.QtWidgets import QWidget, QVBoxLayout
    
    # Create container widget
    widget = QWidget()
    layout = QVBoxLayout(widget)
    
    # Add header
    header = SectionHeader("Test Form", "Integration test")
    layout.addWidget(header)
    
    # Add fields
    field1 = FieldRow("Field 1", "f1", "mm")
    field2 = FieldRow("Field 2", "f2", "MPa")
    layout.addWidget(field1)
    layout.addWidget(field2)
    
    # Add status
    status = StatusBadge("Ready", "ready")
    layout.addWidget(status)
    
    # Add info card
    card = InfoCard("Help")
    layout.addWidget(card)
    
    qtbot.addWidget(widget)
    
    # Verify all components are present
    assert layout.count() == 5
    
    # Test interaction
    field1.set_value(25.0)
    assert field1.get_value() == 25.0
    
    status.set_state("completed")
    assert status.get_state() == "completed"


def test_validation_workflow(qtbot):
    """Test validation workflow with FieldRow and StatusBadge."""
    field = FieldRow("Test Value", "test", "units")
    badge = StatusBadge("Draft", "draft")
    
    qtbot.addWidget(field)
    qtbot.addWidget(badge)
    
    # Initial state
    assert badge.get_state() == "draft"
    
    # Invalid input
    field.set_error("Invalid value")
    badge.set_state("warning", "Input Invalid")
    assert badge.get_state() == "warning"
    assert field._error_msg == "Invalid value"
    
    # Valid input
    field.clear_error()
    field.set_value(100.0)
    badge.set_state("ready", "Ready")
    assert badge.get_state() == "ready"
    assert field._error_msg == ""


# ══════════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
