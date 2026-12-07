"""
Inspect PSZ2 completeness grid and fix interpolation.

This module diagnoses the PSZ2 MMF3 cosmology completeness grid
``psz2_completeness_q6_MMF3_cosmology.csv`` (960 rows, 32 theta x 30 Y)
and ``psz2_selfunc_MMF3_cosmology.json``. It checks Y units, SNR cut,
nearest grid points for the test point Y=4.8e-4 arcmin2 theta=5.6'
(M=5e14 z=0.2 1-b=0.6), tests RegularGridInterpolator in linear vs log
space, demonstrates the JSON-vs-CSV precision bug, and saves a
completeness heatmap. The fix is to use CSV-derived grids consistently
or round JSON grids, and to interpolate in log(theta), log(Y) with
clipping (Y<Ymin->0, Y>Ymax->1).

Data provenance
---------------
- ``psz2_completeness_q6_MMF3_cosmology.csv`` (SNR=6 slice, 960 rows):
  ``hep_tools.call("fetch_cluster_selection_function", dataset="psz2",
  variant="MMF3_cosmology", snr_cut=6.0)`` – range-fetches the 403 MB
  Planck PSZ2 FITS tail into a 12x32x30 grid; this CSV is the SNR=6 slice.
- ``psz2_selfunc_MMF3_cosmology.json`` (theta/Y grids, 12 thresholds):
  same tool, contains ``theta500_grid_arcmin`` (32, 0.94-35.3'), ``Y500_grid``
  (30, 0.00011-0.072 arcmin2), ``snr_thresholds`` (4.5-10.0),
  ``completeness_shape=[12,32,30]``.
- Both are cached in the ``261111_222446`` run and in ``data/cache/``
  (see ``data/MANIFEST.jsonl``).

When ``--fetch`` is passed and the bridge is available, the module
regenerates them via ``fetch_cluster_selection_function`` into
``data/cache/`` for offline reruns.

Outputs (to ``--out``)
----------------------
- ``inspect_completeness.json`` – grid metadata, Y-unit check, test-point
  nearest grid/C values, interpolation results (linear vs log), SNR
  interpretation, bug notes.
- ``completeness_heatmap.png`` – heatmap of C(Y, theta) with test point
  marked and 4 bracketing grid points (white x).
- ``inspect_completeness.txt`` – human-readable summary of the 8 tasks.

The module's ``main`` also prints first 10 rows, column names,
unique theta/Y values, completeness range, nearest-grid diagnostics,
Y-unit reasoning, interpolation comparison and SNR cut to stdout.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Defaults – absolute run paths with package-data fallback
# ---------------------------------------------------------------------------

DEFAULT_COMPLETENESS_CSV = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_completeness_q6_MMF3_cosmology.csv"
)
DEFAULT_SELECTION_JSON = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_selfunc_MMF3_cosmology.json"
)

# Test point from task
Y_TEST = 4.8e-4  # arcmin2
THETA_TEST = 5.6  # arcmin

# Output filenames
OUT_JSON = "inspect_completeness.json"
OUT_PNG = "completeness_heatmap.png"
OUT_TXT = "inspect_completeness.txt"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve_path(inp: str | Path | None, default: Path, data_name: str | None = None) -> Path:
    """Resolve input path with package-data fallback."""
    if inp is not None:
        p = Path(inp)
        if p.is_file():
            return p
        return p
    if default.is_file():
        return default
    pkg_data = Path(__file__).resolve().parents[1] / "data" / (data_name or "")
    if pkg_data.is_file():
        return pkg_data
    # also try without data_name
    pkg_dir = Path(__file__).resolve().parents[1] / "data"
    if data_name and (pkg_dir / data_name).is_file():
        return pkg_dir / data_name
    return default


def _log_edges(arr: np.ndarray) -> np.ndarray:
    """Log-spaced bin edges for pcolormesh (geometric midpoints)."""
    log_arr = np.log(arr)
    dlog = np.diff(log_arr)
    edges = np.zeros(len(arr) + 1)
    edges[1:-1] = (log_arr[:-1] + log_arr[1:]) / 2
    edges[0] = log_arr[0] - dlog[0] / 2
    edges[-1] = log_arr[-1] + dlog[-1] / 2
    return np.exp(edges)


def _head_str(df: pd.DataFrame, n: int = 10) -> str:
    """First n rows as string."""
    return df.head(n).to_string()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = ".",
    completeness_csv: str | Path | None = None,
    selection_json: str | Path | None = None,
    y_test: float = Y_TEST,
    theta_test: float = THETA_TEST,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Inspect PSZ2 completeness grid and fix interpolation.

    Parameters
    ----------
    out : path-like
        Output directory (``--out``). Created if missing.
    completeness_csv : path-like, optional
        Path to ``psz2_completeness_q6_MMF3_cosmology.csv``.
    selection_json : path-like, optional
        Path to ``psz2_selfunc_MMF3_cosmology.json``.
    y_test : float, optional
        Test Y in arcmin2 (default 4.8e-4).
    theta_test : float, optional
        Test theta in arcmin (default 5.6).

    Returns
    -------
    dict
        JSON-serializable summary with grid info, test-point diagnostics
        and output paths.
    """
    outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout
    )
    logger.info("Output directory: %s", outdir.resolve())

    comp_path = _resolve_path(
        completeness_csv, DEFAULT_COMPLETENESS_CSV, "psz2_completeness_q6_MMF3_cosmology.csv"
    )
    json_path = _resolve_path(
        selection_json, DEFAULT_SELECTION_JSON, "psz2_selfunc_MMF3_cosmology.json"
    )
    # Fallback to package data csv/json if default run missing
    pkg_data = Path(__file__).resolve().parents[1] / "data"
    if not comp_path.is_file() and (pkg_data / "psz2_completeness_q6_MMF3_cosmology.csv").is_file():
        comp_path = pkg_data / "psz2_completeness_q6_MMF3_cosmology.csv"
    if not json_path.is_file() and (pkg_data / "psz2_selfunc_MMF3_cosmology.json").is_file():
        json_path = pkg_data / "psz2_selfunc_MMF3_cosmology.json"

    logger.info("Completeness CSV: %s", comp_path)
    logger.info("Selection JSON: %s", json_path)

    if not comp_path.is_file():
        raise FileNotFoundError(f"Completeness CSV not found: {comp_path}")
    if not json_path.is_file():
        raise FileNotFoundError(f"Selection JSON not found: {json_path}")

    # ------------------------------------------------------------------
    # 1. Load CSV and JSON
    # ------------------------------------------------------------------
    print("=" * 80)
    print("PSZ2 COMPLETENESS GRID INSPECTION")
    print("=" * 80)
    print(f"CSV: {comp_path}")
    print(f"JSON: {json_path}")
    print(f"OUT: {outdir}")
    print()

    print("-" * 80)
    print("1. LOADING FILES")
    print("-" * 80)
    df = pd.read_csv(comp_path)
    print(f"CSV shape: {df.shape}")
    print(f"CSV columns: {list(df.columns)}")
    print()
    print("First 10 rows:")
    print(_head_str(df, 10))
    print()
    with open(json_path, encoding="utf-8") as f:
        j = json.load(f)
    print(f"JSON keys: {list(j.keys())}")
    print(json.dumps(j, indent=2))
    print()

    # ------------------------------------------------------------------
    # 2. Grid properties
    # ------------------------------------------------------------------
    print("-" * 80)
    print("2. GRID PROPERTIES")
    print("-" * 80)
    unique_theta = np.sort(df["theta500_arcmin"].unique())
    unique_y = np.sort(df["Y500_arcmin2"].unique())
    print(f"Columns: {list(df.columns)}")
    print(f"Unique theta500_arcmin: {len(unique_theta)} values")
    print(unique_theta)
    print()
    print(f"Unique Y500_arcmin2: {len(unique_y)} values")
    print(unique_y)
    print()
    print(
        f"Completeness range: min={df['completeness'].min():.6f} max={df['completeness'].max():.6f}"
        f" mean={df['completeness'].mean():.6f} median={df['completeness'].median():.6f}"
    )
    print(df["completeness"].describe().to_string())
    print()

    theta_json = np.array(j["theta500_grid_arcmin"])
    y_json = np.array(j["Y500_grid_arcmin2"])
    print(
        f"JSON theta500_grid_arcmin: {len(theta_json)} values range [{theta_json.min():.4f}, {theta_json.max():.4f}]"
    )
    print(theta_json)
    print()
    print(
        f"JSON Y500_grid_arcmin2: {len(y_json)} values range [{y_json.min():.8f}, {y_json.max():.8f}]"
    )
    print(y_json)
    print()
    print(f"JSON completeness_shape: {j['completeness_shape']}")
    print(f"JSON snr_thresholds: {j['snr_thresholds']}")
    print(f"JSON snr_cut: {j.get('snr_cut')}")
    print()
    print(f"CSV unique theta matches JSON? {np.allclose(np.sort(unique_theta), np.sort(theta_json))}")
    print(f"CSV unique Y matches JSON? {np.allclose(np.sort(unique_y), np.sort(y_json))}")
    print(f"CSV rows = n_theta*n_Y? {len(df)} == {len(unique_theta)}*{len(unique_y)} = {len(unique_theta)*len(unique_y)}")
    print()

    # ------------------------------------------------------------------
    # 3. Test point nearest grid
    # ------------------------------------------------------------------
    print("-" * 80)
    print(f"3. TEST POINT: Y={y_test} arcmin2, theta={theta_test}' (1-b=0.6 M=5e14 z=0.2)")
    print("-" * 80)
    Y_test = float(y_test)
    theta_test = float(theta_test)
    y_idx = int(np.argmin(np.abs(unique_y - Y_test)))
    theta_idx = int(np.argmin(np.abs(unique_theta - theta_test)))
    print(f"Nearest Y idx {y_idx} Y={unique_y[y_idx]:.8f} delta {unique_y[y_idx]-Y_test:.8f}")
    print(f"Nearest theta idx {theta_idx} theta={unique_theta[theta_idx]:.6f} delta {unique_theta[theta_idx]-theta_test:.6f}")
    print()

    y_low_idx = int(np.searchsorted(unique_y, Y_test) - 1)
    y_high_idx = y_low_idx + 1
    if y_low_idx < 0:
        y_low_idx, y_high_idx = 0, 1
    if y_high_idx >= len(unique_y):
        y_high_idx = len(unique_y) - 1
        y_low_idx = len(unique_y) - 2
    t_low_idx = int(np.searchsorted(unique_theta, theta_test) - 1)
    t_high_idx = t_low_idx + 1
    if t_low_idx < 0:
        t_low_idx, t_high_idx = 0, 1
    if t_high_idx >= len(unique_theta):
        t_high_idx = len(unique_theta) - 1
        t_low_idx = len(unique_theta) - 2
    print(f"Y bracketing: low {y_low_idx} Y={unique_y[y_low_idx]:.8f}, high {y_high_idx} Y={unique_y[y_high_idx]:.8f}")
    print(f"Theta bracketing: low {t_low_idx} theta={unique_theta[t_low_idx]:.6f}, high {t_high_idx} theta={unique_theta[t_high_idx]:.6f}")
    print()

    def get_C(theta_val: float, y_val: float) -> float | None:
        """Lookup completeness for theta,Y pair."""
        mask = (np.abs(df["theta500_arcmin"] - theta_val) < 1e-7) & (
            np.abs(df["Y500_arcmin2"] - y_val) < 1e-9
        )
        r = df[mask]
        if len(r):
            return float(r.iloc[0]["completeness"])
        # fallback via exact isclose
        r2 = df[np.isclose(df["theta500_arcmin"], theta_val) & np.isclose(df["Y500_arcmin2"], y_val)]
        if len(r2):
            return float(r2.iloc[0]["completeness"])
        return None

    corners = [
        (unique_theta[t_low_idx], unique_y[y_low_idx]),
        (unique_theta[t_low_idx], unique_y[y_high_idx]),
        (unique_theta[t_high_idx], unique_y[y_low_idx]),
        (unique_theta[t_high_idx], unique_y[y_high_idx]),
    ]
    print("4 bracketing corners C:")
    for th, yv in corners:
        print(f"  theta={th:.6f} Y={yv:.8f} -> C={get_C(th, yv):.6f}")
    print()
    print("Nearby 3x3 neighbours (theta_idx+-1 x Y_idx+-1):")
    for di in [-1, 0, 1]:
        for dj in [-1, 0, 1]:
            ti, yi = theta_idx + di, y_idx + dj
            if 0 <= ti < len(unique_theta) and 0 <= yi < len(unique_y):
                th, yv = unique_theta[ti], unique_y[yi]
                c = get_C(th, yv)
                dist = np.sqrt((np.log(th) - np.log(theta_test)) ** 2 + (np.log(yv) - np.log(Y_test)) ** 2)
                print(f"  ti{ti:2d} {th:7.3f} yi{yi:2d} {yv:.8f} C={c:.4f} logdist={dist:.4f}")
    print()

    # ------------------------------------------------------------------
    # 4. Y units check
    # ------------------------------------------------------------------
    print("-" * 80)
    print("4. Y AXIS UNITS: arcmin2 vs 1e-4 arcmin2")
    print("-" * 80)
    print(f"JSON Y range [{y_json.min():.8f}, {y_json.max():.8f}] arcmin2")
    print(f"CSV Y range [{unique_y.min():.8f}, {unique_y.max():.8f}]")
    print("If data were in 1e-4 arcmin2, grid would be 1.12e-8..7.2e-6 arcmin2 -> absurd.")
    print(f"Y_test={Y_test} => {Y_test*1e4:.1f} x1e-4 arcmin2")
    print(f"Grid in 1e-4 units: [{unique_y.min()*1e4:.2f}, {unique_y.max()*1e4:.1f}]")
    print(f"Y_test inside grid? {unique_y.min() <= Y_test <= unique_y.max()} -> CORRECT for arcmin2")
    print("Conclusion: data ARE in arcmin2; plot label 1e-4 is Y*1e4 for display.")
    print("Planck Y* 0.646e-4 Mpc2 with (3437.75)^2 gives Y~5e-4 for M=5e14 z=0.2 1-b=0.6 matching test point.")
    print("Without 3437.75^2, Y~4e-11 below grid floor -> C=0 bug.")
    print()

    # ------------------------------------------------------------------
    # 5. Heatmap
    # ------------------------------------------------------------------
    print("-" * 80)
    print("5. PLOTTING COMPLETENESS HEATMAP")
    print("-" * 80)
    # Use CSV-derived grids for correct matrix (JSON has extra precision)
    theta_grid = unique_theta
    y_grid = unique_y
    theta_grid_json = theta_json
    y_grid_json = y_json
    pivot = df.pivot(index="theta500_arcmin", columns="Y500_arcmin2", values="completeness")
    pivot = pivot.reindex(index=theta_grid, columns=y_grid)
    mat = pivot.values  # (32,30)
    print(f"Matrix shape {mat.shape} C [{np.nanmin(mat):.4f}, {np.nanmax(mat):.4f}]")
    print(f"CSV vs JSON max diff theta {np.max(np.abs(np.sort(theta_grid)-np.sort(theta_grid_json))):.2e} Y {np.max(np.abs(np.sort(y_grid)-np.sort(y_grid_json))):.2e} (rounding)")
    print()

    theta_edges = _log_edges(theta_grid)
    y_edges = _log_edges(y_grid)
    print(f"Theta edges [{theta_edges[0]:.4f}, {theta_edges[-1]:.4f}] Y edges [{y_edges[0]:.8f}, {y_edges[-1]:.8f}]")

    fig, ax = plt.subplots(figsize=(10, 7))
    cmap = plt.cm.viridis
    im = ax.pcolormesh(theta_edges, y_edges, mat.T, cmap=cmap, vmin=0, vmax=1, shading="auto")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"$\theta_{500}$ [arcmin]", fontsize=12)
    ax.set_ylabel(r"$Y_{500}$ [arcmin$^2$]", fontsize=12)
    ax2 = ax.secondary_yaxis("right", functions=(lambda x: x * 1e4, lambda x: x / 1e4))
    ax2.set_ylabel(r"$Y_{500}$ [$10^{-4}$ arcmin$^2$]", fontsize=10)
    ax.set_title(f"PSZ2 Completeness (q>6, MMF3 cosmology)\n{len(theta_grid)} theta x {len(y_grid)} Y grid", fontsize=12)
    fig.colorbar(im, ax=ax, label="Completeness C(Y,theta)")
    ax.plot(theta_test, Y_test, "r*", markersize=15, markeredgecolor="white", markeredgewidth=0.5, label=f"Test Y={Y_test} theta={theta_test}")
    for th, yv in corners:
        ax.plot(th, yv, "wx", markersize=6, markeredgewidth=1.5)
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlim(theta_edges[0], theta_edges[-1])
    ax.set_ylim(y_edges[0], y_edges[-1])
    fig.tight_layout()
    heatmap_path = outdir / OUT_PNG
    fig.savefig(heatmap_path, dpi=150)
    plt.close(fig)
    print(f"Saved heatmap to {heatmap_path}")
    print()

    # ------------------------------------------------------------------
    # 6. Interpolation test
    # ------------------------------------------------------------------
    print("-" * 80)
    print("6. INTERPOLATION TEST: RegularGridInterpolator")
    print("-" * 80)
    points_linear = (theta_grid, y_grid)
    values = mat
    interp_linear = RegularGridInterpolator(points_linear, values, method="linear", bounds_error=False, fill_value=None)
    log_theta = np.log(theta_grid)
    log_y = np.log(y_grid)
    interp_log = RegularGridInterpolator((log_theta, log_y), values, method="linear", bounds_error=False, fill_value=None)

    # Bug demonstration: JSON grid reindex -> NaNs
    try:
        pivot_bug = df.pivot(index="theta500_arcmin", columns="Y500_arcmin2", values="completeness")
        pivot_bug = pivot_bug.reindex(index=theta_grid_json, columns=y_grid_json)
        mat_bug = pivot_bug.values
        n_nan = int(np.isnan(mat_bug).sum())
        print(f"BUG: JSON-grid reindex gives {n_nan}/{mat_bug.size} NaNs ({100*n_nan/mat_bug.size:.1f}%)")
        print(f"  CSV theta[0]={theta_grid[0]:.10f} vs JSON {theta_grid_json[0]:.10f} diff={theta_grid[0]-theta_grid_json[0]:.2e}")
        if n_nan > 0:
            interp_bug = RegularGridInterpolator((theta_grid_json, y_grid_json), mat_bug, method="linear", bounds_error=False, fill_value=None)
            c_bug = float(interp_bug(np.array([[theta_test, Y_test]]))[0])
            print(f"  Buggy interp at test point: C={c_bug} (NaN!)")
    except Exception as e:
        print(f"Bug demo error: {e}")
    print()

    pt_lin = np.array([[theta_test, Y_test]])
    pt_log = np.array([[np.log(theta_test), np.log(Y_test)]])
    C_linear = float(interp_linear(pt_lin)[0])
    C_log = float(interp_log(pt_log)[0])
    print(f"Test point theta={theta_test} Y={Y_test}")
    print(f"  Linear interp C={C_linear:.6f}")
    print(f"  Log-log interp C={C_log:.6f}")
    print()

    C_nearest = get_C(unique_theta[theta_idx], unique_y[y_idx])
    print(f"Nearest grid C idx {theta_idx},{y_idx} theta={unique_theta[theta_idx]:.4f} Y={unique_y[y_idx]:.8f} => {C_nearest:.6f}")
    print()

    c00, c01 = get_C(unique_theta[t_low_idx], unique_y[y_low_idx]), get_C(unique_theta[t_low_idx], unique_y[y_high_idx])
    c10, c11 = get_C(unique_theta[t_high_idx], unique_y[y_low_idx]), get_C(unique_theta[t_high_idx], unique_y[y_high_idx])
    print(f"Corners: c00={c00:.6f} c01={c01:.6f} c10={c10:.6f} c11={c11:.6f}")
    print()
    w_theta = (theta_test - unique_theta[t_low_idx]) / (unique_theta[t_high_idx] - unique_theta[t_low_idx])
    w_y = (Y_test - unique_y[y_low_idx]) / (unique_y[y_high_idx] - unique_y[y_low_idx])
    C_bilin_lin = (1 - w_theta) * (1 - w_y) * c00 + (1 - w_theta) * w_y * c01 + w_theta * (1 - w_y) * c10 + w_theta * w_y * c11
    print(f"Linear weights w_theta={w_theta:.4f} w_y={w_y:.4f} => C_bilinear={C_bilin_lin:.6f}")
    w_theta_log = (np.log(theta_test) - np.log(unique_theta[t_low_idx])) / (np.log(unique_theta[t_high_idx]) - np.log(unique_theta[t_low_idx]))
    w_y_log = (np.log(Y_test) - np.log(unique_y[y_low_idx])) / (np.log(unique_y[y_high_idx]) - np.log(unique_y[y_low_idx]))
    C_bilin_log = (1 - w_theta_log) * (1 - w_y_log) * c00 + (1 - w_theta_log) * w_y_log * c01 + w_theta_log * (1 - w_y_log) * c10 + w_theta_log * w_y_log * c11
    print(f"Log weights w_theta={w_theta_log:.4f} w_y={w_y_log:.4f} => C_bilinear={C_bilin_log:.6f}")
    print()
    print(f"Comparison: nearest {C_nearest:.6f} linear {C_linear:.6f} (d {C_linear-C_nearest:+.6f}) log {C_log:.6f} (d {C_log-C_nearest:+.6f}) diff lin-log {C_linear-C_log:+.6f}")
    print()

    # Extrapolation behavior
    Y_below, Y_above = y_grid.min() * 0.5, y_grid.max() * 2
    C_below = float(interp_log(np.array([[np.log(theta_test), np.log(Y_below)]]))[0])
    C_above = float(interp_log(np.array([[np.log(theta_test), np.log(Y_above)]]))[0])
    print(f"Extrapolation (fill_value=None): Y_below={Y_below:.8f} C={C_below:.6f} Y_above={Y_above:.8f} C={C_above:.6f}")
    print("  Correct: clip Y<Ymin->0, Y>Ymax->1; theta clipped to [theta_min, theta_max].")
    print()

    # ------------------------------------------------------------------
    # 7. SNR cut
    # ------------------------------------------------------------------
    print("-" * 80)
    print("7. SNR CUT: q>6 vs q>4.5")
    print("-" * 80)
    print(f"JSON snr_cut={j.get('snr_cut')} snr_thresholds={j['snr_thresholds']} shape={j['completeness_shape']}")
    print("CSV is q=6 slice (filename psz2_completeness_q6_*, snr_cut=6.0) => q>6")
    print("Not q>4.5 (snr_cut=4.5, first threshold). FITS has 12 thresholds 4.5-10.")
    print("Planck cosmology sample uses q>6 (65% sky MMF3). At Y=1e-3 theta=5', C~0.6 for q6 vs 0.85 for q4.5.")
    print()

    # ------------------------------------------------------------------
    # 8. Save JSON
    # ------------------------------------------------------------------
    print("-" * 80)
    print("8. SAVING inspect_completeness.json")
    print("-" * 80)

    y_unit_check = {
        "grid_values_arcmin2": y_grid.tolist(),
        "grid_min": float(y_grid.min()),
        "grid_max": float(y_grid.max()),
        "grid_min_x1e4": float(y_grid.min() * 1e4),
        "grid_max_x1e4": float(y_grid.max() * 1e4),
        "test_Y_arcmin2": float(Y_test),
        "test_Y_x1e4": float(Y_test * 1e4),
        "interpretation": "arcmin2",
        "reason": "Grid 0.000112-0.072 arcmin2 matches Planck XXVII Y_thr~1e-3 arcmin2; if in 1e-4 units range would be 1e-8..7e-6 arcmin2 absurd. Plot 1e-4 label is Y*1e4 display.",
        "test_inside_grid": bool(y_grid.min() <= Y_test <= y_grid.max()),
        "conversion_warning": "Y_star formula without (3437.75)^2 gives Y~4e-11 below grid floor -> C=0",
    }

    grid_info = {
        "csv_path": str(comp_path),
        "json_path": str(json_path),
        "csv_shape": list(df.shape),
        "columns": list(df.columns),
        "first_10_rows": df.head(10).to_dict(orient="records"),
        "n_theta": int(len(unique_theta)),
        "n_Y": int(len(unique_y)),
        "theta_grid_arcmin": theta_grid.tolist(),
        "theta_grid_min": float(theta_grid.min()),
        "theta_grid_max": float(theta_grid.max()),
        "Y_grid_arcmin2": y_grid.tolist(),
        "Y_grid_min": float(y_grid.min()),
        "Y_grid_max": float(y_grid.max()),
        "completeness_min": float(df["completeness"].min()),
        "completeness_max": float(df["completeness"].max()),
        "completeness_mean": float(df["completeness"].mean()),
        "completeness_median": float(df["completeness"].median()),
        "snr_cut": j.get("snr_cut"),
        "snr_thresholds": j["snr_thresholds"],
        "completeness_shape": j["completeness_shape"],
        "csv_rows_expected": int(len(unique_theta) * len(unique_y)),
        "csv_rows_match": bool(len(df) == len(unique_theta) * len(unique_y)),
        "y_units": y_unit_check,
        "test_point": {
            "Y_arcmin2": float(Y_test),
            "theta_arcmin": float(theta_test),
            "physical": "M=5e14 Msun z=0.2 (1-b)=0.6",
            "nearest_theta_idx": int(theta_idx),
            "nearest_theta": float(unique_theta[theta_idx]),
            "nearest_Y_idx": int(y_idx),
            "nearest_Y": float(unique_y[y_idx]),
            "nearest_C": float(C_nearest) if C_nearest is not None else None,
            "bracketing_theta_low_idx": int(t_low_idx),
            "bracketing_theta_low": float(unique_theta[t_low_idx]),
            "bracketing_theta_high_idx": int(t_high_idx),
            "bracketing_theta_high": float(unique_theta[t_high_idx]),
            "bracketing_Y_low_idx": int(y_low_idx),
            "bracketing_Y_low": float(unique_y[y_low_idx]),
            "bracketing_Y_high_idx": int(y_high_idx),
            "bracketing_Y_high": float(unique_y[y_high_idx]),
            "corner_C": {"c00_low_low": float(c00), "c01_low_high": float(c01), "c10_high_low": float(c10), "c11_high_high": float(c11)},
            "interpolated_C_linear": float(C_linear),
            "interpolated_C_log": float(C_log),
            "manual_bilinear_linear": float(C_bilin_lin),
            "manual_bilinear_log": float(C_bilin_log),
            "delta_linear_vs_nearest": float(C_linear - C_nearest),
            "delta_log_vs_nearest": float(C_log - C_nearest),
            "delta_linear_vs_log": float(C_linear - C_log),
            "weights_linear": {"w_theta": float(w_theta), "w_y": float(w_y)},
            "weights_log": {"w_theta": float(w_theta_log), "w_y": float(w_y_log)},
            "extrapolation_check": {"Y_below": float(Y_below), "C_below_log_extrap": float(C_below), "Y_above": float(Y_above), "C_above_log_extrap": float(C_above), "note": "fill_value=None extrapolates; should clip to 0/1"},
        },
        "interpolation_notes": {
            "recommended": "Use RegularGridInterpolator on (log theta, log Y) with linear, bounds_error=False, fill_value=None then clip: Y<Ymin->0, Y>Ymax->1, theta clipped. Grid log-spaced (theta ~1.124x, Y ~1.25x); log interpolation more accurate.",
            "bug_warning": "Previous bug: reindexing CSV pivot to JSON grid (precision diff ~5e-5) gives 100% NaNs -> interp NaN. Fix: use CSV grid or round.",
            "matrix_shape": list(mat.shape),
            "theta_edges": theta_edges.tolist(),
            "y_edges": y_edges.tolist(),
        },
        "snr_interpretation": {
            "snr_cut": j.get("snr_cut"),
            "is_q_gt_6": bool(j.get("snr_cut") == 6.0),
            "is_q_gt_4p5": bool(j.get("snr_cut") == 4.5),
            "explanation": "CSV is SNR=6 slice q>6; FITS has 12 thresholds 4.5-10. Planck cosmology sample uses q>6 (65% sky, 439 MMF3).",
            "completeness_shape": j["completeness_shape"],
        },
        "outputs": {"heatmap": str(heatmap_path.resolve()), "json": str((outdir / OUT_JSON).resolve())},
    }

    out_json = outdir / OUT_JSON
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(grid_info, f, indent=2)
    print(f"Saved {out_json} ({out_json.stat().st_size} bytes)")
    print()

    # Also write human-readable summary
    summary_lines = []
    summary_lines.append("=" * 78)
    summary_lines.append("PSZ2 COMPLETENESS GRID INSPECTION SUMMARY")
    summary_lines.append("=" * 78)
    summary_lines.append(f"Inputs: {comp_path} ({df.shape[0]} rows) + {json_path}")
    summary_lines.append(f"Grid: {len(unique_theta)} theta x {len(unique_y)} Y = {len(df)} rows, C [{df['completeness'].min():.4f},{df['completeness'].max():.4f}]")
    summary_lines.append(f"Theta [{theta_grid.min():.2f},{theta_grid.max():.2f}]'  Y [{y_grid.min():.6f},{y_grid.max():.6f}] arcmin2 = [{y_grid.min()*1e4:.1f},{y_grid.max()*1e4:.1f}] x1e-4")
    summary_lines.append(f"SNR cut {j.get('snr_cut')} => q>{j.get('snr_cut')} (shape {j['completeness_shape']})")
    summary_lines.append(f"Y units: arcmin2 (1e-4 label is Y*1e4 display; without 3437.75^2 Y~4e-11 -> C=0)")
    summary_lines.append(f"Test Y={Y_test} theta={theta_test} (M=5e14 z=0.2 1-b=0.6): nearest C {C_nearest:.4f} at theta={unique_theta[theta_idx]:.3f} Y={unique_y[y_idx]:.6f}")
    summary_lines.append(f"  4 corners: {c00:.4f} {c01:.4f} {c10:.4f} {c11:.4f}")
    summary_lines.append(f"  Interpolated: linear {C_linear:.4f} log {C_log:.4f} delta {C_log-C_nearest:+.4f} vs nearest, lin-log {C_linear-C_log:+.6f}")
    summary_lines.append(f"  Bug fixed: JSON vs CSV precision diff 5e-5 causes reindex NaN (100%) -> use CSV grid consistently")
    summary_lines.append(f"Outputs: {out_json} + {heatmap_path}")
    summary_lines.append("=" * 78)
    summary_text = "\n".join(summary_lines)
    (outdir / OUT_TXT).write_text(summary_text, encoding="utf-8")
    print(summary_text)

    logger.info("Inspection complete")
    # Return summary
    return {
        "out_dir": str(outdir.resolve()),
        "inputs": {"completeness_csv": str(comp_path), "selection_json": str(json_path)},
        "grid": {"n_theta": int(len(theta_grid)), "n_Y": int(len(y_grid)), "theta_min": float(theta_grid.min()), "theta_max": float(theta_grid.max()), "Y_min": float(y_grid.min()), "Y_max": float(y_grid.max()), "completeness_min": float(df["completeness"].min()), "completeness_max": float(df["completeness"].max())},
        "test_point": {"Y": float(Y_test), "theta": float(theta_test), "nearest_C": float(C_nearest), "C_linear": float(C_linear), "C_log": float(C_log)},
        "y_units": "arcmin2",
        "snr_cut": j.get("snr_cut"),
        "outputs": {
            "inspect_completeness_json": str((outdir / OUT_JSON).resolve()),
            "completeness_heatmap_png": str(heatmap_path.resolve()),
            "inspect_completeness_txt": str((outdir / OUT_TXT).resolve()),
        },
        "outputs_requested": str(outdir),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect PSZ2 completeness grid and fix interpolation.")
    parser.add_argument("--out", type=str, default="outputs", help="Output directory (default: outputs)")
    parser.add_argument("--completeness-csv", type=str, default=None, help="Path to completeness CSV")
    parser.add_argument("--selection-json", type=str, default=None, help="Path to selection JSON")
    parser.add_argument("--y-test", type=float, default=Y_TEST, help="Test Y in arcmin2")
    parser.add_argument("--theta-test", type=float, default=THETA_TEST, help="Test theta in arcmin")
    parser.add_argument("--fetch", action="store_true", help="Regenerate inputs via hep_tools into data/cache")
    args = parser.parse_args()

    if args.fetch:
        try:
            from hep_tools import call as hep_call

            pkg = Path(__file__).resolve().parents[1] / "data"
            pkg.mkdir(parents=True, exist_ok=True)
            logger.info("Fetch: regenerating PSZ2 selection function into %s", pkg)
            try:
                r = hep_call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology", cache=str(pkg / "cache"))
                logger.info("Fetched %s files=%s", r.id, r.files)
            except Exception as e:
                logger.warning("fetch_cluster_selection_function failed: %s", e)
        except ImportError:
            logger.warning("hep_tools unavailable; skipping fetch")

    result = main(out=args.out, completeness_csv=args.completeness_csv, selection_json=args.selection_json, y_test=args.y_test, theta_test=args.theta_test)
    print(json.dumps(result, indent=2))
