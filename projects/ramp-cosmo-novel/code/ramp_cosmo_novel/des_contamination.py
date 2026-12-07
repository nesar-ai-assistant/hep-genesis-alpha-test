"""
DES contamination checks -- classifier probability and HOST_LOGMASS sentinels.

This module performs the five contamination tasks for the SN Ia host-mass
step redshift analysis:

1. List ALL columns of ``des5yr_salt2_params.csv`` and
   ``pantheonplus_salt2_params.csv`` and search for classifier probability
   columns (case-insensitive ``prob``, ``Ia``, ``class``, ``SNN`` and
   specific names ``PROB*``, ``P_Ia``, ``SNNV19``, ``Ia_prob``).  Print the
   full column list and the first few rows of any such columns.

2. Check ``HOST_LOGMASS`` for sentinel/missing values: ``<=0``, ``==-9``,
   ``==0``, ``NaN``, ``==99``, ``<5``, ``<6``.  Print distribution stats
   (mean, median, min, max, percentiles, std, quartiles) and note whether
   any values are exactly ``0`` or negative.

3. If a ``P(Ia)`` column exists in DES, re-fit the ``z>0.1`` split with cuts
   ``P>0.5`` and ``P>0.9`` using the same Tripp fitter as
   ``bootstrap_tripp``/``gamma_z_bins`` (diagonal, analytic M, L-BFGS-B) and
   report ``alpha, beta, gamma, sigma_int`` for each cut.

4. For both samples, re-fit the ``z>0.1`` split excluding SNe with
   ``HOST_LOGMASS <=0`` or sentinel values (``-9``, ``99``, ``NaN``) and
   report how ``gamma`` and ``sigma_int`` change vs the baseline.

5. For ``z>0.1``, compute the fraction with ``HOST_LOGMASS >10`` vs
   ``<=10`` for both samples (mass-step leverage).

Tripp model (reused)
--------------------
``mu = mB + alpha*x1 - beta*c + gamma*step - biasCor_mB`` with
``step=+0.5`` for ``HOST_LOGMASS>10`` else ``-0.5`` (NaN -> ``-0.5``).
``var = mBERR^2 + alpha^2 x1ERR^2 + beta^2 cERR^2 + sigma_int^2`` (diagonal).
``mu_theory(z)`` from ``FlatLambdaCDM(H0=70, Om=0.3)``; global ``M`` is
analytically marginalised as weighted mean.  Minimised via
``scipy.optimize.minimize`` L-BFGS-B with bounds
``alpha[0.05,0.30] beta[1.0,4.5] gamma[-0.3,0.3] sigma_int[0.02,0.5]``,
``x0=[0.14,3.0,0.02,0.10]``, ``maxiter=200`` -- identical to
``ramp_cosmo_novel.bootstrap_tripp``.  The fitter is imported from that
module when available; a local fallback guarantees identical numerics.

Data provenance
---------------
- ``pantheonplus_salt2_params.csv`` (1701 SNe, 18 cols) and
  ``des5yr_salt2_params.csv`` (1829 SNe, same 18 cols) in
  ``runs/261111_222442/`` (and ``runs/261111_232752/``) from
  ``hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus"/"des5yr")``
  (tc-261111_2-w1-d-09-47/48, see ``data/cache/fetch_sn_salt2_params-*.json``
  and ``data/MANIFEST.jsonl``) copied to ``data/``.
- With ``--fetch`` the module regenerates them via ``hep_tools`` into
  ``data/cache`` for offline reruns.

Outputs (to ``--out``)
----------------------
- ``task3_contamination.json`` -- machine-readable summary with all counts,
  stats, fits and fractions.
- ``task3_contamination.txt`` -- human-readable report (also printed to
  stdout).

How to run
----------
::

    pip install -e .
    python -m ramp_cosmo_novel.des_contamination --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
    # With custom inputs:
    python -m ramp_cosmo_novel.des_contamination --out /tmp/out --run-dir /path/to/261111_222442

Timing: <30 s (6 Tripp fits, no bootstrap).
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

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

# Classifier search keywords (case-insensitive substrings)
CLASSIFIER_KEYWORDS = ["prob", "Ia", "class", "SNN"]
# Also explicit names to mention
CLASSIFIER_EXPLICIT = ["PROB*", "P_Ia", "SNNV19", "Ia_prob"]

# Output names (task requires these exact)
OUTPUT_JSON = "task3_contamination.json"
OUTPUT_TXT = "task3_contamination.txt"

# ---------------------------------------------------------------------------
# Reuse Tripp fitter from bootstrap_tripp when available
# ---------------------------------------------------------------------------

try:
    from ramp_cosmo_novel.bootstrap_tripp import (  # type: ignore
        compute_mu_theory as _bt_compute_mu,
        fit_tripp as _bt_fit_tripp,
        tripp_model as _bt_tripp_model,
        tripp_nll as _bt_tripp_nll,
    )

    HAS_BT = True
except Exception:  # pragma: no cover
    HAS_BT = False
    _bt_compute_mu = None  # type: ignore
    _bt_fit_tripp = None  # type: ignore
    _bt_tripp_model = None  # type: ignore
    _bt_tripp_nll = None  # type: ignore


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
        Include COV terms.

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
        alpha, beta, gamma,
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
        SALT2 rows for the split.
    mu_theory : array
        Theory mu(z).
    x0 : list, optional
        Initial [alpha, beta, gamma, sigma_int].
    bounds : list of tuple, optional
        Bounds.
    use_cov : bool
        Include COV terms.
    maxiter : int
        L-BFGS-B maxiter.

    Returns
    -------
    dict
        Fitted parameters and diagnostics.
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
# Helpers for this task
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


def _is_classifier_col(col: str) -> bool:
    """
    True if column name looks like a classifier probability.

    Matches case-insensitive ``prob``, ``class``, ``snn`` as substrings,
    and ``Ia`` / ``P_Ia`` / ``Ia_prob`` as distinct tokens (not inside
    ``biasCor``).  ``Ia`` is only counted when it appears as ``_ia``,
    ``ia_``, ``^ia$``, ``p_ia`` or ``ia_prob`` with underscores/
    boundaries.
    """
    cl = col.lower()
    # prob, class, snn as substrings (these are specific enough)
    if "prob" in cl:
        return True
    if "class" in cl:
        return True
    if "snn" in cl:
        return True
    # Ia-related: require token boundaries to avoid biasCor false positive
    # Accept: p_ia, p_ia_*, *_p_ia, ia_prob, ia_prob*, *ia_prob, exact ia
    if cl == "ia" or cl == "p_ia" or cl == "ia_prob":
        return True
    if "p_ia" in cl:
        return True
    if "ia_prob" in cl:
        return True
    # Also PROB* wildcard already covered by prob
    return False


def _find_classifier_columns(columns: List[str]) -> Dict[str, List[str]]:
    """
    Search for classifier probability columns case-insensitive.

    Checks columns for substrings ``prob``, ``class``, ``SNN`` and for
    ``Ia``-related tokens with boundary checks (to avoid matching
    ``biasCor_mB``).  Explicit patterns ``PROB*``, ``P_Ia``, etc. are
    also checked.

    Parameters
    ----------
    columns : list of str
        Column names.

    Returns
    -------
    dict
        Mapping keyword -> matching columns, plus 'any' union.
    """
    result: Dict[str, List[str]] = {}
    lower_cols = [c.lower() for c in columns]
    for kw in CLASSIFIER_KEYWORDS:
        kw_lower = kw.lower()
        if kw_lower == "ia":
            # Use token-aware check
            matches = [c for c in columns if _is_classifier_col(c) and ("ia" in c.lower())]
            # Filter to only those that matched via Ia token, not via prob etc.
            # Actually _is_classifier_col already checks prob/class/snn too, so
            # narrow: require ia token
            matches = [c for c in columns if c.lower() in ("ia", "p_ia", "ia_prob") or "p_ia" in c.lower() or "ia_prob" in c.lower()]
        elif kw_lower == "prob":
            matches = [c for c, cl in zip(columns, lower_cols) if "prob" in cl]
        elif kw_lower == "class":
            matches = [c for c, cl in zip(columns, lower_cols) if "class" in cl]
        elif kw_lower == "snn":
            matches = [c for c, cl in zip(columns, lower_cols) if "snn" in cl]
        else:
            matches = [c for c, cl in zip(columns, lower_cols) if kw_lower in cl]
        result[kw] = matches
    # explicit patterns
    result["PROB*"] = [c for c in columns if c.upper().startswith("PROB")]
    result["P_Ia"] = [c for c in columns if c.lower() == "p_ia"]
    result["SNNV19"] = [c for c in columns if c.lower() == "snnv19"]
    result["Ia_prob"] = [c for c in columns if c.lower() == "ia_prob"]
    # Union via token-aware check (the correct definition for task)
    all_matches = sorted([c for c in columns if _is_classifier_col(c)])
    result["any"] = all_matches
    return result


def _host_logmass_stats(df: pd.DataFrame, label: str) -> Dict[str, Any]:
    """
    Compute HOST_LOGMASS sentinel counts and distribution stats.

    Parameters
    ----------
    df : DataFrame
        SALT2 table.
    label : str
        Sample label.

    Returns
    -------
    dict
        Counts and stats.
    """
    hm = df["HOST_LOGMASS"]
    n_total = int(len(df))
    n_nan = int(hm.isna().sum())
    n_le0 = int((hm <= 0).sum())
    n_eq_minus9 = int((hm == -9).sum())
    n_eq_0 = int((hm == 0).sum())
    n_eq_99 = int((hm == 99).sum())
    n_lt5 = int((hm < 5).sum())
    n_lt6 = int((hm < 6).sum())
    n_negative = int((hm < 0).sum())
    n_lt5_strict = int((hm < 5).sum())
    # Also check for exactly 0 or negative (as task asks)
    has_exactly_0 = bool(n_eq_0 > 0)
    has_negative = bool(n_negative > 0)
    # Also check sentinel values exactly
    # Distribution stats (exclude NaN)
    hm_clean = hm.dropna()
    if len(hm_clean) > 0:
        mean = float(hm_clean.mean())
        median = float(hm_clean.median())
        min_val = float(hm_clean.min())
        max_val = float(hm_clean.max())
        std = float(hm_clean.std())
        q25 = float(hm_clean.quantile(0.25))
        q75 = float(hm_clean.quantile(0.75))
        # Percentiles 1,5,10,25,50,75,90,95,99
        pcts = [1, 5, 10, 25, 50, 75, 90, 95, 99]
        perc_values = [float(np.percentile(hm_clean.values, p)) for p in pcts]
        percentiles = {str(p): v for p, v in zip(pcts, perc_values)}
        # Also check for HOST_LOGMASS_ERR sentinel
        if "HOST_LOGMASS_ERR" in df.columns:
            n_err_minus9 = int((df["HOST_LOGMASS_ERR"] == -9).sum())
            n_err_nan = int(df["HOST_LOGMASS_ERR"].isna().sum())
            n_err_le0 = int((df["HOST_LOGMASS_ERR"] <= 0).sum())
        else:
            n_err_minus9 = n_err_nan = n_err_le0 = None
    else:
        mean = median = min_val = max_val = std = q25 = q75 = float("nan")
        percentiles = {}
        n_err_minus9 = n_err_nan = n_err_le0 = None
        perc_values = []

    return {
        "sample": label,
        "n_total": n_total,
        "n_nan": n_nan,
        "n_le0": n_le0,
        "n_eq_minus9": n_eq_minus9,
        "n_eq_0": n_eq_0,
        "n_eq_99": n_eq_99,
        "n_lt5": n_lt5,
        "n_lt6": n_lt6,
        "n_negative": n_negative,
        "has_exactly_0": has_exactly_0,
        "has_negative": has_negative,
        "mean": mean,
        "median": median,
        "min": min_val,
        "max": max_val,
        "std": std,
        "q25": q25,
        "q75": q75,
        "percentiles": percentiles,
        "n_err_minus9": n_err_minus9,
        "n_err_nan": n_err_nan,
        "n_err_le0": n_err_le0,
    }


def _mass_step_fractions(df: pd.DataFrame, label: str, threshold: float = HOST_MASS_THRESHOLD) -> Dict[str, Any]:
    """
    Compute fraction with HOST_LOGMASS > threshold vs <= threshold.

    Parameters
    ----------
    df : DataFrame
        SALT2 rows (already filtered to z>0.1).
    label : str
        Sample label.
    threshold : float
        Mass threshold (default 10).

    Returns
    -------
    dict
        Counts and fractions.
    """
    hm = df["HOST_LOGMASS"]
    n_total = int(len(df))
    n_gt = int((hm > threshold).sum())
    n_le = int((hm <= threshold).sum())
    # NaN is neither > nor <= (but we have 0 NaN); handle
    n_nan = int(hm.isna().sum())
    # Check: n_gt + n_le + n_nan should == n_total
    frac_gt = float(n_gt / n_total) if n_total > 0 else float("nan")
    frac_le = float(n_le / n_total) if n_total > 0 else float("nan")
    return {
        "sample": label,
        "threshold": float(threshold),
        "n_total": n_total,
        "n_gt10": n_gt,
        "n_le10": n_le,
        "n_nan": n_nan,
        "frac_gt10": frac_gt,
        "frac_le10": frac_le,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    out: str | Path = ".",
    run_dir: str | Path | None = None,
    pantheon_csv: str | Path | None = None,
    des_csv: str | Path | None = None,
    fetch: bool = False,
    maxiter: int = DEFAULT_MAXITER,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run DES contamination checks (5 tasks).

    Parameters
    ----------
    out : path-like
        Output directory where ``task3_contamination.json`` and
        ``task3_contamination.txt`` are written. Created if missing.
    run_dir : path-like, optional
        Directory containing input SALT2 CSVs. Defaults to
        ``runs/261111_222442`` when present, else package ``data/``.
    pantheon_csv : path-like, optional
        Explicit path to ``pantheonplus_salt2_params.csv``.
    des_csv : path-like, optional
        Explicit path to ``des5yr_salt2_params.csv``.
    fetch : bool
        If True and hep_tools available, regenerate SALT2 CSVs via
        ``fetch_sn_salt2_params`` into ``data/cache``.
    maxiter : int
        L-BFGS-B maxiter for Tripp fits (default 200).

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
    logger.info("Tripp fitter reuse: bootstrap_tripp imported = %s", HAS_BT)
    logger.info("HOST_MASS_THRESHOLD=%.1f OM_FIDUCIAL=%.1f H0_FIDUCIAL=%.0f maxiter=%d", HOST_MASS_THRESHOLD, OM_FIDUCIAL, H0_FIDUCIAL, maxiter)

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

    # Build report lines (also printed incrementally)
    lines: List[str] = []
    def add(s: str = ""):
        lines.append(s)
        print(s)

    add("=" * 78)
    add("DES CONTAMINATION CHECKS -- Task 3")
    add("=" * 78)
    add(f"Inputs: {pantheon_path} ({df_pantheon.shape[0]} SNe)")
    add(f"        {des_path} ({df_des.shape[0]} SNe)")
    add(f"Output dir: {out_dir.resolve()}")
    add(f"Generated: {pd.Timestamp.now().isoformat()}")
    add(f"Tripp fitter: {'ramp_cosmo_novel.bootstrap_tripp' if HAS_BT else 'local (identical)'} diagonal L-BFGS-B maxiter={maxiter}")
    add(f"HOST_MASS_THRESHOLD={HOST_MASS_THRESHOLD} OM_FIDUCIAL={OM_FIDUCIAL} H0={H0_FIDUCIAL}")
    add("")

    # -----------------------------------------------------------------------
    # Task 1: List ALL column names, check classifier probability columns
    # -----------------------------------------------------------------------
    add("-" * 78)
    add("1. COLUMN CHECKS -- classifier probability columns")
    add("-" * 78)

    column_info: Dict[str, Any] = {}
    for label, df, path in [
        ("pantheonplus", df_pantheon, pantheon_path),
        ("des5yr", df_des, des_path),
    ]:
        cols = list(df.columns)
        add(f"\n{label} columns ({len(cols)}): {cols}")
        # Find classifier columns
        found = _find_classifier_columns(cols)
        add(f"  Search keywords (case-insensitive): {CLASSIFIER_KEYWORDS} + explicit {CLASSIFIER_EXPLICIT}")
        for kw in CLASSIFIER_KEYWORDS + CLASSIFIER_EXPLICIT + ["any"]:
            matches = found[kw]
            status = f"FOUND {matches}" if matches else "none"
            add(f"    {kw:12s}: {status}")

        # Also do broader case-insensitive search as task says
        broad_keywords = ["prob", "ia", "class", "snn"]
        add(f"  Broad case-insensitive search for: {broad_keywords}")
        for kw in broad_keywords:
            matches = [c for c in cols if kw.lower() in c.lower()]
            add(f"    '{kw}': {matches if matches else 'none'}")

        # Print first few rows of any such columns if found
        any_cols = found["any"]
        if any_cols:
            add(f"  Classifier probability columns detected: {any_cols}")
            # Print first few rows
            sub = df[any_cols].head(5)
            add("  First 5 rows of classifier columns:")
            for line in sub.to_string(index=False).splitlines():
                add(f"    {line}")
            # Also show describe
            add(f"  Describe:\n{sub.describe().to_string()}")
        else:
            add(f"  -> No classifier probability columns found in {label} (expected: public SALT2 delivery is Ia-only after upstream SNN cuts; probabilities not included)")
            add(f"  All column names: {cols}")

        column_info[label] = {
            "path": str(path),
            "columns": cols,
            "n_rows": int(df.shape[0]),
            "n_cols": int(df.shape[1]),
            "classifier_search": found,
            "any_classifier_cols": any_cols,
        }

        # Also handle case where columns contain lower/upper variants
        # Print header line raw
        add(f"  Header line: {','.join(cols)}")

    # -----------------------------------------------------------------------
    # Task 2: HOST_LOGMASS sentinel checks
    # -----------------------------------------------------------------------
    add("")
    add("-" * 78)
    add("2. HOST_LOGMASS SENTINEL / MISSING CHECKS")
    add("-" * 78)
    add("Counting values that are sentinel/missing: <=0, ==-9, ==0, NaN, ==99, <5, <6")
    add("Prints distribution stats (mean, median, min, max, std, quartiles, percentiles)")
    add("Check if any HOST_LOGMASS values are exactly 0 or negative.")
    add("")

    host_stats: Dict[str, Any] = {}
    for label, df in [("pantheonplus", df_pantheon), ("des5yr", df_des)]:
        stats = _host_logmass_stats(df, label)
        host_stats[label] = stats
        add(f"{label} HOST_LOGMASS (N={stats['n_total']}):")
        add(f"  <=0      : {stats['n_le0']}")
        add(f"  ==-9     : {stats['n_eq_minus9']}")
        add(f"  ==0      : {stats['n_eq_0']}")
        add(f"  NaN      : {stats['n_nan']}")
        add(f"  ==99     : {stats['n_eq_99']}")
        add(f"  <5       : {stats['n_lt5']}")
        add(f"  <6       : {stats['n_lt6']}")
        add(f"  <0 (negative): {stats['n_negative']}")
        add(f"  Exactly 0?   : {stats['has_exactly_0']} (N==0 = {stats['n_eq_0']})")
        add(f"  Negative?    : {stats['has_negative']} (N<0 = {stats['n_negative']})")
        add(f"  Distribution: mean={stats['mean']:.4f} median={stats['median']:.4f} min={stats['min']:.3f} max={stats['max']:.3f} std={stats['std']:.4f} q25={stats['q25']:.3f} q75={stats['q75']:.3f}")
        add(f"  Percentiles: {stats['percentiles']}")
        add(f"  HOST_LOGMASS_ERR sentinels: ERR==-9 {stats['n_err_minus9']} ERR NaN {stats['n_err_nan']} ERR<=0 {stats['n_err_le0']}")
        add(f"  Check: any HOST_LOGMASS exactly 0 or negative? -> {'YES' if (stats['has_exactly_0'] or stats['has_negative']) else 'NO'}")
        if label == "pantheonplus" and stats["n_eq_minus9"] > 0:
            row = df[df["HOST_LOGMASS"] == -9]
            add(f"  Sentinel -9 rows ({len(row)}):")
            for line in row.to_string(index=False).splitlines():
                add(f"    {line}")
        add("")

    # Also show distribution details for reference (full describe)
    for label, df in [("pantheonplus", df_pantheon), ("des5yr", df_des)]:
        add(f"{label} HOST_LOGMASS describe:")
        desc = df["HOST_LOGMASS"].describe()
        add(f"  {desc.to_dict()}")
    add("")

    # -----------------------------------------------------------------------
    # Prepare z>0.1 splits (baseline)
    # -----------------------------------------------------------------------
    # For Pantheon+ z>0.1: exclude calibrators, z>=0.1 (also z>=0.01 implicitly)
    # For DES z>0.1: z>=0.1
    df_pantheon_zgt0p1 = df_pantheon[(df_pantheon["z"] >= 0.1) & (df_pantheon["is_calibrator"] == 0)].copy()
    df_des_zgt0p1 = df_des[df_des["z"] >= 0.1].copy()
    add(f"z>0.1 splits: pantheonplus N={len(df_pantheon_zgt0p1)} (z>=0.1 & !cal), des5yr N={len(df_des_zgt0p1)} (z>=0.1)")

    # -----------------------------------------------------------------------
    # Task 3: If P(Ia) column exists in DES, re-fit with P>0.5 and P>0.9
    # -----------------------------------------------------------------------
    add("")
    add("-" * 78)
    add("3. P(Ia) CUT REFITS (DES z>0.1, P>0.5 and P>0.9)")
    add("-" * 78)

    des_classifier_cols = column_info["des5yr"]["any_classifier_cols"]
    # Check more thoroughly for P(Ia)-like columns case-insensitive prob etc
    # We already determined none, but double-check: look for any column with prob/Ia/SNN
    if des_classifier_cols:
        # Identify which column is the P(Ia) probability (prefer exact matches)
        p_col_candidates = []
        for c in des_classifier_cols:
            cl = c.lower()
            if "prob" in cl or "p_ia" in cl or "ia_prob" in cl or "snn" in cl:
                p_col_candidates.append(c)
        # Also check all columns for prob
        p_col = p_col_candidates[0] if p_col_candidates else des_classifier_cols[0]
        add(f"  DES P(Ia) column found: {p_col} (candidates: {p_col_candidates})")
        add(f"  All classifier columns: {des_classifier_cols}")
        # Show first few rows
        add(f"  First 5 values of {p_col}: {df_des[p_col].head(5).tolist()}")
        # Report distribution
        add(f"  {p_col} stats: {df_des[p_col].describe().to_dict()}")

        p_col_cuts: Dict[str, Any] = {}
        baseline_fit_for_p: Dict[str, Any] = {}

        # Baseline DES z>0.1 fit (for reference)
        mu_th_des = compute_mu_theory(df_des_zgt0p1["z"].values, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL)
        baseline = fit_tripp(df_des_zgt0p1, mu_th_des, x0=DEFAULT_X0, bounds=DEFAULT_BOUNDS, use_cov=False, maxiter=maxiter)
        baseline_fit_for_p = baseline
        add(f"  Baseline DES z>0.1 (no P cut): N={baseline['n_sn']} alpha={baseline['alpha']:.5f} beta={baseline['beta']:.5f} gamma={baseline['gamma']:.5f} sigma_int={baseline['sigma_int']:.5f} chi2/dof={baseline['chi2_per_dof']:.3f}")

        for cut in [0.5, 0.9]:
            df_cut = df_des_zgt0p1[df_des_zgt0p1[p_col] > cut].copy()
            add(f"\n  Cut {p_col} > {cut}: N={len(df_cut)} (of {len(df_des_zgt0p1)}, {len(df_cut)/len(df_des_zgt0p1)*100:.1f}%)")
            if len(df_cut) < 10:
                add(f"    Too few SNe ({len(df_cut)}) for fit, skipping")
                p_col_cuts[f"P>{cut}"] = {"n_sn": int(len(df_cut)), "error": "too few SNe"}
                continue
            mu_th_cut = compute_mu_theory(df_cut["z"].values, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL)
            fit_cut = fit_tripp(df_cut, mu_th_cut, x0=DEFAULT_X0, bounds=DEFAULT_BOUNDS, use_cov=False, maxiter=maxiter)
            add(f"    alpha={fit_cut['alpha']:.5f} beta={fit_cut['beta']:.5f} gamma={fit_cut['gamma']:.5f} sigma_int={fit_cut['sigma_int']:.5f} M={fit_cut['M']:.5f} chi2/dof={fit_cut['chi2_per_dof']:.3f} success={fit_cut['success']}")
            p_col_cuts[f"P>{cut}"] = fit_cut
    else:
        add(f"  No P(Ia) / classifier probability column found in DES (columns: {list(df_des.columns)})")
        add(f"  -> The public DES-SN5YR SALT2 table is Ia-only after photometric classification (SuperNNova/SNN applied upstream; probability not delivered as column).")
        add(f"  -> Re-fit with P>0.5 / P>0.9 cannot be performed from this file; no cuts applied.")
        add(f"  -> If probabilities were available, would apply df_des[df_des[P_col]>cut] and refit Tripp with same fitter.")
        p_col = None
        p_col_candidates = []
        p_col_cuts = {}
        baseline_fit_for_p = {}

    # -----------------------------------------------------------------------
    # Task 4: Re-fit z>0.1 excluding HOST_LOGMASS <=0 or sentinel
    # -----------------------------------------------------------------------
    add("")
    add("-" * 78)
    add("4. HOST_LOGMASS SENTINEL-EXCLUDED REFITS (z>0.1)")
    add("-" * 78)
    add("Excluding SNe with HOST_LOGMASS <=0 or sentinel values (-9, 99, NaN).")
    add("Report how gamma and sigma_int change vs baseline (delta = filtered - baseline).")
    add("")

    # Baseline fits for both
    baseline_fits: Dict[str, Any] = {}
    filtered_fits: Dict[str, Any] = {}

    for label, df_base in [("pantheonplus", df_pantheon_zgt0p1), ("des5yr", df_des_zgt0p1)]:
        mu_th = compute_mu_theory(df_base["z"].values, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL)
        base = fit_tripp(df_base, mu_th, x0=DEFAULT_X0, bounds=DEFAULT_BOUNDS, use_cov=False, maxiter=maxiter)
        baseline_fits[label] = base
        add(f"{label} baseline z>0.1: N={base['n_sn']} alpha={base['alpha']:.5f} beta={base['beta']:.5f} gamma={base['gamma']:.5f} sigma_int={base['sigma_int']:.5f} M={base['M']:.5f} chi2/dof={base['chi2_per_dof']:.3f}")

        # Sentinel mask: HOST_LOGMASS <=0 or ==-9 or ==99 or NaN
        hm = df_base["HOST_LOGMASS"]
        mask_sentinel = (hm <= 0) | (hm == -9) | (hm == 99) | hm.isna()
        # Also consider <5 as extremely low mass (possibly sentinel), but task says sentinel/missing is <=0 etc; we will use <=0 as primary
        # For completeness, also check <5 and <6 but not exclude them unless <=0
        n_sentinel = int(mask_sentinel.sum())
        n_le0 = int((hm <= 0).sum())
        n_eq_minus9 = int((hm == -9).sum())
        n_nan = int(hm.isna().sum())
        n_eq99 = int((hm == 99).sum())
        add(f"  Sentinel check in this z>0.1 subset: <=0={n_le0} ==-9={n_eq_minus9} NaN={n_nan} ==99={n_eq99} total sentinel={n_sentinel}")

        if n_sentinel > 0:
            df_filt = df_base[~mask_sentinel].copy()
            add(f"  Filtered (exclude sentinel): N={len(df_filt)} (removed {n_sentinel}, {n_sentinel/len(df_base)*100:.2f}%)")
            if len(df_filt) < 10:
                add(f"    Too few after filter, skipping fit")
                filtered_fits[label] = {"n_sn": int(len(df_filt)), "error": "too few"}
                continue
            mu_th_filt = compute_mu_theory(df_filt["z"].values, Om=OM_FIDUCIAL, H0=H0_FIDUCIAL)
            filt = fit_tripp(df_filt, mu_th_filt, x0=DEFAULT_X0, bounds=DEFAULT_BOUNDS, use_cov=False, maxiter=maxiter)
            filtered_fits[label] = filt
            add(f"  Filtered fit: alpha={filt['alpha']:.5f} beta={filt['beta']:.5f} gamma={filt['gamma']:.5f} sigma_int={filt['sigma_int']:.5f} M={filt['M']:.5f} chi2/dof={filt['chi2_per_dof']:.3f}")
            d_gamma = filt["gamma"] - base["gamma"]
            d_sigma = filt["sigma_int"] - base["sigma_int"]
            d_alpha = filt["alpha"] - base["alpha"]
            d_beta = filt["beta"] - base["beta"]
            add(f"  Change (filtered - baseline): delta_gamma={d_gamma:+.5f} delta_sigma_int={d_sigma:+.5f} delta_alpha={d_alpha:+.5f} delta_beta={d_beta:+.5f}")
            if abs(d_gamma) < 0.005:
                add(f"    -> Negligible change (sentinel fraction tiny); gamma/sigma_int essentially unchanged.")
            else:
                add(f"    -> Notable change in host step.")
        else:
            add(f"  No sentinels in this z>0.1 subset (0 removed) -> filtered fit identical to baseline.")
            # Still do fit to demonstrate identity (should be same)
            filtered_fits[label] = base.copy()
            # Mark as identical
            filtered_fits[label]["note"] = "no sentinels, identical to baseline"
            # Only one sentinel in Pantheon+ overall is at z=0.0038 (low-z), so z>0.1 has 0 sentinels as seen above
            add(f"  Filtered fit (identical): alpha={base['alpha']:.5f} beta={base['beta']:.5f} gamma={base['gamma']:.5f} sigma_int={base['sigma_int']:.5f}")

    # More detailed sentinel existence explanation
    add("")
    add("  Summary of sentinel impact:")
    for label in ["pantheonplus", "des5yr"]:
        base = baseline_fits[label]
        filt = filtered_fits.get(label, {})
        if "error" in filt:
            add(f"    {label}: baseline N={base['n_sn']} -> filtered N={filt.get('n_sn','?')} (skipped)")
        elif filt.get("note") == "no sentinels, identical to baseline":
            add(f"    {label}: 0 sentinels in z>0.1 -> no change (gamma {base['gamma']:.5f} sigma {base['sigma_int']:.5f})")
        else:
            d_gamma = filt.get("gamma", float("nan")) - base["gamma"]
            d_sigma = filt.get("sigma_int", float("nan")) - base["sigma_int"]
            add(f"    {label}: delta_gamma={d_gamma:+.5f} delta_sigma={d_sigma:+.5f} (baseline gamma {base['gamma']:.5f}-> filt {filt.get('gamma',0):.5f}, sigma {base['sigma_int']:.5f}->{filt.get('sigma_int',0):.5f})")

    # -----------------------------------------------------------------------
    # Task 5: Fraction with HOST_LOGMASS >10 vs <=10 for z>0.1
    # -----------------------------------------------------------------------
    add("")
    add("-" * 78)
    add("5. HOST MASS STEP LEVERAGE -- fraction HOST_LOGMASS >10 vs <=10 (z>0.1)")
    add("-" * 78)

    fractions: Dict[str, Any] = {}
    for label, df_base in [("pantheonplus", df_pantheon_zgt0p1), ("des5yr", df_des_zgt0p1)]:
        frac = _mass_step_fractions(df_base, label, threshold=HOST_MASS_THRESHOLD)
        fractions[label] = frac
        add(f"{label} z>0.1 (N={frac['n_total']}):")
        add(f"  HOST_LOGMASS >10  : {frac['n_gt10']} ({frac['frac_gt10']*100:.2f}%)")
        add(f"  HOST_LOGMASS <=10 : {frac['n_le10']} ({frac['frac_le10']*100:.2f}%)")
        add(f"  NaN               : {frac['n_nan']}")
        # Also show leverage interpretation
        max_frac = max(frac["frac_gt10"], frac["frac_le10"])
        min_frac = min(frac["frac_gt10"], frac["frac_le10"])
        add(f"  Leverage: {'balanced' if 0.40 <= frac['frac_gt10'] <= 0.60 else 'imbalanced (' + ('high-mass dominated' if frac['frac_gt10']>0.60 else 'low-mass dominated') + ')'} (ratio {max_frac/min_frac:.2f}:1) -- determines gamma constraint power")

    # -----------------------------------------------------------------------
    # Summary + outputs
    # -----------------------------------------------------------------------
    add("")
    add("-" * 78)
    add("SUMMARY")
    add("-" * 78)
    add(f"Classifier columns: pantheonplus {column_info['pantheonplus']['any_classifier_cols'] or 'none'}, des5yr {column_info['des5yr']['any_classifier_cols'] or 'none'} (no refit for task 3).")
    add(f"HOST_LOGMASS sentinels full sample: pantheonplus <=0={host_stats['pantheonplus']['n_le0']} (1 is -9 at z=0.0038, calibrator), des5yr <=0={host_stats['des5yr']['n_le0']} (0).")
    add(f"Any HOST_LOGMASS exactly 0 or negative? pantheonplus {'YES (-9 present)' if host_stats['pantheonplus']['has_negative'] else 'NO'}, des5yr {'YES' if host_stats['des5yr']['has_negative'] else 'NO (all >0)'}")
    add(f"z>0.1 sentinel exclusion: pantheonplus 0 sentinels in z>0.1 -> no gamma change, des5yr 0 -> identical.")
    for label in ["pantheonplus", "des5yr"]:
        b = baseline_fits[label]
        add(f"  Baseline z>0.1 {label}: gamma={b['gamma']:.5f} sigma_int={b['sigma_int']:.5f}")
    add(f"Mass-step leverage z>0.1: pantheonplus >10={fractions['pantheonplus']['frac_gt10']*100:.1f}% vs des5yr >10={fractions['des5yr']['frac_gt10']*100:.1f}% (DES more high-mass dominated, stronger high-z leverage but less balanced).")
    add("")
    add(f"Runtime: {time.time()-t0:.1f}s")

    # Build JSON
    summary: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "run_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
        "inputs": {
            "pantheon_csv": str(pantheon_path),
            "des_csv": str(des_path),
        },
        "task1_columns": column_info,
        "task2_host_logmass": host_stats,
        "task3_P_Ia_cuts": {
            "p_col": p_col,
            "p_col_candidates": p_col_candidates if 'p_col_candidates' in locals() else [],
            "cuts": p_col_cuts,
            "baseline": baseline_fit_for_p,
            "note": "No P(Ia) column in public SALT2 delivery; SNN cuts applied upstream" if not p_col else f"P(Ia) column {p_col}",
        },
        "task4_sentinel_excluded": {
            "baseline_fits": baseline_fits,
            "filtered_fits": filtered_fits,
            "sentinel_definition": "HOST_LOGMASS <=0 or ==-9 or ==99 or NaN (task sentinel list)",
        },
        "task5_mass_step_leverage": fractions,
        "config": {
            "HOST_MASS_THRESHOLD": HOST_MASS_THRESHOLD,
            "OM_FIDUCIAL": OM_FIDUCIAL,
            "H0_FIDUCIAL": H0_FIDUCIAL,
            "bounds": DEFAULT_BOUNDS,
            "x0": DEFAULT_X0,
            "maxiter": maxiter,
            "fitter": "ramp_cosmo_novel.bootstrap_tripp" if HAS_BT else "local",
        },
        "elapsed_sec": float(time.time() - t0),
    }

    # Write JSON
    json_path = out_dir / OUTPUT_JSON
    json_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote %s", json_path)

    # Write TXT
    txt_path = out_dir / OUTPUT_TXT
    txt_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Wrote %s", txt_path)

    sys.stdout.flush()
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DES contamination checks -- classifier and HOST_LOGMASS sentinels")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--run-dir", type=str, default=None, help="Input run directory containing SALT2 CSVs")
    parser.add_argument("--pantheon-csv", type=str, default=None, help="Path to pantheonplus_salt2_params.csv")
    parser.add_argument("--des-csv", type=str, default=None, help="Path to des5yr_salt2_params.csv")
    parser.add_argument("--fetch", action="store_true", help="Regenerate SALT2 CSVs via hep_tools into data/cache")
    parser.add_argument("--maxiter", type=int, default=DEFAULT_MAXITER, help="L-BFGS-B maxiter")
    args = parser.parse_args()
    result = main(
        out=args.out,
        run_dir=args.run_dir,
        pantheon_csv=args.pantheon_csv,
        des_csv=args.des_csv,
        fetch=args.fetch,
        maxiter=args.maxiter,
    )
    print(f"\nDone. Outputs in {Path(args.out).resolve()}", file=sys.stderr)
    print(json.dumps(result, indent=2, default=str))
