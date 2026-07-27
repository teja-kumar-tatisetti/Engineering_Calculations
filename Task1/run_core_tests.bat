@echo off
echo ================================================================================
echo PYTHAGORAS PROFESSIONAL - CORE TEST SUITE
echo ================================================================================
echo Date: %DATE% %TIME%
echo.

set TOTAL_PASSED=0
set TOTAL_FAILED=0

echo Running test_validator.py...
python -m pytest tests/test_validator.py -q
echo.

echo Running test_engine.py...
python -m pytest tests/test_engine.py -q
echo.

echo Running test_solvers.py...
python -m pytest tests/test_solvers.py -q
echo.

echo Running test_settings.py...
python -m pytest tests/test_settings.py -q
echo.

echo Running test_project.py...
python -m pytest tests/test_project.py -q
echo.

echo Running test_exports.py...
python -m pytest tests/test_exports.py -q
echo.

echo Running test_plotting.py...
python -m pytest tests/test_plotting.py -q
echo.

echo ================================================================================
echo TEST SUITE COMPLETE
echo ================================================================================
