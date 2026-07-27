"""
User preferences: theme, recent projects, last folder, unit system.
Stored as JSON in the user home directory.
"""
from __future__ import annotations
import json
import logging
import os
from typing import List, Optional

logger = logging.getLogger(__name__)

_SETTINGS_PATH = os.path.join(
    os.path.expanduser("~"), ".pythagoras_professional", "settings.json"
)

_DEFAULTS: dict = {
    "theme":          "light",
    "unit_system":    "SI",
    "recent_projects": [],
    "last_folder":    "",
    "max_recent":     10,
    "autosave_interval_min": 5,
    "show_tooltips":  True,
}


class Settings:
    def __init__(self) -> None:
        self._data: dict = dict(_DEFAULTS)
        self._load()

    # ------------------------------------------------------------------ #
    def _load(self) -> None:
        try:
            if os.path.isfile(_SETTINGS_PATH):
                with open(_SETTINGS_PATH, "r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
                    if isinstance(loaded, dict):
                        self._data.update(loaded)
        except Exception as exc:
            logger.warning("Could not load settings (%s); using defaults.", exc)

    def save(self) -> None:
        try:
            os.makedirs(os.path.dirname(_SETTINGS_PATH), exist_ok=True)
            tmp = _SETTINGS_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2, ensure_ascii=False)
            os.replace(tmp, _SETTINGS_PATH)
        except Exception as exc:
            logger.warning("Could not save settings: %s", exc)

    # ------------------------------------------------------------------ #
    def get(self, key: str, default=None):
        return self._data.get(key, default if default is not None
                              else _DEFAULTS.get(key))

    def set(self, key: str, value) -> None:
        self._data[key] = value

    # ------------------------------------------------------------------ #
    @property
    def theme(self) -> str:
        return self._data.get("theme", "light")

    @theme.setter
    def theme(self, v: str) -> None:
        self._data["theme"] = v

    @property
    def unit_system(self) -> str:
        return self._data.get("unit_system", "SI")

    @unit_system.setter
    def unit_system(self, v: str) -> None:
        self._data["unit_system"] = v

    @property
    def recent_projects(self) -> List[str]:
        return self._data.get("recent_projects", [])

    def add_recent_project(self, path: str) -> None:
        recent = self.recent_projects
        if path in recent:
            recent.remove(path)
        recent.insert(0, path)
        self._data["recent_projects"] = recent[:self._data.get("max_recent", 10)]

    def remove_recent_project(self, path: str) -> None:
        recent = self.recent_projects
        if path in recent:
            recent.remove(path)
        self._data["recent_projects"] = recent

    @property
    def last_folder(self) -> str:
        return self._data.get("last_folder", "")

    @last_folder.setter
    def last_folder(self, v: str) -> None:
        self._data["last_folder"] = v


# Module-level singleton
_instance: Optional[Settings] = None


def get_settings() -> Settings:
    global _instance
    if _instance is None:
        _instance = Settings()
    return _instance
