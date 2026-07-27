import subprocess, sys, os
result = subprocess.run(
    [sys.executable, "verify_numbers.py"],
    capture_output=True, text=True, encoding="utf-8",
    cwd=r"D:\Python_Intership\Task1",
    env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
)
print("stdout:", result.stdout[:200])
print("stderr:", result.stderr[:500] if result.stderr else "none")
print("exit:", result.returncode)
