"""
Regression test: Verify plate_crack module can be imported and loaded.
This prevents recurrence of the "No module named 'modules.plate_crack'" error.
"""
import pytest


def test_plate_crack_module_imports():
    """Test that plate_crack module can be imported."""
    from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
    assert PlatecrackAnalysisView is not None
    assert PlatecrackAnalysisView.__name__ == "PlatecrackAnalysisView"


def test_plate_crack_module_in_registry():
    """Test that plate_crack module is registered correctly."""
    from core.registry import get_registry, register_builtin_modules
    
    # Register modules
    register_builtin_modules()
    
    # Get registry
    registry = get_registry()
    
    # Check module exists
    module = registry.get("plate_crack_sif")
    assert module is not None, "plate_crack_sif module not found in registry"
    assert module.active is True, "plate_crack_sif module should be active"
    assert module.factory is not None, "plate_crack_sif module should have a factory"
    
    # Verify factory can be instantiated (without showing UI)
    factory = module.factory
    assert factory.__name__ == "PlatecrackAnalysisView"


def test_plate_crack_view_instantiation():
    """Test that PlatecrackAnalysisView can be instantiated."""
    from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
    from PySide6.QtWidgets import QApplication
    import sys
    
    # Create QApplication if it doesn't exist
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    
    try:
        # Instantiate the view
        view = PlatecrackAnalysisView()
        assert view is not None
        assert view.windowTitle() == "" or view.windowTitle() is not None
    finally:
        # Clean up
        if view:
            view.deleteLater()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
