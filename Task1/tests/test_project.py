"""
Tests for common/project.py — save, load, atomic write, corrupt file handling.
"""
import json
import os
import pytest
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from common.project import Project


def test_new_project_defaults():
    p = Project("Test Project")
    assert p.name == "Test Project"
    assert not p.is_dirty
    assert p.file_path is None
    assert p.run_history == []


def test_mark_dirty():
    p = Project()
    p.mark_dirty()
    assert p.is_dirty


def test_mark_clean():
    p = Project()
    p.mark_dirty()
    p.mark_clean()
    assert not p.is_dirty


# ── Serialisation ────────────────────────────────────────────────────────────

def test_to_dict_round_trip():
    p = Project("Round Trip")
    p.solution_id = "test_sol"
    p.unit_system = "SI"
    p.inputs = {"t": "25", "a": "10"}
    d = p.to_dict()
    p2 = Project.from_dict(d)
    assert p2.name == "Round Trip"
    assert p2.solution_id == "test_sol"
    assert p2.inputs["t"] == "25"


# ── Atomic save ───────────────────────────────────────────────────────────────

def test_save_creates_file(tmp_path):
    p = Project("Save Test")
    path = str(tmp_path / "test_save.ppro")
    saved = p.save(path)
    assert os.path.isfile(saved)
    assert not p.is_dirty


def test_save_no_tmp_left_behind(tmp_path):
    p = Project("No Tmp")
    path = str(tmp_path / "notmp.ppro")
    p.save(path)
    assert not os.path.exists(path + ".tmp")


def test_save_adds_extension(tmp_path):
    p = Project("Ext Test")
    path = str(tmp_path / "noext")
    saved = p.save(path)
    assert saved.endswith(".ppro")


# ── Load ─────────────────────────────────────────────────────────────────────

def test_load_round_trip(tmp_path):
    p = Project("Load Test")
    p.solution_id = "my_solution"
    p.inputs = {"t": "30"}
    path = str(tmp_path / "load_test.ppro")
    p.save(path)
    p2 = Project.load(path)
    assert p2.name == "Load Test"
    assert p2.solution_id == "my_solution"
    assert p2.inputs["t"] == "30"
    assert not p2.is_dirty


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        Project.load(str(tmp_path / "nonexistent.ppro"))


def test_load_corrupt_json_raises(tmp_path):
    bad = tmp_path / "corrupt.ppro"
    bad.write_text("{this is not: valid json!!}", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        Project.load(str(bad))


def test_load_wrong_type_raises(tmp_path):
    bad = tmp_path / "list.ppro"
    bad.write_text("[1, 2, 3]", encoding="utf-8")
    with pytest.raises(ValueError):
        Project.load(str(bad))


# ── Run history ───────────────────────────────────────────────────────────────

def test_add_run():
    p = Project("History Test")
    rec = p.add_run(
        solution_id="sol_a",
        solution_name="Solution A",
        inputs={"t": "25"},
        result={"KI_mpa_sqrt_mm": None},
        validation_state="valid",
        warnings=[],
    )
    assert len(p.run_history) == 1
    assert rec.solution_id == "sol_a"
    assert p.is_dirty


def test_latest_run_none():
    p = Project()
    assert p.latest_run() is None


def test_latest_run():
    p = Project()
    p.add_run("s1", "S1", {}, {}, "valid", [])
    p.add_run("s2", "S2", {}, {}, "valid", [])
    assert p.latest_run().solution_id == "s2"


def test_run_history_preserved_in_save_load(tmp_path):
    p = Project("History Save")
    p.add_run("s", "S", {"t": "10"}, {"ki": None}, "valid", ["warn1"])
    path = str(tmp_path / "history.ppro")
    p.save(path)
    p2 = Project.load(path)
    assert len(p2.run_history) == 1
    assert p2.run_history[0].solution_id == "s"
    assert p2.run_history[0].warnings == ["warn1"]


# ── Save without path raises ──────────────────────────────────────────────────

def test_save_no_path_raises():
    p = Project("No Path")
    with pytest.raises(ValueError):
        p.save()
