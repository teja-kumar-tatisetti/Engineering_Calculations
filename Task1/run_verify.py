import subprocess, sys, os
result = subprocess.run(
    [sys.executable, "-X", "utf8", "verify_numbers.py"],
    capture_output=True, text=True, encoding="utf-8",
    cwd=r"D:\Python_Intership\Task1",
    env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
)
with open("verify_output.txt", "w", encoding="utf-8") as f:
    f.write(result.stdout)
    if result.stderr:
        f.write("\n=== STDERR ===\n" + result.stderr)
print("Done")
