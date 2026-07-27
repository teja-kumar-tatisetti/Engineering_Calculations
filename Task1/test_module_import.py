"""Quick test to verify plate_crack module can be imported"""
import sys

try:
    from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
    print(f"✓ Import successful: {PlatecrackAnalysisView.__name__}")
    print(f"✓ Module path: {PlatecrackAnalysisView.__module__}")
    sys.exit(0)
except Exception as e:
    print(f"✗ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
