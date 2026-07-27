"""Runner: executes generate_report.py and captures all output to a file."""
import subprocess, sys, os

result = subprocess.run(
    [sys.executable, "generate_report.py"],
    capture_output=True, text=True,
    cwd=r"D:\Python_Intership\Task1"
)
with open("report_run_output.txt", "w", encoding="utf-8") as f:
    f.write("=== STDOUT ===\n")
    f.write(result.stdout)
    f.write("\n=== STDERR ===\n")
    f.write(result.stderr)
    f.write(f"\n=== EXIT CODE: {result.returncode} ===\n")
print("Done. Check report_run_output.txt")
