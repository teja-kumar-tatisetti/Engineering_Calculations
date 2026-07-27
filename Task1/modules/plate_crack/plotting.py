"""
Plotting functions for the Plate Crack SIF module.
All functions return a matplotlib Figure. They never raise unhandled exceptions.
"""
from __future__ import annotations
import logging
import math
from typing import Optional, List

import matplotlib
# Only set backend if none has been set yet (avoids crashing headless/test contexts).
# The Qt backend is set by the application entry point (app.py) before importing this module.
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from calculations.models import CrackInputs, SIFResult, SolutionID

logger = logging.getLogger(__name__)

# ── Professional style constants ─────────────────────────────────────────────
# Colors matching core/theme.py design system
NAVY      = "#0A2463"  # Primary brand color
TEAL      = "#00A8A8"  # Accent/data color
RED       = "#C0392B"  # Error/crack color
DIM       = "#475569"  # Secondary text
GREEN     = "#2D6A4F"  # Success/loading
PURPLE    = "#8E44AD"  # Parametric angle
BGFIG     = "#F8FAFC"  # Light grey background
BGAX      = "#FFFFFF"  # White plot area
GRID      = "#E2E8F0"  # Subtle grid lines

# Typography
FONT_TITLE    = 11
FONT_AXIS     = 10
FONT_TICK     = 9
FONT_LEGEND   = 9
FONT_ANNOT    = 8

def _base_fig(figsize=(6, 4)) -> tuple:
    """Create professional figure with consistent styling."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(BGFIG)
    ax.set_facecolor(BGAX)
    
    # Professional grid - subtle, behind data
    ax.grid(True, color=GRID, linewidth=0.5, linestyle="-", alpha=0.7, zorder=0)
    ax.set_axisbelow(True)
    
    # Clean tick styling
    ax.tick_params(
        axis='both',
        which='major',
        labelsize=FONT_TICK,
        color=DIM,
        labelcolor=DIM,
        width=0.8,
        length=4
    )
    
    # Spine styling - subtle borders
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
        spine.set_linewidth(1)
    
    return fig, ax

def _safe(fn, *args, label="Plot", **kwargs):
    """Wrap a plot function; return an error-figure on failure."""
    try:
        return fn(*args, **kwargs)
    except Exception as exc:
        logger.exception("Plotting error in %s: %s", label, exc)
        return _error_figure(str(exc), label)

def _error_figure(msg: str, label: str = "") -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5, 3))
    fig.patch.set_facecolor("#FFF5F5")
    ax.text(0.5, 0.5, f"{label}\n\nPlot unavailable:\n{msg[:200]}",
            ha="center", va="center", transform=ax.transAxes,
            fontsize=9, color=RED,
            bbox=dict(boxstyle="round", fc="#FFF0F0", ec=RED, alpha=0.8))
    ax.axis("off")
    return fig

# ── 1. Geometry schematic ────────────────────────────────────────────────────

def _draw_geometry(inputs: CrackInputs) -> plt.Figure:
    sid = inputs.solution_id
    if sid == SolutionID.THROUGH_WALL_MEMBRANE_BENDING:
        return _geom_through_wall(inputs)
    elif sid in (SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
                 SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY):
        return _geom_surface_infinite(inputs)
    elif sid in (SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
                 SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL,
                 SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY):
        return _geom_semi_elliptical(inputs)
    elif sid == SolutionID.EMBEDDED_INFINITE_POLYNOMIAL:
        return _geom_embedded_infinite(inputs)
    else:
        return _geom_elliptical_embedded(inputs)

def geometry_figure(inputs: CrackInputs) -> plt.Figure:
    return _safe(_draw_geometry, inputs, label="Geometry Schematic")

def _gv(inputs, *keys):
    """Get geometry values safely."""
    return [getattr(inputs, k, None) for k in keys]

def _geom_through_wall(inp: CrackInputs) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.5, 4))
    fig.patch.set_facecolor(BGFIG)
    ax.set_facecolor(BGAX)
    t = inp.t or 50.0; a = min(inp.a or 20.0, t*0.9); W = inp.W or 100.0
    ax.add_patch(mpatches.FancyBboxPatch((0,0),W,t,boxstyle="round,pad=0",
        lw=1.5,ec=NAVY,fc="#D6EAF8"))
    cx = W/2
    ax.plot([cx,cx],[0,t],color=RED,lw=3,zorder=5)
    ax.scatter([cx],[0],marker="v",s=80,color=RED,zorder=6)
    ax.scatter([cx],[t],marker="^",s=80,color=RED,zorder=6)
    ax.annotate("",xy=(-W*.07,t),xytext=(-W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.3))
    ax.text(-W*.13,t/2,"t",ha="center",va="center",fontsize=12,color=DIM,fontweight="bold")
    ax.annotate("",xy=(W*1.04,-t*.12),xytext=(0,-t*.12),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(W/2,-t*.2,"W",ha="center",fontsize=12,color=DIM,fontweight="bold")
    for xx in [W*.15,W*.35,W*.65,W*.85]:
        ax.annotate("",xy=(xx,t*1.12),xytext=(xx,t*1.26),
            arrowprops=dict(arrowstyle="->",color=GREEN,lw=1.3))
    ax.text(W*1.1,t*0.5,"σ",fontsize=11,color=GREEN)
    ax.set_xlim(-W*.22,W*1.18); ax.set_ylim(-t*.35,t*1.42)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Through-Wall Crack — Plate Cross-Section View",
                 fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    fig.tight_layout(pad=1.0)
    return fig

def _geom_surface_infinite(inp: CrackInputs) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.5, 4))
    fig.patch.set_facecolor(BGFIG); ax.set_facecolor(BGAX)
    t = inp.t or 50.0; a = min(inp.a or 18.0, t*0.9); W = t*2.5
    ax.add_patch(mpatches.FancyBboxPatch((0,0),W,t,boxstyle="round,pad=0",
        lw=1.5,ec=NAVY,fc="#D6EAF8"))
    cx=W/2
    ax.plot([cx,cx],[0,a],color=RED,lw=3,zorder=5)
    ax.scatter([cx],[a],marker="^",s=80,color=RED,zorder=6)
    ax.annotate("",xy=(cx+W*.07,a),xytext=(cx+W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=RED,lw=1.3))
    ax.text(cx+W*.14,a/2,"a",ha="center",fontsize=12,color=RED,fontweight="bold")
    ax.annotate("",xy=(-W*.07,t),xytext=(-W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.3))
    ax.text(-W*.13,t/2,"t",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.set_xlim(-W*.22,W*1.22); ax.set_ylim(-t*.22,t*1.18)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Infinite-Length Surface Crack — Front View",
                 fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    fig.tight_layout(pad=1.0)
    return fig

def _geom_semi_elliptical(inp: CrackInputs) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.5, 4))
    fig.patch.set_facecolor(BGFIG); ax.set_facecolor(BGAX)
    t = inp.t or 50.0; a = min(inp.a or 15.0,t*.9)
    c = inp.c or t*.6; phi = inp.phi or 0.0; W = max(c*4, t*3)
    ax.add_patch(mpatches.FancyBboxPatch((0,0),W,t,boxstyle="round,pad=0",
        lw=1.5,ec=NAVY,fc="#D6EAF8"))
    cx=W/2
    theta=np.linspace(0,np.pi,200)
    ax.plot(cx+c*np.cos(theta),a*np.sin(theta),color=RED,lw=2.5,zorder=5)
    ax.fill_between(cx+c*np.cos(theta),0,a*np.sin(theta),alpha=.18,color=RED)
    phi_r=math.radians(phi)
    px=cx+c*math.cos(math.pi-phi_r); py=a*math.sin(math.pi-phi_r)
    ax.plot([cx,px],[0,py],color="#8E44AD",lw=1.3,ls="--")
    ax.scatter([px],[py],s=50,color="#8E44AD",zorder=7)
    ax.text(cx,a*1.18,"φ",fontsize=11,color="#8E44AD",fontweight="bold",ha="center")
    ax.annotate("",xy=(cx+c,-t*.09),xytext=(cx,-t*.09),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(cx+c/2,-t*.17,"c",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.annotate("",xy=(cx+c+W*.07,a),xytext=(cx+c+W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=RED,lw=1.2))
    ax.text(cx+c+W*.14,a/2,"a",ha="center",fontsize=12,color=RED,fontweight="bold")
    ax.annotate("",xy=(-W*.06,t),xytext=(-W*.06,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(-W*.12,t/2,"t",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.set_xlim(-W*.22,W*1.22); ax.set_ylim(-t*.3,t*1.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Semi-Elliptical Surface Crack — 3D Geometry",
                 fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    fig.tight_layout(pad=1.0)
    return fig

def _geom_embedded_infinite(inp: CrackInputs) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.5, 4))
    fig.patch.set_facecolor(BGFIG); ax.set_facecolor(BGAX)
    t = inp.t or 60.0; a = inp.a or t*.12; z = inp.z or t*.4; W = t*2.5
    ax.add_patch(mpatches.FancyBboxPatch((0,0),W,t,boxstyle="round,pad=0",
        lw=1.5,ec=NAVY,fc="#D6EAF8"))
    cx=W/2; hl=W*.4
    ax.plot([cx-hl,cx+hl],[z,z],color=RED,lw=3,zorder=5)
    ax.scatter([cx-hl,cx+hl],[z,z],marker="|",s=150,color=RED,zorder=6)
    ax.scatter([cx-hl],[z],marker="<",s=70,color=RED,zorder=7)
    ax.scatter([cx+hl],[z],marker=">",s=70,color=RED,zorder=7)
    ax.annotate("",xy=(-W*.07,z),xytext=(-W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(-W*.14,z/2,"z",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.annotate("",xy=(-W*.07,t),xytext=(-W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(-W*.14,t/2,"t",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.set_xlim(-W*.25,W*1.12); ax.set_ylim(-t*.2,t*1.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Infinite-Length Embedded Crack — Cross-Section",
                 fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    fig.tight_layout(pad=1.0)
    return fig

def _geom_elliptical_embedded(inp: CrackInputs) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.5, 4))
    fig.patch.set_facecolor(BGFIG); ax.set_facecolor(BGAX)
    t = inp.t or 60.0; a = inp.a or t*.1; c = inp.c or t*.4
    z = inp.z or t*.4; phi = inp.phi or 0.0; W = max(c*4, t*3)
    ax.add_patch(mpatches.FancyBboxPatch((0,0),W,t,boxstyle="round,pad=0",
        lw=1.5,ec=NAVY,fc="#D6EAF8"))
    cx=W/2
    theta=np.linspace(0,2*np.pi,300)
    ax.fill(cx+c*np.cos(theta),z+a*np.sin(theta),alpha=.22,color=RED)
    ax.plot(cx+c*np.cos(theta),z+a*np.sin(theta),color=RED,lw=2,zorder=5)
    phi_r=math.radians(phi)
    px=cx+c*math.cos(phi_r); py=z+a*math.sin(phi_r)
    ax.scatter([px],[py],s=50,color="#8E44AD",zorder=7)
    ax.plot([cx,px],[z,py],ls="--",color="#8E44AD",lw=1.2)
    ax.text(cx+c*.1,z+a*1.25,"φ",fontsize=11,color="#8E44AD",fontweight="bold")
    ax.annotate("",xy=(-W*.07,z),xytext=(-W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(-W*.14,z/2,"z",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.annotate("",xy=(-W*.07,t),xytext=(-W*.07,0),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(-W*.14,t/2,"t",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.annotate("",xy=(cx+c,-t*.09),xytext=(cx,-t*.09),
        arrowprops=dict(arrowstyle="<->",color=DIM,lw=1.2))
    ax.text(cx+c/2,-t*.16,"c",ha="center",fontsize=12,color=DIM,fontweight="bold")
    ax.set_xlim(-W*.25,W*1.1); ax.set_ylim(-t*.25,t*1.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Elliptical Embedded Crack — 3D Geometry",
                 fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    fig.tight_layout(pad=1.0)
    return fig

# ── 2. Stress distribution ───────────────────────────────────────────────────

def _draw_stress(inputs: CrackInputs) -> plt.Figure:
    fig, ax = _base_fig((6, 4))
    sid = inputs.solution_id
    plotted = False

    if sid in (SolutionID.SURFACE_CRACK_INFINITE_POLYNOMIAL,
               SolutionID.SEMI_ELLIPTICAL_SURFACE_POLYNOMIAL,
               SolutionID.EMBEDDED_INFINITE_POLYNOMIAL,
               SolutionID.ELLIPTICAL_EMBEDDED_POLYNOMIAL):
        coeffs = [getattr(inputs, f"sigma_{i}", None) or 0.0 for i in range(5)]
        if any(c != 0 for c in coeffs):
            xs = np.linspace(0, 1, 300)
            ys = sum(c * xs**i for i, c in enumerate(coeffs))
            ax.plot(xs, ys, color=TEAL, lw=2.5, label="σ(x/t)", zorder=3)
            ax.fill_between(xs, ys, 0, alpha=0.12, color=TEAL, zorder=2)
            ax.axhline(0, color=DIM, lw=0.8, ls="--", alpha=0.6, zorder=1)
            plotted = True
            
            # Build coefficient display (max 3 terms shown)
            terms = [(i, c) for i, c in enumerate(coeffs) if abs(c) > 1e-10][:3]
            coeff_str = " + ".join(
                f"{c:.2g}·(x/t)^{i}" if i > 0 else f"{c:.2g}"
                for i, c in terms)
            if len([c for c in coeffs if abs(c) > 1e-10]) > 3:
                coeff_str += " + ..."
            
            ax.set_title(f"Polynomial Stress Distribution\nσ(x/t) = {coeff_str}",
                         fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)

    elif sid in (SolutionID.THROUGH_WALL_MEMBRANE_BENDING,
                 SolutionID.SEMI_ELLIPTICAL_SURFACE_MEMBRANE_BENDING,
                 SolutionID.ELLIPTICAL_EMBEDDED_MEMBRANE_BENDING):
        sm = inputs.sigma_m or 0.0; sb = inputs.sigma_b or 0.0
        if sm != 0 or sb != 0:
            xs = np.linspace(0, 1, 200)
            ys = sm + sb * (1 - 2*xs)
            ax.plot(xs, ys, color=TEAL, lw=2.5, 
                   label=f"σₘ = {sm:.2g} MPa, σᵦ = {sb:.2g} MPa", zorder=3)
            ax.fill_between(xs, ys, 0, alpha=0.12, color=TEAL, zorder=2)
            ax.axhline(0, color=DIM, lw=0.8, ls="--", alpha=0.6, zorder=1)
            plotted = True
            ax.set_title("Membrane + Bending Stress Distribution", 
                        fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)

    elif sid in (SolutionID.SURFACE_CRACK_INFINITE_ARBITRARY,
                 SolutionID.SEMI_ELLIPTICAL_SURFACE_ARBITRARY):
        pts = sorted(
            [(p.x_over_t, p.stress_mpa) for p in inputs.stress_table
             if math.isfinite(p.x_over_t) and math.isfinite(p.stress_mpa)],
            key=lambda p: p[0])
        if len(pts) >= 2:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            ax.plot(xs, ys, color=TEAL, lw=2.5, marker="o", ms=6, mec="white", 
                   mew=1.5, label=f"Tabulated ({len(pts)} points)", zorder=3)
            ax.fill_between(xs, ys, 0, alpha=0.12, color=TEAL, zorder=2)
            ax.axhline(0, color=DIM, lw=0.8, ls="--", alpha=0.6, zorder=1)
            plotted = True
            ax.set_title("Arbitrary Stress Distribution (User-Defined)", 
                        fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)

    if not plotted:
        ax.text(0.5, 0.5, "Enter stress parameters to visualize distribution",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=FONT_AXIS, color=DIM, style="italic",
                bbox=dict(boxstyle="round,pad=0.8", fc="#FFFDE7", ec="#FDB813", lw=1.5))
        ax.set_title("Stress Distribution Through Thickness", 
                    fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
        ax.set_xlim(0, 1)
        ax.set_ylim(-10, 110)

    ax.set_xlabel("Normalized depth through thickness  x/t", fontsize=FONT_AXIS, 
                 color=DIM, fontweight=500)
    ax.set_ylabel("Stress  σ(x/t)  (MPa)", fontsize=FONT_AXIS, color=DIM, fontweight=500)
    
    if plotted:
        ax.legend(fontsize=FONT_LEGEND, loc="best", framealpha=0.95, 
                 edgecolor=GRID, fancybox=True)
    
    fig.tight_layout(pad=1.0)
    return fig

def stress_figure(inputs: CrackInputs) -> plt.Figure:
    return _safe(_draw_stress, inputs, label="Stress Distribution")

# ── 3. KI along crack front (placeholder — shown as "unavailable" when no data) ──

def ki_front_figure(inputs: CrackInputs, result: SIFResult) -> plt.Figure:
    return _safe(_draw_ki_front, inputs, result, label="KI Front")

def _draw_ki_front(inputs: CrackInputs, result: SIFResult) -> plt.Figure:
    fig, ax = _base_fig((6, 4))
    if not result.calculated or result.KI_mpa_sqrt_mm is None:
        ax.text(0.5, 0.5,
                "KI distribution along crack front unavailable\n\n"
                + (result.status_message or "Verified equation data not configured."),
                ha="center", va="center", transform=ax.transAxes,
                fontsize=FONT_AXIS, color=DIM, style="italic",
                bbox=dict(boxstyle="round,pad=0.8", fc="#FFFDE7", ec="#FDB813", lw=1.5))
        ax.set_title("KI Distribution Along Crack Front  (Data Not Available)", 
                    fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
        ax.axis("off")
        fig.tight_layout(pad=1.0)
        return fig

    # When verified data is available, phi sweep would be plotted here.
    # For now display a single-point result clearly.
    phi = inputs.phi or 0.0
    ki  = result.KI_mpa_sqrt_mm
    
    bar = ax.bar([phi], [ki], width=8, color=TEAL, alpha=0.85, 
                 edgecolor=NAVY, linewidth=1.5, label=f"KI at φ = {phi}°", zorder=3)
    
    # Add value label on bar
    ax.text(phi, ki * 1.05, f"{ki:.2f}", ha="center", va="bottom", 
           fontsize=FONT_ANNOT, color=NAVY, fontweight="bold")
    
    ax.set_xlabel("Parametric angle  φ  (degrees)", fontsize=FONT_AXIS, 
                 color=DIM, fontweight=500)
    ax.set_ylabel("Stress Intensity Factor  KI  (MPa√mm)", fontsize=FONT_AXIS, 
                 color=DIM, fontweight=500)
    ax.set_title("KI Distribution Along Crack Front", 
                fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    ax.legend(fontsize=FONT_LEGEND, loc="best", framealpha=0.95, 
             edgecolor=GRID, fancybox=True)
    ax.set_ylim(0, ki * 1.15)
    fig.tight_layout(pad=1.0)
    return fig


# ── 4. KI sensitivity plot ───────────────────────────────────────────────────

def sensitivity_figure(inputs: CrackInputs, result: SIFResult,
                       vary_param: str = "a") -> plt.Figure:
    return _safe(_draw_sensitivity, inputs, result, vary_param, label="Sensitivity")

def _draw_sensitivity(inputs: CrackInputs, result: SIFResult,
                      vary_param: str) -> plt.Figure:
    fig, ax = _base_fig((6, 4))
    if not result.calculated or result.KI_mpa_sqrt_mm is None:
        ax.text(0.5, 0.5,
                f"KI sensitivity analysis for parameter '{vary_param}'\n"
                "is unavailable\n\n"
                "Verified equation data must be configured\n"
                "before sensitivity plots can be generated.",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=FONT_AXIS, color=DIM, style="italic",
                bbox=dict(boxstyle="round,pad=0.8", fc="#FFFDE7", ec="#FDB813", lw=1.5))
        ax.set_title(f"KI Sensitivity Analysis — varying {vary_param}  (Data Not Available)",
                     fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
        ax.axis("off")
        fig.tight_layout(pad=1.0)
        return fig

    # Placeholder swept curve when engine has a verified result
    base_val = getattr(inputs, vary_param, None) or 1.0
    fracs = np.linspace(0.5, 1.5, 80)
    ki_base = result.KI_mpa_sqrt_mm
    ki_vals  = ki_base * np.sqrt(fracs)   # schematic sqrt scaling; real engine will replace this
    
    # Main curve
    ax.plot(fracs * base_val, ki_vals, color=TEAL, lw=2.8, zorder=3,
           label="KI sensitivity")
    ax.fill_between(fracs * base_val, ki_vals, alpha=0.12, color=TEAL, zorder=2)
    
    # Current value markers
    ax.axvline(base_val, color=RED, lw=2, ls="--", alpha=0.8, zorder=4,
              label=f"Current {vary_param} = {base_val:.2f} mm")
    ax.axhline(ki_base,  color=DIM, lw=1.2, ls=":", alpha=0.7, zorder=1,
              label=f"Current KI = {ki_base:.2f}")
    ax.scatter([base_val], [ki_base], s=120, color=RED, marker="o", 
              edgecolor="white", linewidths=2, zorder=5)
    
    ax.set_xlabel(f"Crack parameter  {vary_param}  (mm)", fontsize=FONT_AXIS, 
                 color=DIM, fontweight=500)
    ax.set_ylabel("Stress Intensity Factor  KI  (MPa√mm)", fontsize=FONT_AXIS, 
                 color=DIM, fontweight=500)
    ax.set_title(f"KI Sensitivity Analysis — varying {vary_param}", 
                fontsize=FONT_TITLE, color=NAVY, fontweight="bold", pad=10)
    ax.legend(fontsize=FONT_LEGEND, loc="best", framealpha=0.95, 
             edgecolor=GRID, fancybox=True)
    
    # Note about schematic data
    ax.text(0.98, 0.02, "Note: Schematic √scaling shown; actual engine sweep when data installed",
            transform=ax.transAxes, fontsize=7, color=DIM, style="italic",
            ha="right", va="bottom",
            bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=GRID, alpha=0.9))
    
    fig.tight_layout(pad=1.0)
    return fig


# ── 5. Results summary table figure ─────────────────────────────────────────

def summary_table_figure(result: SIFResult) -> plt.Figure:
    return _safe(_draw_summary_table, result, label="Summary Table")

def _draw_summary_table(result: SIFResult) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6, 4.5))
    fig.patch.set_facecolor(BGFIG)
    ax.axis("off")

    rows = [
        ["Solution Family",  result.solution_name or "—"],
        ["KI (MPa√mm)",     result.ki_display_mpa_sqrt_mm()],
        ["KI (MPa√m)",      result.ki_display_mpa_sqrt_m()],
        ["Status",          (result.status_message or "—")[:65]],
        ["Reference",       (result.reference or "—")[:65]],
    ]
    if result.geometry_ratios:
        for k, v in result.geometry_ratios.as_display_dict().items():
            rows.append([k, v])

    col_labels = ["Parameter", "Value"]
    tbl = ax.table(
        cellText=rows,
        colLabels=col_labels,
        cellLoc="left", loc="center",
        colWidths=[0.40, 0.60],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(FONT_AXIS)
    tbl.scale(1, 1.8)

    # Professional table styling
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(GRID)
        cell.set_linewidth(1)
        
        if r == 0:  # Header row
            cell.set_facecolor(NAVY)
            cell.get_text().set_color("white")
            cell.get_text().set_fontweight("bold")
            cell.get_text().set_fontsize(FONT_AXIS)
        elif r % 2 == 0:  # Even rows
            cell.set_facecolor("#F8FAFC")
        else:  # Odd rows
            cell.set_facecolor(BGAX)
        
        # Make first column (parameter names) bold
        if c == 0 and r > 0:
            cell.get_text().set_color(DIM)
            cell.get_text().set_fontweight("600")
        else:
            cell.get_text().set_color(NAVY if r > 0 else "white")

    ax.set_title("Analysis Results Summary", fontsize=FONT_TITLE + 1, 
                color=NAVY, fontweight="bold", pad=12)
    fig.tight_layout(pad=0.8)
    return fig


# ── Save helper ──────────────────────────────────────────────────────────────

def save_figure(fig: plt.Figure, path: str, dpi: int = 150) -> bool:
    """Save figure to path. Returns True on success."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        fig.savefig(path, dpi=dpi, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        return True
    except Exception as exc:
        logger.error("Failed to save figure %s: %s", path, exc)
        return False

import os  # ensure os is available (appended section)
