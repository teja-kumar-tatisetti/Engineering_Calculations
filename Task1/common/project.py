"""
Project model and project service.
Each project stores inputs, solution, units, run history, and metadata.
"""
from __future__ import annotations
import json
import logging
import os
import uuid
from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

APP_VERSION = "1.0.0"
PROJECT_FILE_VERSION = "1.1"


class RunRecord:
    """Immutable snapshot of one analysis run."""
    def __init__(self, run_id: str, timestamp: str, module_id: str,
                 solution_id: str, solution_name: str,
                 inputs: dict, unit_system: str,
                 result: dict, validation_state: str,
                 warnings: List[str], data_version: str,
                 app_version: str):
        self.run_id          = run_id
        self.timestamp       = timestamp
        self.module_id       = module_id
        self.solution_id     = solution_id
        self.solution_name   = solution_name
        self.inputs          = deepcopy(inputs)
        self.unit_system     = unit_system
        self.result          = deepcopy(result)
        self.validation_state = validation_state
        self.warnings        = list(warnings)
        self.data_version    = data_version
        self.app_version     = app_version

    def to_dict(self) -> dict:
        return {
            "run_id":          self.run_id,
            "timestamp":       self.timestamp,
            "module_id":       self.module_id,
            "solution_id":     self.solution_id,
            "solution_name":   self.solution_name,
            "inputs":          self.inputs,
            "unit_system":     self.unit_system,
            "result":          self.result,
            "validation_state": self.validation_state,
            "warnings":        self.warnings,
            "data_version":    self.data_version,
            "app_version":     self.app_version,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "RunRecord":
        return cls(
            run_id          = d.get("run_id", ""),
            timestamp       = d.get("timestamp", ""),
            module_id       = d.get("module_id", ""),
            solution_id     = d.get("solution_id", ""),
            solution_name   = d.get("solution_name", ""),
            inputs          = d.get("inputs", {}),
            unit_system     = d.get("unit_system", "SI"),
            result          = d.get("result", {}),
            validation_state = d.get("validation_state", ""),
            warnings        = d.get("warnings", []),
            data_version    = d.get("data_version", ""),
            app_version     = d.get("app_version", ""),
        )


class Project:
    """
    Represents one Pythagoras Professional project file (.ppro).
    Holds module selection, current inputs, unit system, and full run history.
    Never silently overwrites a previous run.
    """

    EXTENSION = ".ppro"

    def __init__(self, name: str = "Untitled Project"):
        self.project_id:   str  = str(uuid.uuid4())
        self.name:         str  = name
        self.description:  str  = ""
        self.created:      str  = datetime.now().isoformat()
        self.modified:     str  = self.created
        self.file_path:    Optional[str] = None
        self.module_id:    str  = "plate_crack_sif"
        self.solution_id:  str  = ""
        self.unit_system:  str  = "SI"
        self.inputs:       dict = {}
        self.stress_table: list = []
        self.notes:        str  = ""
        self.run_history:  List[RunRecord] = []
        self._dirty:       bool = False   # unsaved changes

    # ------------------------------------------------------------------ #
    # Dirty flag
    # ------------------------------------------------------------------ #
    @property
    def is_dirty(self) -> bool:
        return self._dirty

    def mark_dirty(self) -> None:
        self._dirty = True
        self.modified = datetime.now().isoformat()

    def mark_clean(self) -> None:
        self._dirty = False

    # ------------------------------------------------------------------ #
    # Run history
    # ------------------------------------------------------------------ #
    def add_run(self, solution_id: str, solution_name: str,
                inputs: dict, result: dict,
                validation_state: str, warnings: List[str],
                data_version: str = "unverified") -> RunRecord:
        rec = RunRecord(
            run_id          = str(uuid.uuid4()),
            timestamp       = datetime.now().isoformat(),
            module_id       = self.module_id,
            solution_id     = solution_id,
            solution_name   = solution_name,
            inputs          = inputs,
            unit_system     = self.unit_system,
            result          = result,
            validation_state = validation_state,
            warnings        = warnings,
            data_version    = data_version,
            app_version     = APP_VERSION,
        )
        self.run_history.append(rec)
        self.mark_dirty()
        return rec

    def latest_run(self) -> Optional[RunRecord]:
        return self.run_history[-1] if self.run_history else None

    # ------------------------------------------------------------------ #
    # Serialisation
    # ------------------------------------------------------------------ #
    def to_dict(self) -> dict:
        return {
            "_file_version": PROJECT_FILE_VERSION,
            "project_id":    self.project_id,
            "name":          self.name,
            "description":   self.description,
            "created":       self.created,
            "modified":      self.modified,
            "module_id":     self.module_id,
            "solution_id":   self.solution_id,
            "unit_system":   self.unit_system,
            "inputs":        self.inputs,
            "stress_table":  self.stress_table,
            "notes":         self.notes,
            "run_history":   [r.to_dict() for r in self.run_history],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Project":
        p = cls(name=d.get("name", "Untitled Project"))
        p.project_id   = d.get("project_id", p.project_id)
        p.description  = d.get("description", "")
        p.created      = d.get("created", p.created)
        p.modified     = d.get("modified", p.modified)
        p.module_id    = d.get("module_id", "plate_crack_sif")
        p.solution_id  = d.get("solution_id", "")
        p.unit_system  = d.get("unit_system", "SI")
        p.inputs       = d.get("inputs", {})
        p.stress_table = d.get("stress_table", [])
        p.notes        = d.get("notes", "")
        p.run_history  = [RunRecord.from_dict(r)
                          for r in d.get("run_history", [])]
        return p

    # ------------------------------------------------------------------ #
    # Atomic save / load
    # ------------------------------------------------------------------ #
    def save(self, path: Optional[str] = None) -> str:
        """
        Atomically save project to *path* (or self.file_path).
        Writes to a .tmp file first, then os.replace().
        Returns the final save path.
        """
        target = path or self.file_path
        if not target:
            raise ValueError("No file path specified for save.")
        if not target.endswith(self.EXTENSION):
            target += self.EXTENSION

        tmp_path = target + ".tmp"
        try:
            os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
            with open(tmp_path, "w", encoding="utf-8") as fh:
                json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
            os.replace(tmp_path, target)
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

        self.file_path = target
        self.mark_clean()
        logger.info("Project saved: %s", target)
        return target

    @classmethod
    def load(cls, path: str) -> "Project":
        """Load and validate a project file. Raises on corrupt/missing file."""
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Project file not found: {path}")
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)   # JSONDecodeError propagates to caller
        if not isinstance(raw, dict):
            raise ValueError("Project file is not a valid JSON object.")
        p = cls.from_dict(raw)
        p.file_path = path
        p.mark_clean()
        logger.info("Project loaded: %s", path)
        return p

    def display_path(self) -> str:
        return self.file_path or "(unsaved)"
