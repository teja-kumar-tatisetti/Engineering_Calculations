"""
Test imports step by step, writing errors to file
"""
import sys
import traceback

def test_import(step_num, description, import_func):
    """Test an import and log result to file"""
    try:
        import_func()
        return True, f"Step {step_num}: {description} - OK"
    except Exception as e:
        error_msg = f"Step {step_num}: {description} - FAILED\n"
        error_msg += f"Error: {str(e)}\n"
        error_msg += f"Traceback:\n{traceback.format_exc()}\n"
        return False, error_msg

def main():
    results = []
    
    # Step 1
    success, msg = test_import(
        1, 
        "Import modules package",
        lambda: __import__('modules')
    )
    results.append(msg)
    if not success:
        with open('import_error.txt', 'w') as f:
            f.write('\n'.join(results))
        return
    
    # Step 2
    success, msg = test_import(
        2,
        "Import modules.plate_crack package",
        lambda: __import__('modules.plate_crack')
    )
    results.append(msg)
    if not success:
        with open('import_error.txt', 'w') as f:
            f.write('\n'.join(results))
        return
    
    # Step 3
    success, msg = test_import(
        3,
        "Import modules.plate_crack.views package",
        lambda: __import__('modules.plate_crack.views')
    )
    results.append(msg)
    if not success:
        with open('import_error.txt', 'w') as f:
            f.write('\n'.join(results))
        return
    
    # Step 4 - The failing one
    success, msg = test_import(
        4,
        "Import PlatecrackAnalysisView from analysis_view",
        lambda: __import__('modules.plate_crack.views.analysis_view', fromlist=['PlatecrackAnalysisView'])
    )
    results.append(msg)
    if not success:
        with open('import_error.txt', 'w') as f:
            f.write('\n'.join(results))
        return
    
    # If we got here, all passed
    results.append("\n✓ All imports successful!")
    with open('import_error.txt', 'w') as f:
        f.write('\n'.join(results))

if __name__ == '__main__':
    main()
    print("Results written to import_error.txt")
