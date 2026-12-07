"""
Gamma(z) and beta(z) in 5 redshift bins.

Fits Tripp parameters (alpha, beta, gamma, M, sigma_int) in 5 redshift
bins for Pantheon+ and DES-SN5YR using the same diagonal, analytic-M
MLE as ``bootstrap_tripp`` (L-BFGS-B).  Bootstrap errors (100 resamples
per bin) and weighted linear trends ``gamma(z)=gamma0+gamma1*z`` and
``beta(z)=beta0+beta1*z`` are derived.

Bins
----
``[0.01,0.05), [0.05,0.1), [0.1,0.3), [0.3,0.6), [0.6, 10.0)``.
Pantheon+: exclude calibrators (``z<0.01`` or ``IS_CALIBRATOR==1`` →
``z>=0.01`` and ``is_calibrator==0``).  DES: include ``z>=0.01``
(``z>=0.0`` equivalent since DES ``z_min~0.025``).

Method
------
``mu = mB + alpha*x1 - beta*c + gamma*step - biasCor_mB``,
``step=+0.5`` for ``HOST_LOGMASS>10`` else ``-0.5`` (NaN → ``-0.5``).
``var = mBERR^2 + alpha^2*x1ERR^2 + beta^2*cERR^2 + sigma_int^2``
(diagonal), ``mu_theory`` from ``FlatLambdaCDM(H0=70, Om=0.3)``,
``M`` marginalised analytically as weighted mean, ``-2lnL`` minimised
via ``scipy.optimize.minimize`` L-BFGS-B with bounds
``alpha[0.05,0.30] beta[1,4.5] gamma[-0.3,0.3] sigma_int[0.02,0.5]``,
``x0=[0.14,3,0.02,0.10]``, ``maxiter=200``.  Identical to
``ramp_cosmo_novel.bootstrap_tripp``.

For each of 10 bins (5 per sample): 1 best-fit + 100 bootstrap
resamples → 1010 fits (~5 min).  Bootstrap ``std(ddof=1)`` is the
reported error.

Linear trend: weighted least-squares with ``w=1/err^2``,
``X=[1, zmean]``, ``cov=(X^T W X)^{-1}``, ``chi2=sum w (y - a - b x)^2``,
significance ``b/sigma_b``.

Data provenance
---------------
- ``pantheonplus_salt2_params.csv`` (1701 SNe) and
  ``des5yr_salt2_params.csv`` (1829 SNe) in
  ``runs/261111_222442/`` from
  ``hep_tools.call("fetch_sn_salt2_params", dataset=...)``
  (tc-261111_2-w1-d-09-47/48, see ``data/cache/fetch_sn_salt2_params-*.json``
  and ``data/MANIFEST.jsonl``) copied to ``data/``.
- With ``--fetch`` regenerated via ``hep_tools`` into ``data/cache``.

Outputs (to ``--out``)
----------------------
- ``task2_gamma_z.csv`` (10 rows, 15 cols per spec)
- ``task2_gamma_z_linearfit.json`` (per-sample gamma/beta trends)
- ``task2_gamma_beta_z.png`` (2×2 panels)

Reuse
-----
Fitter functions are imported from ``bootstrap_tripp`` to guarantee
identical logic; a local fallback is provided for stand-alone use.

"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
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

DEFAULT_X0 = [0.14, 3.0, 0.02, 0.10]
DEFAULT_BOUNDS = [(0.05, 0.30), (1.0, 4.5), (-0.3, 0.3), (0.02, 0.5)]
DEFAULT_MAXITER = 200
DEFAULT_N_BOOTSTRAP = 100
DEFAULT_SEED = 42

# Bins as specified: [0.01,0.05), [0.05,0.1), [0.1,0.3), [0.3,0.6), [0.6,10.0)
Z_BINS: List[Tuple[float, float]] = [
    (0.01, 0.05),
    (0.05, 0.10),
    (0.10, 0.30),
    (0.30, 0.60),
    (0.60, 10.0),
]

OUTPUT_CSV = "task2_gamma_z.csv"
OUTPUT_JSON = "task2_gamma_z_linearfit.json"
OUTPUT_PNG = "task2_gamma_beta_z.png"


# ---------------------------------------------------------------------------
# Try to reuse bootstrap_tripp fitter logic (guarantees identical MLE)
# ---------------------------------------------------------------------------

try:
    # Import the exact helpers so we don't duplicate numerics
    from ramp_cosmo_novel.bootstrap_tripp import (  # type: ignore
        compute_mu_theory as _bt_compute_mu,
        fit_tripp as _bt_fit_tripp,
        tripp_model as _bt_tripp_model,
        tripp_nll as _bt_tripp_nll,
    )

    HAS_BT = True
except Exception:  # pragma: no cover - fallback for isolated env
    HAS_BT = False
    _bt_compute_mu = None  # type: ignore
    _bt_fit_tripp = None  # type: ignore


# ---------------------------------------------------------------------------
# Local fitter (identical to bootstrap_tripp; used if import fails or for
# explicit documentation; when HAS_BT is True we delegate to the imported
# version, so there is a single source of truth).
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
    if HAS_BT and _bt_compute_mu is not None:
        return _bt_compute_mu(z, Om=Om, H0=H0)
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
    mB, x1, c, host_logmass, biasCor : np.ndarray
        SALT2 parameters.
    alpha, beta, gamma : float
        Tripp coefficients.

    Returns
    -------
    np.ndarray
        Standardised mu_obs before global offset M.
    """
    if HAS_BT and _bt_tripp_model is not None:
        return _bt_tripp_model(mB, x1, c, host_logmass, biasCor, alpha, beta, gamma)
    step = np.where(host_logmass > HOST_MASS_THRESHOLD, 0.5, -0.5)
    step = np.where(np.isnan(host_logmass), -0.5, step)
    return mB + alpha * x1 - beta * c + gamma * step - biasCor


def tripp_nll(
    params: np.ndarray,
    df: pd.DataFrame,
    mu_theory: np.ndarray,
    use_cov: bool = False,
) -> float:
    """
    Negative log-likelihood for Tripp fit (M marginalised).

    Parameters
    ----------
    params : array [alpha, beta, gamma, sigma_int]
    df : DataFrame
        SALT2 rows.
    mu_theory : array
        Theory mu(z).
    use_cov : bool
        Include COV terms if present.

    Returns
    -------
    float
        0.5*sum(log(var)+(res-delta)^2/var).
    """
    if HAS_BT and _bt_tripp_nll is not None:
        return _bt_tripp_nll(params, df, mu_theory, use_cov=use_cov)
    alpha, beta, gamma, sigma_int = params
    mu_obs = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        df["HOST_LOGMASS"].values,
        df["biasCor_mB"].values,
        alpha,
        beta,
        gamma,
    )
    var = (
        df["mBERR"].values ** 2
        + (alpha**2) * df["x1ERR"].values ** 2
        + (beta**2) * df["cERR"].values ** 2
        + sigma_int**2
    )
    if use_cov and all(k in df.columns for k in ["COV_x1_c", "COV_mB_x1", "COV_mB_c"]):
        var = (
            var
            + 2 * alpha * df["COV_mB_x1"].values
            - 2 * beta * df["COV_mB_c"].values
            - 2 * alpha * beta * df["COV_x1_c"].values
        )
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
        SALT2 rows for the bin.
    mu_theory : array
        Theory mu(z).
    x0 : list, optional
        Initial [alpha, beta, gamma, sigma_int].
    bounds : list of tuple, optional
        Bounds per parameter.
    use_cov : bool
        Include COV terms.
    maxiter : int
        L-BFGS-B maxiter.

    Returns
    -------
    dict
        Fitted parameters and diagnostics (alpha, beta, gamma,
        sigma_int, M, chi2, chi2_per_dof, success, etc.).
    """
    if HAS_BT and _bt_fit_tripp is not None:
        return _bt_fit_tripp(df, mu_theory, x0=x0, bounds=bounds, use_cov=use_cov, maxiter=maxiter)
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
    mu_obs = tripp_model(
        df["mB"].values,
        df["x1"].values,
        df["c"].values,
        df["HOST_LOGMASS"].values,
        df["biasCor_mB"].values,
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
        "delta_M": float(delta),
        "n_sn": int(len(df)),
        "success": bool(res.success),
        "nll": float(res.fun),
        "message": str(res.message),
        "use_cov": bool(use_cov),
    }


# ---------------------------------------------------------------------------
# Helpers: data location, weighted linear fit, plotting
# ---------------------------------------------------------------------------

def _resolve_csv(
    arg: str | Path | None,
    name: str,
    run_dir: Path,
) -> Path:
    """Resolve SALT2 CSV path from explicit arg, run_dir, or package data."""
    if arg is not None:
        return Path(arg)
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
    """
    Locate or fetch SALT2 CSVs.

    Parameters
    ----------
    run_dir : Path
        Preferred run directory.
    pantheon_csv, des_csv : path-like or None
        Explicit overrides.
    fetch : bool
        If True, call hep_tools.fetch_sn_salt2_params.
    out_dir : Path
        Output dir (used as fetch output_dir when fetching).

    Returns
    -------
    (pantheon_path, des_path)
    """
    if fetch:
        try:
            from hep_tools import available, call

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
                logger.warning("hep_tools not available; --fetch ignored (using cached data/)")
        except Exception as exc:
            logger.warning("Fetch failed: %s", exc)

    pantheon_path = _resolve_csv(pantheon_csv, "pantheonplus_salt2_params.csv", run_dir)
    des_path = _resolve_csv(des_csv, "des5yr_salt2_params.csv", run_dir)
    return pantheon_path, des_path


def weighted_linear_fit(
    x: np.ndarray,
    y: np.ndarray,
    yerr: np.ndarray,
) -> Dict[str, float]:
    """
    Weighted linear fit y = a + b*x with w=1/err^2.

    Parameters
    ----------
    x, y, yerr : np.ndarray
        Data; ``yerr`` must be >0. Non-finite entries are dropped.

    Returns
    -------
    dict
        a, a_err, b, b_err, b_sigma, chi2, dof, cov matrix entries.
    """
    mask = np.isfinite(x) & np.isfinite(y) & np.isfinite(yerr) & (yerr > 0)
    x = x[mask]
    y = y[mask]
    yerr = yerr[mask]
    n = len(x)
    if n < 3:
        logger.warning("weighted_linear_fit: only %d points after mask (need >=3)", n)
        # Still try with n>=2
        if n < 2:
            return {
                "a": float("nan"),
                "a_err": float("nan"),
                "b": float("nan"),
                "b_err": float("nan"),
                "b_sigma": float("nan"),
                "chi2": float("nan"),
                "dof": int(n - 2),
                "cov_aa": float("nan"),
                "cov_ab": float("nan"),
                "cov_bb": float("nan"),
                "n": int(n),
            }
    w = 1.0 / (yerr**2)
    # Design matrix
    # X^T W X
    S = np.sum(w)
    Sx = np.sum(w * x)
    Sy = np.sum(w * y)
    Sxx = np.sum(w * x * x)
    Sxy = np.sum(w * x * y)
    # Normal equations
    denom = S * Sxx - Sx * Sx
    if denom == 0:
        logger.warning("Singular X^T W X in weighted_linear_fit")
        return {
            "a": float("nan"),
            "a_err": float("nan"),
            "b": float("nan"),
            "b_err": float("nan"),
            "b_sigma": float("nan"),
            "chi2": float("nan"),
            "dof": int(n - 2),
            "cov_aa": float("nan"),
            "cov_ab": float("nan"),
            "cov_bb": float("nan"),
            "n": int(n),
        }
    b = (S * Sxy - Sx * Sy) / denom
    a = (Sxx * Sy - Sx * Sxy) / denom
    # Covariance = inv(X^T W X)
    # X^T W X = [[S, Sx],[Sx, Sxx]]
    # inv = 1/denom * [[Sxx, -Sx],[-Sx, S]]
    cov_aa = Sxx / denom
    cov_bb = S / denom
    cov_ab = -Sx / denom
    a_err = float(np.sqrt(max(cov_aa, 0)))
    b_err = float(np.sqrt(max(cov_bb, 0)))
    b_sigma = float(b / b_err) if b_err != 0 and np.isfinite(b_err) else float("nan")
    # chi2
    ypred = a + b * x
    chi2 = float(np.sum(w * (y - ypred) ** 2))
    dof = int(n - 2)
    return {
        "a": float(a),
        "a_err": a_err,
        "b": float(b),
        "b_err": b_err,
        "b_sigma": b_sigma,
        "chi2": chi2,
        "dof": dof,
        "cov_aa": float(cov_aa),
        "cov_ab": float(cov_ab),
        "cov_bb": float(cov_bb),
        "n": int(n),
    }


def _bin_dataframe(
    df: pd.DataFrame,
    sample: str,
    z_bins: List[Tuple[float, float]],
) -> List[Dict[str, Any]]:
    """
    Split DataFrame into bins (already filtered for z cuts).

    Returns list of dicts with df_bin, zmin, zmax, zmean, N.
    """
    binned = []
    for zmin, zmax in z_bins:
        # Include zmin, exclude zmax except last bin inclusive of upper
        if zmax >= 10:
            mask = (df["z"] >= zmin) & (df["z"] < zmax)  # 10 is far beyond data
        else:
            mask = (df["z"] >= zmin) & (df["z"] < zmax)
        df_bin = df[mask].copy()
        n = len(df_bin)
        zmean = float(df_bin["z"].mean()) if n > 0 else float("nan")
        binned.append(
            {
                "sample": sample,
                "zmin": float(zmin),
                "zmax": float(zmax),
                "zmean": zmean,
                "N": int(n),
                "df": df_bin,
            }
        )
    return binned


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
    fetch: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Fit Tripp parameters in 5 redshift bins for Pantheon+ and DES.

    Parameters
    ----------
    out : path-like
        Output directory where ``task2_gamma_z.csv``,
        ``task2_gamma_z_linearfit.json`` and ``task2_gamma_beta_z.png``
        are written. Created if missing.
    run_dir : path-like, optional
        Directory containing input SALT2 CSVs. Defaults to
        ``runs/261111_222442`` when present, else package ``data/``.
    pantheon_csv : path-like, optional
        Explicit path to ``pantheonplus_salt2_params.csv``.
    des_csv : path-like, optional
        Explicit path to ``des5yr_salt2_params.csv``.
    n_bootstrap : int
        Bootstrap resamples per bin (default 100; 50 if too slow).
    seed : int
        Random seed.
    maxiter : int
        L-BFGS-B maxiter (default 200, same as bootstrap_tripp).
    fetch : bool
        If True and hep_tools available, regenerate SALT2 CSVs.

    Returns
    -------
    dict
        JSON-serializable summary.
    """
    t0 = time.time()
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
    logger.info("Run dir (inputs): %s", run_path.resolve())
    logger.info("Bins: %s", Z_BINS)
    logger.info("n_bootstrap per bin: %d seed=%d maxiter=%d", n_bootstrap, seed, maxiter)
    logger.info("Fitter reuse: bootstrap_tripp imported = %s", HAS_BT)

    pantheon_path, des_path = _load_salt2_inputs(run_path, pantheon_csv, des_csv, fetch, out_dir)
    logger.info("Pantheon CSV: %s", pantheon_path)
    logger.info("DES CSV: %s", des_path)
    if not pantheon_path.is_file():
        raise FileNotFoundError(f"Pantheon+ CSV not found: {pantheon_path}")
    if not des_path.is_file():
        raise FileNotFoundError(f"DES CSV not found: {des_path}")

    df_pantheon = pd.read_csv(pantheon_path)
    df_des = pd.read_csv(des_path)
    logger.info("Loaded Pantheon+ %d rows, DES %d rows", df_pantheon.shape[0], df_des.shape[0])

    # Apply sample-specific redshift/calibrator cuts before binning
    # Pantheon+: exclude calibrators (z<0.01 or IS_CALIBRATOR==1) -> keep z>=0.01 & is_calibrator==0
    mask_p = (df_pantheon["z"] >= 0.01) & (df_pantheon["is_calibrator"] == 0)
    df_pantheon_f = df_pantheon[mask_p].copy()
    logger.info("Pantheon+ after cut (z>=0.01 & !cal): %d (removed %d)", len(df_pantheon_f), len(df_pantheon) - len(df_pantheon_f))
    # DES: include all z>=0.01 (or z>=0.0) -> keep z>=0.01
    # Spec says "for DES include all z>=0.01 (or z>=0.0 but bin accordingly)"
    # DES SALT2 has z>=0.025, so both equivalent; we use >=0.01 to be inclusive
    mask_d = df_des["z"] >= 0.01
    df_des_f = df_des[mask_d].copy()
    logger.info("DES after cut (z>=0.01): %d (removed %d)", len(df_des_f), len(df_des) - len(df_des_f))

    # Bin
    binned_p = _bin_dataframe(df_pantheon_f, "pantheonplus", Z_BINS)
    binned_d = _bin_dataframe(df_des_f, "des5yr", Z_BINS)

    for b in binned_p:
        logger.info("Pantheon+ bin [%.2f,%.2f) zmean=%.4f N=%d", b["zmin"], b["zmax"], b["zmean"], b["N"])
    for b in binned_d:
        logger.info("DES bin [%.2f,%.2f) zmean=%.4f N=%d", b["zmin"], b["zmax"], b["zmean"], b["N"])

    all_bins = binned_p + binned_d  # 10 bins

    rng = np.random.default_rng(seed)
    bounds = DEFAULT_BOUNDS

    rows: List[Dict[str, Any]] = []

    for bin_info in all_bins:
        sample = bin_info["sample"]
        zmin = bin_info["zmin"]
        zmax = bin_info["zmax"]
        zmean = bin_info["zmean"]
        N = bin_info["N"]
        df_bin = bin_info["df"]

        if N < 10:
            logger.warning("Bin %s [%.2f,%.2f) has N=%d <10, fit may be unstable", sample, zmin, zmax, N)
            # Still attempt fit, but record NaNs if fails
        # mu_theory for this bin
        mu_theory = compute_mu_theory(df_bin["z"].values, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL) if N > 0 else np.array([])

        # Best fit
        logger.info("Fitting best-fit for %s [%.2f,%.2f) N=%d zmean=%.4f ...", sample, zmin, zmax, N, zmean)
        try:
            best = fit_tripp(df_bin, mu_theory, x0=DEFAULT_X0, bounds=bounds, use_cov=False, maxiter=maxiter)
        except Exception as exc:
            logger.error("Best fit failed for %s [%.2f,%.2f): %s", sample, zmin, zmax, exc)
            best = {
                "alpha": float("nan"),
                "beta": float("nan"),
                "gamma": float("nan"),
                "sigma_int": float("nan"),
                "M": float("nan"),
                "chi2": float("nan"),
                "chi2_per_dof": float("nan"),
                "success": False,
                "message": str(exc),
            }

        logger.info(
            "Best %s [%.2f,%.2f): alpha=%.4f beta=%.4f gamma=%.4f sigma=%.4f M=%.4f chi2/dof=%.3f",
            sample, zmin, zmax, best["alpha"], best["beta"], best["gamma"], best["sigma_int"], best["M"], best.get("chi2_per_dof", float("nan")),
        )

        x0_boot = [best["alpha"], best["beta"], best["gamma"], best["sigma_int"]]
        # Clamp x0_boot to bounds if NaN
        for i, (lo, hi) in enumerate(bounds):
            if not np.isfinite(x0_boot[i]):
                x0_boot[i] = DEFAULT_X0[i]
            x0_boot[i] = float(np.clip(x0_boot[i], lo, hi))

        # Bootstrap
        alphas = np.zeros(n_bootstrap, dtype=float)
        betas = np.zeros(n_bootstrap, dtype=float)
        gammas = np.zeros(n_bootstrap, dtype=float)
        sigmas = np.zeros(n_bootstrap, dtype=float)
        Ms = np.zeros(n_bootstrap, dtype=float)
        n_fail = 0

        for i in range(n_bootstrap):
            idx = rng.integers(0, N, size=N) if N > 0 else np.array([], dtype=int)
            df_boot = df_bin.iloc[idx] if N > 0 else df_bin
            mu_boot = mu_theory[idx] if N > 0 else mu_theory
            try:
                bfit = fit_tripp(df_boot, mu_boot, x0=x0_boot, bounds=bounds, use_cov=False, maxiter=maxiter)
                alphas[i] = bfit["alpha"]
                betas[i] = bfit["beta"]
                gammas[i] = bfit["gamma"]
                sigmas[i] = bfit["sigma_int"]
                Ms[i] = bfit["M"]
                if not bfit.get("success", True):
                    n_fail += 1
            except Exception as exc:
                alphas[i] = np.nan
                betas[i] = np.nan
                gammas[i] = np.nan
                sigmas[i] = np.nan
                Ms[i] = np.nan
                n_fail += 1
            # Progress log every 25
            if (i + 1) % 25 == 0:
                logger.info("  bootstrap %s [%.2f,%.2f) %d/%d done (fail %d)", sample, zmin, zmax, i + 1, n_bootstrap, n_fail)

        alpha_err = float(np.nanstd(alphas, ddof=1)) if np.sum(np.isfinite(alphas)) > 1 else float("nan")
        beta_err = float(np.nanstd(betas, ddof=1)) if np.sum(np.isfinite(betas)) > 1 else float("nan")
        gamma_err = float(np.nanstd(gammas, ddof=1)) if np.sum(np.isfinite(gammas)) > 1 else float("nan")
        sigma_int_err = float(np.nanstd(sigmas, ddof=1)) if np.sum(np.isfinite(sigmas)) > 1 else float("nan")
        M_err = float(np.nanstd(Ms, ddof=1)) if np.sum(np.isfinite(Ms)) > 1 else float("nan")

        logger.info(
            "Bootstrap errors %s [%.2f,%.2f): alpha_err=%.5f beta_err=%.5f gamma_err=%.5f sigma_err=%.5f M_err=%.5f (fail %d/%d)",
            sample, zmin, zmax, alpha_err, beta_err, gamma_err, sigma_int_err, M_err, n_fail, n_bootstrap,
        )

        row = {
            "sample": sample,
            "zmin": zmin,
            "zmax": zmax,
            "zmean": zmean,
            "N": int(N),
            "alpha": float(best["alpha"]),
            "alpha_err": alpha_err,
            "beta": float(best["beta"]),
            "beta_err": beta_err,
            "gamma": float(best["gamma"]),
            "gamma_err": gamma_err,
            "sigma_int": float(best["sigma_int"]),
            "sigma_int_err": sigma_int_err,
            "M": float(best["M"]),
            "M_err": M_err,
        }
        rows.append(row)

    # Build DataFrame in required column order
    df_out = pd.DataFrame(
        rows,
        columns=[
            "sample",
            "zmin",
            "zmax",
            "zmean",
            "N",
            "alpha",
            "alpha_err",
            "beta",
            "beta_err",
            "gamma",
            "gamma_err",
            "sigma_int",
            "sigma_int_err",
            "M",
            "M_err",
        ],
    )
    # Sort by sample then zmin
    df_out = df_out.sort_values(["sample", "zmin"]).reset_index(drop=True)

    csv_path = out_dir / OUTPUT_CSV
    df_out.to_csv(csv_path, index=False, float_format="%.6f")
    logger.info("Wrote %s (%d rows)", csv_path, len(df_out))
    # Also print first rows
    logger.info("\n%s", df_out.to_string(index=False))

    # -------------------------------------------------------------------
    # Weighted linear fits per sample
    # -------------------------------------------------------------------
    linearfit: Dict[str, Any] = {}
    for sample in ["pantheonplus", "des5yr"]:
        sub = df_out[df_out["sample"] == sample]
        x = sub["zmean"].values.astype(float)
        # gamma(z)
        y_g = sub["gamma"].values.astype(float)
        ye_g = sub["gamma_err"].values.astype(float)
        fit_g = weighted_linear_fit(x, y_g, ye_g)
        # beta(z)
        y_b = sub["beta"].values.astype(float)
        ye_b = sub["beta_err"].values.astype(float)
        fit_b = weighted_linear_fit(x, y_b, ye_b)

        logger.info(
            "Linear fit %s gamma(z)=gamma0+gamma1*z: gamma0=%.5f +/- %.5f gamma1=%.5f +/- %.5f sigma=%.2f chi2=%.2f dof=%d",
            sample, fit_g["a"], fit_g["a_err"], fit_g["b"], fit_g["b_err"], fit_g["b_sigma"], fit_g["chi2"], fit_g["dof"],
        )
        logger.info(
            "Linear fit %s beta(z)=beta0+beta1*z: beta0=%.5f +/- %.5f beta1=%.5f +/- %.5f sigma=%.2f chi2=%.2f dof=%d",
            sample, fit_b["a"], fit_b["a_err"], fit_b["b"], fit_b["b_err"], fit_b["b_sigma"], fit_b["chi2"], fit_b["dof"],
        )

        linearfit[sample] = {
            "gamma0": fit_g["a"],
            "gamma0_err": fit_g["a_err"],
            "gamma1": fit_g["b"],
            "gamma1_err": fit_g["b_err"],
            "gamma1_sigma": fit_g["b_sigma"],
            "beta0": fit_b["a"],
            "beta0_err": fit_b["a_err"],
            "beta1": fit_b["b"],
            "beta1_err": fit_b["b_err"],
            "beta1_sigma": fit_b["b_sigma"],
            "chi2_gamma": fit_g["chi2"],
            "chi2_beta": fit_b["chi2"],
            # extra provenance
            "dof_gamma": fit_g["dof"],
            "dof_beta": fit_b["dof"],
            "n_bins": len(x),
            "zmean": [float(v) for v in x],
            "gamma": [float(v) for v in y_g],
            "gamma_err": [float(v) for v in ye_g],
            "beta": [float(v) for v in y_b],
            "beta_err": [float(v) for v in ye_b],
            "gamma_fit_cov_aa": fit_g["cov_aa"],
            "gamma_fit_cov_ab": fit_g["cov_ab"],
            "gamma_fit_cov_bb": fit_g["cov_bb"],
            "beta_fit_cov_aa": fit_b["cov_aa"],
            "beta_fit_cov_ab": fit_b["cov_ab"],
            "beta_fit_cov_bb": fit_b["cov_bb"],
        }

    json_path = out_dir / OUTPUT_JSON
    # Also include provenance
    summary_to_save = {
        **linearfit,
        "_meta": {
            "out_dir": str(out_dir.resolve()),
            "run_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
            "pantheon_csv": str(pantheon_path),
            "des_csv": str(des_path),
            "bins": [[float(a), float(b)] for a, b in Z_BINS],
            "n_bootstrap": int(n_bootstrap),
            "seed": int(seed),
            "maxiter": int(maxiter),
            "OM_FIDUCIAL": OM_FIDUCIAL,
            "H0_FIDUCIAL": H0_FIDUCIAL,
            "HOST_MASS_THRESHOLD": HOST_MASS_THRESHOLD,
            "bounds": DEFAULT_BOUNDS,
            "x0": DEFAULT_X0,
            "fitter_reuse": "ramp_cosmo_novel.bootstrap_tripp" if HAS_BT else "local (identical)",
            "elapsed_sec": float(time.time() - t0),
            "outputs": {
                "csv": str((out_dir / OUTPUT_CSV).resolve()),
                "json": str((out_dir / OUTPUT_JSON).resolve()),
                "png": str((out_dir / OUTPUT_PNG).resolve()),
            },
        },
    }
    # For backward compatibility, also provide top-level entries with required keys
    # The spec says entries for each sample: {gamma0, gamma0_err, gamma1, gamma1_err, gamma1_sigma, beta0, beta0_err, beta1, beta1_err, beta1_sigma, chi2_gamma, chi2_beta}
    # We already have those plus extras; keep them.

    json_path.write_text(json.dumps(summary_to_save, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote %s", json_path)

    # -------------------------------------------------------------------
    # Figure 2x2 panels
    # -------------------------------------------------------------------
    png_path = out_dir / OUTPUT_PNG
    try:
        fig, axes = plt.subplots(2, 2, figsize=(10, 8), sharex=False, sharey=False)
        # Layout: rows gamma/beta, cols Pantheon/DES
        # Top-left gamma Pantheon, top-right gamma DES
        # Bottom-left beta Pantheon, bottom-right beta DES
        samples_for_fig = ["pantheonplus", "des5yr"]
        titles = {"pantheonplus": "Pantheon+", "des5yr": "DES-SN5YR"}
        # Helper to draw one panel
        for col, sample in enumerate(samples_for_fig):
            sub = df_out[df_out["sample"] == sample].sort_values("zmean")
            x = sub["zmean"].values
            # gamma panel (row 0)
            ax_g = axes[0, col]
            y_g = sub["gamma"].values
            ye_g = sub["gamma_err"].values
            ax_g.errorbar(x, y_g, yerr=ye_g, fmt="o", color="C0", ecolor="C0", capsize=3, label="binned $\\gamma$")
            # linear fit line
            lf = linearfit[sample]
            # draw line across observed zmean range plus extension
            x_line = np.linspace(0.0, 0.9, 100) if sample == "pantheonplus" else np.linspace(0.0, 0.85, 100)
            # Use gamma fit
            y_line_g = lf["gamma0"] + lf["gamma1"] * x_line
            ax_g.plot(x_line, y_line_g, color="C1", lw=1.5, ls="--", label=f'fit: $\\gamma_0$={lf["gamma0"]:.3f}$\\pm${lf["gamma0_err"]:.3f}\n$\\gamma_1$={lf["gamma1"]:.3f}$\\pm${lf["gamma1_err"]:.3f}\n$\\gamma_1/\\sigma$={lf["gamma1_sigma"]:.2f}')
            ax_g.axhline(0, color="gray", lw=0.8, ls=":")
            ax_g.set_ylabel("$\\gamma$ (host mass step) [mag]")
            ax_g.set_title(f'{titles[sample]}: $\\gamma(z)$  $\\chi^2$={lf["chi2_gamma"]:.2f} dof={lf["dof_gamma"]}')
            ax_g.legend(fontsize=8, loc="best")
            ax_g.set_xlim(-0.02, 0.95)
            # beta panel (row 1)
            ax_b = axes[1, col]
            y_b = sub["beta"].values
            ye_b = sub["beta_err"].values
            ax_b.errorbar(x, y_b, yerr=ye_b, fmt="s", color="C2", ecolor="C2", capsize=3, label="binned $\\beta$")
            y_line_b = lf["beta0"] + lf["beta1"] * x_line
            ax_b.plot(x_line, y_line_b, color="C3", lw=1.5, ls="--", label=f'fit: $\\beta_0$={lf["beta0"]:.3f}$\\pm${lf["beta0_err"]:.3f}\n$\\beta_1$={lf["beta1"]:.3f}$\\pm${lf["beta1_err"]:.3f}\n$\\beta_1/\\sigma$={lf["beta1_sigma"]:.2f}')
            ax_b.set_xlabel("$z_\\mathrm{mean}$")
            ax_b.set_ylabel("$\\beta$ (colour)")
            ax_b.set_title(f'{titles[sample]}: $\\beta(z)$  $\\chi^2$={lf["chi2_beta"]:.2f} dof={lf["dof_beta"]}')
            ax_b.legend(fontsize=8, loc="best")
            ax_b.set_xlim(-0.02, 0.95)

        fig.suptitle("$\\gamma(z)$ and $\\beta(z)$ in 5 redshift bins (diagonal Tripp MLE, 100 bootstraps)", fontsize=11)
        fig.tight_layout(rect=[0, 0, 1, 0.96])
        fig.savefig(png_path, dpi=150)
        plt.close(fig)
        logger.info("Wrote %s", png_path)
    except Exception as exc:
        logger.warning("Figure failed: %s", exc)
        import traceback

        traceback.print_exc()

    elapsed = time.time() - t0
    logger.info("Done in %.1f sec", elapsed)

    # Return summary
    summary: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "run_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
        "pantheon_csv": str(pantheon_path),
        "des_csv": str(des_path),
        "bins": [[float(a), float(b)] for a, b in Z_BINS],
        "n_bootstrap": int(n_bootstrap),
        "seed": int(seed),
        "maxiter": int(maxiter),
        "elapsed_sec": float(elapsed),
        "rows": rows,
        "linearfit": linearfit,
        "outputs": {
            "csv": str((out_dir / OUTPUT_CSV).resolve()),
            "json": str((out_dir / OUTPUT_JSON).resolve()),
            "png": str((out_dir / OUTPUT_PNG).resolve()),
        },
        "config": {
            "HOST_MASS_THRESHOLD": HOST_MASS_THRESHOLD,
            "OM_FIDUCIAL": OM_FIDUCIAL,
            "H0_FIDUCIAL": H0_FIDUCIAL,
            "bounds": DEFAULT_BOUNDS,
            "x0": DEFAULT_X0,
            "Z_BINS": Z_BINS,
        },
    }
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gamma(z) and beta(z) in 5 redshift bins")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--run-dir", type=str, default=None, help="Input run directory containing SALT2 CSVs")
    parser.add_argument("--pantheon-csv", type=str, default=None, help="Path to pantheonplus_salt2_params.csv")
    parser.add_argument("--des-csv", type=str, default=None, help="Path to des5yr_salt2_params.csv")
    parser.add_argument("--n-bootstrap", type=int, default=DEFAULT_N_BOOTSTRAP, help="Bootstrap resamples per bin (default 100)")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed")
    parser.add_argument("--maxiter", type=int, default=DEFAULT_MAXITER, help="L-BFGS-B maxiter")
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
        fetch=args.fetch,
    )
    print(f"\nDone. Outputs in {Path(args.out).resolve()}", file=sys.stderr)
    print(json.dumps(result, indent=2, default=str))
