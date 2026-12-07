"""
Bootstrap errors for Tripp splits (100 resamples).

This module reuses the Tripp fitter from ``inspect_sn_salt2`` (diagonal,
analytic M marginalisation, L-BFGS-B) to fit SN Ia SALT2 parameters in
redshift splits and estimate parameter errors via bootstrap resampling.

Tripp model
-----------
``mu = mB + alpha*x1 - beta*c + gamma*step - biasCor_mB``
with ``step = +0.5`` for ``HOST_LOGMASS > 10`` else ``-0.5`` (NaN -> -0.5).
``sigma_int`` added in quadrature to the diagonal variance:
``var = mBERR^2 + alpha^2 x1ERR^2 + beta^2 cERR^2 + sigma_int^2``.
``mu_theory(z)`` from ``FlatLambdaCDM(H0=70, Om0=0.3)`` via astropy;
global offset ``M`` (degenerate with H0) is analytically marginalised as
weighted mean ``delta = sum((mu_obs-mu_th)/var)/sum(1/var)`` and reported
as ``M``.  Likelihood ``-2lnL = sum(log var + (res-delta)^2/var)`` minimised
via ``scipy.optimize.minimize`` L-BFGS-B.

Splits
------
- Pantheon+ ``z<0.1`` : ``0.01 < z < 0.1`` and ``is_calibrator==0``
- Pantheon+ ``z>0.1`` : ``z >= 0.1`` and ``is_calibrator==0``
- DES-SN5YR ``z<0.1`` : ``z < 0.1``
- DES-SN5YR ``z>0.1`` : ``z >= 0.1``

For each split: one best-fit, then 100 bootstrap resamples (sample with
replacement, same N, refit with same starting point, L-BFGS-B maxiter 200).
Bootstrap standard deviation is taken as parameter error.

Data provenance
---------------
- ``pantheonplus_salt2_params.csv`` (1701 SNe) and
  ``des5yr_salt2_params.csv`` (1829 SNe) in
  ``runs/261111_222442/`` from
  ``hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus"/"des5yr")``
  (tc-261111_2-w1-d-09-47/48, see ``data/cache/fetch_sn_salt2_params-*.json``)
  and copied to ``data/`` (see ``data/MANIFEST.jsonl``).  The six
  ``standardize_sn_salt2`` summaries in that run are the reference for the
  splits.
- With ``--fetch`` the module regenerates the SALT2 CSVs via
  ``fetch_sn_salt2_params`` into ``data/cache`` for offline reruns.

Outputs (to ``--out``)
----------------------
- ``task1_bootstrap_results.csv`` (4 rows, 13 cols: sample/split/N/alpha/...)
- ``task1_deltas.csv`` (2 rows: sample/Delta_gamma/... Delta = high-low)
- ``task1_bootstrap.npz`` (bootstrap arrays per split/parameter, shape 100)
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
from astropy.cosmology import FlatLambdaCDM
from scipy.optimize import minimize

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants (reuse inspect_sn_salt2 values)
# ---------------------------------------------------------------------------

DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442"
)
PKG_DATA = Path(__file__).resolve().parents[1] / "data"

HOST_MASS_THRESHOLD = 10.0
OM_FIDUCIAL = 0.3
H0_FIDUCIAL = 70.0

# Fit defaults (same bounds/x0 as inspect_sn_salt2, but maxiter 200 per task)
DEFAULT_X0 = [0.14, 3.0, 0.02, 0.10]
DEFAULT_BOUNDS = [(0.05, 0.30), (1.0, 4.5), (-0.3, 0.3), (0.02, 0.5)]
DEFAULT_MAXITER = 200
DEFAULT_N_BOOTSTRAP = 100
DEFAULT_SEED = 42

# Output filenames (absolute paths given by task)
OUTPUT_RESULTS_CSV = "task1_bootstrap_results.csv"
OUTPUT_DELTAS_CSV = "task1_deltas.csv"
OUTPUT_NPZ = "task1_bootstrap.npz"


# ---------------------------------------------------------------------------
# Tripp helpers (identical to inspect_sn_salt2; re-implemented here to allow
# maxiter=200 and to avoid importing-side effects, but logic is the same)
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
        Tripp parameters.
    df : DataFrame
        SALT2 table.
    mu_theory : array
        Theory mu(z).
    use_cov : bool
        Include off-diagonal COV terms if present.

    Returns
    -------
    float
        0.5*sum(log(var)+(res-delta)^2/var).
    """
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
    if use_cov:
        if all(k in df.columns for k in ["COV_x1_c", "COV_mB_x1", "COV_mB_c"]):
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
        SALT2 rows for the split.
    mu_theory : array
        Theory mu(z) same length as df.
    x0 : list, optional
        Initial [alpha, beta, gamma, sigma_int].
    bounds : list of tuple, optional
        Bounds for each parameter.
    use_cov : bool
        Whether to include COV terms.
    maxiter : int
        L-BFGS-B maxiter (task requires 200).

    Returns
    -------
    dict
        Fitted parameters and diagnostics.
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
    # Compute M (delta) and chi2 at best fit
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
    # Fallback: default run dir (even if run_dir was something else)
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
        Preferred run directory containing the CSVs.
    pantheon_csv, des_csv : path-like or None
        Explicit overrides.
    fetch : bool
        If True, call hep_tools.fetch_sn_salt2_params.
    out_dir : Path
        Output dir (used as fetch output_dir when fetching).

    Returns
    -------
    (pantheon_path, des_path) : tuple of Path
    """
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
                # After fetch, prefer freshly fetched files if they exist
                # (tool writes to output_dir)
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
    Bootstrap Tripp fits for 4 redshift splits.

    Parameters
    ----------
    out : path-like
        Output directory where ``task1_bootstrap_results.csv``,
        ``task1_deltas.csv`` and ``task1_bootstrap.npz`` are written.
        Created if missing.
    run_dir : path-like, optional
        Directory containing input SALT2 CSVs. Defaults to
        ``runs/261111_222442`` when that path exists, otherwise to package
        ``data/``.
    pantheon_csv : path-like, optional
        Explicit path to ``pantheonplus_salt2_params.csv``.
    des_csv : path-like, optional
        Explicit path to ``des5yr_salt2_params.csv``.
    n_bootstrap : int
        Number of bootstrap resamples per split (default 100).
    seed : int
        Random seed for bootstrap.
    maxiter : int
        L-BFGS-B maxiter (default 200 per task).
    fetch : bool
        If True and hep_tools is available, regenerate SALT2 CSVs via
        ``fetch_sn_salt2_params`` into ``data/cache``.

    Returns
    -------
    dict
        JSON-serializable summary with best-fits, bootstrap errors and
        delta significances.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Resolve run_dir
    if run_dir is not None:
        run_path = Path(run_dir)
    elif DEFAULT_RUN_DIR.exists():
        run_path = DEFAULT_RUN_DIR
    else:
        run_path = PKG_DATA

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output dir: %s", out_dir.resolve())
    logger.info("Run dir (inputs): %s", run_path.resolve())

    pantheon_path, des_path = _load_salt2_inputs(run_path, pantheon_csv, des_csv, fetch, out_dir)
    logger.info("Pantheon CSV: %s", pantheon_path)
    logger.info("DES CSV: %s", des_path)

    if not pantheon_path.is_file():
        raise FileNotFoundError(f"Pantheon+ CSV not found: {pantheon_path}")
    if not des_path.is_file():
        raise FileNotFoundError(f"DES CSV not found: {des_path}")

    df_pantheon = pd.read_csv(pantheon_path)
    df_des = pd.read_csv(des_path)
    logger.info("Loaded Pantheon+ %s rows, DES %s rows", df_pantheon.shape[0], df_des.shape[0])

    # Define splits exactly as task
    cases: List[Tuple[str, str, pd.DataFrame]] = []
    # Pantheon+ z<0.1 : 0.01<z<0.1 exclude calibrators
    mask_p_low = (df_pantheon["z"] > 0.01) & (df_pantheon["z"] < 0.1) & (df_pantheon["is_calibrator"] == 0)
    df_p_low = df_pantheon[mask_p_low].copy()
    cases.append(("pantheonplus", "z<0.1", df_p_low))
    # Pantheon+ z>0.1 : z>=0.1 exclude calibrators (calibrators at low-z anyway)
    mask_p_high = (df_pantheon["z"] >= 0.1) & (df_pantheon["is_calibrator"] == 0)
    df_p_high = df_pantheon[mask_p_high].copy()
    cases.append(("pantheonplus", "z>0.1", df_p_high))
    # DES z<0.1
    mask_d_low = df_des["z"] < 0.1
    df_d_low = df_des[mask_d_low].copy()
    cases.append(("des5yr", "z<0.1", df_d_low))
    # DES z>0.1
    mask_d_high = df_des["z"] >= 0.1
    df_d_high = df_des[mask_d_high].copy()
    cases.append(("des5yr", "z>0.1", df_d_high))

    for sample, split, df in cases:
        logger.info("Case %s %s N=%d", sample, split, len(df))

    rng = np.random.default_rng(seed)
    bounds = DEFAULT_BOUNDS

    # Storage
    results: List[Dict[str, Any]] = []
    bootstrap_storage: Dict[str, np.ndarray] = {}
    # For deltas, group by sample
    per_sample: Dict[str, Dict[str, Dict[str, Any]]] = {"pantheonplus": {}, "des5yr": {}}

    for sample, split, df_case in cases:
        N = len(df_case)
        z = df_case["z"].values
        mu_theory = compute_mu_theory(z, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL)

        # Initial best-fit from default x0
        logger.info("Fitting best-fit for %s %s N=%d ...", sample, split, N)
        best = fit_tripp(df_case, mu_theory, x0=DEFAULT_X0, bounds=bounds, use_cov=False, maxiter=maxiter)
        logger.info(
            "Best %s %s: alpha=%.5f beta=%.5f gamma=%.5f sigma_int=%.5f M=%.5f chi2/dof=%.3f success=%s",
            sample,
            split,
            best["alpha"],
            best["beta"],
            best["gamma"],
            best["sigma_int"],
            best["M"],
            best["chi2_per_dof"],
            best["success"],
        )

        x0_boot = [best["alpha"], best["beta"], best["gamma"], best["sigma_int"]]

        # Bootstrap arrays
        alphas = np.zeros(n_bootstrap, dtype=float)
        betas = np.zeros(n_bootstrap, dtype=float)
        gammas = np.zeros(n_bootstrap, dtype=float)
        sigmas = np.zeros(n_bootstrap, dtype=float)
        Ms = np.zeros(n_bootstrap, dtype=float)
        # Track failures
        n_fail = 0

        for i in range(n_bootstrap):
            idx = rng.integers(0, N, size=N)  # sample with replacement
            # Need to ensure mu_theory alignment: mu_theory[idx]
            # Use iloc for DataFrame sampling
            df_boot = df_case.iloc[idx]
            mu_boot = mu_theory[idx]
            try:
                bfit = fit_tripp(df_boot, mu_boot, x0=x0_boot, bounds=bounds, use_cov=False, maxiter=maxiter)
                # If fit failed but parameters within bounds, still record
                alphas[i] = bfit["alpha"]
                betas[i] = bfit["beta"]
                gammas[i] = bfit["gamma"]
                sigmas[i] = bfit["sigma_int"]
                Ms[i] = bfit["M"]
                if not bfit["success"]:
                    n_fail += 1
            except Exception as exc:
                logger.warning("Bootstrap fit failed %s %s iter %d: %s", sample, split, i, exc)
                # On failure, fill with NaN and count
                alphas[i] = np.nan
                betas[i] = np.nan
                gammas[i] = np.nan
                sigmas[i] = np.nan
                Ms[i] = np.nan
                n_fail += 1
            if (i + 1) % 20 == 0:
                logger.info("  bootstrap %s %s %d/%d done (fail=%d)", sample, split, i + 1, n_bootstrap, n_fail)

        # Compute bootstrap std (ignore NaN)
        alpha_err = float(np.nanstd(alphas, ddof=1))
        beta_err = float(np.nanstd(betas, ddof=1))
        gamma_err = float(np.nanstd(gammas, ddof=1))
        sigma_int_err = float(np.nanstd(sigmas, ddof=1))
        M_err = float(np.nanstd(Ms, ddof=1))

        logger.info(
            "Bootstrap errors %s %s: alpha_err=%.5f beta_err=%.5f gamma_err=%.5f sigma_err=%.5f M_err=%.5f (fail %d/%d)",
            sample,
            split,
            alpha_err,
            beta_err,
            gamma_err,
            sigma_int_err,
            M_err,
            n_fail,
            n_bootstrap,
        )

        # Store result row
        row = {
            "sample": sample,
            "split": split,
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
        results.append(row)
        per_sample[sample][split] = row

        # Save bootstrap arrays for npz: sanitized keys low/high
        split_key = "low" if "z<0.1" in split else "high"
        prefix = f"{sample}_{split_key}"
        bootstrap_storage[f"{prefix}_alpha"] = alphas
        bootstrap_storage[f"{prefix}_beta"] = betas
        bootstrap_storage[f"{prefix}_gamma"] = gammas
        bootstrap_storage[f"{prefix}_sigma_int"] = sigmas
        bootstrap_storage[f"{prefix}_M"] = Ms
        # Also store with original split string sanitized for completeness
        s_san = split.replace("<", "lt").replace(">", "gt")
        prefix2 = f"{sample}_{s_san}"
        bootstrap_storage[f"{prefix2}_alpha"] = alphas
        bootstrap_storage[f"{prefix2}_beta"] = betas
        bootstrap_storage[f"{prefix2}_gamma"] = gammas
        bootstrap_storage[f"{prefix2}_sigma_int"] = sigmas
        bootstrap_storage[f"{prefix2}_M"] = Ms

        # Also keep best-fit storage for reference
        bootstrap_storage[f"{prefix}_best_alpha"] = np.array([best["alpha"]])
        bootstrap_storage[f"{prefix}_best_beta"] = np.array([best["beta"]])
        bootstrap_storage[f"{prefix}_best_gamma"] = np.array([best["gamma"]])
        bootstrap_storage[f"{prefix}_best_sigma_int"] = np.array([best["sigma_int"]])
        bootstrap_storage[f"{prefix}_best_M"] = np.array([best["M"]])

    # Build results DataFrame
    df_results = pd.DataFrame(results, columns=["sample", "split", "N", "alpha", "alpha_err", "beta", "beta_err", "gamma", "gamma_err", "sigma_int", "sigma_int_err", "M", "M_err"])
    # Ensure ordering: pantheonplus low, high, des5yr low, high (as cases order)
    results_csv_path = out_dir / OUTPUT_RESULTS_CSV
    df_results.to_csv(results_csv_path, index=False, float_format="%.6f")
    logger.info("Wrote %s", results_csv_path)

    # Build deltas DataFrame: one row per sample
    delta_rows: List[Dict[str, Any]] = []
    for sample in ["pantheonplus", "des5yr"]:
        low = per_sample[sample].get("z<0.1")
        high = per_sample[sample].get("z>0.1")
        if low is None or high is None:
            logger.warning("Missing split for %s", sample)
            continue
        # Deltas high - low
        Delta_gamma = float(high["gamma"] - low["gamma"])
        Delta_gamma_err = float(np.sqrt(high["gamma_err"] ** 2 + low["gamma_err"] ** 2))
        Delta_gamma_sigma = float(Delta_gamma / Delta_gamma_err) if Delta_gamma_err != 0 else float("nan")

        Delta_beta = float(high["beta"] - low["beta"])
        Delta_beta_err = float(np.sqrt(high["beta_err"] ** 2 + low["beta_err"] ** 2))
        Delta_beta_sigma = float(Delta_beta / Delta_beta_err) if Delta_beta_err != 0 else float("nan")

        Delta_alpha = float(high["alpha"] - low["alpha"])
        Delta_alpha_err = float(np.sqrt(high["alpha_err"] ** 2 + low["alpha_err"] ** 2))
        Delta_alpha_sigma = float(Delta_alpha / Delta_alpha_err) if Delta_alpha_err != 0 else float("nan")

        delta_rows.append(
            {
                "sample": sample,
                "Delta_gamma": Delta_gamma,
                "Delta_gamma_err": Delta_gamma_err,
                "Delta_gamma_sigma": Delta_gamma_sigma,
                "Delta_beta": Delta_beta,
                "Delta_beta_err": Delta_beta_err,
                "Delta_beta_sigma": Delta_beta_sigma,
                "Delta_alpha": Delta_alpha,
                "Delta_alpha_err": Delta_alpha_err,
                "Delta_alpha_sigma": Delta_alpha_sigma,
            }
        )
        logger.info(
            "Delta %s: gamma %.5f +/- %.5f (%.2f sigma) beta %.5f +/- %.5f (%.2f sigma) alpha %.5f +/- %.5f (%.2f sigma)",
            sample,
            Delta_gamma,
            Delta_gamma_err,
            Delta_gamma_sigma,
            Delta_beta,
            Delta_beta_err,
            Delta_beta_sigma,
            Delta_alpha,
            Delta_alpha_err,
            Delta_alpha_sigma,
        )

    df_deltas = pd.DataFrame(
        delta_rows,
        columns=[
            "sample",
            "Delta_gamma",
            "Delta_gamma_err",
            "Delta_gamma_sigma",
            "Delta_beta",
            "Delta_beta_err",
            "Delta_beta_sigma",
            "Delta_alpha",
            "Delta_alpha_err",
            "Delta_alpha_sigma",
        ],
    )
    deltas_csv_path = out_dir / OUTPUT_DELTAS_CSV
    df_deltas.to_csv(deltas_csv_path, index=False, float_format="%.6f")
    logger.info("Wrote %s", deltas_csv_path)

    # Save bootstrap arrays to npz
    npz_path = out_dir / OUTPUT_NPZ
    # Add metadata
    bootstrap_storage["_seed"] = np.array([seed])
    bootstrap_storage["_n_bootstrap"] = np.array([n_bootstrap])
    bootstrap_storage["_OM_FIDUCIAL"] = np.array([OM_FIDUCIAL])
    bootstrap_storage["_H0_FIDUCIAL"] = np.array([H0_FIDUCIAL])
    bootstrap_storage["_HOST_MASS_THRESHOLD"] = np.array([HOST_MASS_THRESHOLD])
    np.savez(npz_path, **bootstrap_storage)
    logger.info("Wrote %s (%d arrays)", npz_path, len(bootstrap_storage))

    # Summary JSON return
    summary: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "run_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
        "pantheon_csv": str(pantheon_path),
        "des_csv": str(des_path),
        "n_bootstrap": int(n_bootstrap),
        "seed": int(seed),
        "maxiter": int(maxiter),
        "cases": [
            {"sample": r["sample"], "split": r["split"], "N": r["N"], "alpha": r["alpha"], "beta": r["beta"], "gamma": r["gamma"], "sigma_int": r["sigma_int"], "M": r["M"]}
            for r in results
        ],
        "bootstrap_errors": [
            {"sample": r["sample"], "split": r["split"], "alpha_err": r["alpha_err"], "beta_err": r["beta_err"], "gamma_err": r["gamma_err"], "sigma_int_err": r["sigma_int_err"], "M_err": r["M_err"]}
            for r in results
        ],
        "deltas": delta_rows,
        "outputs": {
            "results_csv": str(results_csv_path.resolve()),
            "deltas_csv": str(deltas_csv_path.resolve()),
            "npz": str(npz_path.resolve()),
        },
        "inputs": {
            "pantheon_csv": str(pantheon_path),
            "des_csv": str(des_path),
        },
        "config": {
            "HOST_MASS_THRESHOLD": HOST_MASS_THRESHOLD,
            "OM_FIDUCIAL": OM_FIDUCIAL,
            "H0_FIDUCIAL": H0_FIDUCIAL,
            "bounds": DEFAULT_BOUNDS,
            "x0": DEFAULT_X0,
        },
    }

    # Also write a small json summary to out dir for provenance
    json_path = out_dir / "task1_bootstrap_summary.json"
    json_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote %s", json_path)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bootstrap errors for Tripp splits (100 resamples)")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--run-dir", type=str, default=None, help="Input run directory containing SALT2 CSVs")
    parser.add_argument("--pantheon-csv", type=str, default=None, help="Path to pantheonplus_salt2_params.csv")
    parser.add_argument("--des-csv", type=str, default=None, help="Path to des5yr_salt2_params.csv")
    parser.add_argument("--n-bootstrap", type=int, default=DEFAULT_N_BOOTSTRAP, help="Number of bootstrap resamples")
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

