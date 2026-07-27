"""Count tests in each test file"""
import ast
import os

def count_test_functions(filepath):
    """Count test functions in a Python file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        tree = ast.parse(f.read())
    
    count = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith('test_'):
            count += 1
    return count

test_files = [
    'tests/test_validator.py',
    'tests/test_engine.py',
    'tests/test_solvers.py',
    'tests/test_settings.py',
    'tests/test_project.py',
    'tests/test_exports.py',
    'tests/test_plotting.py',
]

print("Test Count by File:")
print("=" * 60)
total = 0
for test_file in test_files:
    if os.path.exists(test_file):
        count = count_test_functions(test_file)
        total += count
        print(f"{test_file:40s} {count:3d} tests")
    else:
        print(f"{test_file:40s} NOT FOUND")

print("=" * 60)
print(f"{'TOTAL':40s} {total:3d} tests")
