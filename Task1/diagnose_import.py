"""
Diagnose import failure using subprocess to capture clean error output
"""
import subprocess
import sys

code = """
import sys
import traceback
try:
    from modules.plate_crack.views.analysis_view import PlatecrackAnalysisView
    print("SUCCESS: Import worked!")
except Exception as e:
    print("FAILED:")
    print(f"Error: {e}")
    print("\\nTraceback:")
    traceback.print_exc()
    sys.exit(1)
"""

result = subprocess.run(
    [sys.executable, "-c", code],
    capture_output=True,
    text=True,
    cwd="D:\\Python_Intership\\Task1"
)

print("=== STDOUT ===")
print(result.stdout)
print("\n=== STDERR ===")
print(result.stderr)
print(f"\n=== EXIT CODE: {result.returncode} ===")

# Write to file for persistence
with open("diagnose_output.txt", "w") as f:
    f.write("=== STDOUT ===\n")
    f.write(result.stdout)
    f.write("\n\n=== STDERR ===\n")
    f.write(result.stderr)
    f.write(f"\n\n=== EXIT CODE: {result.returncode} ===\n")

print("\nOutput also saved to diagnose_output.txt")
