"""
Sequential Test Runner - Runs each test file separately to avoid collection hangs
"""
import subprocess
import sys
import time
from datetime import datetime

TEST_FILES = [
    'tests/test_validator.py',
    'tests/test_engine.py',
    'tests/test_solvers.py',
    'tests/test_settings.py',
    'tests/test_project.py',
    'tests/test_exports.py',
    'tests/test_plotting.py',
]

def main():
    print("=" * 80)
    print("PYTHAGORAS PROFESSIONAL - SEQUENTIAL TEST RUNNER")
    print("=" * 80)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python: {sys.version.split()[0]}")
    print()
    
    total_start = time.time()
    all_results = []
    total_passed = 0
    total_failed = 0
    total_tests = 0
    
    for test_file in TEST_FILES:
        print(f"\nRunning: {test_file}")
        print("-" * 80)
        
        start = time.time()
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', test_file, '-v'],
            capture_output=True,
            text=True,
            timeout=60
        )
        duration = time.time() - start
        
        # Parse output for pass/fail counts
        output = result.stdout
        print(output)
        
        # Extract summary line
        for line in output.split('\n'):
            if 'passed' in line.lower() or 'failed' in line.lower():
                if '====' in line:
                    # Parse "21 passed in 0.05s" format
                    parts = line.split()
                    for i, part in enumerate(parts):
                        if 'passed' in part and i > 0:
                            try:
                                passed = int(parts[i-1])
                                total_passed += passed
                                total_tests += passed
                            except:
                                pass
                        if 'failed' in part and i > 0:
                            try:
                                failed = int(parts[i-1])
                                total_failed += failed
                                total_tests += failed
                            except:
                                pass
        
        all_results.append({
            'file': test_file,
            'duration': duration,
            'returncode': result.returncode,
            'output': output
        })
    
    total_duration = time.time() - total_start
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total Tests Run: {total_tests}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print(f"Total Duration: {total_duration:.2f}s")
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Save detailed report
    with open('TEST_RESULTS_DETAILED.txt', 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("PYTHAGORAS PROFESSIONAL - TEST RESULTS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Python: {sys.version.split()[0]}\n\n")
        
        for res in all_results:
            f.write(f"\n{'=' * 80}\n")
            f.write(f"File: {res['file']}\n")
            f.write(f"Duration: {res['duration']:.2f}s\n")
            f.write(f"Exit Code: {res['returncode']}\n")
            f.write("-" * 80 + "\n")
            f.write(res['output'])
        
        f.write(f"\n\n{'=' * 80}\n")
        f.write("FINAL SUMMARY\n")
        f.write("=" * 80 + "\n")
        f.write(f"Total Tests: {total_tests}\n")
        f.write(f"Passed: {total_passed}\n")
        f.write(f"Failed: {total_failed}\n")
        f.write(f"Total Duration: {total_duration:.2f}s\n")
    
    print("\nDetailed results saved to: TEST_RESULTS_DETAILED.txt")
    
    return 0 if total_failed == 0 else 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        sys.exit(1)
