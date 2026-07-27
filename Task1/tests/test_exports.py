"""
Tests for common/exports.py
"""
import csv
import os
import sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from common.project import Project, RunRecord
from common.exports import export_csv, export_html_report


def _make_run(solution_id="sol_a", ki=None):
    return RunRecord(
        run_id="r1", timestamp="2024-01-01T12:00:00",
        module_id="plate_crack_sif",
        solution_id=solution_id, solution_name="Solution A",
        inputs={"t": "25", "a": "10"},
        unit_system="SI",
        result={"KI_mpa_sqrt_mm": ki, "KI_mpa_sqrt_m": ki,
                "status_message": "Not configured"},
        validation_state="valid",
        warnings=["warn1"],
        data_version="unverified",
        app_version="1.0.0",
    )


# ── CSV export ────────────────────────────────────────────────────────────────

def test_csv_export_creates_file(tmp_path):
    runs = [_make_run()]
    path = str(tmp_path / "results.csv")
    ok, msg = export_csv(runs, path)
    assert ok
    assert os.path.isfile(path)


def test_csv_export_correct_columns(tmp_path):
    runs = [_make_run()]
    path = str(tmp_path / "results.csv")
    export_csv(runs, path)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        row = next(reader)
    assert "run_id" in row
    assert "solution_name" in row
    assert "ki_mm" in row


def test_csv_export_empty_history():
    ok, msg = export_csv([], "/nonexistent/path.csv")
    assert not ok
    assert "No run history" in msg


def test_csv_export_no_tmp_left_behind(tmp_path):
    runs = [_make_run()]
    path = str(tmp_path / "check.csv")
    export_csv(runs, path)
    assert not os.path.exists(path + ".tmp")


def test_csv_export_permission_error(tmp_path):
    runs = [_make_run()]
    # Write to a directory path (should fail)
    ok, msg = export_csv(runs, str(tmp_path))
    assert not ok


# ── HTML report export ────────────────────────────────────────────────────────

def test_html_report_creates_file(tmp_path):
    p = Project("Test")
    run = _make_run()
    path = str(tmp_path / "report.html")
    ok, msg = export_html_report(p, run, str(tmp_path), path)
    assert ok
    assert os.path.isfile(path)


def test_html_report_contains_branding(tmp_path):
    p = Project("My Project")
    run = _make_run()
    path = str(tmp_path / "brand.html")
    export_html_report(p, run, str(tmp_path), path)
    content = open(path, encoding="utf-8").read()
    assert "Pythagoras Professional" in content
    assert "EDUCATIONAL USE ONLY" in content


def test_html_report_no_tmp_left_behind(tmp_path):
    p = Project("Tmp Check")
    run = _make_run()
    path = str(tmp_path / "notmp.html")
    export_html_report(p, run, "", path)
    assert not os.path.exists(path + ".tmp")


def test_html_report_invalid_dir(tmp_path):
    p = Project("Bad Dir")
    run = _make_run()
    # Writing to a nonexistent deep path
    bad_path = str(tmp_path / "deep" / "nonexistent" / "report.html")
    # Should create dirs or return error gracefully
    ok, msg = export_html_report(p, run, "", bad_path)
    # Either succeeds (created dirs) or fails gracefully
    assert isinstance(ok, bool)
    assert isinstance(msg, str)
