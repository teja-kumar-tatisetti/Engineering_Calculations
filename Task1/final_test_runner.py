"""
Final Test Runner - Runs core tests with timeout protection
"""
import subprocess
import sys
import time
from datetime import datetime

TEST_FILES = [
    ('tests/test_validator.py', 21),
    ('tests/test_engine.py', 11),
    ('tests/test_solvers.py', 76),
    ('tests/test_settings.py', 8),
    ('tests/test_project.py', 16),
    ('tests/test_exports.py', 9),
    ('tests/test_plotting.py', 18),
]

def run_single_test(test_file, expected_count):
    """Run a single test file with timeout."""
    print(f"\nRunning: {test_file} (expected: {expected_count} tests)")
    print("-" * 70)
    
    try:
        start = time.time()
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', test_file, '-q'],
            capture_output=True,
            text=True,
            timeout=30  # 30 second timeout per file
        )
        duration = time.time() - start
        
        output = result.stdout + result.stderr
        print(output)
        
        # Parse results
        passed = 0
        failed = 0
        for line in output.split('\n'):
            if 'passed' in line.lower():
                parts = line.split()
                for i, part in enumerate(parts):
                    if 'passed' in part.lower() and i > 0:
                        try:
                            passed = int(parts[i-1])
                        except:
                            pass
            if 'failed' in line.lower() and 'passed' not in line.lower():
                parts = line.split()
                for i, part in enumerate(parts):
                    if 'failed' in part.lower() and i > 0:
                        try:
                            failed = int(parts[i-1])
                        except:
                            pass
        
        return {
            'file': test_file,
            'passed': passed,
            'failed': failed,
            'duration': duration,
            'success': result.returncode == 0,
            'output': output
        }
        
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT: {test_file} exceeded 30 seconds")
        return {
            'file': test_file,
            'passed': 0,
            'failed': 0,
            'duration': 30.0,
            'success': False,
            'output': 'Test collection or execution timed out after 30 seconds'
        }
    except Exception as e:
        print(f"ERROR: {test_file} - {e}")
        return {
            'file': test_file,
            'passed': 0,
            'failed': 0,
            'duration': 0.0,
            'success': False,
            'output': str(e)
        }

def main():
    print("=" * 80)
    print("PYTHAGORAS PROFESSIONAL - CORE TEST SUITE")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python: {sys.version.split()[0]}")
    print()
    
    total_start = time.time()
    results = []
    total_passed = 0
    total_failed = 0
    
    for test_file, expected_count in TEST_FILES:
        result = run_single_test(test_file, expected_count)
        results.append(result)
        total_passed += result['passed']
        total_failed += result['failed']
    
    total_duration = time.time() - total_start
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUITE SUMMARY")
    print("=" * 80)
    print(f"Total Passed:  {total_passed}")
    print(f"Total Failed:  {total_failed}")
    print(f"Total Tests:   {total_passed + total_failed}")
    print(f"Duration:      {total_duration:.2f}s")
    print(f"Completed:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Individual results
    print("\nPER-FILE RESULTS:")
    print("-" * 80)
    for r in results:
        status = "PASS" if r['success'] else "FAIL"
        print(f"{r['file']:35s} {status:6s} {r['passed']:3d} passed  {r['duration']:5.2f}s")
    print("-" * 80)
    
    # Save report
    with open('TEST_RESULTS.txt', 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("PYTHAGORAS PROFESSIONAL - CORE TEST RESULTS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Python: {sys.version}\n")
        f.write(f"\nCommand: python -m pytest <test_file> -q\n")
        f.write("-" * 80 + "\n\n")
        
        f.write("SUMMARY\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total Tests:   {total_passed + total_failed}\n")
        f.write(f"Passed:        {total_passed}\n")
        f.write(f"Failed:        {total_failed}\n")
        f.write(f"Duration:      {total_duration:.2f}s\n")
        f.write("\n\n")
        
        f.write("PER-FILE RESULTS\n")
        f.write("-" * 80 + "\n")
        for r in results:
            f.write(f"\nFile: {r['file']}\n")
            f.write(f"Passed: {r['passed']}, Failed: {r['failed']}, Duration: {r['duration']:.2f}s\n")
            f.write(f"Status: {'SUCCESS' if r['success'] else 'FAILED'}\n")
            f.write("-" * 80 + "\n")
            f.write(r['output'])
            f.write("\n\n")
    
    print(f"\nDetailed results saved to: TEST_RESULTS.txt")
    
    return 0 if total_failed == 0 else 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
