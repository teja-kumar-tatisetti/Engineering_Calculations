"""
Sample input cases for the Plate Crack SIF module.
Marked clearly as illustrative — no verified KI unless data is installed.
"""
from __future__ import annotations
from typing import Optional
from calculations.models import SolutionID

SAMPLE_CASES = [
    {
        "label": "Sample A – Through-Wall Crack (Membrane & Bending)",
        "solution_id": SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
        "inputs": {"t":"25.0","a":"10.0","W":"100.0","sigma_m":"150.0","sigma_b":"50.0"},
        "stress_table": [],
    },
    {
        "label": "Sample B – Semi-Elliptical Surface Crack (Membrane & Bending)",
        "solution_id": SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
        "inputs": {"t":"30.0","a":"9.0","c":"18.0","W":"120.0","phi":"0.0",
                   "sigma_m":"100.0","sigma_b":"30.0"},
        "stress_table": [],
    },
    {
        "label": "Sample C – Infinite Surface Crack (Polynomial Stress)",
        "solution_id": SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
        "inputs": {"t":"20.0","a":"6.0","sigma_0":"200.0","sigma_1":"-50.0",
                   "sigma_2":"0.0","sigma_3":"0.0","sigma_4":"0.0"},
        "stress_table": [],
    },
    {
        "label": "Sample D – Surface Crack (Arbitrary Stress Profile)",
        "solution_id": SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY,
        "inputs": {"t":"25.0","a":"8.0"},
        "stress_table": [
            {"x_over_t":"0.0",  "stress_mpa":"200.0"},
            {"x_over_t":"0.2",  "stress_mpa":"160.0"},
            {"x_over_t":"0.4",  "stress_mpa":"100.0"},
            {"x_over_t":"0.6",  "stress_mpa":"50.0"},
            {"x_over_t":"0.8",  "stress_mpa":"20.0"},
            {"x_over_t":"1.0",  "stress_mpa":"0.0"},
        ],
    },
    {
        "label": "Sample E – Elliptical Embedded Crack (Membrane & Bending)",
        "solution_id": SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING,
        "inputs": {"t":"40.0","a":"6.0","c":"15.0","z":"20.0","W":"160.0",
                   "phi":"0.0","sigma_m":"120.0","sigma_b":"40.0"},
        "stress_table": [],
    },
]


def show_sample_dialog(parent, cases: list) -> Optional[dict]:
    """Show a chooser dialog and return the selected case dict, or None."""
    try:
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QLabel,
            QListWidget, QListWidgetItem, QPushButton,
        )
        from PySide6.QtGui import QFont
        from core.theme import Palette as P

        dlg = QDialog(parent)
        dlg.setWindowTitle("Load Sample Case")
        dlg.setMinimumWidth(520)
        dlg.setModal(True)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(10)

        lbl = QLabel("Select a sample input case:")
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        lay.addWidget(lbl)

        note = QLabel("⚠  Illustrative only — no verified KI result unless "
                      "calculation data is installed.")
        note.setFont(QFont("Segoe UI", 9))
        note.setStyleSheet(f"color: {P.WARN_FG}; background: {P.WARN_BG};"
                           "border-radius:4px; padding:6px 10px;")
        note.setWordWrap(True)
        lay.addWidget(note)

        listbox = QListWidget()
        listbox.setFont(QFont("Segoe UI", 10))
        listbox.setMinimumHeight(180)
        for c in cases:
            listbox.addItem(c["label"])
        listbox.setCurrentRow(0)
        lay.addWidget(listbox)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.setFixedWidth(90)
        cancel_btn.clicked.connect(dlg.reject)
        load_btn = QPushButton("Load")
        load_btn.setFixedWidth(90)
        load_btn.setDefault(True)
        load_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(load_btn)
        lay.addLayout(btn_row)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            idx = listbox.currentRow()
            if 0 <= idx < len(cases):
                return cases[idx]
        return None
    except Exception as exc:
        import logging
        logging.getLogger(__name__).exception("Sample dialog error: %s", exc)
        return None
