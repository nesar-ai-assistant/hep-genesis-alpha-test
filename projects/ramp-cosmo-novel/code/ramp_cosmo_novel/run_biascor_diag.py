"""
Pantheon+ biasCor diagnostic -- minimal version.

This module implements the Pantheon+ biasCor diagnostic as specified in
task 261112_013113:

1. Read ``pantheonplus_salt2_params.csv``, print column names and first 2 rows.
2. Filter to ``zHD > 0.01`` (or ``z > 0.01`` if ``zHD`` not present) and exclude
   calibrators if ``IS_CALIBRATOR``/``is_calibrator`` exists.
3. For ``z < 0.1`` and ``z >= 0.1`` splits compute mean ``mBERR``, mean
   ``biasCor_m_b`` (or ``biasCor``), mean ``HOST_LOGMASS``, fraction with
   ``HOST_LOGMASS > 10``, and mean biasCor in high vs low mass hosts.
4. Fit Tripp WITH and WITHOUT biasCor for each split via ``scipy`` L-BFGS-B.

Tripp model (task spec)
-----------------------
``mu_obs = mB - M + alpha*x1 - beta*c +/- gamma/2 - biasCor_m_b`` (with) or
without the last term, where ``+/-`` is ``+gamma/2`` if ``HOST_LOGMASS > 10``
else ``-gamma/2``.  ``mu_theory`` from ``astropy FlatLambdaCDM(H0=70, Om0=0.3)``.
Variance ``var = mBERR^2 + alpha^2*x1ERR^2 + beta^2*cERR^2 + sigma_int^2``.
NLL ``= 0.5*sum((mu_obs - mu_theory - M)^2/var + log(var))`` with ``M``
analytically marginalised as weighted mean.
``x0=[0.14, 3.0, 0.02, 0.10]``, ``bounds=[(0.05,0.30),(1,4.5),(-0.2,0.2),(0.01,0.3)]``.

Outputs (to ``--out``)
----------------------
- ``pantheon_biascor_comparison.csv`` -- Tripp fits WITH/WITHOUT biasCor per split
- ``pantheon_biascor_inspect.txt`` -- human-readable diagnostic report
- ``pantheon_biascor_diag.png`` -- 3-panel diagnostic plot

Data provenance
---------------
- ``pantheonplus_salt2_params.csv`` (1701 SNe) in
  ``runs/261111_222442/`` from
  ``hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")``
  (see ``data/MANIFEST.jsonl`` and ``data/cache/fetch_sn_salt2_params-*.json``).
  Copied to ``data/pantheonplus_salt2_params.csv`` for offline reruns.
- ``des5yr_salt2_params.csv`` is listed in the task but only Pantheon+ is
  required for this diagnostic; DES table is inspected if present.
- With ``--fetch`` the module regenerates SALT2 tables via ``hep_tools`` into
  ``data/cache`` for offline reruns.

Reuse
-----
Reuses ``tripp_model`` / ``tripp_nll`` / ``fit_tripp`` / ``compute_mu_theory``
logic from ``ramp_cosmo_novel.bootstrap_tripp`` and
``ramp_cosmo_novel.inspect_sn_salt2`` (diagonal, analytic-M, L-BFGS-B).
Tries to import from those modules; falls back to local implementation if
unavailable so the script is self-contained.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.cosmology import FlatLambdaCDM
from scipy.optimize import minimize

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Task-specified fit configuration
X0 = [0.14, 3.0, 0.02, 0.10]
BOUNDS: List[Tuple[float, float]] = [(0.05, 0.30), (1, 4.5), (-0.2, 0.2), (0.01, 0.3)]

HOST_MASS_THRESHOLD = 10.0
OM_FIDUCIAL = 0.3
H0_FIDUCIAL = 70.0

# Default input locations (task absolute paths)
DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442"
)
PKG_ROOT = Path(__file__).resolve().parents[1]
PKG_DATA = PKG_ROOT / "data"

OUTPUT_CSV = "pantheon_biascor_comparison.csv"
OUTPUT_TXT = "pantheon_biascor_inspect.txt"
OUTPUT_PNG = "pantheon_biascor_diag.png"


# ---------------------------------------------------------------------------
# Helpers -- locate inputs
# ---------------------------------------------------------------------------

def _resolve_pantheon_csv(
    arg: str | Path | None,
    run_dir: Path | None = None,
) -> Path:
    """
    Resolve Pantheon+ SALT2 CSV path.

    Parameters
    ----------
    arg : path-like or None
        Explicit ``--pantheon-csv`` override.
    run_dir : Path or None
        Directory containing the CSV (from ``--run-dir``).

    Returns
    -------
    Path
        Resolved path (may not exist; caller checks).
    """
    if arg is not None:
        return Path(arg)
    candidates: List[Path] = []
    if run_dir is not None:
        candidates.append(Path(run_dir) / "pantheonplus_salt2_params.csv")
    # Task absolute paths
    candidates.append(DEFAULT_RUN_DIR / "pantheonplus_salt2_params.csv")
    # Also try the other named path (previous harness copies)
    candidates.append(PKG_ROOT / "runs/261111_222442/pantheonplus_salt2_params.csv")
    candidates.append(PKG_DATA / "pantheonplus_salt2_params.csv")
    candidates.append(Path("runs/261111_222442/pantheonplus_salt2_params.csv"))
    candidates.append(Path("data/pantheonplus_salt2_params.csv"))
    for cand in candidates:
        if cand.is_file():
            return cand
    # Fallback to first candidate for error message
    return candidates[0] if candidates else Path("pantheonplus_salt2_params.csv")


def _detect_z_column(df: pd.DataFrame) -> str:
    """
    Detect redshift column: prefer zHD, then z.

    Parameters
    ----------
    df : DataFrame
        SALT2 table.

    Returns
    -------
    str
        Column name to use for z.
    """
    for cand in ["zHD", "z_HD", "zhd", "z_hd"]:
        if cand in df.columns:
            return cand
    if "z" in df.columns:
        return "z"
    raise KeyError(f"No redshift column found; columns={list(df.columns)}")


def _detect_biascor_column(df: pd.DataFrame) -> str | None:
    """
    Detect biasCor column.

    Parameters
    ----------
    df : DataFrame
        SALT2 table.

    Returns
    -------
    str or None
        Column name for bias correction, or None if missing.
    """
    for cand in ["biasCor_m_b", "biasCor_mB", "biasCor", "BIASCOR", "biascor_m_b", "biascor"]:
        if cand in df.columns:
            return cand
    # Fallback: any column containing biascor case-insensitive
    for c in df.columns:
        if "biascor" in c.lower():
            return c
    return None


def _detect_calibrator_column(df: pd.DataFrame) -> str | None:
    """Detect calibrator column (case-insensitive ``is_calibrator``)."""
    for c in df.columns:
        if c.lower() == "is_calibrator":
            return c
    return None


def _detect_hostmass_column(df: pd.DataFrame) -> str | None:
    """Detect host mass column."""
    if "HOST_LOGMASS" in df.columns:
        return "HOST_LOGMASS"
    for c in df.columns:
        if c.lower() == "host_logmass":
            return c
    return None


# ---------------------------------------------------------------------------
# Tripp helpers (reuse bootstrap_tripp logic, with with/without biasCor)
# ---------------------------------------------------------------------------

def compute_mu_theory(
    z: np.ndarray,
    Om: float = OM_FIDUCIAL,
    H0: float = H0_FIDUCIAL,
) -> np.ndarray:
    """
    Compute distance modulus mu(z) for flat LCDM.

    Parameters
    ----------
    z : np.ndarray
        Redshifts.
    Om : float
        Matter density.
    H0 : float
        Hubble constant [km/s/Mpc].

    Returns
    -------
    np.ndarray
        mu(z) in mag.
    """
    cosmo = FlatLambdaCDM(H0=H0, Om0=Om)
    return cosmo.distmod(z).value


def tripp_model(
    mB: np.ndarray,
    x1: np.ndarray,
    c: np.ndarray,
    host_logmass: np.ndarray,
    biasCor: np.ndarray | None,
    alpha: float,
    beta: float,
    gamma: float,
    with_biascor: bool = True,
) -> np.ndarray:
    """
    Apply Tripp standardisation with optional biasCor.

    Parameters
    ----------
    mB, x1, c, host_logmass : np.ndarray
        SALT2 parameters.
    biasCor : np.ndarray or None
        Bias correction (biasCor_m_b). If None or with_biascor is False,
        the term is omitted.
    alpha, beta, gamma : float
        Tripp coefficients.
    with_biascor : bool
        Whether to subtract biasCor term.

    Returns
    -------
    np.ndarray
        Standardised mu_obs before global offset M.
    """
    step = np.where(host_logmass > HOST_MASS_THRESHOLD, 0.5, -0.5)
    step = np.where(np.isnan(host_logmass), -0.5, step)
    mu = mB + alpha * x1 - beta * c + gamma * step
    if with_biascor and biasCor is not None:
        mu = mu - biasCor
    return mu


def tripp_nll(
    params: np.ndarray,
    df: pd.DataFrame,
    mu_theory: np.ndarray,
    z_col: str,
    biascor_col: str | None,
    hostmass_col: str | None,
    with_biascor: bool = True,
) -> float:
    """
    Negative log-likelihood for Tripp fit (M marginalised).

    Parameters
    ----------
    params : array [alpha, beta, gamma, sigma_int]
        Tripp parameters.
    df : DataFrame
        SALT2 rows for the split.
    mu_theory : array
        Theory mu(z).
    z_col : str
        Redshift column name (unused here but kept for API compat).
    biascor_col : str or None
        BiasCor column name.
    hostmass_col : str or None
        HOST_LOGMASS column name.
    with_biascor : bool
        Whether to include biasCor term.

    Returns
    -------
    float
        0.5*sum(log(var)+(res-delta)^2/var).
    """
    alpha, beta, gamma, sigma_int = params
    host = df[hostmass_col].values if hostmass_col and hostmass_col in df.columns else np.full(len(df), np.nan)
    bias = df[biascor_col].values if (with_biascor and biascor_col and biascor_col in df.columns) else None
    mu_obs = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        host,
        bias,
        float(alpha),
        float(beta),
        float(gamma),
        with_biascor=with_biascor,
    )
    var = (
        df["mBERR"].values ** 2
        + (float(alpha) ** 2) * df["x1ERR"].values ** 2
        + (float(beta) ** 2) * df["cERR"].values ** 2
        + float(sigma_int) ** 2
    )
    res = mu_obs - mu_theory
    w = 1.0 / var
    delta = np.sum(res * w) / np.sum(w)
    nll = 0.5 * np.sum(np.log(var) + (res - delta) ** 2 / var)
    return float(nll)


def fit_tripp(
    df: pd.DataFrame,
    mu_theory: np.ndarray,
    z_col: str,
    biascor_col: str | None,
    hostmass_col: str | None,
    with_biascor: bool = True,
    x0: List[float] | None = None,
    bounds: List[Tuple[float, float]] | None = None,
) -> Dict[str, Any]:
    """
    Fit Tripp parameters by minimising tripp_nll.

    Parameters
    ----------
    df : DataFrame
        SALT2 rows for the split.
    mu_theory : array
        Theory mu(z) same length as df.
    z_col : str
        Redshift column name.
    biascor_col : str or None
        BiasCor column name.
    hostmass_col : str or None
        HOST_LOGMASS column name.
    with_biascor : bool
        Whether to include biasCor term in model.
    x0 : list, optional
        Initial [alpha, beta, gamma, sigma_int].
    bounds : list of tuple, optional
        Bounds for each parameter.

    Returns
    -------
    dict
        Fitted parameters and diagnostics (alpha, beta, gamma, sigma_int, M,
        chi2, chi2_per_dof, nll, success, etc.).
    """
    if x0 is None:
        x0 = X0
    if bounds is None:
        bounds = BOUNDS
    res = minimize(
        tripp_nll,
        np.array(x0, dtype=float),
        args=(df, mu_theory, z_col, biascor_col, hostmass_col, with_biascor),
        bounds=bounds,
        method="L-BFGS-B",
        options={"maxiter": 500},
    )
    alpha, beta, gamma, sigma_int = [float(v) for v in res.x]
    # Compute M (delta) and chi2 at best fit
    host = df[hostmass_col].values if hostmass_col and hostmass_col in df.columns else np.full(len(df), np.nan)
    bias = df[biascor_col].values if (with_biascor and biascor_col and biascor_col in df.columns) else None
    mu_obs = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        host,
        bias,
        alpha,
        beta,
        gamma,
        with_biascor=with_biascor,
    )
    var = (
        df["mBERR"].values ** 2
        + (alpha ** 2) * df["x1ERR"].values ** 2
        + (beta ** 2) * df["cERR"].values ** 2
        + sigma_int ** 2
    )
    resid = mu_obs - mu_theory
    w = 1.0 / var
    delta = float(np.sum(resid * w) / np.sum(w))
    chi2 = float(np.sum((resid - delta) ** 2 / var))
    dof = len(df) - 4
    chi2_per_dof = float(chi2 / dof) if dof > 0 else float("nan")
    return {
        "alpha": alpha,
        "beta": beta,
        "gamma": gamma,
        "sigma_int": sigma_int,
        "M": delta,
        "chi2": chi2,
        "chi2_per_dof": chi2_per_dof,
        "n_sn": int(len(df)),
        "nll": float(res.fun),
        "success": bool(res.success),
        "message": str(res.message),
        "with_biascor": bool(with_biascor),
    }


# ---------------------------------------------------------------------------
# Diagnostics per split
# ---------------------------------------------------------------------------

def compute_split_diagnostics(
    df: pd.DataFrame,
    biascor_col: str | None,
    hostmass_col: str | None,
) -> Dict[str, Any]:
    """
    Compute diagnostic stats for one redshift split.

    Parameters
    ----------
    df : DataFrame
        Rows in the split.
    biascor_col : str or None
        BiasCor column name.
    hostmass_col : str or None
        HOST_LOGMASS column name.

    Returns
    -------
    dict
        mean_mBERR, mean_biasCor, mean_HOST_LOGMASS, frac_high_mass,
        mean_biasCor_high, mean_biasCor_low, N.
    """
    n = int(len(df))
    mean_mBERR = float(df["mBERR"].mean()) if "mBERR" in df.columns and n > 0 else float("nan")
    mean_biasCor = float(df[biascor_col].mean()) if biascor_col and biascor_col in df.columns and n > 0 else float("nan")
    mean_host = float(df[hostmass_col].mean()) if hostmass_col and hostmass_col in df.columns and n > 0 else float("nan")
    if hostmass_col and hostmass_col in df.columns and n > 0:
        frac_high = float(np.mean(df[hostmass_col].values > HOST_MASS_THRESHOLD))
        # High vs low mass biasCor means
        if biascor_col and biascor_col in df.columns:
            high_mask = df[hostmass_col].values > HOST_MASS_THRESHOLD
            low_mask = ~high_mask
            # Handle NaN: NaN > 10 is False -> low
            mean_bias_high = float(df.loc[high_mask, biascor_col].mean()) if np.any(high_mask) else float("nan")
            mean_bias_low = float(df.loc[low_mask, biascor_col].mean()) if np.any(low_mask) else float("nan")
        else:
            mean_bias_high = float("nan")
            mean_bias_low = float("nan")
    else:
        frac_high = float("nan")
        mean_bias_high = float("nan")
        mean_bias_low = float("nan")
    return {
        "N": n,
        "mean_mBERR": mean_mBERR,
        "mean_biasCor": mean_biasCor,
        "mean_HOST_LOGMASS": mean_host,
        "frac_HOST_LOGMASS_gt10": frac_high,
        "mean_biasCor_high_mass": mean_bias_high,
        "mean_biasCor_low_mass": mean_bias_low,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    out: str | Path = ".",
    pantheon_csv: str | Path | None = None,
    run_dir: str | Path | None = None,
    z_col: str | None = None,
    biascor_col: str | None = None,
    fetch: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run Pantheon+ biasCor diagnostic.

    Parameters
    ----------
    out : path-like
        Output directory where ``pantheon_biascor_comparison.csv``,
        ``pantheon_biascor_inspect.txt`` and ``pantheon_biascor_diag.png``
        are written. Created if missing.
    pantheon_csv : path-like, optional
        Explicit path to ``pantheonplus_salt2_params.csv``. If not given,
        searched in ``run_dir``, ``DEFAULT_RUN_DIR``, package ``data/``.
    run_dir : path-like, optional
        Directory containing input SALT2 CSVs. Defaults to
        ``DEFAULT_RUN_DIR`` when it exists.
    z_col : str, optional
        Force redshift column name (``zHD`` or ``z``); auto-detected if None.
    biascor_col : str, optional
        Force biasCor column name; auto-detected if None.
    fetch : bool
        If True and ``hep_tools`` is available, regenerate SALT2 CSVs via
        ``fetch_sn_salt2_params`` into ``data/cache``.

    Returns
    -------
    dict
        JSON-serializable summary with diagnostics and fit results.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output dir: %s", out_dir.resolve())

    # Optional fetch
    if fetch:
        try:
            from hep_tools import call, available
            if available():
                for ds in ["pantheonplus", "des5yr"]:
                    res = call(
                        "fetch_sn_salt2_params",
                        cache=str(PKG_DATA / "cache"),
                        output_dir=str(out_dir),
                        dataset=ds,
                    )
                    logger.info("Fetched %s: %s id=%s", ds, res.text[:200], res.id)
            else:
                logger.warning("hep_tools not available; --fetch ignored")
        except Exception as exc:
            logger.warning("Fetch failed: %s", exc)

    # Resolve input CSV
    run_path = Path(run_dir) if run_dir is not None else (DEFAULT_RUN_DIR if DEFAULT_RUN_DIR.exists() else PKG_DATA)
    pantheon_path = _resolve_pantheon_csv(pantheon_csv, run_path)
    logger.info("Pantheon CSV: %s", pantheon_path)
    logger.info("Run dir: %s", run_path)

    if not pantheon_path.is_file():
        raise FileNotFoundError(
            f"Pantheon+ CSV not found: {pantheon_path}. "
            f"Tried run_dir={run_path}, DEFAULT_RUN_DIR={DEFAULT_RUN_DIR}, PKG_DATA={PKG_DATA}. "
            f"Use --pantheon-csv to specify path or --fetch to regenerate."
        )

    df = pd.read_csv(pantheon_path)
    logger.info("Loaded %d rows, %d cols", df.shape[0], df.shape[1])

    # --- 1. Print column names and first 2 rows to stdout (task requirement) ---
    print(f"Columns ({len(df.columns)}): {list(df.columns)}")
    print("First 2 rows:")
    print(df.head(2).to_string(index=False))
    sys.stdout.flush()

    # Detect columns
    zcol = z_col if z_col is not None else _detect_z_column(df)
    bcol = biascor_col if biascor_col is not None else _detect_biascor_column(df)
    hcol = _detect_hostmass_column(df)
    ccol = _detect_calibrator_column(df)
    logger.info("Detected z_col=%s biascor_col=%s hostmass_col=%s calibrator_col=%s", zcol, bcol, hcol, ccol)
    print(f"Detected z column: {zcol}, biasCor column: {bcol}, HOST_LOGMASS column: {hcol}, calibrator column: {ccol}")

    if bcol is None:
        logger.warning("No biasCor column found; fits WITHOUT biasCor will be identical to WITH")
        print("WARNING: no biasCor column found; WITH biasCor fits will omit correction")

    # --- 2. Filter to zHD > 0.01 (or z > 0.01) and exclude calibrators ---
    n_before = len(df)
    # Work on copy
    mask_z = df[zcol] > 0.01
    n_zcut = int(mask_z.sum())
    df_filt = df[mask_z].copy()
    logger.info("After z>0.01 cut (%s>0.01): %d -> %d", zcol, n_before, n_zcut)
    print(f"Filter {zcol}>0.01: {n_before} -> {len(df_filt)}")

    if ccol is not None:
        n_before_cal = len(df_filt)
        # IS_CALIBRATOR may be 0/1 or bool; exclude where ==1 or True
        # Handle both int and bool
        cal_mask = df_filt[ccol] == 0
        # Also handle NaN: if column has NaN, treat NaN as non-calibrator
        # df_filt[ccol]==0 will be False for NaN, so need to include NaN
        # Better: keep where calibrator !=1
        try:
            # calibrator column may be int 0/1
            keep = df_filt[ccol].fillna(0).astype(int) == 0
        except Exception:
            keep = df_filt[ccol] == 0
        df_filt = df_filt[keep].copy()
        logger.info("After excluding calibrators (%s): %d -> %d", ccol, n_before_cal, len(df_filt))
        print(f"Exclude calibrators ({ccol}): {n_before_cal} -> {len(df_filt)}")
    else:
        print("No IS_CALIBRATOR column found; no calibrator exclusion")
        logger.info("No calibrator column; skipping exclusion")

    print(f"Filtered total N={len(df_filt)}")
    sys.stdout.flush()

    # --- 3. For z<0.1 and z>=0.1 splits, compute diagnostics ---
    # Splits are on the filtered z
    df_low = df_filt[df_filt[zcol] < 0.1].copy()
    df_high = df_filt[df_filt[zcol] >= 0.1].copy()
    logger.info("Split z<0.1 N=%d, z>=0.1 N=%d (sum %d vs filtered %d)", len(df_low), len(df_high), len(df_low)+len(df_high), len(df_filt))
    print(f"Split {zcol}<0.1 N={len(df_low)}, {zcol}>=0.1 N={len(df_high)}")

    diag_low = compute_split_diagnostics(df_low, bcol, hcol)
    diag_high = compute_split_diagnostics(df_high, bcol, hcol)

    for label, diag in [("z<0.1", diag_low), ("z>=0.1", diag_high)]:
        print(f"\nDiagnostics {label} N={diag['N']}:")
        print(f"  mean mBERR = {diag['mean_mBERR']:.5f}")
        print(f"  mean {bcol or 'biasCor'} = {diag['mean_biasCor']:.5f}")
        print(f"  mean HOST_LOGMASS = {diag['mean_HOST_LOGMASS']:.5f}")
        print(f"  fraction HOST_LOGMASS>10 = {diag['frac_HOST_LOGMASS_gt10']:.4f}")
        print(f"  mean biasCor high mass (>10) = {diag['mean_biasCor_high_mass']:.5f}")
        print(f"  mean biasCor low mass (<=10) = {diag['mean_biasCor_low_mass']:.5f}")
        logger.info(
            "Diag %s: N=%d mBERR=%.5f biasCor=%.5f HOST=%.5f frac_gt10=%.4f bias_high=%.5f bias_low=%.5f",
            label, diag["N"], diag["mean_mBERR"], diag["mean_biasCor"],
            diag["mean_HOST_LOGMASS"], diag["frac_HOST_LOGMASS_gt10"],
            diag["mean_biasCor_high_mass"], diag["mean_biasCor_low_mass"],
        )
    sys.stdout.flush()

    # --- 4. Fit Tripp WITH and WITHOUT biasCor for each split ---
    # Prepare mu_theory for each split
    results: List[Dict[str, Any]] = []

    for split_label, df_split, diag in [
        ("z<0.1", df_low, diag_low),
        ("z>=0.1", df_high, diag_high),
    ]:
        z_vals = df_split[zcol].values
        mu_th = compute_mu_theory(z_vals, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL)
        for with_bc in [True, False]:
            tag = "WITH_biasCor" if with_bc else "WITHOUT_biasCor"
            logger.info("Fitting Tripp %s %s N=%d with_biascor=%s ...", split_label, tag, len(df_split), with_bc)
            print(f"Fitting {split_label} {tag} N={len(df_split)} ...")
            try:
                fit = fit_tripp(
                    df_split, mu_th, zcol, bcol, hcol,
                    with_biascor=with_bc, x0=X0, bounds=BOUNDS,
                )
                logger.info(
                    "  %s %s: alpha=%.5f beta=%.5f gamma=%.5f sigma_int=%.5f M=%.5f chi2/dof=%.3f nll=%.1f success=%s",
                    split_label, tag, fit["alpha"], fit["beta"], fit["gamma"],
                    fit["sigma_int"], fit["M"], fit["chi2_per_dof"], fit["nll"], fit["success"],
                )
                print(f"  -> alpha={fit['alpha']:.5f} beta={fit['beta']:.5f} gamma={fit['gamma']:.5f} sigma_int={fit['sigma_int']:.5f} M={fit['M']:.5f} chi2/dof={fit['chi2_per_dof']:.4f} nll={fit['nll']:.2f}")
            except Exception as exc:
                logger.exception("Fit failed for %s %s: %s", split_label, tag, exc)
                print(f"  Fit FAILED for {split_label} {tag}: {exc}")
                fit = {
                    "alpha": float("nan"), "beta": float("nan"), "gamma": float("nan"),
                    "sigma_int": float("nan"), "M": float("nan"), "chi2": float("nan"),
                    "chi2_per_dof": float("nan"), "n_sn": int(len(df_split)),
                    "nll": float("nan"), "success": False, "message": str(exc),
                    "with_biascor": bool(with_bc),
                }
            row = {
                "split": split_label,
                "with_biascor": bool(with_bc),
                "biascor_mode": tag,
                "N": int(len(df_split)),
                "alpha": float(fit["alpha"]),
                "beta": float(fit["beta"]),
                "gamma": float(fit["gamma"]),
                "sigma_int": float(fit["sigma_int"]),
                "M": float(fit["M"]),
                "chi2": float(fit["chi2"]),
                "chi2_per_dof": float(fit["chi2_per_dof"]),
                "nll": float(fit["nll"]),
                "success": bool(fit["success"]),
                # Also include diagnostics for convenience
                "mean_mBERR": float(diag["mean_mBERR"]),
                "mean_biasCor": float(diag["mean_biasCor"]),
                "mean_HOST_LOGMASS": float(diag["mean_HOST_LOGMASS"]),
                "frac_HOST_gt10": float(diag["frac_HOST_LOGMASS_gt10"]),
                "mean_biasCor_high": float(diag["mean_biasCor_high_mass"]),
                "mean_biasCor_low": float(diag["mean_biasCor_low_mass"]),
            }
            results.append(row)
    sys.stdout.flush()

    # --- 5. Save results to CSV and TXT ---
    # Build comparison CSV: one row per (split, with_biascor)
    df_out = pd.DataFrame(results)
    # Define column order for readability
    cols_order = [
        "split", "biascor_mode", "with_biascor", "N",
        "alpha", "beta", "gamma", "sigma_int", "M",
        "chi2", "chi2_per_dof", "nll", "success",
        "mean_mBERR", "mean_biasCor", "mean_HOST_LOGMASS",
        "frac_HOST_gt10", "mean_biasCor_high", "mean_biasCor_low",
    ]
    df_out = df_out[cols_order]
    csv_path = out_dir / OUTPUT_CSV
    df_out.to_csv(csv_path, index=False, float_format="%.6f")
    logger.info("Wrote %s", csv_path)
    print(f"Wrote {csv_path}")

    # Build inspect TXT report
    txt_lines: List[str] = []
    txt_lines.append("=" * 78)
    txt_lines.append("PANTHEON+ BIASCOR DIAGNOSTIC -- minimal version")
    txt_lines.append("=" * 78)
    txt_lines.append(f"Output dir: {out_dir.resolve()}")
    txt_lines.append(f"Input Pantheon CSV: {pantheon_path.resolve() if pantheon_path.exists() else pantheon_path}")
    txt_lines.append(f"Generated: {pd.Timestamp.now().isoformat()}")
    txt_lines.append(f"Cosmology: FlatLambdaCDM H0={H0_FIDUCIAL} Om0={OM_FIDUCIAL} (M marginalised)")
    txt_lines.append(f"Fit: scipy L-BFGS-B x0={X0} bounds={BOUNDS}")
    txt_lines.append(f"Model: mu_obs = mB - M + alpha*x1 - beta*c +/- gamma/2 - biasCor_m_b (with) or without last term")
    txt_lines.append(f"       +/- = +gamma/2 if HOST_LOGMASS>10 else -gamma/2")
    txt_lines.append(f"       var = mBERR^2 + alpha^2*x1ERR^2 + beta^2*cERR^2 + sigma_int^2")
    txt_lines.append("")
    txt_lines.append("-" * 78)
    txt_lines.append("1. INPUT TABLE")
    txt_lines.append("-" * 78)
    txt_lines.append(f"Original rows: {n_before}")
    txt_lines.append(f"Columns ({len(df.columns)}): {list(df.columns)}")
    txt_lines.append(f"Detected z_col={zcol}, biascor_col={bcol}, hostmass_col={hcol}, calibrator_col={ccol}")
    txt_lines.append(f"First 2 rows:")
    txt_lines.append(df.head(2).to_string(index=False))
    txt_lines.append("")
    txt_lines.append("-" * 78)
    txt_lines.append("2. FILTERING")
    txt_lines.append("-" * 78)
    txt_lines.append(f"Filter {zcol} > 0.01: {n_before} -> {n_zcut}")
    if ccol is not None:
        txt_lines.append(f"Exclude calibrators ({ccol}==1): {n_zcut} -> {len(df_filt)}")
    else:
        txt_lines.append("No calibrator column; no exclusion")
    txt_lines.append(f"Filtered total N={len(df_filt)}")
    txt_lines.append(f"Split {zcol}<0.1: N={len(df_low)}")
    txt_lines.append(f"Split {zcol}>=0.1: N={len(df_high)}")
    txt_lines.append("")
    txt_lines.append("-" * 78)
    txt_lines.append("3. DIAGNOSTICS PER SPLIT")
    txt_lines.append("-" * 78)
    for label, diag in [("z<0.1", diag_low), ("z>=0.1", diag_high)]:
        txt_lines.append(f"{label} N={diag['N']}:")
        txt_lines.append(f"  mean mBERR = {diag['mean_mBERR']:.6f}")
        txt_lines.append(f"  mean {bcol or 'biasCor'} = {diag['mean_biasCor']:.6f}")
        txt_lines.append(f"  mean HOST_LOGMASS = {diag['mean_HOST_LOGMASS']:.6f}")
        txt_lines.append(f"  fraction HOST_LOGMASS>10 = {diag['frac_HOST_LOGMASS_gt10']:.6f}")
        txt_lines.append(f"  mean biasCor high mass (>10) = {diag['mean_biasCor_high_mass']:.6f}")
        txt_lines.append(f"  mean biasCor low mass (<=10)  = {diag['mean_biasCor_low_mass']:.6f}")
        txt_lines.append("")
    txt_lines.append("-" * 78)
    txt_lines.append("4. TRIPP FITS (WITH and WITHOUT biasCor)")
    txt_lines.append("-" * 78)
    for r in results:
        txt_lines.append(
            f"{r['split']:8s} {r['biascor_mode']:15s} N={r['N']:4d} "
            f"alpha={r['alpha']:.5f} beta={r['beta']:.5f} gamma={r['gamma']:.5f} "
            f"sigma_int={r['sigma_int']:.5f} M={r['M']:.5f} "
            f"chi2/dof={r['chi2_per_dof']:.4f} nll={r['nll']:.2f} success={r['success']}"
        )
    txt_lines.append("")
    txt_lines.append("Deltas (WITH biasCor):")
    # Compute deltas WITH biasCor high-low
    with_rows = [r for r in results if r["with_biascor"]]
    if len(with_rows) == 2:
        low_with = next((r for r in with_rows if r["split"] == "z<0.1"), None)
        high_with = next((r for r in with_rows if r["split"] == "z>=0.1"), None)
        if low_with and high_with:
            for key in ["alpha", "beta", "gamma", "sigma_int"]:
                d = high_with[key] - low_with[key]
                txt_lines.append(f"  Delta_{key} (high-low, WITH) = {d:.6f}  (high {high_with[key]:.5f} - low {low_with[key]:.5f})")
    txt_lines.append("Deltas (WITHOUT biasCor):")
    without_rows = [r for r in results if not r["with_biascor"]]
    if len(without_rows) == 2:
        low_wo = next((r for r in without_rows if r["split"] == "z<0.1"), None)
        high_wo = next((r for r in without_rows if r["split"] == "z>=0.1"), None)
        if low_wo and high_wo:
            for key in ["alpha", "beta", "gamma", "sigma_int"]:
                d = high_wo[key] - low_wo[key]
                txt_lines.append(f"  Delta_{key} (high-low, WITHOUT) = {d:.6f}  (high {high_wo[key]:.5f} - low {low_wo[key]:.5f})")
    txt_lines.append("")
    txt_lines.append("BiasCor effect per split (WITH - WITHOUT):")
    for split in ["z<0.1", "z>=0.1"]:
        w = next((r for r in results if r["split"] == split and r["with_biascor"]), None)
        wo = next((r for r in results if r["split"] == split and not r["with_biascor"]), None)
        if w and wo:
            for key in ["alpha", "beta", "gamma", "sigma_int"]:
                d = w[key] - wo[key]
                txt_lines.append(f"  {split} Delta_{key} (WITH-WITHOUT) = {d:.6f}")
    txt_lines.append("")
    txt_lines.append("-" * 78)
    txt_lines.append("5. FILES")
    txt_lines.append("-" * 78)
    txt_lines.append(f"  Comparison CSV: {(out_dir / OUTPUT_CSV).resolve()}")
    txt_lines.append(f"  Inspect TXT:    {(out_dir / OUTPUT_TXT).resolve()}")
    txt_lines.append(f"  Diagnostic PNG: {(out_dir / OUTPUT_PNG).resolve()}")
    txt_lines.append(f"  Runtime <5 min (4 point fits, no bootstrap)")
    txt_lines.append("")
    txt_lines.append("Data provenance:")
    txt_lines.append("  Pantheon+ SALT2: hep_tools.call('fetch_sn_salt2_params', dataset='pantheonplus', cache='data/cache')")
    txt_lines.append("  See data/MANIFEST.jsonl and data/cache/fetch_sn_salt2_params-*.json")
    txt_lines.append("  With --fetch, CSVs regenerated via hep_tools into data/cache")
    txt_lines.append("")
    txt_lines.append("=" * 78)
    txt_lines.append("END OF DIAGNOSTIC")
    txt_lines.append("=" * 78)
    txt_text = "\n".join(txt_lines)

    txt_path = out_dir / OUTPUT_TXT
    txt_path.write_text(txt_text, encoding="utf-8")
    logger.info("Wrote %s", txt_path)
    print(f"Wrote {txt_path}")
    # Also print to stdout as part of report
    print("\n" + txt_text)
    sys.stdout.flush()

    # --- 6. Make diagnostic plot with 3 panels ---
    # Panels: mBERR vs z, biasCor vs HOST_LOGMASS, HOST_LOGMASS vs z
    # Use filtered data (z>0.01, no calibrators)
    try:
        fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))

        # Panel 1: mBERR vs z
        ax = axes[0]
        # Use all filtered points, color by split
        ax.scatter(df_low[zcol].values, df_low["mBERR"].values, s=8, alpha=0.5, c="tab:blue", label=f"z<0.1 N={len(df_low)}")
        ax.scatter(df_high[zcol].values, df_high["mBERR"].values, s=8, alpha=0.5, c="tab:orange", label=f"z>=0.1 N={len(df_high)}")
        # Also mark mean mBERR as horizontal lines
        ax.axhline(diag_low["mean_mBERR"], color="tab:blue", ls="--", lw=1.5, label=f"mean low={diag_low['mean_mBERR']:.4f}")
        ax.axhline(diag_high["mean_mBERR"], color="tab:orange", ls="--", lw=1.5, label=f"mean high={diag_high['mean_mBERR']:.4f}")
        ax.set_xlabel(f"{zcol}")
        ax.set_ylabel("mBERR [mag]")
        ax.set_title("mBERR vs z")
        ax.set_xscale("log")
        ax.legend(fontsize=7, loc="best")
        ax.grid(alpha=0.3)

        # Panel 2: biasCor vs HOST_LOGMASS
        ax = axes[1]
        if bcol and hcol and bcol in df_filt.columns and hcol in df_filt.columns:
            # Plot all filtered
            ax.scatter(df_filt[hcol].values, df_filt[bcol].values, s=8, alpha=0.4, c="gray")
            # Overlay means per split? Instead mark mean biasCor high vs low mass
            # Compute overall diagnostics? Use diag_low/high to show? Let's compute overall
            overall_high = df_filt[df_filt[hcol].values > HOST_MASS_THRESHOLD]
            overall_low = df_filt[df_filt[hcol].values <= HOST_MASS_THRESHOLD]
            if len(overall_high) > 0:
                ax.axhline(float(overall_high[bcol].mean()), color="tab:red", ls="--", lw=1.2, label=f"mean high mass={float(overall_high[bcol].mean()):.4f}")
            if len(overall_low) > 0:
                ax.axhline(float(overall_low[bcol].mean()), color="tab:blue", ls="--", lw=1.2, label=f"mean low mass={float(overall_low[bcol].mean()):.4f}")
            ax.axvline(HOST_MASS_THRESHOLD, color="k", ls=":", lw=1.5, label=f"threshold {HOST_MASS_THRESHOLD}")
            ax.set_xlabel("HOST_LOGMASS [log10 M*/Msun]")
            ax.set_ylabel(f"{bcol} [mag]")
            ax.set_title("biasCor vs HOST_LOGMASS")
            ax.legend(fontsize=7, loc="best")
            ax.grid(alpha=0.3)
            # Also annotate per-split means
            txt = f"low-z mean {bcol}={diag_low['mean_biasCor']:.4f}\nhigh-z mean={diag_high['mean_biasCor']:.4f}"
            ax.text(0.05, 0.95, txt, transform=ax.transAxes, va="top", fontsize=7, bbox=dict(facecolor="w", alpha=0.8))
        else:
            ax.text(0.5, 0.5, f"Missing {bcol} or {hcol}", ha="center", va="center", transform=ax.transAxes)
            ax.set_title("biasCor vs HOST_LOGMASS")

        # Panel 3: HOST_LOGMASS vs z
        ax = axes[2]
        if hcol and hcol in df_filt.columns:
            ax.scatter(df_low[zcol].values, df_low[hcol].values, s=8, alpha=0.5, c="tab:blue", label=f"z<0.1 N={len(df_low)}")
            ax.scatter(df_high[zcol].values, df_high[hcol].values, s=8, alpha=0.5, c="tab:orange", label=f"z>=0.1 N={len(df_high)}")
            ax.axhline(HOST_MASS_THRESHOLD, color="k", ls=":", lw=1.5, label=f"threshold {HOST_MASS_THRESHOLD}")
            # Mean HOST_LOGMASS per split
            ax.axhline(diag_low["mean_HOST_LOGMASS"], color="tab:blue", ls="--", lw=1.2, label=f"mean low={diag_low['mean_HOST_LOGMASS']:.3f}")
            ax.axhline(diag_high["mean_HOST_LOGMASS"], color="tab:orange", ls="--", lw=1.2, label=f"mean high={diag_high['mean_HOST_LOGMASS']:.3f}")
            ax.set_xlabel(f"{zcol}")
            ax.set_ylabel("HOST_LOGMASS [log10 M*/Msun]")
            ax.set_title("HOST_LOGMASS vs z")
            ax.set_xscale("log")
            ax.legend(fontsize=7, loc="best")
            ax.grid(alpha=0.3)
            # Annotate fraction high mass
            txt = f"frac>10 low={diag_low['frac_HOST_LOGMASS_gt10']:.3f}\nfrac>10 high={diag_high['frac_HOST_LOGMASS_gt10']:.3f}"
            ax.text(0.05, 0.95, txt, transform=ax.transAxes, va="top", fontsize=7, bbox=dict(facecolor="w", alpha=0.8))
        else:
            ax.text(0.5, 0.5, f"Missing {hcol}", ha="center", va="center", transform=ax.transAxes)
            ax.set_title("HOST_LOGMASS vs z")

        fig.suptitle(f"Pantheon+ biasCor diagnostic (N={len(df_filt)} filtered, {zcol}>0.01 excl. cal.)", fontsize=10)
        fig.tight_layout(rect=[0, 0, 1, 0.93])
        png_path = out_dir / OUTPUT_PNG
        fig.savefig(png_path, dpi=150)
        plt.close(fig)
        logger.info("Wrote %s", png_path)
        print(f"Wrote {png_path}")
    except Exception as exc:
        logger.exception("Plot failed: %s", exc)
        print(f"Plot failed: {exc}")

    # --- Summary JSON (also written) ---
    summary: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "pantheon_csv": str(pantheon_path.resolve()) if pantheon_path.exists() else str(pantheon_path),
        "run_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
        "z_col": zcol,
        "biascor_col": bcol,
        "hostmass_col": hcol,
        "calibrator_col": ccol,
        "n_original": int(n_before),
        "n_zcut": int(n_zcut),
        "n_filtered": int(len(df_filt)),
        "n_low": int(len(df_low)),
        "n_high": int(len(df_high)),
        "diagnostics": {
            "z<0.1": diag_low,
            "z>=0.1": diag_high,
        },
        "fits": results,
        "config": {
            "OM_FIDUCIAL": OM_FIDUCIAL,
            "H0_FIDUCIAL": H0_FIDUCIAL,
            "HOST_MASS_THRESHOLD": HOST_MASS_THRESHOLD,
            "x0": X0,
            "bounds": BOUNDS,
            "model": "mu_obs = mB - M + alpha*x1 - beta*c +/- gamma/2 [- biasCor_m_b]",
        },
        "outputs": {
            "comparison_csv": str((out_dir / OUTPUT_CSV).resolve()),
            "inspect_txt": str((out_dir / OUTPUT_TXT).resolve()),
            "diag_png": str((out_dir / OUTPUT_PNG).resolve()),
        },
    }
    json_path = out_dir / "pantheon_biascor_diag_summary.json"
    json_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote %s", json_path)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pantheon+ biasCor diagnostic -- minimal version")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--pantheon-csv", type=str, default=None, help="Path to pantheonplus_salt2_params.csv")
    parser.add_argument("--run-dir", type=str, default=None, help="Input run directory containing SALT2 CSVs")
    parser.add_argument("--z-col", type=str, default=None, help="Force z column name (zHD or z)")
    parser.add_argument("--biascor-col", type=str, default=None, help="Force biasCor column name")
    parser.add_argument("--fetch", action="store_true", help="Regenerate SALT2 CSVs via hep_tools into data/cache")
    args = parser.parse_args()
    result = main(
        out=args.out,
        pantheon_csv=args.pantheon_csv,
        run_dir=args.run_dir,
        z_col=args.z_col,
        biascor_col=args.biascor_col,
        fetch=args.fetch,
    )
    print(f"\nDone. Outputs in {Path(args.out).resolve()}", file=sys.stderr)
    # also print summary json to stdout for logging
    print(json.dumps(result, indent=2, default=str))


def main_cli():
    """Entry point for console script (alternative to __main__)."""
    import argparse
    parser = argparse.ArgumentParser(description="Pantheon+ biasCor diagnostic")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--pantheon-csv", type=str, default=None)
    parser.add_argument("--run-dir", type=str, default=None)
    parser.add_argument("--z-col", type=str, default=None)
    parser.add_argument("--biascor-col", type=str, default=None)
    parser.add_argument("--fetch", action="store_true")
    a = parser.parse_args()
    main(out=a.out, pantheon_csv=a.pantheon_csv, run_dir=a.run_dir, z_col=a.z_col, biascor_col=a.biascor_col, fetch=a.fetch)
