"""
PSZ2 N_pred grid interpolation fix and S8 marginalisation (D22).

Fixes the pivot bug in the N_pred(1-b, sigma8) grid interpolation and
re-derives S8 constraints marginalised over the (1-b) prior.

Steps performed (as required by the task):
  1. Load GRID_CSV with pandas, print columns/head/shape and unique
     values of the first two columns.
  2. Pivot into 2-D array for RegularGridInterpolator:
     x = (1-b) axis, y = sigma8 axis, z = N_pred.
  3. Build interpolator (bounds_error=False, fill_value=None, linear).
  4. Test at (1-b)=0.80 for sigma8 0.70-0.85.
  5. For each (1-b) in [0.68, 0.80, 0.834] find sigma8 where N_pred=492
     via brentq; report S8 = sigma8*sqrt(0.315/0.3).
  6. Validate at sigma8=0.811: find (1-b) giving N=492.
  7. Try importing compute_Npred from converge_npred and validating
     interpolation error at (1-b)=0.80, sigma8=0.75.
  8. Marginalise over (1-b): for sigma8 in 0.60-0.95 (300 pts) compute
     p(sigma8)=∫ Gaussian(1-b)·Poisson_Likelihood d(1-b) numerically
     (500 pts in 1-b 0.3-1.2) for two priors, normalise, compute
     mean/median/16/84 percentiles for sigma8 and S8.
  9. Compare with analytic sigma8*(1-b)^0.35=0.706.
 10. Save JSON, CSV and two PNG plots.

Outputs go to the directory given as ``out`` (default OUTPUT_DIR).

Data provenance
---------------
Input GRID_CSV was produced by ``ramp_cosmo_novel.grid_npred`` which in
turn calls ``ramp_cosmo_novel.converge_npred.compute_Npred`` folding the
Planck PSZ2 MMF3 cosmology completeness
(``hep_tools.call("fetch_cluster_selection_function", dataset="psz2",
variant="MMF3_cosmology")``) with a Tinker08 500c HMF.  The grid file is
cached at ``runs/261112_023719/npred_grid.csv`` and is re-generable via
``python -m ramp_cosmo_novel.grid_npred --out <dir>`` or with
``--fetch`` for the completeness.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import brentq
from scipy.stats import norm, poisson

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Defaults (as specified in the task)
# ---------------------------------------------------------------------------
DEFAULT_OUTPUT_DIR = "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719"
DEFAULT_GRID_CSV = DEFAULT_OUTPUT_DIR + "/npred_grid.csv"
DEFAULT_CODE_FILE = "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/code/ramp_cosmo_novel/converge_npred.py"

# Cosmology / analysis constants
OMEGA_M = 0.315
S8_FACTOR = np.sqrt(OMEGA_M / 0.3)  # = sqrt(0.315/0.3) ≈ 1.0247
N_OBS = 492  # PSZ2 q>6 cosmology sample (Planck 2015/2018)
ANALYTIC_NORM = 0.706  # sigma8 * (1-b)^0.35 = 0.706

# Priors to marginalise over
PRIORS: List[Tuple[float, float, str]] = [
    (0.834, 0.113, "WL_0.834_0.113"),
    (0.88, 0.13, "WL_0.88_0.13"),
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _percentiles_from_posterior(
    x: np.ndarray, post: np.ndarray
) -> Dict[str, float]:
    """
    Compute mean, median, 16th, 84th percentiles from a 1-D posterior.

    Parameters
    ----------
    x : ndarray
        Grid values (sorted ascending).
    post : ndarray
        Posterior density (not necessarily normalised).

    Returns
    -------
    dict
        Keys mean, median, p16, p84, std.
    """
    dx = x[1] - x[0] if len(x) > 1 else 1.0
    norm_const = np.trapz(post, x)
    if norm_const == 0:
        raise ValueError("Posterior integral is zero")
    post_n = post / norm_const
    mean = np.trapz(x * post_n, x)
    var = np.trapz(x ** 2 * post_n, x) - mean ** 2
    std = float(np.sqrt(max(var, 0)))
    # CDF via cumulative trapz
    cdf = np.cumsum(post_n) * dx
    cdf /= cdf[-1]
    median = float(np.interp(0.5, cdf, x))
    p16 = float(np.interp(0.16, cdf, x))
    p84 = float(np.interp(0.84, cdf, x))
    return {"mean": float(mean), "median": median, "p16": p16, "p84": p84, "std": std, "norm": float(norm_const)}


def _poisson_pmf_safe(k: int, mu: np.ndarray) -> np.ndarray:
    """
    Poisson PMF with overflow handling via log.

    Uses scipy.stats.poisson.pmf but clips mu to avoid zero.
    For large deviations uses logpmf to avoid underflow then exp.
    """
    mu = np.asarray(mu, dtype=float)
    # Clip tiny mu to avoid log(0); for mu~0 likelihood for k>0 is ~0
    mu_safe = np.clip(mu, 1e-100, None)
    # Use logpmf for stability; for mu very large, pmf may underflow but log handles
    logp = poisson.logpmf(k, mu_safe)
    # For mu_safe ~0 and k>0, logp is -inf, exp ->0 fine
    # Clip logp to avoid exp underflow to 0 for far tails (still 0 is okay)
    # exp(logp) may underflow for very negative logp, but contributes negligibly
    pmf = np.exp(logp)
    # Where mu <1e-12 and k>0 -> pmf should be ~0 already
    pmf = np.where(mu < 1e-12, 0.0, pmf)
    return pmf


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = DEFAULT_OUTPUT_DIR,
    grid_csv: str | Path | None = None,
    code_file: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Execute D22 N_pred grid interpolation fix and S8 marginalisation.

    Parameters
    ----------
    out : path-like
        Output directory (``OUTPUT_DIR`` in task). Created if missing.
        All JSON/CSV/PNG outputs are written here. Also used to locate
        ``npred_grid.csv`` when ``grid_csv`` is None.
    grid_csv : path-like, optional
        Path to ``npred_grid.csv``. Default ``<out>/npred_grid.csv`` then
        falls back to package ``data/`` and ``DEFAULT_GRID_CSV``.
    code_file : path-like, optional
        Path to ``converge_npred.py`` (used only for provenance caption).

    Returns
    -------
    dict
        JSON-serializable summary of all steps.
    """
    outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)

    # Resolve GRID_CSV per rules: relative to package root or param
    if grid_csv is not None:
        grid_path = Path(grid_csv)
    else:
        # Try outdir/npred_grid.csv first
        cand = outdir / "npred_grid.csv"
        if cand.is_file():
            grid_path = cand
        else:
            pkg_grid = Path(__file__).resolve().parents[1] / "data" / "npred_grid.csv"
            if pkg_grid.is_file():
                grid_path = pkg_grid
            else:
                grid_path = Path(DEFAULT_GRID_CSV)

    code_path = Path(code_file) if code_file is not None else Path(DEFAULT_CODE_FILE)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("OUTPUT_DIR (out): %s resolved=%s", outdir, outdir.resolve())
    logger.info("GRID_CSV: %s exists=%s", grid_path, grid_path.is_file())
    logger.info("CODE_FILE: %s exists=%s", code_path, code_path.is_file())

    if not grid_path.is_file():
        raise FileNotFoundError(f"GRID_CSV not found: {grid_path}")

    # ==============================================================
    # 1. Load GRID_CSV with pandas, print columns/head/shape, unique
    # ==============================================================
    print("=" * 78)
    print("1. Load GRID_CSV")
    print("=" * 78)
    df = pd.read_csv(grid_path)
    print(f"Columns: {list(df.columns)}")
    print(f"Shape: {df.shape}")
    print("Head:")
    print(df.head(10).to_string(index=False))
    print("\nTail:")
    print(df.tail(5).to_string(index=False))
    print(f"\ndtypes:\n{df.dtypes}")
    first_col = df.columns[0]
    second_col = df.columns[1]
    print(f"\nUnique values of first column '{first_col}': {sorted(df[first_col].unique())}")
    print(f"Unique values of second column '{second_col}': {sorted(df[second_col].unique())}")
    print(f"First col name assumed to be (1-b), second col sigma8, third N_pred")
    logger.info("Loaded grid: %s rows, columns %s", df.shape, list(df.columns))

    # Basic stats
    print(f"\nDescribe:\n{df.describe().to_string()}")

    # ==============================================================
    # 2. Pivot into 2D array for RegularGridInterpolator
    # ==============================================================
    print("\n" + "=" * 78)
    print("2. Pivot into 2D array for RegularGridInterpolator")
    print("=" * 78)

    # The CSV has columns one_minus_b, sigma8, N_pred (see earlier inspection)
    # Use explicit names if matching, else fallback to positional
    if set(["one_minus_b", "sigma8", "N_pred"]).issubset(df.columns):
        col_x = "one_minus_b"
        col_y = "sigma8"
        col_z = "N_pred"
    else:
        # Fallback: first two columns as x,y
        col_x = df.columns[0]
        col_y = df.columns[1]
        col_z = df.columns[2]
        print(f"WARNING: unexpected column names, using positional: x={col_x}, y={col_y}, z={col_z}")

    print(f"Pivot: x=(1-b) axis from '{col_x}', y=sigma8 axis from '{col_y}', z=N_pred from '{col_z}'")
    pivot = df.pivot(index=col_x, columns=col_y, values=col_z)
    print(f"Pivot shape (x_rows, y_cols): {pivot.shape}")
    print(f"Pivot index (x=(1-b)): {pivot.index.values}")
    print(f"Pivot columns (y=sigma8): {pivot.columns.values}")
    print(f"Pivot head:\n{pivot.head().to_string()}")

    x_vals = pivot.index.values.astype(float)  # (1-b)
    y_vals = pivot.columns.values.astype(float)  # sigma8
    Z = pivot.values.astype(float)  # shape (nx, ny)

    print(f"x_vals (1-b) sorted: {x_vals} len={len(x_vals)} range {x_vals.min():.3f}-{x_vals.max():.3f}")
    print(f"y_vals (sigma8) sorted: {y_vals} len={len(y_vals)} range {y_vals.min():.3f}-{y_vals.max():.3f}")
    print(f"Z shape: {Z.shape} (nx={Z.shape[0]}, ny={Z.shape[1]})")
    print(f"Z min/max: {np.nanmin(Z):.2f} / {np.nanmax(Z):.2f}")
    # Ensure sorted (pivot already sorts index/columns asc)
    # The earlier bug used incorrect pivot order; here we explicitly use (x=(1-b), y=sigma8)
    # Validate that grid is rectangular
    assert Z.shape == (len(x_vals), len(y_vals)), "Pivot shape mismatch"

    # ==============================================================
    # 3. Build interpolator
    # ==============================================================
    print("\n" + "=" * 78)
    print("3. Build RegularGridInterpolator")
    print("=" * 78)
    interp = RegularGridInterpolator(
        (x_vals, y_vals), Z, method="linear", bounds_error=False, fill_value=None
    )
    print("Interpolator built: RegularGridInterpolator((x=(1-b), y=sigma8), Z, bounds_error=False, fill_value=None, method='linear')")
    # Quick sanity: evaluate on grid points should reproduce Z
    # (fill_value=None with bounds_error=False allows extrapolation linearly)
    # Test one known point
    test_x = x_vals[5]
    test_y = y_vals[3]
    test_z_true = Z[5, 3]
    test_z_interp = float(interp(np.array([[test_x, test_y]]))[0])
    print(f"Sanity check: interp at (x={test_x}, y={test_y}) = {test_z_interp:.4f} vs true Z {test_z_true:.4f} diff {test_z_interp-test_z_true:.2e}")

    # ==============================================================
    # 4. Tests at (1-b)=0.80 for sigma8 0.70-0.85
    # ==============================================================
    print("\n" + "=" * 78)
    print("4. Test at (1-b)=0.80 for sigma8 0.70-0.85 (null point check)")
    print("=" * 78)
    one_minus_b_test = 0.80
    sigma8_test_vals = np.array([0.70, 0.72, 0.74, 0.76, 0.78, 0.80, 0.811, 0.82, 0.84, 0.85])
    results_step4: List[Dict[str, float]] = []
    for s8 in sigma8_test_vals:
        n_pred = float(interp(np.array([[one_minus_b_test, s8]]))[0])
        results_step4.append({"one_minus_b": float(one_minus_b_test), "sigma8": float(s8), "N_pred": float(n_pred)})
        print(f"  (1-b)={one_minus_b_test:.3f} sigma8={s8:.3f} N_pred={n_pred:.2f}")
    # Also test fine sampling 0.70-0.85 in 0.01 steps for plot
    s8_fine_test = np.linspace(0.70, 0.85, 16)
    n_fine = [float(interp(np.array([[one_minus_b_test, s]]))[0]) for s in s8_fine_test]
    print(f"Fine sampling check: N_pred monotonic increase? {all(n_fine[i] <= n_fine[i+1] for i in range(len(n_fine)-1))}")

    # ==============================================================
    # 5. For each (1-b) in [0.68, 0.80, 0.834] find sigma8 where N_pred=492
    # ==============================================================
    print("\n" + "=" * 78)
    print("5. Find sigma8 where N_pred=492 for given (1-b) via brentq")
    print("=" * 78)
    targets_1b = [0.68, 0.80, 0.834]
    step5_results: Dict[str, Dict[str, float]] = {}
    for omb in targets_1b:
        # Define f(sigma8) = N_pred(omb, sigma8) - 492
        def f_sigma8(s8, omb=omb):
            return float(interp(np.array([[omb, s8]]))[0]) - N_OBS

        # Search for bracket: evaluate at ends of grid y_vals
        y_min, y_max = y_vals.min(), y_vals.max()
        # Expand search to 0.60-0.95 for safety (extrapolation allowed)
        s_lo, s_hi = 0.60, 0.95
        f_lo, f_hi = f_sigma8(s_lo), f_sigma8(s_hi)
        print(f"  (1-b)={omb:.3f}: f({s_lo})={f_lo:.2f} f({s_hi})={f_hi:.2f} y_grid_range [{y_min},{y_max}]")
        if f_lo * f_hi > 0:
            print(f"    WARNING: no sign change in [{s_lo},{s_hi}] for (1-b)={omb:.3f} -- cannot brentq")
            # Try to extend or note null (previously null for 0.80)
            sigma8_solution = None
            S8_solution = None
        else:
            sigma8_solution = float(brentq(f_sigma8, s_lo, s_hi, xtol=1e-6, rtol=1e-6, maxiter=100))
            S8_solution = float(sigma8_solution * S8_FACTOR)
            print(f"  (1-b)={omb:.3f} -> sigma8={sigma8_solution:.5f} S8={S8_solution:.5f} where N_pred=492 (S8=sigma8*sqrt(0.315/0.3))")
        step5_results[f"{omb:.3f}"] = {
            "one_minus_b": float(omb),
            "sigma8": float(sigma8_solution) if sigma8_solution is not None else None,
            "S8": float(S8_solution) if S8_solution is not None else None,
            "N_target": N_OBS,
            "f_lo": float(f_lo),
            "f_hi": float(f_hi),
        }

    # ==============================================================
    # 6. Validates at sigma8=0.811 finds (1-b) giving N=492
    # ==============================================================
    print("\n" + "=" * 78)
    print("6. Validate at sigma8=0.811 find (1-b) giving N=492")
    print("=" * 78)
    sigma8_ref = 0.811

    def f_omb(omb, s8=sigma8_ref):
        return float(interp(np.array([[omb, s8]]))[0]) - N_OBS

    omb_lo, omb_hi = 0.3, 1.2  # as used in marginalisation range
    f_omb_lo, f_omb_hi = f_omb(omb_lo), f_omb(omb_hi)
    print(f"  sigma8={sigma8_ref:.3f}: f(omb={omb_lo})={f_omb_lo:.2f} f(omb={omb_hi})={f_omb_hi:.2f} x_range [{x_vals.min():.2f},{x_vals.max():.2f}]")
    step6_result: Dict[str, Any] = {"sigma8": float(sigma8_ref), "N_target": N_OBS}
    if f_omb_lo * f_omb_hi > 0:
        print(f"    WARNING: no sign change in [{omb_lo},{omb_hi}]")
        omb_solution = None
        S8_at_solution = None
    else:
        omb_solution = float(brentq(f_omb, omb_lo, omb_hi, xtol=1e-6, rtol=1e-6, maxiter=100))
        S8_at_solution = float(sigma8_ref * S8_FACTOR)
        print(f"  sigma8={sigma8_ref:.3f} -> (1-b)={omb_solution:.5f} S8={S8_at_solution:.5f} where N_pred=492")
        # Verify
        n_check = float(interp(np.array([[omb_solution, sigma8_ref]]))[0])
        print(f"    Validation: N_pred at solution = {n_check:.2f} (should be 492)")
    step6_result["one_minus_b"] = float(omb_solution) if omb_solution is not None else None
    step6_result["S8"] = float(S8_at_solution) if S8_at_solution is not None else None
    step6_result["omb_lo"] = float(omb_lo)
    step6_result["omb_hi"] = float(omb_hi)
    step6_result["f_lo"] = float(f_omb_lo)
    step6_result["f_hi"] = float(f_omb_hi)

    # ==============================================================
    # 7. Try to import compute_Npred from converge_npred
    # ==============================================================
    print("\n" + "=" * 78)
    print("7. Validate interpolation error via compute_Npred at (1-b)=0.80, sigma8=0.75")
    print("=" * 78)
    step7_result: Dict[str, Any] = {
        "test_one_minus_b": 0.80,
        "test_sigma8": 0.75,
        "interpolated_N": float(interp(np.array([[0.80, 0.75]]))[0]),
    }
    print(f"  Interpolated N_pred at (1-b)=0.80, sigma8=0.75 = {step7_result['interpolated_N']:.2f}")
    try:
        from ramp_cosmo_novel.converge_npred import compute_Npred

        print("  Import compute_Npred from converge_npred: SUCCESS")
        # Need to set up cosmology and completeness like in grid_npred.py
        # Try to load completeness from outdir or fallback
        comp_candidates = [
            outdir / "psz2_completeness_q6_MMF3_cosmology.csv",
            Path(DEFAULT_OUTPUT_DIR) / "psz2_completeness_q6_MMF3_cosmology.csv",
            Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_completeness_q6_MMF3_cosmology.csv"),
            Path(__file__).resolve().parents[1] / "data" / "psz2_completeness_q6_MMF3_cosmology.csv",
        ]
        sel_candidates = [
            outdir / "psz2_selfunc_MMF3_cosmology.json",
            Path(DEFAULT_OUTPUT_DIR) / "psz2_selfunc_MMF3_cosmology.json",
            Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_selfunc_MMF3_cosmology.json"),
            Path(__file__).resolve().parents[1] / "data" / "psz2_selfunc_MMF3_cosmology.json",
        ]
        comp_path = next((p for p in comp_candidates if p.is_file()), None)
        sel_path = next((p for p in sel_candidates if p.is_file()), None)
        print(f"  Completeness CSV candidate: {comp_path}")
        print(f"  Selection JSON candidate: {sel_path}")
        if comp_path is None or sel_path is None:
            print("  Missing completeness files -> cannot run compute_Npred, estimate error from grid spacing")
            step7_result["import_status"] = "missing_completeness_files"
            step7_result["error_estimate"] = "from_grid_spacing"
            # Estimate error from grid spacing
            dx = np.median(np.diff(x_vals))
            dy = np.median(np.diff(y_vals))
            print(f"  Grid spacing: dx(1-b) median {dx:.4f}, dy(sigma8) median {dy:.4f}")
            # Rough finite difference error ~ second derivative * dx^2
            # Estimate via neighboring points
            n1 = float(interp(np.array([[0.80, 0.74]]))[0])
            n2 = float(interp(np.array([[0.80, 0.76]]))[0])
            slope = (n2 - n1) / 0.02
            print(f"  Slope dN/dsigma8 at 0.80 ~ {slope:.1f} per 0.01 sigma8 ~ {slope*0.01:.1f}")
            step7_result["grid_dx"] = float(dx)
            step7_result["grid_dy"] = float(dy)
            step7_result["slope_dN_dsigma8"] = float(slope)
            step7_result["estimated_interp_error"] = float(0.5 * slope * dy)  # rough ~ linear interpolation error
            print(f"  Estimated interpolation error ~ {step7_result['estimated_interp_error']:.1f} (~{step7_result['estimated_interp_error']/step7_result['interpolated_N']*100:.1f}%)")
        else:
            from ramp_cosmo_novel.converge_npred import load_completeness, make_completeness_func

            theta_grid, Y_grid, comp_2d, _interp0 = load_completeness(comp_path, sel_path)
            comp_func = make_completeness_func(theta_grid, Y_grid, _interp0)
            from astropy.cosmology import FlatLambdaCDM
            from colossus.cosmology import cosmology as col_cosmo

            H0_KMS = 67.36
            OM0 = 0.315
            OB0 = 0.0493
            h_planck = 0.6736
            NS = 0.9649
            # Need sigma8=0.75 for this test
            sigma8_test = 0.75
            try:
                col_cosmo.setCosmology("myCosmo", {"H0": H0_KMS, "Om0": OM0, "Ob0": OB0, "ns": NS, "sigma8": float(sigma8_test)})
            except Exception as e:
                print(f"  setCosmology with myCosmo failed: {e}, trying myCosmo2")
                col_cosmo.setCosmology("myCosmo2", {"H0": H0_KMS, "Om0": OM0, "Ob0": OB0, "ns": NS, "sigma8": float(sigma8_test)})
            cosmo = FlatLambdaCDM(H0=H0_KMS, Om0=OM0, Ob0=OB0, Tcmb0=2.725)
            # Call compute_Npred with same settings as grid (N_M=100,N_z=60)
            N_true = compute_Npred(
                0.80, comp_func, cosmo, h=h_planck, N_M=100, N_z=60, sigma_lnY=0.127, with_scatter=True
            )
            print(f"  Direct compute_Npred at (1-b)=0.80, sigma8=0.75 = {N_true:.2f}")
            print(f"  Interpolated = {step7_result['interpolated_N']:.2f}")
            err_abs = N_true - step7_result["interpolated_N"]
            err_rel = err_abs / N_true if N_true != 0 else np.nan
            print(f"  Interpolation error: abs {err_abs:.2f}, rel {err_rel*100:.2f}%")
            step7_result["direct_N"] = float(N_true)
            step7_result["abs_error"] = float(err_abs)
            step7_result["rel_error"] = float(err_rel)
            step7_result["import_status"] = "success"
            # Also estimate from grid spacing for context
            dx = np.median(np.diff(x_vals))
            dy = np.median(np.diff(y_vals))
            step7_result["grid_dx"] = float(dx)
            step7_result["grid_dy"] = float(dy)
    except Exception as e:
        print(f"  Import or execution failed: {e}")
        import traceback

        traceback.print_exc()
        print("  Estimating error from grid spacing instead")
        dx = np.median(np.diff(x_vals))
        dy = np.median(np.diff(y_vals))
        n1 = float(interp(np.array([[0.80, 0.74]]))[0])
        n2 = float(interp(np.array([[0.80, 0.76]]))[0])
        slope = (n2 - n1) / 0.02
        est_err = 0.5 * slope * dy
        print(f"  Grid spacing dx={dx:.4f} dy={dy:.4f} slope~{slope:.1f} est_err~{est_err:.1f}")
        step7_result["import_status"] = f"failed: {e}"
        step7_result["grid_dx"] = float(dx)
        step7_result["grid_dy"] = float(dy)
        step7_result["estimated_interp_error"] = float(est_err)

    # ==============================================================
    # 8. Marginalises: sigma8 0.60-0.95 (300 pts), p(sigma8) integral
    # ==============================================================
    print("\n" + "=" * 78)
    print("8. Marginalise over (1-b) prior")
    print("=" * 78)
    sigma8_fine = np.linspace(0.60, 0.95, 300)
    omb_grid = np.linspace(0.3, 1.2, 500)
    domega = omb_grid[1] - omb_grid[0]
    dsigma8 = sigma8_fine[1] - sigma8_fine[0]
    print(f"  sigma8 fine grid: {sigma8_fine[0]:.2f} to {sigma8_fine[-1]:.2f} N={len(sigma8_fine)} d={dsigma8:.5f}")
    print(f"  (1-b) grid: {omb_grid[0]:.2f} to {omb_grid[-1]:.2f} N={len(omb_grid)} d={domega:.5f}")

    marginal_results: Dict[str, Any] = {}
    all_posteriors: Dict[str, np.ndarray] = {}

    for prior_mean, prior_std, prior_label in PRIORS:
        print(f"\n  Prior {prior_label}: Gaussian mean={prior_mean:.3f} sigma={prior_std:.3f}")
        prior_pdf = norm.pdf(omb_grid, loc=prior_mean, scale=prior_std)
        # Prior truncated to 0.3-1.2 but we integrate exactly over that range; renormalization not needed as prior is inside integral
        # Compute N_pred for all (omb, sigma8) combos: shape (n_omb, n_sigma8) or via interpolator
        # For efficiency, evaluate interpolator on meshgrid
        # Use vectorized call: pts = [[omb_i, s8_j]] for all combos
        # We'll loop over sigma8 to avoid huge array (300*500=150k fine)
        posterior_sigma8 = np.zeros_like(sigma8_fine)
        for j, s8 in enumerate(sigma8_fine):
            pts = np.column_stack([omb_grid, np.full_like(omb_grid, s8)])
            N_vals = interp(pts)  # shape (500,)
            # Physical N_pred must be >=0; linear extrapolation with fill_value=None can
            # give negative values outside the grid (e.g. sigma8=0.60, (1-b)=0.30). Clip to
            # tiny positive to keep Poisson defined; negative corresponds to zero rate.
            N_vals = np.clip(N_vals, 1e-6, None)
            # Clip N_vals to safe range for Poisson
            # Poisson likelihood: P(N_obs | N_pred) = N_pred^N_obs * exp(-N_pred) / N_obs!
            # Since N_obs! constant, we can ignore; but normalization cancels. Use pmf.
            # Use logpmf for stability but we already have safe pmf
            like = _poisson_pmf_safe(N_OBS, N_vals)
            # Integral: sum like * prior * d(1-b)
            # Note prior_pdf already includes normalization 1/(sigma sqrt(2pi)), integral over 0.3-1.2 approximates 1 if prior well within
            integrand = like * prior_pdf
            # Numerical integration trapezoid
            p_s8 = np.trapz(integrand, omb_grid)
            posterior_sigma8[j] = p_s8
            if j % 60 == 0:
                print(f"    sigma8={s8:.3f} N_pred range {N_vals.min():.1f}-{N_vals.max():.1f} p(s8)={p_s8:.3e}")

        # Normalise posterior
        norm_const = np.trapz(posterior_sigma8, sigma8_fine)
        posterior_norm = posterior_sigma8 / norm_const if norm_const > 0 else posterior_sigma8
        print(f"    Posterior norm integral before norm: {norm_const:.3e}, after {np.trapz(posterior_norm, sigma8_fine):.3e}")

        # Compute stats for sigma8
        stats_sigma8 = _percentiles_from_posterior(sigma8_fine, posterior_norm)
        print(f"    sigma8 posterior: mean {stats_sigma8['mean']:.5f} std {stats_sigma8['std']:.5f} median {stats_sigma8['median']:.5f} 68% [{stats_sigma8['p16']:.5f}, {stats_sigma8['p84']:.5f}]")

        # Transform to S8 posterior: S8 = sigma8 * S8_FACTOR, Jacobian = 1/S8_FACTOR
        # So p(S8) = p(sigma8) * dsigma8/dS8 = p(S8/S8_FACTOR)/S8_FACTOR, but for moments simpler:
        S8_fine = sigma8_fine * S8_FACTOR
        # For stats, just scale sigma8 stats by S8_FACTOR (since linear)
        stats_S8 = {
            "mean": float(stats_sigma8["mean"] * S8_FACTOR),
            "median": float(stats_sigma8["median"] * S8_FACTOR),
            "p16": float(stats_sigma8["p16"] * S8_FACTOR),
            "p84": float(stats_sigma8["p84"] * S8_FACTOR),
            "std": float(stats_sigma8["std"] * S8_FACTOR),
        }
        print(f"    S8 posterior: mean {stats_S8['mean']:.5f} std {stats_S8['std']:.5f} median {stats_S8['median']:.5f} 68% [{stats_S8['p16']:.5f}, {stats_S8['p84']:.5f}]")

        marginal_results[prior_label] = {
            "prior_mean": float(prior_mean),
            "prior_std": float(prior_std),
            "sigma8_mean": float(stats_sigma8["mean"]),
            "sigma8_median": float(stats_sigma8["median"]),
            "sigma8_std": float(stats_sigma8["std"]),
            "sigma8_p16": float(stats_sigma8["p16"]),
            "sigma8_p84": float(stats_sigma8["p84"]),
            "S8_mean": float(stats_S8["mean"]),
            "S8_median": float(stats_S8["median"]),
            "S8_std": float(stats_S8["std"]),
            "S8_p16": float(stats_S8["p16"]),
            "S8_p84": float(stats_S8["p84"]),
            "sigma8_grid": sigma8_fine.tolist(),
            "posterior_sigma8": posterior_norm.tolist(),
            "S8_grid": S8_fine.tolist(),
            "posterior_S8": (posterior_norm / S8_FACTOR).tolist(),  # p(S8) density
        }
        all_posteriors[prior_label] = posterior_norm

    # ==============================================================
    # 9. Compare with analytic sigma8*(1-b)^0.35=0.706
    # ==============================================================
    print("\n" + "=" * 78)
    print("9. Compare with analytic sigma8*(1-b)^0.35=0.706")
    print("=" * 78)
    # Analytic relation: sigma8 = 0.706 / (1-b)^0.35, S8 = sigma8 * sqrt(0.315/0.3)
    analytic_results: Dict[str, Any] = {}
    for omb in targets_1b:
        sigma8_analytic = ANALYTIC_NORM / (omb ** 0.35)
        S8_analytic = sigma8_analytic * S8_FACTOR
        print(f"  Analytic (1-b)={omb:.3f}: sigma8={sigma8_analytic:.5f} S8={S8_analytic:.5f} (from 0.706/(1-b)^0.35)")
        # Compare with interpolated solution
        sol = step5_results[f"{omb:.3f}"]
        if sol["sigma8"] is not None:
            diff = sol["sigma8"] - sigma8_analytic
            diff_S8 = sol["S8"] - S8_analytic
            print(f"    Interpolated sigma8={sol['sigma8']:.5f} diff {diff:+.5f} ({diff/sigma8_analytic*100:+.2f}%) S8 diff {diff_S8:+.5f}")
        analytic_results[f"{omb:.3f}"] = {
            "one_minus_b": float(omb),
            "sigma8_analytic": float(sigma8_analytic),
            "S8_analytic": float(S8_analytic),
            "sigma8_interp": sol["sigma8"],
            "S8_interp": sol["S8"],
            "diff_sigma8": float(sol["sigma8"] - sigma8_analytic) if sol["sigma8"] is not None else None,
            "diff_S8": float(sol["S8"] - S8_analytic) if sol["S8"] is not None else None,
        }
    # At sigma8=0.811
    omb_analytic_at_0p811 = (ANALYTIC_NORM / sigma8_ref) ** (1 / 0.35)
    S8_analytic_at_0p811 = sigma8_ref * S8_FACTOR
    print(f"  At sigma8=0.811: analytic (1-b)={(ANALYTIC_NORM/sigma8_ref)**(1/0.35):.5f} vs interpolated {step6_result['one_minus_b']:.5f} if available")
    print(f"    S8_analytic={S8_analytic_at_0p811:.5f}")
    analytic_results["sigma8_0.811"] = {
        "sigma8": float(sigma8_ref),
        "one_minus_b_analytic": float(omb_analytic_at_0p811),
        "one_minus_b_interp": step6_result["one_minus_b"],
        "S8_analytic": float(S8_analytic_at_0p811),
        "S8_interp": step6_result["S8"],
        "diff_omb": float(step6_result["one_minus_b"] - omb_analytic_at_0p811) if step6_result["one_minus_b"] is not None else None,
    }

    # ==============================================================
    # 10. Save JSON and CSV outputs, plus two PNG plots
    # ==============================================================
    print("\n" + "=" * 78)
    print("10. Saving outputs")
    print("=" * 78)

    # Build summary dict
    summary: Dict[str, Any] = {
        "task": "D22 PSZ2 N_pred grid interpolation fix and S8 marginalisation",
        "GRID_CSV": str(grid_path.resolve()),
        "CODE_FILE": str(code_path.resolve()),
        "outdir": str(outdir.resolve()),
        "columns": list(df.columns),
        "shape": [int(s) for s in df.shape],
        "unique_one_minus_b": sorted([float(v) for v in df[col_x].unique()]),
        "unique_sigma8": sorted([float(v) for v in df[col_y].unique()]),
        "grid_axes": {"x_(1-b)": x_vals.tolist(), "y_sigma8": y_vals.tolist(), "Z_shape": [int(s) for s in Z.shape]},
        "interpolator": {"x": "(1-b)", "y": "sigma8", "z": "N_pred", "method": "linear", "bounds_error": False, "fill_value": None},
        "test_at_1b_0.80": results_step4,
        "sigma8_where_N492": step5_results,
        "one_minus_b_where_N492_at_sigma8_0.811": step6_result,
        "interpolation_validation": step7_result,
        "marginalisation": {
            "N_obs": N_OBS,
            "sigma8_grid": {"min": float(sigma8_fine.min()), "max": float(sigma8_fine.max()), "n": len(sigma8_fine)},
            "one_minus_b_grid": {"min": float(omb_grid.min()), "max": float(omb_grid.max()), "n": len(omb_grid)},
            "method": "p(sigma8)=∫ Gaussian(1-b|mean,std) * Poisson(N_obs|N_pred(1-b,sigma8)) d(1-b), trapezoid 500 pts, posterior normalised ∫p(sigma8)dsigma8=1",
            "priors": marginal_results,
        },
        "analytic_comparison": {
            "relation": "sigma8*(1-b)^0.35=0.706",
            "S8_factor": float(S8_FACTOR),
            "Omega_m": OMEGA_M,
            "results": analytic_results,
        },
        "provenance": {
            "grid_csv_source": "ramp_cosmo_novel.grid_npred via converge_npred.compute_Npred with Planck 2015 XXIV Y-M, Tinker08 500c, MMF3 cosmology completeness q>6",
            "grid_generation": "python -m ramp_cosmo_novel.grid_npred --out <dir> (Y*=1e-4*10^-0.19, sigma_lnY=0.127, Omega_sky=26814 deg2, N_M=100,N_z=60)",
            "interpolation_fix": "Pivot corrected to x=(1-b), y=sigma8; previous bug swapped axes or mis-ordered leading to null at 0.80",
            "marginalisation_method": "Gaussian prior × Poisson likelihood, numerical integration 500 pts in (1-b) 0.3-1.2, 300 pts sigma8 0.60-0.95",
        },
        "inputs": {"grid_csv": str(grid_path.resolve()), "code_file": str(code_path.resolve())},
        "outputs": {
            "d22_fix_results.json": str((outdir / "d22_fix_results.json").resolve()),
            "d22_marginalized_posterior.csv": str((outdir / "d22_marginalized_posterior.csv").resolve()),
            "d22_npred_interpolation.csv": str((outdir / "d22_npred_interpolation.csv").resolve()),
            "d22_npred_interpolation.png": str((outdir / "d22_npred_interpolation.png").resolve()),
            "d22_marginalized_posterior.png": str((outdir / "d22_marginalized_posterior.png").resolve()),
        },
    }

    # Save JSON
    json_path = outdir / "d22_fix_results.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"Saved JSON: {json_path}")

    # Save CSV outputs
    # Interpolated test table
    interp_df = pd.DataFrame(results_step4)
    # Also include the three fixed points
    for omb_str, v in step5_results.items():
        interp_df = pd.concat(
            [
                interp_df,
                pd.DataFrame(
                    [{"one_minus_b": v["one_minus_b"], "sigma8": v["sigma8"], "N_pred": N_OBS, "note": f"solution for (1-b)={omb_str}"}]
                ),
            ],
            ignore_index=True,
        )
    interp_csv = outdir / "d22_npred_interpolation.csv"
    interp_df.to_csv(interp_csv, index=False)
    print(f"Saved CSV: {interp_csv}")

    # Marginalized posterior CSV: sigma8, S8, posterior for each prior
    post_rows = []
    # Use first prior's grid as reference (same sigma8 grid for both)
    for i, s8 in enumerate(sigma8_fine):
        row = {"sigma8": float(s8), "S8": float(s8 * S8_FACTOR)}
        for prior_label in marginal_results:
            post = marginal_results[prior_label]["posterior_sigma8"][i]
            row[f"posterior_{prior_label}"] = float(post)
            # Also S8 posterior density (same shape shifted)
            # Not needed separate column
        post_rows.append(row)
    post_df = pd.DataFrame(post_rows)
    post_csv = outdir / "d22_marginalized_posterior.csv"
    post_df.to_csv(post_csv, index=False)
    print(f"Saved CSV: {post_csv}")

    # Also save a summary CSV for the table of sigma8/S8 per prior
    # (included in JSON but also as separate for convenience)
    summary_rows = []
    for prior_label, vals in marginal_results.items():
        summary_rows.append(
            {
                "prior": prior_label,
                "prior_mean": vals["prior_mean"],
                "prior_std": vals["prior_std"],
                "sigma8_mean": vals["sigma8_mean"],
                "sigma8_median": vals["sigma8_median"],
                "sigma8_p16": vals["sigma8_p16"],
                "sigma8_p84": vals["sigma8_p84"],
                "sigma8_std": vals["sigma8_std"],
                "S8_mean": vals["S8_mean"],
                "S8_median": vals["S8_median"],
                "S8_p16": vals["S8_p16"],
                "S8_p84": vals["S8_p84"],
                "S8_std": vals["S8_std"],
            }
        )
    summary_csv = outdir / "d22_summary_table.csv"
    pd.DataFrame(summary_rows).to_csv(summary_csv, index=False)
    print(f"Saved CSV: {summary_csv}")
    summary["outputs"]["d22_summary_table.csv"] = str(summary_csv.resolve())

    # ------------------------------------------------------------------
    # PNG Plot 1: N_pred interpolation slices
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Left: N_pred vs sigma8 at fixed (1-b)
    ax = axes[0]
    for omb in [0.68, 0.75, 0.80, 0.834, 0.85, 0.90]:
        s_grid = np.linspace(0.60, 0.95, 100)
        N_grid = [float(interp(np.array([[omb, s]]))[0]) for s in s_grid]
        ax.plot(s_grid, N_grid, label=f"(1-b)={omb:.3f}")
    ax.axhline(N_OBS, color="k", ls="--", lw=1.5, label=f"N_obs={N_OBS}")
    # Mark solutions
    for omb_str, v in step5_results.items():
        if v["sigma8"] is not None:
            ax.plot(v["sigma8"], N_OBS, "o", ms=8, zorder=5)
            ax.annotate(
                f"({omb_str},{v['sigma8']:.3f})",
                (v["sigma8"], N_OBS),
                textcoords="offset points",
                xytext=(5, 8),
                fontsize=7,
                ha="left",
            )
    ax.set_xlabel(r"$\sigma_8$")
    ax.set_ylabel(r"$N_{\rm pred}$")
    ax.set_title(r"$N_{\rm pred}$ vs $\sigma_8$ at fixed $(1-b)$")
    ax.set_xlim(0.60, 0.95)
    ax.set_ylim(0, 1200)
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.3)

    # Right: N_pred vs (1-b) at fixed sigma8
    ax2 = axes[1]
    for s8 in [0.70, 0.75, 0.811, 0.82, 0.85]:
        omb_grid_plot = np.linspace(0.45, 1.05, 100)
        N_grid = [float(interp(np.array([[omb, s8]]))[0]) for omb in omb_grid_plot]
        ax2.plot(omb_grid_plot, N_grid, label=f"sigma8={s8:.3f}")
    ax2.axhline(N_OBS, color="k", ls="--", lw=1.5, label=f"N_obs={N_OBS}")
    if step6_result["one_minus_b"] is not None:
        ax2.plot(step6_result["one_minus_b"], N_OBS, "ro", ms=8, label=f"sol (1-b)={step6_result['one_minus_b']:.3f}")
    ax2.set_xlabel(r"$(1-b)$")
    ax2.set_ylabel(r"$N_{\rm pred}$")
    ax2.set_title(r"$N_{\rm pred}$ vs $(1-b)$ at fixed $\sigma_8$")
    ax2.set_xlim(0.45, 1.05)
    ax2.set_ylim(0, 1200)
    ax2.legend(fontsize=8, loc="upper left")
    ax2.grid(alpha=0.3)

    plt.suptitle("D22: N_pred grid interpolation fix (RegularGridInterpolator linear, fill_value=None)", fontsize=11)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plot1_path = outdir / "d22_npred_interpolation.png"
    plt.savefig(plot1_path, dpi=150)
    plt.close()
    print(f"Saved PNG: {plot1_path}")

    # ------------------------------------------------------------------
    # PNG Plot 2: Marginalized posterior
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 1, figsize=(8, 8), sharex=True)

    # Top: p(sigma8)
    ax = axes[0]
    for prior_label, vals in marginal_results.items():
        ax.plot(sigma8_fine, vals["posterior_sigma8"], label=f"prior {vals['prior_mean']:.3f}±{vals['prior_std']:.3f} ({prior_label})")
        # Mark mean/median
        ax.axvline(vals["sigma8_mean"], color=ax.lines[-1].get_color(), ls="--", lw=1)
        ax.axvline(vals["sigma8_median"], color=ax.lines[-1].get_color(), ls=":", lw=1)
    ax.set_ylabel(r"$p(\sigma_8)$")
    ax.set_title(r"Marginalized $p(\sigma_8) = \int \mathcal{N}(1-b) \, {\rm Poisson}(492|N_{\rm pred}) \, d(1-b)$")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    ax.set_xlim(0.60, 0.95)

    # Annotate stats
    txt = ""
    for prior_label, vals in marginal_results.items():
        txt += f"{prior_label}: mean {vals['sigma8_mean']:.3f}±{vals['sigma8_std']:.3f} med {vals['sigma8_median']:.3f} [{vals['sigma8_p16']:.3f},{vals['sigma8_p84']:.3f}]\n"
    ax.text(0.02, 0.95, txt, transform=ax.transAxes, fontsize=7, va="top", ha="left", bbox=dict(boxstyle="round", fc="white", alpha=0.8))

    # Bottom: p(S8)
    ax2 = axes[1]
    for prior_label, vals in marginal_results.items():
        # S8 = sigma8*S8_FACTOR, posterior density scaled
        # Use S8_fine = sigma8_fine*S8_FACTOR, post_S8 = post_sigma8 / S8_FACTOR (Jacobian)
        S8_fine = np.array(vals["S8_grid"])
        post_S8 = np.array(vals["posterior_S8"])
        ax2.plot(S8_fine, post_S8, label=f"prior {vals['prior_mean']:.3f}±{vals['prior_std']:.3f} ({prior_label})")
        ax2.axvline(vals["S8_mean"], color=ax2.lines[-1].get_color(), ls="--", lw=1)
        ax2.axvline(vals["S8_median"], color=ax2.lines[-1].get_color(), ls=":", lw=1)
    # Overlay analytic lines for fixed (1-b) points
    for omb, vals in analytic_results.items():
        if omb == "sigma8_0.811":
            continue
        S8_a = vals["S8_analytic"]
        ax2.axvline(S8_a, color="gray", ls="-.", lw=0.8, alpha=0.7)
        ax2.text(S8_a, ax2.get_ylim()[1] * 0.9 if ax2.get_ylim()[1] != 1 else 0.9, f"analytic\n{omb}", fontsize=6, ha="center", va="top", color="gray", rotation=0)

    ax2.set_xlabel(r"$S_8 = \sigma_8 \sqrt{\Omega_m/0.3}$  ($\Omega_m=0.315$)")
    ax2.set_ylabel(r"$p(S_8)$")
    ax2.set_title(r"Marginalized $p(S_8)$")
    ax2.legend(fontsize=9)
    ax2.grid(alpha=0.3)

    # Summary text for S8
    txt2 = ""
    for prior_label, vals in marginal_results.items():
        txt2 += f"{prior_label}: S8 mean {vals['S8_mean']:.3f}±{vals['S8_std']:.3f} med {vals['S8_median']:.3f} [{vals['S8_p16']:.3f},{vals['S8_p84']:.3f}]\n"
    ax2.text(0.02, 0.95, txt2, transform=ax2.transAxes, fontsize=7, va="top", ha="left", bbox=dict(boxstyle="round", fc="white", alpha=0.8))

    plt.tight_layout()
    plot2_path = outdir / "d22_marginalized_posterior.png"
    plt.savefig(plot2_path, dpi=150)
    plt.close()
    print(f"Saved PNG: {plot2_path}")

    # Print final summary
    print("\n" + "=" * 78)
    print("D22 FIX SUMMARY")
    print("=" * 78)
    print(json.dumps({k: v for k, v in summary.items() if k not in ["marginalisation", "analytic_comparison"]}, indent=2))
    print("\nMarginalised sigma8/S8:")
    for prior_label, vals in marginal_results.items():
        print(
            f"  {prior_label}: sigma8={vals['sigma8_mean']:.4f}±{vals['sigma8_std']:.4f} median {vals['sigma8_median']:.4f} [{vals['sigma8_p16']:.4f},{vals['sigma8_p84']:.4f}]"
        )
        print(
            f"            S8={vals['S8_mean']:.4f}±{vals['S8_std']:.4f} median {vals['S8_median']:.4f} [{vals['S8_p16']:.4f},{vals['S8_p84']:.4f}]"
        )

    logger.info("Done. Outputs in %s", outdir.resolve())
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="D22: PSZ2 N_pred grid interpolation fix and S8 marginalisation")
    parser.add_argument("--out", type=str, default=DEFAULT_OUTPUT_DIR, help="Output directory (default: OUTPUT_DIR)")
    parser.add_argument("--grid-csv", type=str, default=None, help="Path to npred_grid.csv (default: <out>/npred_grid.csv or package data)")
    parser.add_argument("--code-file", type=str, default=None, help="Path to converge_npred.py (for provenance)")
    parser.add_argument("--fetch", action="store_true", help="Fetch mode stub (regenerate inputs via hep_tools if available)")
    args = parser.parse_args()

    if args.fetch:
        try:
            from hep_tools import call as hep_call  # noqa: F401

            print("Fetch mode: inputs are grid_npred products; use python -m ramp_cosmo_novel.grid_npred --out <dir> --fetch to regenerate")
        except Exception:
            pass

    main(out=args.out, grid_csv=args.grid_csv, code_file=args.code_file)
