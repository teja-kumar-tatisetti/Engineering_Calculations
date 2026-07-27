"""Simple import test without Qt"""
import sys
import os

print("Python path:", sys.path[:3])
print("Current dir:", os.getcwd())

try:
    print("\n1. Testing modules package...")
    import modules
    print("   ✓ modules package imported")
    
    print("\n2. Testing modules.plate_crack package...")
    import modules.plate_crack
    print("   ✓ modules.plate_crack package imported")
    
    print("\n3. Testing modules.plate_crack.views package...")
    import modules.plate_crack.views
    print("   ✓ modules.plate_crack.views package imported")
    
    print("\n4. Testing PlatecrackAnalysisView import...")
    from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
    print(f"   ✓ PlatecrackAnalysisView imported: {PlatecrackAnalysisView.__name__}")
    
    print("\n5. Testing registry...")
    from core.registry import get_registry, register_builtin_modules
    register_builtin_modules()
    registry = get_registry()
    module = registry.get("plate_crack_sif")
    if module:
        print(f"   ✓ Module registered: {module.display_name}")
        print(f"   ✓ Active: {module.active}")
        print(f"   ✓ Factory: {module.factory.__name__ if module.factory else 'None'}")
    else:
        print("   ✗ Module NOT found in registry")
        sys.exit(1)
    
    print("\n✓✓✓ ALL TESTS PASSED ✓✓✓")
    sys.exit(0)
    
except Exception as e:
    print(f"\n✗✗✗ IMPORT FAILED ✗✗✗")
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
