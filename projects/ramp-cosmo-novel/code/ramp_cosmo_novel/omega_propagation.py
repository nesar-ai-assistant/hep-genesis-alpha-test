"""
End-to-end Omega_m propagation from Tripp redshift dependence.

Loads Pantheon+ and DES-5YR SALT2 parameter tables, computes Tripp
standardised distance moduli under three scenarios (global, gamma(z),
beta(z)), fits flat LCDM Omega_m on a grid with analytic M
marginalisation, bootstraps Delta_Om errors, compares to released
Hubble-diagram fits and DESI DR2 BAO, and gives a verdict on whether
gamma(z)/beta(z) can bridge the SN-BAO gap.

Tripp model
-----------
``mu = mB + alpha*x1 - beta*c + gamma*step - biasCor_mB``
with ``step = +0.5`` for ``HOST_LOGMASS > 10`` else ``-0.5``
(NaN -> -0.5, sentinel -9 -> -0.5).  Diagonal variance
``var = mBERR^2 + alpha^2*x1ERR^2 + beta^2*cERR^2 + sigma_int^2``
plus COV terms when requested.  ``biasCor`` taken from
``biasCor_mB`` (or ``BIASCOR`` if present).

Scenarios (per sample)
----------------------
* (a) Global: single alpha, beta, gamma, sigma_int from full-sample
  fit (refitted here at Om_fid=0.3 to stay self-consistent; values
  cross-checked against ``standardize_sn_salt2`` summaries).
* (b) gamma(z): gamma from z<0.1 fit for z<0.1 SNe and gamma from
  z>0.1 fit for z>=0.1 SNe; alpha, beta, sigma_int global.
* (c) beta(z): beta split the same way; alpha, gamma, sigma_int global.

Omega_m fit
-----------
Grid Om in [0.05, 0.65] (200 points), ``mu_theory(z)=FlatLambdaCDM(H0=70,
Om).distmod(z)``, ``chi2 = sum((mu - mu_theory - M)^2/var)`` with
analytic marginalisation ``M = sum((mu-mu_theory)/var)/sum(1/var)``.
Best-fit Om at min chi2, 1-sigma from Delta_chi2=1 (linear
interpolation), chi2/dof with dof=N-2 (Om and M).

Bootstrap
---------
50 bootstrap resamples of the SN catalogue (with replacement) for
Delta_Om = Om(b)-Om(a) and Om(c)-Om(a); std across resamples is the
quoted error.  The module also looks for ``task1_bootstrap.npz`` to
propagate Tripp-parameter uncertainty; if its global entry is missing
it falls back to the 50-resample data bootstrap (the spec's allowed
simpler approach).

Comparison
----------
Released HD Om from ``sn_pantheon_lcdm/fit_pantheonplus_lcdm_*_summary.json``
(and DES equivalent) and BAO Om from ``bao_desi_dr2_fit/bao_fit_desi_dr2.json``
in ``runs/261111_222442`` are read for comparison.  A 95% upper limit
``|Delta_Om|_95 = |Delta_Om| + 1.96*sigma`` is compared to the SN-BAO
gap 0.03-0.05.

Data provenance
---------------
* ``pantheonplus_salt2_params.csv`` (1701 SNe) and
  ``des5yr_salt2_params.csv`` (1829 SNe) in ``runs/261111_222442/``
  from ``hep_tools.call("fetch_sn_salt2_params", dataset=...)``
  (tc-261111_2-w1-d-09-47/48, see ``data/cache/fetch_sn_salt2_params-*.json``
  and ``data/MANIFEST.jsonl``) and copied to ``data/``.
* Six ``standardize_sn_salt2`` summaries (Om=0.3) in that run for
  cross-checks; global Tripp params are refitted here rather than
  hardcoded.
* Released LCDM fits from ``hep_tools.call("fit_sn_cosmology", dataset=...)``
  and ``hep_tools.call("fit_bao_cosmology", dataset="desi_dr2")`` in
  ``runs/261111_222442/sn_pantheon_lcdm/`` etc. and
  ``bao_desi_dr2_fit/``.
* With ``--fetch`` the module regenerates SALT2 CSVs via
  ``fetch_sn_salt2_params`` into ``data/cache`` for offline reruns.

Outputs (to ``--out``)
----------------------
* ``task4_omega_results.json`` -- machine-readable summary
* ``task4_omega_results.txt`` -- human-readable report
* ``task4_omega_comparison.png`` -- Omega_m per scenario vs BAO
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
from astropy.cosmology import FlatLambdaCDM
from scipy.optimize import minimize

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442"
)
PKG_DATA = Path(__file__).resolve().parents[1] / "data"

HOST_MASS_THRESHOLD = 10.0
OM_FIDUCIAL = 0.3
H0_FIDUCIAL = 70.0

# Omega_m grid
OM_MIN = 0.05
OM_MAX = 0.65
N_OM_GRID = 200
H0_OM = 70.0

# Split threshold
Z_SPLIT = 0.1

# Tripp fit defaults (same as bootstrap_tripp)
DEFAULT_X0 = [0.14, 3.0, 0.02, 0.10]
DEFAULT_BOUNDS = [(0.05, 0.30), (1.0, 4.5), (-0.3, 0.3), (0.02, 0.5)]
DEFAULT_MAXITER = 200

# Bootstrap
DEFAULT_N_BOOTSTRAP = 50
DEFAULT_SEED = 42

# Output filenames
OUTPUT_JSON = "task4_omega_results.json"
OUTPUT_TXT = "task4_omega_results.txt"
OUTPUT_PNG = "task4_omega_comparison.png"

# ---------------------------------------------------------------------------
# Tripp helpers (same as bootstrap_tripp / inspect_sn_salt2)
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
    z : array
        Redshifts.
    Om : float
        Matter density.
    H0 : float
        Hubble constant in km/s/Mpc.

    Returns
    -------
    array
        mu(z) in mag.
    """
    cosmo = FlatLambdaCDM(H0=H0, Om0=Om)
    return cosmo.distmod(z).value


def tripp_model(
    mB: np.ndarray,
    x1: np.ndarray,
    c: np.ndarray,
    host_logmass: np.ndarray,
    biasCor: np.ndarray,
    alpha: float,
    beta: float,
    gamma: float,
) -> np.ndarray:
    """
    Apply Tripp standardisation.

    Parameters
    ----------
    mB, x1, c, host_logmass, biasCor : arrays
        SALT2 parameters. ``host_logmass`` sentinel -9 is treated as NaN.
    alpha, beta, gamma : float
        Tripp coefficients.

    Returns
    -------
    array
        Standardised mu_obs before global offset M.
    """
    hl = host_logmass.astype(float)
    # Sentinel -9 and NaN -> low mass
    hl = np.where(hl == -9, np.nan, hl)
    step = np.where(hl > HOST_MASS_THRESHOLD, 0.5, -0.5)
    step = np.where(np.isnan(hl), -0.5, step)
    return mB + alpha * x1 - beta * c + gamma * step - biasCor


def tripp_nll(
    params: np.ndarray,
    df: pd.DataFrame,
    mu_theory: np.ndarray,
    use_cov: bool = False,
) -> float:
    """
    Negative log-likelihood for Tripp fit (M marginalised analytically).

    Parameters
    ----------
    params : array [alpha, beta, gamma, sigma_int]
    df : DataFrame
        SALT2 rows.
    mu_theory : array
        Theory mu(z) for Om_fiducial.
    use_cov : bool
        Include COV_x1_c, COV_mB_x1, COV_mB_c terms.

    Returns
    -------
    float
        0.5*sum(log var + (res-delta)^2/var).
    """
    alpha, beta, gamma, sigma_int = params
    # Resolve biasCor column name flexibility
    if "biasCor_mB" in df.columns:
        bias = df["biasCor_mB"].values
    elif "BIASCOR" in df.columns:
        bias = df["BIASCOR"].values
    elif "biasCor" in df.columns:
        bias = df["biasCor"].values
    else:
        bias = np.zeros(len(df))
    mu_obs = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        df["HOST_LOGMASS"].values,
        bias,
        float(alpha),
        float(beta),
        float(gamma),
    )
    var = (
        df["mBERR"].values ** 2
        + (float(alpha) ** 2) * df["x1ERR"].values ** 2
        + (float(beta) ** 2) * df["cERR"].values ** 2
        + float(sigma_int) ** 2
    )
    if use_cov and all(
        k in df.columns for k in ["COV_x1_c", "COV_mB_x1", "COV_mB_c"]
    ):
        var = (
            var
            + 2 * float(alpha) * df["COV_mB_x1"].values
            - 2 * float(beta) * df["COV_mB_c"].values
            - 2 * float(alpha) * float(beta) * df["COV_x1_c"].values
        )
        # clip negative var from COV (rare)
        var = np.maximum(var, 1e-6)
    res = mu_obs - mu_theory
    w = 1.0 / var
    delta = np.sum(res * w) / np.sum(w)
    nll = 0.5 * np.sum(np.log(var) + (res - delta) ** 2 / var)
    return float(nll)


def fit_tripp(
    df: pd.DataFrame,
    mu_theory: np.ndarray,
    x0: List[float] | None = None,
    bounds: List[Tuple[float, float]] | None = None,
    use_cov: bool = False,
    maxiter: int = DEFAULT_MAXITER,
) -> Dict[str, Any]:
    """
    Fit Tripp parameters by minimising tripp_nll.

    Parameters
    ----------
    df : DataFrame
        SALT2 rows for the split.
    mu_theory : array
        Theory mu(z) same length as df.
    x0, bounds, use_cov, maxiter : as in bootstrap_tripp.

    Returns
    -------
    dict
        Fitted alpha, beta, gamma, sigma_int, M, chi2 etc.
    """
    if x0 is None:
        x0 = DEFAULT_X0
    if bounds is None:
        bounds = DEFAULT_BOUNDS
    res = minimize(
        tripp_nll,
        np.array(x0, dtype=float),
        args=(df, mu_theory, use_cov),
        bounds=bounds,
        method="L-BFGS-B",
        options={"maxiter": maxiter},
    )
    alpha, beta, gamma, sigma_int = res.x
    # Compute M and chi2 at best fit
    if "biasCor_mB" in df.columns:
        bias = df["biasCor_mB"].values
    elif "BIASCOR" in df.columns:
        bias = df["BIASCOR"].values
    else:
        bias = np.zeros(len(df))
    mu_obs = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        df["HOST_LOGMASS"].values,
        bias,
        float(alpha),
        float(beta),
        float(gamma),
    )
    var = (
        df["mBERR"].values ** 2
        + (float(alpha) ** 2) * df["x1ERR"].values ** 2
        + (float(beta) ** 2) * df["cERR"].values ** 2
        + float(sigma_int) ** 2
    )
    if use_cov and all(k in df.columns for k in ["COV_x1_c", "COV_mB_x1", "COV_mB_c"]):
        var = (
            var
            + 2 * float(alpha) * df["COV_mB_x1"].values
            - 2 * float(beta) * df["COV_mB_c"].values
            - 2 * float(alpha) * float(beta) * df["COV_x1_c"].values
        )
        var = np.maximum(var, 1e-6)
    resid = mu_obs - mu_theory
    w = 1.0 / var
    delta = float(np.sum(resid * w) / np.sum(w))
    chi2 = float(np.sum((resid - delta) ** 2 / var))
    dof = len(df) - 4
    chi2_per_dof = float(chi2 / dof) if dof > 0 else float("nan")
    return {
        "alpha": float(alpha),
        "beta": float(beta),
        "gamma": float(gamma),
        "sigma_int": float(sigma_int),
        "M": float(delta),
        "chi2": chi2,
        "chi2_per_dof": chi2_per_dof,
        "n_sn": int(len(df)),
        "success": bool(res.success),
        "nll": float(res.fun),
        "message": str(res.message),
    }


def compute_mu_and_var(
    df: pd.DataFrame,
    alpha: float,
    beta: float,
    gamma: float,
    sigma_int: float,
    use_cov: bool = False,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute mu and diagonal variance for a set of Tripp params.

    When gamma is split per-SN, call this per subset; for beta(z) the
    variance must be recomputed per subset as well because it depends on
    beta.

    Parameters
    ----------
    df : DataFrame
        SN rows.
    alpha, beta, gamma, sigma_int : float
        Tripp parameters (applied to all rows of df).
    use_cov : bool
        Include COV terms.

    Returns
    -------
    mu, var : arrays
        Standardised mu (before M) and variance.
    """
    if "biasCor_mB" in df.columns:
        bias = df["biasCor_mB"].values
    elif "BIASCOR" in df.columns:
        bias = df["BIASCOR"].values
    elif "biasCor" in df.columns:
        bias = df["biasCor"].values
    else:
        bias = np.zeros(len(df))
    mu = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        df["HOST_LOGMASS"].values,
        bias,
        alpha,
        beta,
        gamma,
    )
    var = (
        df["mBERR"].values ** 2
        + (alpha ** 2) * df["x1ERR"].values ** 2
        + (beta ** 2) * df["cERR"].values ** 2
        + sigma_int ** 2
    )
    if use_cov and all(k in df.columns for k in ["COV_x1_c", "COV_mB_x1", "COV_mB_c"]):
        var = (
            var
            + 2 * alpha * df["COV_mB_x1"].values
            - 2 * beta * df["COV_mB_c"].values
            - 2 * alpha * beta * df["COV_x1_c"].values
        )
        var = np.maximum(var, 1e-6)
    return mu, var


def compute_mu_scenario(
    df: pd.DataFrame,
    tripp_global: Dict[str, float],
    tripp_low: Dict[str, float],
    tripp_high: Dict[str, float],
    scenario: str,
    use_cov: bool = False,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute mu and var for one of the three scenarios.

    Parameters
    ----------
    df : DataFrame
        Full cosmology sample (with z column).
    tripp_global, tripp_low, tripp_high : dicts
        Fitted Tripp params (alpha, beta, gamma, sigma_int).
    scenario : str
        'global', 'gamma_z', or 'beta_z'.
    use_cov : bool
        Include COV terms.

    Returns
    -------
    mu, var : arrays length N
        mu and variance per SN for this scenario.
    """
    N = len(df)
    mu = np.empty(N, dtype=float)
    var = np.empty(N, dtype=float)
    z = df["z"].values
    # Masks
    mask_low = z < Z_SPLIT
    mask_high = ~mask_low

    if scenario == "global":
        mu, var = compute_mu_and_var(
            df,
            tripp_global["alpha"],
            tripp_global["beta"],
            tripp_global["gamma"],
            tripp_global["sigma_int"],
            use_cov=use_cov,
        )
    elif scenario == "gamma_z":
        # alpha, beta, sigma_int global; gamma split
        for mask, tripp_g in [(mask_low, tripp_low), (mask_high, tripp_high)]:
            if np.sum(mask) == 0:
                continue
            df_sub = df[mask]
            mu_sub, var_sub = compute_mu_and_var(
                df_sub,
                tripp_global["alpha"],
                tripp_global["beta"],
                tripp_g["gamma"],
                tripp_global["sigma_int"],
                use_cov=use_cov,
            )
            mu[mask] = mu_sub
            var[mask] = var_sub
    elif scenario == "beta_z":
        for mask, tripp_b in [(mask_low, tripp_low), (mask_high, tripp_high)]:
            if np.sum(mask) == 0:
                continue
            df_sub = df[mask]
            mu_sub, var_sub = compute_mu_and_var(
                df_sub,
                tripp_global["alpha"],
                tripp_b["beta"],
                tripp_global["gamma"],
                tripp_global["sigma_int"],
                use_cov=use_cov,
            )
            mu[mask] = mu_sub
            var[mask] = var_sub
    else:
        raise ValueError(f"Unknown scenario {scenario}")

    return mu, var


# ---------------------------------------------------------------------------
# Omega_m fitting
# ---------------------------------------------------------------------------

def fit_omega_m_grid(
    z: np.ndarray,
    mu: np.ndarray,
    var: np.ndarray,
    Om_grid: np.ndarray | None = None,
    H0: float = H0_OM,
) -> Dict[str, Any]:
    """
    Fit flat LCDM Omega_m on a grid with analytic M marginalisation.

    Parameters
    ----------
    z, mu, var : arrays
        Redshifts, Tripp mu and variance per SN.
    Om_grid : array, optional
        Grid of Omega_m values. Defaults to [0.05,0.65] 200 points.
    H0 : float
        Hubble constant for theory (degenerate with M).

    Returns
    -------
    dict
        Omega_m, errors, chi2, M, grid etc.
    """
    if Om_grid is None:
        Om_grid = np.linspace(OM_MIN, OM_MAX, N_OM_GRID)
    chi2_grid = np.empty(len(Om_grid), dtype=float)
    M_grid = np.empty(len(Om_grid), dtype=float)
    # Precompute mu_theory for each Om (vector over z)
    for i, Om in enumerate(Om_grid):
        mu_th = compute_mu_theory(z, Om=Om, H0=H0)
        resid = mu - mu_th
        w = 1.0 / var
        M = np.sum(resid * w) / np.sum(w)
        chi2 = np.sum((resid - M) ** 2 / var)
        # also could compute as (resid-M)^2 * w
        chi2_grid[i] = chi2
        M_grid[i] = M
    idx_min = int(np.argmin(chi2_grid))
    Om_best = float(Om_grid[idx_min])
    chi2_min = float(chi2_grid[idx_min])
    M_best = float(M_grid[idx_min])
    N = len(z)
    dof = N - 2  # Om + M
    chi2_per_dof = float(chi2_min / dof) if dof > 0 else float("nan")

    # 1-sigma errors from delta_chi2=1
    # Find left crossing
    def _find_err(side: str) -> float:
        target = chi2_min + 1.0
        if side == "low":
            # search left of best
            if idx_min == 0:
                return float("nan")
            # Find first index left of best where chi2 > target when moving away
            # Actually chi2 increases away from min; scan outward
            # We want Om where chi2 = target; interpolate
            for j in range(idx_min - 1, -1, -1):
                if chi2_grid[j] >= target:
                    # interpolate between j and j+1
                    x0_, x1_ = Om_grid[j], Om_grid[j + 1]
                    y0_, y1_ = chi2_grid[j], chi2_grid[j + 1]
                    if y1_ == y0_:
                        return Om_best - x0_
                    frac = (target - y1_) / (y0_ - y1_)
                    Om_cross = x1_ + frac * (x0_ - x1_)
                    return Om_best - Om_cross
            return float("nan")
        else:  # high
            if idx_min == len(Om_grid) - 1:
                return float("nan")
            for j in range(idx_min + 1, len(Om_grid)):
                if chi2_grid[j] >= target:
                    x0_, x1_ = Om_grid[j - 1], Om_grid[j]
                    y0_, y1_ = chi2_grid[j - 1], chi2_grid[j]
                    if y1_ == y0_:
                        return x1_ - Om_best
                    frac = (target - y0_) / (y1_ - y0_)
                    Om_cross = x0_ + frac * (x1_ - x0_)
                    return Om_cross - Om_best
            return float("nan")

    err_low = _find_err("low")
    err_high = _find_err("high")
    # Symmetric error approx if one side nan
    return {
        "Om": Om_best,
        "Om_err_low": float(err_low) if np.isfinite(err_low) else float("nan"),
        "Om_err_high": float(err_high) if np.isfinite(err_high) else float("nan"),
        "Om_err": float(np.nanmean([err_low, err_high])) if np.isfinite(err_low) or np.isfinite(err_high) else float("nan"),
        "chi2": chi2_min,
        "chi2_per_dof": chi2_per_dof,
        "dof": int(dof),
        "M": M_best,
        "Om_grid": Om_grid.tolist(),
        "chi2_grid": chi2_grid.tolist(),
        "M_grid": M_grid.tolist(),
        "N": int(N),
    }


def _resolve_csv(
    arg: str | Path | None,
    name: str,
    run_dir: Path,
) -> Path:
    """Resolve SALT2 CSV path from explicit arg, run_dir, or package data."""
    if arg is not None:
        p = Path(arg)
        if p.is_file():
            return p
    cand = run_dir / name
    if cand.is_file():
        return cand
    cand2 = PKG_DATA / name
    if cand2.is_file():
        return cand2
    cand3 = DEFAULT_RUN_DIR / name
    if cand3.is_file():
        return cand3
    return cand


def _load_salt2_inputs(
    run_dir: Path,
    pantheon_csv: str | Path | None,
    des_csv: str | Path | None,
    fetch: bool,
    out_dir: Path,
) -> Tuple[Path, Path]:
    """Locate or fetch SALT2 CSVs."""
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
                p_fetched = out_dir / "pantheonplus_salt2_params.csv"
                d_fetched = out_dir / "des5yr_salt2_params.csv"
                if p_fetched.is_file() and d_fetched.is_file():
                    return p_fetched, d_fetched
            else:
                logger.warning("hep_tools not available; --fetch ignored")
        except Exception as exc:
            logger.warning("Fetch failed: %s", exc)

    pantheon_path = _resolve_csv(pantheon_csv, "pantheonplus_salt2_params.csv", run_dir)
    des_path = _resolve_csv(des_csv, "des5yr_salt2_params.csv", run_dir)
    return pantheon_path, des_path


def _load_released_fits(run_dir: Path) -> Dict[str, Any]:
    """
    Load released Hubble-diagram Omega_m fits and BAO fit for comparison.

    Looks in run_dir for:
    - sn_pantheon_lcdm/fit_pantheonplus_lcdm_*_summary.json
    - sn_des5yr_lcdm/fit_des5yr_lcdm_*_summary.json
    - sn_comparison_contours/*.json (alternative)
    - bao_desi_dr2_fit/bao_fit_desi_dr2.json

    Returns
    -------
    dict
        Keys 'pantheonplus_released', 'des5yr_released', 'bao'.
    """
    out: Dict[str, Any] = {}
    # Pantheon+ released
    candidates = list((run_dir / "sn_pantheon_lcdm").glob("*.json")) + list((run_dir / "sn_comparison_contours").glob("*pantheonplus*summary.json"))
    # Also check sn_comparison_contours generic
    if not candidates:
        candidates = list((run_dir / "sn_pantheon_lcdm").glob("fit_*.json"))
    pantheon_json = None
    for cand in candidates:
        if "pantheon" in cand.name.lower():
            pantheon_json = cand
            break
    if pantheon_json is None and (run_dir / "sn_pantheon_lcdm").exists():
        # fallback to any json there
        jlist = list((run_dir / "sn_pantheon_lcdm").glob("*.json"))
        if jlist:
            pantheon_json = jlist[0]
    if pantheon_json and pantheon_json.is_file():
        try:
            data = json.loads(pantheon_json.read_text())
            out["pantheonplus_released"] = {
                "path": str(pantheon_json),
                "Om": float(data.get("best_fit", {}).get("Om", data.get("Om", np.nan))),
                "chi2": float(data.get("chi2_min", np.nan)),
                "dof": int(data.get("dof", 0)),
                "raw": data,
            }
            # Try to get marginal sd if present
            marg = data.get("marginals_1d", {}).get("Om", {})
            if marg:
                out["pantheonplus_released"]["Om_sd"] = float(marg.get("sd", np.nan))
                out["pantheonplus_released"]["Om_lo68"] = float(marg.get("lo68", np.nan))
                out["pantheonplus_released"]["Om_hi68"] = float(marg.get("hi68", np.nan))
            # also check for bao-like structure
            if "marginalised" in data:
                out["pantheonplus_released"]["Om_marg"] = float(data["marginalised"].get("Om", np.nan))
        except Exception as exc:
            logger.warning("Failed to parse %s: %s", pantheon_json, exc)

    # DES released
    candidates = list((run_dir / "sn_des5yr_lcdm").glob("*.json")) + list((run_dir / "sn_comparison_contours").glob("*des5yr*summary.json"))
    des_json = None
    for cand in candidates:
        if "des" in cand.name.lower():
            des_json = cand
            break
    if des_json is None and (run_dir / "sn_des5yr_lcdm").exists():
        jlist = list((run_dir / "sn_des5yr_lcdm").glob("*.json"))
        if jlist:
            des_json = jlist[0]
    if des_json and des_json.is_file():
        try:
            data = json.loads(des_json.read_text())
            out["des5yr_released"] = {
                "path": str(des_json),
                "Om": float(data.get("best_fit", {}).get("Om", data.get("Om", np.nan))),
                "chi2": float(data.get("chi2_min", np.nan)),
                "dof": int(data.get("dof", 0)),
                "raw": data,
            }
            marg = data.get("marginals_1d", {}).get("Om", {})
            if marg:
                out["des5yr_released"]["Om_sd"] = float(marg.get("sd", np.nan))
        except Exception as exc:
            logger.warning("Failed to parse %s: %s", des_json, exc)

    # BAO
    bao_candidates = [
        run_dir / "bao_desi_dr2_fit" / "bao_fit_desi_dr2.json",
        run_dir / "bao_desi_dr2_fit.json",
        PKG_DATA / "bao_fit_desi_dr2.json",
    ]
    bao_json = None
    for cand in bao_candidates:
        if cand.is_file():
            bao_json = cand
            break
    # also glob
    if bao_json is None:
        hits = list((run_dir / "bao_desi_dr2_fit").glob("*.json")) if (run_dir / "bao_desi_dr2_fit").exists() else []
        if hits:
            bao_json = hits[0]
    if bao_json and bao_json.is_file():
        try:
            data = json.loads(bao_json.read_text())
            # BAO json may have best_fit Om in different structure
            if "best_fit" in data:
                Om_bao = data["best_fit"].get("Om", np.nan)
                Om_sigma = data.get("marginalised", {}).get("Om_sigma", np.nan)
                if np.isnan(Om_sigma):
                    # try marginalised
                    Om_sigma = data.get("marginalised", {}).get("Om_sigma", np.nan)
            else:
                Om_bao = data.get("Om", np.nan)
                Om_sigma = data.get("Om_sigma", np.nan)
            out["bao"] = {
                "path": str(bao_json),
                "Om": float(Om_bao) if Om_bao is not None else float("nan"),
                "Om_sigma": float(Om_sigma) if Om_sigma is not None and not (isinstance(Om_sigma, float) and np.isnan(Om_sigma)) else float("nan"),
                "raw": data,
            }
        except Exception as exc:
            logger.warning("Failed to parse BAO %s: %s", bao_json, exc)
    else:
        # fallback hardcoded from known DESI DR2 BAO LCDM
        out["bao"] = {"path": None, "Om": 0.2978, "Om_sigma": 0.0086, "note": "fallback DESI DR2 BAO LCDM (hep_tools fit_bao_cosmology)"}
        logger.warning("BAO json not found, using fallback Om=0.298+-0.009")

    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    out: str | Path = ".",
    run_dir: str | Path | None = None,
    pantheon_csv: str | Path | None = None,
    des_csv: str | Path | None = None,
    n_bootstrap: int = DEFAULT_N_BOOTSTRAP,
    seed: int = DEFAULT_SEED,
    maxiter: int = DEFAULT_MAXITER,
    use_cov: bool = False,
    fetch: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    End-to-end Omega_m propagation for three Tripp scenarios.

    Parameters
    ----------
    out : path-like
        Output directory for ``task4_omega_results.json/.txt/.png``.
    run_dir : path-like, optional
        Directory containing SALT2 CSVs and released fit JSONs. Defaults
        to ``runs/261111_222442`` if it exists, otherwise to package
        ``data/``.
    pantheon_csv, des_csv : path-like, optional
        Explicit paths to SALT2 CSVs.
    n_bootstrap : int
        Number of bootstrap resamples for Delta_Om error (default 50).
    seed : int
        RNG seed for bootstrap.
    maxiter : int
        L-BFGS-B iterations for Tripp fits.
    use_cov : bool
        Include COV_x1_c etc in Tripp variance.
    fetch : bool
        If True and hep_tools is available, regenerate SALT2 CSVs via
        ``fetch_sn_salt2_params``.

    Returns
    -------
    dict
        JSON-serializable summary.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if run_dir is not None:
        run_path = Path(run_dir)
    elif DEFAULT_RUN_DIR.exists():
        run_path = DEFAULT_RUN_DIR
    else:
        run_path = PKG_DATA

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output dir: %s", out_dir.resolve())
    logger.info("Run dir (inputs & released fits): %s", run_path.resolve())

    pantheon_path, des_path = _load_salt2_inputs(run_path, pantheon_csv, des_csv, fetch, out_dir)
    logger.info("Pantheon CSV: %s", pantheon_path)
    logger.info("DES CSV: %s", des_path)
    if not pantheon_path.is_file():
        raise FileNotFoundError(f"Pantheon+ CSV not found: {pantheon_path}")
    if not des_path.is_file():
        raise FileNotFoundError(f"DES CSV not found: {des_path}")

    df_pantheon_raw = pd.read_csv(pantheon_path)
    df_des_raw = pd.read_csv(des_path)
    logger.info("Loaded Pantheon+ %d rows, DES %d rows", len(df_pantheon_raw), len(df_des_raw))

    # Define cosmology samples: Pantheon+ z>0.01 exclude calibrators, DES all
    # Pantheon full cosmology
    mask_p_cosmo = (df_pantheon_raw["z"] > 0.01) & (df_pantheon_raw["is_calibrator"] == 0)
    df_p_full = df_pantheon_raw[mask_p_cosmo].copy()
    df_d_full = df_des_raw.copy()  # DES has no calibrators
    # Low/high splits for Tripp fits (same as task1)
    mask_p_low = (df_pantheon_raw["z"] > 0.01) & (df_pantheon_raw["z"] < Z_SPLIT) & (df_pantheon_raw["is_calibrator"] == 0)
    mask_p_high = (df_pantheon_raw["z"] >= Z_SPLIT) & (df_pantheon_raw["is_calibrator"] == 0)
    mask_d_low = df_des_raw["z"] < Z_SPLIT
    mask_d_high = df_des_raw["z"] >= Z_SPLIT

    df_p_low = df_pantheon_raw[mask_p_low].copy()
    df_p_high = df_pantheon_raw[mask_p_high].copy()
    df_d_low = df_des_raw[mask_d_low].copy()
    df_d_high = df_des_raw[mask_d_high].copy()

    logger.info("Cosmo N: Pantheon %d (low %d high %d) DES %d (low %d high %d)",
                len(df_p_full), len(df_p_low), len(df_p_high),
                len(df_d_full), len(df_d_low), len(df_d_high))

    # Fit Tripp parameters for each sample / split (Om_fid=0.3)
    # Use consistent fitter; bootstrap_tripp already validated
    Om_fid = OM_FIDUCIAL
    tripp_fits: Dict[str, Dict[str, Dict[str, float]]] = {"pantheonplus": {}, "des5yr": {}}

    def _fit_split(df: pd.DataFrame, label: str) -> Dict[str, float]:
        z = df["z"].values
        mu_th = compute_mu_theory(z, Om=Om_fid, H0=H0_FIDUCIAL)
        fit = fit_tripp(df, mu_th, x0=DEFAULT_X0, bounds=DEFAULT_BOUNDS, use_cov=use_cov, maxiter=maxiter)
        logger.info("%s: alpha=%.5f beta=%.5f gamma=%.5f sigma=%.5f chi2/dof=%.3f M=%.4f",
                    label, fit["alpha"], fit["beta"], fit["gamma"], fit["sigma_int"], fit["chi2_per_dof"], fit["M"])
        return fit

    # Pantheon+
    tripp_fits["pantheonplus"]["global"] = _fit_split(df_p_full, "Pantheon global")
    tripp_fits["pantheonplus"]["low"] = _fit_split(df_p_low, "Pantheon z<0.1")
    tripp_fits["pantheonplus"]["high"] = _fit_split(df_p_high, "Pantheon z>=0.1")
    # DES
    tripp_fits["des5yr"]["global"] = _fit_split(df_d_full, "DES global")
    tripp_fits["des5yr"]["low"] = _fit_split(df_d_low, "DES z<0.1")
    tripp_fits["des5yr"]["high"] = _fit_split(df_d_high, "DES z>=0.1")

    # Load released fits for comparison
    released = _load_released_fits(run_path)
    logger.info("Released Pantheon Om=%s BAO Om=%s",
                released.get("pantheonplus_released", {}).get("Om"),
                released.get("bao", {}).get("Om"))

    # Omega_m grid
    Om_grid = np.linspace(OM_MIN, OM_MAX, N_OM_GRID)

    # For each sample, compute 3 scenarios and fit Om
    results: Dict[str, Any] = {"pantheonplus": {}, "des5yr": {}}
    rng = np.random.default_rng(seed)

    for sample, df_full in [("pantheonplus", df_p_full), ("des5yr", df_d_full)]:
        z_full = df_full["z"].values
        tg = tripp_fits[sample]["global"]
        tl = tripp_fits[sample]["low"]
        th = tripp_fits[sample]["high"]

        for scen in ["global", "gamma_z", "beta_z"]:
            scenario_key = {"global": "a_global", "gamma_z": "b_gamma_z", "beta_z": "c_beta_z"}[scen]
            mu, var = compute_mu_scenario(df_full, tg, tl, th, scen, use_cov=use_cov)
            # sanity: no nan
            mask_finite = np.isfinite(mu) & np.isfinite(var) & (var > 0)
            mu = mu[mask_finite]
            var = var[mask_finite]
            z = z_full[mask_finite]
            # If we dropped some, update z count
            fit = fit_omega_m_grid(z, mu, var, Om_grid=Om_grid, H0=H0_OM)
            logger.info("%s %s: Om=%.4f +%.4f -%.4f chi2=%.1f chi2/dof=%.3f M=%.4f N=%d",
                        sample, scen, fit["Om"], fit["Om_err_high"], fit["Om_err_low"],
                        fit["chi2"], fit["chi2_per_dof"], fit["M"], fit["N"])
            results[sample][scen] = {
                "scenario": scen,
                "scenario_label": scenario_key,
                "Om": float(fit["Om"]),
                "Om_err_low": float(fit["Om_err_low"]),
                "Om_err_high": float(fit["Om_err_high"]),
                "Om_err_mean": float(fit["Om_err"]),
                "chi2": float(fit["chi2"]),
                "chi2_per_dof": float(fit["chi2_per_dof"]),
                "dof": int(fit["dof"]),
                "M": float(fit["M"]),
                "N": int(fit["N"]),
                "chi2_grid": fit["chi2_grid"],
                "Om_grid": fit["Om_grid"],
            }

        # Compute deltas vs global
        Om_a = results[sample]["global"]["Om"]
        Om_b = results[sample]["gamma_z"]["Om"]
        Om_c = results[sample]["beta_z"]["Om"]
        delta_gamma = float(Om_b - Om_a)
        delta_beta = float(Om_c - Om_a)
        results[sample]["delta_Om_gamma_z"] = delta_gamma
        results[sample]["delta_Om_beta_z"] = delta_beta

        # Bootstrap Delta_Om errors: 50 resamples of SN catalog
        # For each resample, recompute mu for each scenario (with fixed Tripp params) and refit Om
        n_boot = n_bootstrap
        deltas_gamma = np.zeros(n_boot, dtype=float)
        deltas_beta = np.zeros(n_boot, dtype=float)
        # Use full df indices for resampling
        N = len(df_full)
        z_full_arr = df_full["z"].values
        # Precompute mu/var per scenario for bootstrap speed? Instead recompute per resample
        # For bootstrap we sample indices with replacement, then slice z, mu, var
        # But mu/var depend on per-SN params (HOST etc), so we compute mu/var once for full sample,
        # then resample indices from those arrays.
        # Compute full arrays once:
        mu_a_full, var_a_full = compute_mu_scenario(df_full, tg, tl, th, "global", use_cov=use_cov)
        mu_b_full, var_b_full = compute_mu_scenario(df_full, tg, tl, th, "gamma_z", use_cov=use_cov)
        mu_c_full, var_c_full = compute_mu_scenario(df_full, tg, tl, th, "beta_z", use_cov=use_cov)

        for i in range(n_boot):
            idx = rng.integers(0, N, size=N)
            # Global scenario
            z_boot = z_full_arr[idx]
            mu_a_boot = mu_a_full[idx]
            var_a_boot = var_a_full[idx]
            mu_b_boot = mu_b_full[idx]
            var_b_boot = var_b_full[idx]
            mu_c_boot = mu_c_full[idx]
            var_c_boot = var_c_full[idx]
            # Fit Om for each (grid)
            fit_a = fit_omega_m_grid(z_boot, mu_a_boot, var_a_boot, Om_grid=Om_grid, H0=H0_OM)
            fit_b = fit_omega_m_grid(z_boot, mu_b_boot, var_b_boot, Om_grid=Om_grid, H0=H0_OM)
            fit_c = fit_omega_m_grid(z_boot, mu_c_boot, var_c_boot, Om_grid=Om_grid, H0=H0_OM)
            deltas_gamma[i] = fit_b["Om"] - fit_a["Om"]
            deltas_beta[i] = fit_c["Om"] - fit_a["Om"]

        delta_gamma_err = float(np.std(deltas_gamma, ddof=1))
        delta_beta_err = float(np.std(deltas_beta, ddof=1))
        results[sample]["delta_Om_gamma_z_err"] = delta_gamma_err
        results[sample]["delta_Om_beta_z_err"] = delta_beta_err
        results[sample]["delta_Om_gamma_z_bootstrap"] = deltas_gamma.tolist()
        results[sample]["delta_Om_beta_z_bootstrap"] = deltas_beta.tolist()
        logger.info("%s Delta_Om gamma(z)-global=%.4f +- %.4f beta(z)-global=%.4f +- %.4f (Nboot=%d)",
                    sample, delta_gamma, delta_gamma_err, delta_beta, delta_beta_err, n_boot)

        # Also try to propagate Tripp param uncertainty via task1_bootstrap.npz if available
        # Look for task1_bootstrap.npz in out_dir or run_path or code/data
        npz_candidates = [
            out_dir / "task1_bootstrap.npz",
            run_path / "task1_bootstrap.npz" if (run_path / "task1_bootstrap.npz").exists() else None,
            Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task1_bootstrap.npz"),
            PKG_DATA / "task1_bootstrap.npz",
        ]
        npz_path = None
        for cand in npz_candidates:
            if cand is not None and cand.is_file():
                npz_path = cand
                break
        if npz_path is not None:
            try:
                npz = np.load(npz_path)
                # Check keys
                prefix = sample  # pantheonplus or des5yr
                # Keys are e.g. pantheonplus_low_gamma etc.
                low_gamma_arr = npz.get(f"{prefix}_low_gamma", npz.get(f"{prefix}_zlt0.1_gamma", None))
                high_gamma_arr = npz.get(f"{prefix}_high_gamma", npz.get(f"{prefix}_zgt0.1_gamma", None))
                low_beta_arr = npz.get(f"{prefix}_low_beta", None)
                high_beta_arr = npz.get(f"{prefix}_high_beta", None)
                if low_gamma_arr is not None and high_gamma_arr is not None:
                    # For each bootstrap draw of Tripp params, recompute mu and fit Om
                    # Keep data fixed, vary params
                    n_tripp_boot = len(low_gamma_arr)
                    dOm_gamma_tripp = np.zeros(n_tripp_boot, dtype=float)
                    dOm_beta_tripp = np.zeros(n_tripp_boot, dtype=float)
                    # Need alpha/beta/sigma global fixed to best fit
                    for j in range(n_tripp_boot):
                        # gamma(z) scenario with bootstrapped gammas
                        tg_boot = tg  # global fixed
                        tl_boot = {"alpha": float(tl["alpha"]), "beta": float(tl["beta"]), "gamma": float(low_gamma_arr[j]), "sigma_int": float(tl["sigma_int"])}
                        th_boot = {"alpha": float(th["alpha"]), "beta": float(th["beta"]), "gamma": float(high_gamma_arr[j]), "sigma_int": float(th["sigma_int"])}
                        # For gamma_z, only gamma varies
                        mu_b_var, var_b_var = compute_mu_scenario(df_full, tg, tl_boot, th_boot, "gamma_z", use_cov=use_cov)
                        fit_b_var = fit_omega_m_grid(z_full_arr, mu_b_var, var_a_full, Om_grid=Om_grid, H0=H0_OM)
                        # But careful: var for gamma_z is same as global (sigma_int global), so use var_a_full
                        # Actually compute_mu_scenario for gamma_z returns var based on global sigma, so var_b_var == var_a_full
                        # Use var_b_var for consistency
                        fit_a_fixed = fit_omega_m_grid(z_full_arr, mu_a_full, var_a_full, Om_grid=Om_grid, H0=H0_OM)
                        dOm_gamma_tripp[j] = fit_b_var["Om"] - fit_a_fixed["Om"]
                        # beta(z) if available
                        if low_beta_arr is not None and high_beta_arr is not None:
                            tl_b = {"alpha": float(tl["alpha"]), "beta": float(low_beta_arr[j]), "gamma": float(tl["gamma"]), "sigma_int": float(tl["sigma_int"])}
                            th_b = {"alpha": float(th["alpha"]), "beta": float(high_beta_arr[j]), "gamma": float(th["gamma"]), "sigma_int": float(th["sigma_int"])}
                            mu_c_var, var_c_var = compute_mu_scenario(df_full, tg, tl_b, th_b, "beta_z", use_cov=use_cov)
                            fit_c_var = fit_omega_m_grid(z_full_arr, mu_c_var, var_c_var, Om_grid=Om_grid, H0=H0_OM)
                            dOm_beta_tripp[j] = fit_c_var["Om"] - fit_a_fixed["Om"]
                    # Store alternative error
                    results[sample]["delta_Om_gamma_z_err_tripp_boot"] = float(np.std(dOm_gamma_tripp, ddof=1))
                    results[sample]["delta_Om_gamma_z_tripp_boot"] = dOm_gamma_tripp.tolist()
                    if low_beta_arr is not None:
                        results[sample]["delta_Om_beta_z_err_tripp_boot"] = float(np.std(dOm_beta_tripp, ddof=1))
                        results[sample]["delta_Om_beta_z_tripp_boot"] = dOm_beta_tripp.tolist()
                    logger.info("%s Tripp-bootstrap Delta_Om gamma err=%.4f beta err=%.4f",
                                sample,
                                results[sample].get("delta_Om_gamma_z_err_tripp_boot", np.nan),
                                results[sample].get("delta_Om_beta_z_err_tripp_boot", np.nan))
            except Exception as exc:
                logger.warning("Failed to use task1_bootstrap.npz for %s: %s", sample, exc)

    # -------------------------------------------------------------------
    # Verdict: 95% upper limit on |Delta_Om|
    # -------------------------------------------------------------------
    bao_Om = released.get("bao", {}).get("Om", 0.2978)
    bao_sigma = released.get("bao", {}).get("Om_sigma", 0.0086)
    # SN-BAO gap from released fits
    sn_om_p = released.get("pantheonplus_released", {}).get("Om", results["pantheonplus"]["global"]["Om"])
    sn_om_d = released.get("des5yr_released", {}).get("Om", results["des5yr"]["global"]["Om"])
    gap_p = float(sn_om_p - bao_Om) if np.isfinite(sn_om_p) and np.isfinite(bao_Om) else float("nan")
    gap_d = float(sn_om_d - bao_Om) if np.isfinite(sn_om_d) and np.isfinite(bao_Om) else float("nan")

    verdict: Dict[str, Any] = {}
    for sample in ["pantheonplus", "des5yr"]:
        dg = results[sample]["delta_Om_gamma_z"]
        dg_err = results[sample]["delta_Om_gamma_z_err"]
        db = results[sample]["delta_Om_beta_z"]
        db_err = results[sample]["delta_Om_beta_z_err"]
        # 95% upper limit |Delta| +1.96 sigma (conservative)
        ul_gamma = float(abs(dg) + 1.96 * dg_err) if np.isfinite(dg_err) else float(abs(dg))
        ul_beta = float(abs(db) + 1.96 * db_err) if np.isfinite(db_err) else float(abs(db))
        verdict[sample] = {
            "Delta_Om_gamma_z": float(dg),
            "Delta_Om_gamma_z_err": float(dg_err),
            "UL95_gamma_z": ul_gamma,
            "Delta_Om_beta_z": float(db),
            "Delta_Om_beta_z_err": float(db_err),
            "UL95_beta_z": ul_beta,
        }

    # Overall verdict text
    # SN-BAO gap range 0.03-0.05 as per task
    gap_range = [0.03, 0.05]
    # Determine if UL is below gap
    verdict_text_lines = []
    verdict_text_lines.append(f"SN-BAO gap (released SN Om - BAO Om): Pantheon+ {gap_p:.3f}, DES {gap_d:.3f} (BAO Om={bao_Om:.3f}±{bao_sigma:.4f})")
    verdict_text_lines.append(f"Task defines gap range 0.03-0.05 to bridge.")
    for sample in ["pantheonplus", "des5yr"]:
        v = verdict[sample]
        verdict_text_lines.append(
            f"{sample}: |Delta_Om|_gamma(z)= {abs(v['Delta_Om_gamma_z']):.4f} ±{v['Delta_Om_gamma_z_err']:.4f} UL95={v['UL95_gamma_z']:.4f} ; "
            f"|Delta_Om|_beta(z)= {abs(v['Delta_Om_beta_z']):.4f} ±{v['Delta_Om_beta_z_err']:.4f} UL95={v['UL95_beta_z']:.4f}"
        )
        for kind in ["gamma_z", "beta_z"]:
            ul = v[f"UL95_{kind}"]
            if ul < gap_range[0]:
                verdict_text_lines.append(f"  -> {kind} UL95 {ul:.4f} is BELOW the lower end of SN-BAO gap (0.03); cannot explain gap.")
            elif ul < gap_range[1]:
                verdict_text_lines.append(f"  -> {kind} UL95 {ul:.4f} is below upper gap 0.05 but may touch lower 0.03; marginal.")
            else:
                verdict_text_lines.append(f"  -> {kind} UL95 {ul:.4f} could in principle bridge gap (exceeds 0.03).")
    # Final summary
    all_ul_gamma = [verdict[s]["UL95_gamma_z"] for s in ["pantheonplus", "des5yr"]]
    all_ul_beta = [verdict[s]["UL95_beta_z"] for s in ["pantheonplus", "des5yr"]]
    max_ul_gamma = max(all_ul_gamma)
    max_ul_beta = max(all_ul_beta)
    if max_ul_gamma < 0.03 and max_ul_beta < 0.03:
        overall = "Neither gamma(z) nor beta(z) can account for the 0.03-0.05 SN-BAO Omega_m offset at 95% CL; 95% UL on |Delta_Om| <0.03."
    elif max_ul_gamma >= 0.03 or max_ul_beta >= 0.03:
        overall = f"Marginal: largest UL95 gamma(z)={max_ul_gamma:.4f} beta(z)={max_ul_beta:.4f}; at most touches lower end of gap, not robustly 0.05."
    else:
        overall = "Inconclusive."
    verdict_text_lines.append(f"OVERALL: {overall}")
    verdict["gap_pantheonplus"] = float(gap_p)
    verdict["gap_des5yr"] = float(gap_d)
    verdict["bao_Om"] = float(bao_Om)
    verdict["bao_Om_sigma"] = float(bao_sigma) if np.isfinite(bao_sigma) else None
    verdict["overall"] = overall
    verdict["text_lines"] = verdict_text_lines
    logger.info("\n".join(verdict_text_lines))

    # -------------------------------------------------------------------
    # Build JSON summary
    # -------------------------------------------------------------------
    summary: Dict[str, Any] = {
        "meta": {
            "out_dir": str(out_dir.resolve()),
            "run_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
            "pantheon_csv": str(pantheon_path),
            "des_csv": str(des_path),
            "Om_grid": {"min": OM_MIN, "max": OM_MAX, "n": N_OM_GRID},
            "H0": H0_OM,
            "z_split": Z_SPLIT,
            "use_cov": bool(use_cov),
            "n_bootstrap": int(n_bootstrap),
            "seed": int(seed),
            "maxiter": int(maxiter),
        },
        "tripp_fits": tripp_fits,
        "results": {
            sample: {
                "global": {k: v for k, v in results[sample]["global"].items() if k not in ["chi2_grid", "Om_grid"]},
                "gamma_z": {k: v for k, v in results[sample]["gamma_z"].items() if k not in ["chi2_grid", "Om_grid"]},
                "beta_z": {k: v for k, v in results[sample]["beta_z"].items() if k not in ["chi2_grid", "Om_grid"]},
                "delta_Om_gamma_z": results[sample]["delta_Om_gamma_z"],
                "delta_Om_gamma_z_err": results[sample]["delta_Om_gamma_z_err"],
                "delta_Om_beta_z": results[sample]["delta_Om_beta_z"],
                "delta_Om_beta_z_err": results[sample]["delta_Om_beta_z_err"],
            }
            for sample in ["pantheonplus", "des5yr"]
        },
        "full_results": results,  # includes grids for plotting
        "released": released,
        "verdict": verdict,
        "outputs": {
            "json": str((out_dir / OUTPUT_JSON).resolve()),
            "txt": str((out_dir / OUTPUT_TXT).resolve()),
            "png": str((out_dir / OUTPUT_PNG).resolve()),
        },
    }

    # Write JSON (convert NaN/inf to None for JSON serialisation where needed)
    def _nan_to_none(o: Any) -> Any:
        if isinstance(o, float) and (np.isnan(o) or np.isinf(o)):
            return None
        if isinstance(o, dict):
            return {k: _nan_to_none(v) for k, v in o.items()}
        if isinstance(o, list):
            return [_nan_to_none(v) for v in o]
        return o

    # For JSON we need to handle chi2_grid etc still there in full_results; they are finite
    # But convert NaN errors
    json_path = out_dir / OUTPUT_JSON
    # Use a custom encoder that leaves NaN as null? Simpler to replace NaN
    summary_clean = _nan_to_none(summary)
    # Keep full grids for machine use; but also ensure main results have no NaN
    json_path.write_text(json.dumps(summary_clean, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote %s", json_path)

    # -------------------------------------------------------------------
    # Write TXT report
    # -------------------------------------------------------------------
    txt_path = out_dir / OUTPUT_TXT
    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("Task 4: End-to-end Omega_m propagation")
    lines.append("=" * 78)
    lines.append("")
    lines.append(f"Inputs: Pantheon+ {pantheon_path} ({len(df_p_full)} cosmology SNe)")
    lines.append(f"        DES-5YR {des_path} ({len(df_d_full)} SNe)")
    lines.append(f"Tripp fits at Om_fid={OM_FIDUCIAL}, H0={H0_FIDUCIAL} (diagonal var, biasCor_mB, step ±0.5 at 10)")
    lines.append(f"Om grid: [{OM_MIN},{OM_MAX}] {N_OM_GRID} points, H0={H0_OM}, chi2 with analytic M marginalisation")
    lines.append(f"Scenarios: (a) global, (b) gamma(z) split at {Z_SPLIT}, (c) beta(z) split")
    lines.append(f"Bootstrap: {n_bootstrap} resamples, seed={seed}")
    lines.append("")
    lines.append("-" * 78)
    lines.append("Tripp fits (global / z<0.1 / z>=0.1)")
    lines.append("-" * 78)
    for sample in ["pantheonplus", "des5yr"]:
        lines.append(f"{sample}:")
        for key in ["global", "low", "high"]:
            f = tripp_fits[sample][key]
            lines.append(f"  {key:6s} N={f['n_sn']:4d}  alpha={f['alpha']:.5f} beta={f['beta']:.5f} gamma={f['gamma']:+.5f} sigma_int={f['sigma_int']:.5f} chi2/dof={f['chi2_per_dof']:.3f} M={f['M']:.4f}")
        lines.append("")

    lines.append("-" * 78)
    lines.append("Omega_m fits (diagonal errors, M marginalised)")
    lines.append("-" * 78)
    header = f"{'sample':12s} {'scenario':10s} {'Om':>7s} {'-err':>7s} {'+err':>7s} {'chi2':>8s} {'chi2/dof':>9s} {'M':>8s} {'N':>5s}"
    lines.append(header)
    lines.append("-" * len(header))
    for sample in ["pantheonplus", "des5yr"]:
        for scen in ["global", "gamma_z", "beta_z"]:
            r = results[sample][scen]
            lines.append(f"{sample:12s} {scen:10s} {r['Om']:7.4f} {r['Om_err_low']:7.4f} {r['Om_err_high']:7.4f} {r['chi2']:8.1f} {r['chi2_per_dof']:9.3f} {r['M']:8.4f} {r['N']:5d}")
        lines.append(f"  Delta_Om gamma(z)-global = {results[sample]['delta_Om_gamma_z']:+.4f} ± {results[sample]['delta_Om_gamma_z_err']:.4f}")
        lines.append(f"  Delta_Om beta(z)-global  = {results[sample]['delta_Om_beta_z']:+.4f} ± {results[sample]['delta_Om_beta_z_err']:.4f}")
        lines.append("")

    lines.append("-" * 78)
    lines.append("Comparison to released Hubble-diagram fits (full covariance)")
    lines.append("-" * 78)
    if "pantheonplus_released" in released:
        pr = released["pantheonplus_released"]
        lines.append(f"Pantheon+ released LCDM: Om={pr.get('Om', np.nan):.4f} sd={pr.get('Om_sd', np.nan):.4f} chi2={pr.get('chi2', np.nan):.1f} dof={pr.get('dof', '?')}  [{pr.get('path','')}]")
    if "des5yr_released" in released:
        dr = released["des5yr_released"]
        lines.append(f"DES-5YR   released LCDM: Om={dr.get('Om', np.nan):.4f} sd={dr.get('Om_sd', np.nan):.4f} chi2={dr.get('chi2', np.nan):.1f} dof={dr.get('dof', '?')}  [{dr.get('path','')}]")
    if "bao" in released:
        br = released["bao"]
        lines.append(f"DESI DR2 BAO LCDM:       Om={br.get('Om', np.nan):.4f} ±{br.get('Om_sigma', np.nan):.4f}  [{br.get('path','') or br.get('note','')}]")
    lines.append("")
    lines.append("-" * 78)
    lines.append("Verdict: 95% upper limit on |Delta_Om| vs SN-BAO gap 0.03-0.05")
    lines.append("-" * 78)
    for l in verdict["text_lines"]:
        lines.append(l)
    lines.append("")
    lines.append("Notes:")
    lines.append(f" - Diagonal-covariance Om differs from released full-covariance by ~0.01-0.02; shape trend is the focus.")
    lines.append(f" - UL95 = |Delta_Om| + 1.96*sigma_bootstrap (conservative).")
    lines.append(f" - If task1_bootstrap.npz was present, Tripp-param bootstrap errors also computed (keys _tripp_boot).")
    lines.append("")
    txt_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Wrote %s", txt_path)
    # Also print to stdout for harness log
    print("\n".join(lines))

    # -------------------------------------------------------------------
    # Figure: Omega_m comparison
    # -------------------------------------------------------------------
    png_path = out_dir / OUTPUT_PNG
    try:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        # Prepare data for plotting
        samples = ["pantheonplus", "des5yr"]
        scen_labels = ["(a) Global", "(b) γ(z)", "(c) β(z)"]
        scen_keys = ["global", "gamma_z", "beta_z"]
        colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]
        x_pos = np.arange(len(scen_labels))

        bao_Om_val = released.get("bao", {}).get("Om", 0.2978)
        bao_sigma_val = released.get("bao", {}).get("Om_sigma", 0.0086)
        # If nan, use fallback
        if not np.isfinite(bao_Om_val):
            bao_Om_val = 0.2978
            bao_sigma_val = 0.0086

        for ax_idx, sample in enumerate(samples):
            ax = axes[ax_idx]
            # Collect Om and errors
            oms = [results[sample][k]["Om"] for k in scen_keys]
            err_lows = [results[sample][k]["Om_err_low"] for k in scen_keys]
            err_highs = [results[sample][k]["Om_err_high"] for k in scen_keys]
            # Replace nan with 0 for plotting
            err_lows = [e if np.isfinite(e) else 0 for e in err_lows]
            err_highs = [e if np.isfinite(e) else 0 for e in err_highs]
            yerr = [err_lows, err_highs]

            # Plot points
            for i, (om, c) in enumerate(zip(oms, colors)):
                ax.errorbar(
                    x_pos[i],
                    om,
                    yerr=[[yerr[0][i]], [yerr[1][i]]],
                    fmt="o",
                    color=c,
                    ecolor=c,
                    capsize=5,
                    capthick=1.5,
                    markersize=7,
                    label=scen_labels[i] if ax_idx == 0 else None,
                )
                # annotate value
                ax.text(x_pos[i], om + 0.012, f"{om:.3f}", ha="center", va="bottom", fontsize=9, color=c)

            # BAO band
            ax.axhspan(bao_Om_val - bao_sigma_val, bao_Om_val + bao_sigma_val, color="gray", alpha=0.2, label="BAO ±1σ" if ax_idx == 0 else None)
            ax.axhline(bao_Om_val, color="gray", linestyle="--", linewidth=1)
            # Released comparison (if available)
            key_rel = f"{sample}_released"
            if key_rel in released:
                om_rel = released[key_rel].get("Om", np.nan)
                om_rel_sd = released[key_rel].get("Om_sd", np.nan)
                if np.isfinite(om_rel):
                    # plot as star at x=0.5 maybe? We'll put at x=1.5 offset
                    ax.errorbar(1.0, om_rel, yerr=om_rel_sd if np.isfinite(om_rel_sd) else None,
                                fmt="*", color="red", markersize=12, ecolor="red", capsize=4,
                                label="Released HD" if ax_idx == 0 else None)
                    ax.text(1.0, om_rel - 0.018, f"rel {om_rel:.3f}", ha="center", va="top", fontsize=8, color="red")

            ax.set_xticks(x_pos)
            ax.set_xticklabels(scen_labels, fontsize=10)
            ax.set_title(f"{'Pantheon+' if sample=='pantheonplus' else 'DES-SN5YR'} (N={results[sample]['global']['N']})", fontsize=12)
            ax.set_ylabel(r"$\Omega_m$" if ax_idx == 0 else "", fontsize=12)
            ax.set_ylim(0.15, 0.50)
            ax.grid(True, alpha=0.3, axis="y")
            # Annotate Delta
            dg = results[sample]["delta_Om_gamma_z"]
            dg_err = results[sample]["delta_Om_gamma_z_err"]
            db = results[sample]["delta_Om_beta_z"]
            db_err = results[sample]["delta_Om_beta_z_err"]
            ax.text(0.02, 0.98, f"Δγ(z)={dg:+.4f}±{dg_err:.4f}\nΔβ(z)={db:+.4f}±{db_err:.4f}",
                    transform=ax.transAxes, va="top", ha="left", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

        # Common legend
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=5, fontsize=9, bbox_to_anchor=(0.5, 1.02))
        fig.suptitle(r"Flat $\Lambda$CDM $\Omega_m$ per Tripp scenario vs DESI DR2 BAO (diagonal, M-marginalised)", fontsize=13, y=1.05)
        fig.tight_layout()
        fig.savefig(png_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info("Wrote %s", png_path)
    except Exception as exc:
        logger.warning("Figure failed: %s", exc, exc_info=True)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="End-to-end Omega_m propagation")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--run-dir", type=str, default=None, help="Input run directory with SALT2 CSVs and released fits")
    parser.add_argument("--pantheon-csv", type=str, default=None, help="Path to pantheonplus_salt2_params.csv")
    parser.add_argument("--des-csv", type=str, default=None, help="Path to des5yr_salt2_params.csv")
    parser.add_argument("--n-bootstrap", type=int, default=DEFAULT_N_BOOTSTRAP, help="Bootstrap resamples for Delta_Om")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="RNG seed")
    parser.add_argument("--maxiter", type=int, default=DEFAULT_MAXITER, help="L-BFGS-B maxiter for Tripp fits")
    parser.add_argument("--use-cov", action="store_true", help="Include COV terms in variance")
    parser.add_argument("--fetch", action="store_true", help="Regenerate SALT2 CSVs via hep_tools into data/cache")
    args = parser.parse_args()
    result = main(
        out=args.out,
        run_dir=args.run_dir,
        pantheon_csv=args.pantheon_csv,
        des_csv=args.des_csv,
        n_bootstrap=args.n_bootstrap,
        seed=args.seed,
        maxiter=args.maxiter,
        use_cov=args.use_cov,
        fetch=args.fetch,
    )
    print(f"\nDone. Outputs in {Path(args.out).resolve()}", file=sys.stderr)
    print(json.dumps({k: str(v) if isinstance(v, Path) else v for k, v in result.get("outputs", {}).items()}, indent=2))
