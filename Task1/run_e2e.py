import subprocess, sys, os
result = subprocess.run(
    [sys.executable, "e2e_calc_test.py"],
    capture_output=True, text=True, encoding="utf-8",
    cwd=r"D:\Python_Intership\Task1",
    env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
)
print("STDOUT:", result.stdout[:100])
print("STDERR:", result.stderr[:300] if result.stderr else "none")
print("EXIT:", result.returncode)
