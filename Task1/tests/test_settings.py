"""
Tests for core/settings.py
"""
import json, os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


def _make_settings(path):
    """Create a fresh Settings instance pointing at a temp file."""
    import core.settings as sm
    sm._SETTINGS_PATH = path
    sm._instance = None
    from core.settings import Settings
    return Settings()


def test_defaults(tmp_path):
    s = _make_settings(str(tmp_path / "settings.json"))
    assert s.theme == "light"
    assert s.unit_system == "SI"
    assert s.recent_projects == []


def test_set_and_get(tmp_path):
    s = _make_settings(str(tmp_path / "settings.json"))
    s.theme = "dark"
    assert s.theme == "dark"


def test_save_and_reload(tmp_path):
    path = str(tmp_path / "settings.json")
    s = _make_settings(path)
    s.theme = "dark"
    s.unit_system = "imperial"
    s.save()
    assert os.path.isfile(path)
    s2 = _make_settings(path)
    assert s2.theme == "dark"
    assert s2.unit_system == "imperial"


def test_recent_projects(tmp_path):
    s = _make_settings(str(tmp_path / "settings.json"))
    s.add_recent_project("/path/a.ppro")
    s.add_recent_project("/path/b.ppro")
    assert s.recent_projects[0] == "/path/b.ppro"
    assert len(s.recent_projects) == 2


def test_recent_projects_deduplication(tmp_path):
    s = _make_settings(str(tmp_path / "settings.json"))
    s.add_recent_project("/path/a.ppro")
    s.add_recent_project("/path/a.ppro")
    assert s.recent_projects.count("/path/a.ppro") == 1


def test_remove_recent_project(tmp_path):
    s = _make_settings(str(tmp_path / "settings.json"))
    s.add_recent_project("/path/a.ppro")
    s.remove_recent_project("/path/a.ppro")
    assert "/path/a.ppro" not in s.recent_projects


def test_corrupt_settings_file_uses_defaults(tmp_path):
    path = str(tmp_path / "bad_settings.json")
    with open(path, "w") as f:
        f.write("NOT JSON!!!")
    s = _make_settings(path)
    assert s.theme == "light"   # falls back to defaults


def test_save_no_tmp_left_behind(tmp_path):
    path = str(tmp_path / "settings.json")
    s = _make_settings(path)
    s.save()
    assert not os.path.exists(path + ".tmp")
