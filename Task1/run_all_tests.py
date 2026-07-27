"""
Comprehensive Test Runner
Runs all core (non-UI) tests and generates a summary report
"""
import subprocess
import sys
import time
from datetime import datetime

# Core test files (excluding UI tests that require special Qt environment)
CORE_TESTS = [
    'tests/test_validator.py',
    'tests/test_engine.py',
    'tests/test_solvers.py',
    'tests/test_settings.py',
    'tests/test_project.py',
    'tests/test_exports.py',
    'tests/test_plotting.py',
]

def run_tests():
    """Run all core tests and collect results."""
    print("=" * 80)
    print("PYTHAGORAS PROFESSIONAL - CORE TEST SUITE")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python: {sys.version.split()[0]}")
    print()
    
    start_time = time.time()
    
    # Run pytest with all core tests
    test_files = ' '.join(CORE_TESTS)
    cmd = f'{sys.executable} -m pytest {test_files} -v --tb=short'
    
    print(f"Command: {cmd}")
    print("-" * 80)
    print()
    
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True
    )
    
    # Print output
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    end_time = time.time()
    duration = end_time - start_time
    
    print()
    print("=" * 80)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Duration: {duration:.2f}s")
    print(f"Exit Code: {result.returncode}")
    print("=" * 80)
    
    # Save to file
    with open('TEST_RESULTS.txt', 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("PYTHAGORAS PROFESSIONAL - CORE TEST SUITE RESULTS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Python: {sys.version.split()[0]}\n")
        f.write(f"Command: {cmd}\n")
        f.write("-" * 80 + "\n\n")
        f.write(result.stdout)
        if result.stderr:
            f.write("\nSTDERR:\n" + result.stderr)
        f.write(f"\n\nTotal Duration: {duration:.2f}s\n")
        f.write(f"Exit Code: {result.returncode}\n")
    
    print("\nResults saved to: TEST_RESULTS.txt")
    
    return result.returncode

if __name__ == '__main__':
    sys.exit(run_tests())
