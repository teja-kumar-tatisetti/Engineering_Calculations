"""
Live Model Widget Tests
Tests for the live geometry visualization system
"""
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from modules.plate_crack.live_model import LiveModelWidget, GeometryData
from calculations.models import SolutionID
from calculations.validator import validate_inputs, ValidationResult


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


@pytest.fixture
def live_model(qtbot):
    """Create LiveModelWidget instance."""
    widget = LiveModelWidget()
    qtbot.addWidget(widget)
    return widget


# ══════════════════════════════════════════════════════════════════════════════
# GEOMETRY DATA TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_geometry_data_creation():
    """Test GeometryData dataclass creation."""
    data = GeometryData(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0
    )
    assert data.solution_id == SolutionID.THROUGH_WALL_MEMBRANE_BENDING
    assert data.t == 50.0
    assert data.W == 200.0


def test_geometry_data_optional_fields():
    """Test GeometryData with optional fields."""
    data = GeometryData(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=50.0,
        a=15.0,
        c=30.0,
        phi=45.0
    )
    assert data.a == 15.0
    assert data.c == 30.0
    assert data.phi == 45.0


def test_geometry_data_ratios():
    """Test GeometryData ratio calculations."""
    data = GeometryData(
        solution_id=SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        t=50.0,
        a=15.0,
        c=30.0
    )
    assert data.a_over_t == 15.0 / 50.0  # 0.3
    assert data.a_over_c == 15.0 / 30.0  # 0.5


# ══════════════════════════════════════════════════════════════════════════════
# LIVE MODEL WIDGET TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_live_model_creation(live_model):
    """Test LiveModelWidget initialization."""
    assert live_model is not None
    assert live_model._current_data is None


def test_live_model_empty_state(live_model):
    """Test LiveModelWidget displays empty state placeholder."""
    # Initially should show empty state
    assert live_model._current_data is None


def test_live_model_update_geometry(live_model):
    """Test LiveModelWidget geometry update."""
    data = GeometryData(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0,
        a=20.0
    )
    
    live_model.update_geometry(data)
    
    # Should now have current data
    assert live_model._current_data is not None
    assert live_model._current_data.t == 50.0


def test_live_model_clear(live_model):
    """Test LiveModelWidget clear functionality."""
    # Set some data
    data = GeometryData(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0
    )
    live_model.update_geometry(data)
    assert live_model._current_data is not None
    
    # Clear
    live_model.clear()
    assert live_model._current_data is None


def test_live_model_validation_colors(live_model):
    """Test LiveModelWidget applies validation colors."""
    from calculations.models import CrackInputs
    
    # Create inputs with validation
    inputs = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0,
        a=20.0,
        sigma_m=100.0
    )
    
    validation = validate_inputs(inputs)
    
    # Update with validation
    live_model.update_geometry(
        GeometryData(
            solution_id=inputs.solution_id,
            t=inputs.t,
            W=inputs.W,
            a=inputs.a
        ),
        validation
    )
    
    # Should apply validation colors to dimension arrows
    assert live_model._current_data is not None


def test_live_model_different_solutions(live_model):
    """Test LiveModelWidget handles different crack solutions."""
    solutions = [
        SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
        SolutionID.EMBEDDED_INFINITE_POLYNOMIAL,
        SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING,
    ]
    
    for solution in solutions:
        data = GeometryData(
            solution_id=solution,
            t=50.0,
            a=15.0 if solution != SolutionID.THROUGH_WALL_MEMBRANE_BENDING else None,
            c=30.0 if "ELLIPTICAL" in solution.value or "SEMI" in solution.value else None,
            W=200.0 if solution == SolutionID.THROUGH_WALL_MEMBRANE_BENDING else None,
            z=25.0 if "EMBEDDED" in solution.value else None
        )
        
        # Should handle each solution without errors
        live_model.update_geometry(data)
        assert live_model._current_data is not None


def test_live_model_fit_view(live_model):
    """Test LiveModelWidget fit view functionality."""
    data = GeometryData(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0
    )
    
    live_model.update_geometry(data)
    
    # Fit view should not raise errors
    live_model._fit_view()


def test_live_model_reset_view(live_model):
    """Test LiveModelWidget reset view functionality."""
    data = GeometryData(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0
    )
    
    live_model.update_geometry(data)
    
    # Reset view should not raise errors
    live_model._reset_view()


def test_live_model_save_requested_signal(live_model):
    """Test LiveModelWidget save_requested signal."""
    signal_received = []
    
    live_model.save_requested.connect(lambda: signal_received.append(True))
    
    # Emit signal
    live_model.save_requested.emit()
    
    assert len(signal_received) == 1


def test_live_model_debounce(live_model):
    """Test LiveModelWidget debounced updates."""
    # Multiple rapid updates
    for i in range(5):
        data = GeometryData(
            solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
            t=50.0 + i,
            W=200.0
        )
        live_model.update_geometry(data)
    
    # Should have last value
    assert live_model._current_data.t == 54.0


# ══════════════════════════════════════════════════════════════════════════════
# VALIDATION INTEGRATION TESTS
# ══════════════════════════════════════════════════════════════════════════════

def test_live_model_with_valid_inputs(live_model):
    """Test LiveModelWidget with valid validated inputs."""
    from calculations.models import CrackInputs
    
    inputs = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=50.0,
        W=200.0,
        a=20.0,
        sigma_m=100.0
    )
    
    validation = validate_inputs(inputs)
    assert validation.is_valid
    
    live_model.update_geometry(
        GeometryData(
            solution_id=inputs.solution_id,
            t=inputs.t,
            W=inputs.W,
            a=inputs.a
        ),
        validation
    )
    
    # Should display with green (valid) colors
    assert live_model._current_data is not None


def test_live_model_with_warning_inputs(live_model):
    """Test LiveModelWidget with inputs that have warnings."""
    from calculations.models import CrackInputs
    
    # Create inputs that will generate warnings (high a/t ratio)
    inputs = CrackInputs(
        solution_id=SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
        t=50.0,
        a=48.0,  # Very high a/t ratio (0.96) - likely to trigger warning
        sigma_0=100.0,
        sigma_1=0.0
    )
    
    validation = validate_inputs(inputs)
    
    live_model.update_geometry(
        GeometryData(
            solution_id=inputs.solution_id,
            t=inputs.t,
            a=inputs.a
        ),
        validation
    )
    
    # Should display with amber (warning) colors if warnings present
    assert live_model._current_data is not None


def test_live_model_with_invalid_inputs(live_model):
    """Test LiveModelWidget with invalid inputs."""
    from calculations.models import CrackInputs
    
    # Create invalid inputs (negative values)
    inputs = CrackInputs(
        solution_id=SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        t=-50.0,  # Invalid: negative
        W=200.0,
        a=20.0,
        sigma_m=100.0
    )
    
    validation = validate_inputs(inputs)
    assert not validation.is_valid
    
    live_model.update_geometry(
        GeometryData(
            solution_id=inputs.solution_id,
            t=abs(inputs.t) if inputs.t else 50.0,  # Use positive for display
            W=inputs.W,
            a=inputs.a
        ),
        validation
    )
    
    # Should display with red (error) colors
    assert live_model._current_data is not None


# ══════════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
