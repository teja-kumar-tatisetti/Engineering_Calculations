"""Verbose import test with full error details"""
import sys
import traceback

try:
    print("Attempting to import PlatecrackAnalysisView...")
    from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
    print(f"SUCCESS: {PlatecrackAnalysisView.__name__}")
except Exception as e:
    print(f"FAILED: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
