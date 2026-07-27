"""
Export utilities: CSV history, HTML report.
All functions fail safely and return (success: bool, message: str).
"""
from __future__ import annotations
import csv
import json
import logging
import os
from datetime import datetime
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

APP_VERSION = "1.0.0"


def export_csv(run_history: list, path: str) -> Tuple[bool, str]:
    """Export run history list to CSV. Returns (success, message)."""
    try:
        if not run_history:
            return False, "No run history to export."
        fieldnames = [
            "run_id", "timestamp", "solution_name", "unit_system",
            "ki_mm", "ki_m", "status", "warnings"
        ]
        rows = []
        for r in run_history:
            result = r.result if isinstance(r.result, dict) else {}
            rows.append({
                "run_id":        getattr(r, "run_id", ""),
                "timestamp":     getattr(r, "timestamp", ""),
                "solution_name": getattr(r, "solution_name", ""),
                "unit_system":   getattr(r, "unit_system", "SI"),
                "ki_mm":         result.get("KI_mpa_sqrt_mm", "—"),
                "ki_m":          result.get("KI_mpa_sqrt_m",  "—"),
                "status":        result.get("status_message", ""),
                "warnings":      "; ".join(getattr(r, "warnings", [])),
            })

        tmp = path + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(tmp, path)
        logger.info("CSV exported: %s", path)
        return True, f"Exported {len(rows)} records to:\n{path}"
    except PermissionError as exc:
        return False, f"Permission denied: {exc}"
    except OSError as exc:
        return False, f"File error: {exc}"
    except Exception as exc:
        logger.exception("Unexpected CSV export error")
        return False, f"Unexpected error: {exc}"


def export_html_report(project, run_record, plots_dir: str,
                       output_path: str) -> Tuple[bool, str]:
    """
    Generate a branded HTML report for one run.
    plot images are embedded as <img src="..."> relative to output_path.
    """
    try:
        from common.project import RunRecord
        r: RunRecord = run_record
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        result = r.result if isinstance(r.result, dict) else {}
        ki_mm = result.get("KI_mpa_sqrt_mm")
        ki_m  = result.get("KI_mpa_sqrt_m")
        ki_mm_str = f"{ki_mm:.4g} MPa√mm" if ki_mm is not None else "—"
        ki_m_str  = f"{ki_m:.4g} MPa√m"   if ki_m  is not None else "—"

        # Inputs table rows
        input_rows = ""
        for k, v in r.inputs.items():
            if v not in (None, "", []):
                input_rows += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

        # Warnings
        warn_html = ""
        if r.warnings:
            warn_html = (
                "<div class='warn'><b>⚠ Warnings</b><ul>"
                + "".join(f"<li>{w}</li>" for w in r.warnings)
                + "</ul></div>"
            )

        # Plot images
        plot_html = ""
        if os.path.isdir(plots_dir):
            for fname in sorted(os.listdir(plots_dir)):
                if fname.lower().endswith((".png", ".svg", ".jpg")):
                    rel = os.path.relpath(
                        os.path.join(plots_dir, fname),
                        os.path.dirname(output_path)
                    ).replace("\\", "/")
                    plot_html += (
                        f"<div class='plot-card'>"
                        f"<img src='{rel}' alt='{fname}'/>"
                        f"<p class='plot-caption'>{fname.replace('_', ' ').replace('.png','')}</p>"
                        f"</div>\n"
                    )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>Pythagoras Professional – Calculation Report</title>
  <style>
    *{{box-sizing:border-box; margin:0; padding:0;}}
    body{{font-family:"Segoe UI",Arial,sans-serif;background:#F0F2F5;color:#1A202C;padding:32px;}}
    .header{{background:#0A2463;color:white;padding:24px 32px;border-radius:10px;margin-bottom:24px;}}
    .header h1{{font-size:24px;margin-bottom:4px;}}
    .header p{{opacity:0.8;font-size:13px;}}
    .warn{{background:#FFF3CD;color:#856404;border:1px solid #FFEAA7;
           border-radius:6px;padding:12px 16px;margin:16px 0;}}
    .section{{background:white;border:1px solid #CDD1D9;border-radius:10px;
              padding:20px 24px;margin-bottom:20px;}}
    h2{{color:#0A2463;font-size:16px;margin-bottom:12px;border-bottom:2px solid #00A8A8;
        padding-bottom:6px;}}
    table{{width:100%;border-collapse:collapse;}}
    th{{background:#0A2463;color:white;padding:8px 12px;text-align:left;font-size:13px;}}
    td{{border:1px solid #CDD1D9;padding:7px 12px;font-size:13px;}}
    tr:nth-child(even){{background:#F0F2F5;}}
    .ki-value{{font-size:22px;font-weight:bold;color:#0A2463;}}
    .ki-unit{{font-size:14px;color:#00A8A8;margin-left:6px;}}
    .plot-grid{{display:flex;flex-wrap:wrap;gap:16px;margin-top:12px;}}
    .plot-card{{background:#FAFAFA;border:1px solid #CDD1D9;border-radius:8px;
                padding:10px;flex:1 1 280px;max-width:420px;}}
    .plot-card img{{width:100%;height:auto;border-radius:4px;}}
    .plot-caption{{text-align:center;font-size:11px;color:#4A5568;margin-top:6px;}}
    .edu-notice{{background:#F8D7DA;color:#721C24;border:1px solid #F5C6CB;
                 border-radius:6px;padding:10px 16px;margin-bottom:20px;
                 font-weight:600;}}
    .meta td:first-child{{font-weight:600;color:#0A2463;width:200px;}}
  </style>
</head>
<body>

<div class="header">
  <h1>Pythagoras Professional</h1>
  <p>Engineering Consultant Services  |  Plate Crack SIF Calculator  |  v{APP_VERSION}</p>
  <p>Report generated: {now}</p>
</div>

<div class="edu-notice">
  ⚠ ENGINEERING RESPONSIBILITY — All calculation results must be independently reviewed and verified by a qualified, responsible engineer before use in any design, assessment, or decision-making process. The user is responsible for confirming that the selected solution applies to their specific geometry, loading, and applicable codes.
</div>

<div class="section">
  <h2>Run Metadata</h2>
  <table class="meta">
    <tr><td>Project</td><td>{getattr(project, 'name', '—')}</td></tr>
    <tr><td>Run ID</td><td>{r.run_id}</td></tr>
    <tr><td>Timestamp</td><td>{r.timestamp}</td></tr>
    <tr><td>Solution</td><td>{r.solution_name}</td></tr>
    <tr><td>Unit System</td><td>{r.unit_system}</td></tr>
    <tr><td>Validation State</td><td>{r.validation_state}</td></tr>
    <tr><td>Calculation Data</td><td>{r.data_version}</td></tr>
    <tr><td>App Version</td><td>{r.app_version}</td></tr>
  </table>
</div>

<div class="section">
  <h2>Results</h2>
  <p><span class="ki-value">{ki_mm_str}</span></p>
  <p style="margin-top:8px"><span class="ki-value" style="font-size:18px">{ki_m_str}</span></p>
  <p style="margin-top:8px;color:#4A5568;font-size:12px">{result.get('status_message','')}</p>
</div>

{warn_html}

<div class="section">
  <h2>Input Parameters</h2>
  <table>
    <thead><tr><th>Parameter</th><th>Value</th></tr></thead>
    <tbody>
{input_rows}
    </tbody>
  </table>
</div>

{"<div class='section'><h2>Plots</h2><div class='plot-grid'>" + plot_html + "</div></div>" if plot_html else ""}

</body>
</html>"""

        tmp = output_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(html)
        os.replace(tmp, output_path)
        logger.info("HTML report exported: %s", output_path)
        return True, f"Report saved to:\n{output_path}"

    except PermissionError as exc:
        return False, f"Permission denied: {exc}"
    except OSError as exc:
        return False, f"File error: {exc}"
    except Exception as exc:
        logger.exception("Unexpected HTML export error")
        return False, f"Unexpected error: {exc}"
