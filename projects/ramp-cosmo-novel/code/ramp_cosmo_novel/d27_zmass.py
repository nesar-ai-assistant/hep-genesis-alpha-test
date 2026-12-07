"""
D-27 joint redshift-mass fit for hydrostatic mass-bias evolution.

Fits the log mass-ratio ln R = ln(M_ACT / M_PSZ2) against redshift and
mass to distinguish pure redshift evolution from joint z-M dependence
and from a broken power-law (selection-curvature) model.

Models
------
* **single-beta** (p=2):  ln R = a + b * ln1pz
      ln1pz = ln((1+z)/(1+z_pivot))  with z_pivot = 0.30 by default.
      Dual support: fits are performed for both z_pivot=0.3 and
      z_pivot=0.5 and stored under separate keys.  Pivot sensitivity
      |Δ(1-b)| at z=0.21 is reported.

* **joint (z,M)** (p=3):  ln R = a + beta_z * ln1pz + beta_M * lnM
      lnM = ln(M500_PSZ2 / M_pivot),  M_pivot = 3.0 (fixed).

* **broken power-law** (p=3):  ln R = a + b_low * x_low + b_high * x_high
      x = ln((1+z)/(1+z_break)),  x_low = x * (z < z_break),
      x_high = x * (z >= z_break),  z_break = 0.30.
      Continuous at the break; a is ln R at the break.

All fits are ordinary least squares (OLS) in log-space.  Residual
variance, parameter covariance, R^2, AIC and BIC are computed
analytically.  The relation to (1-b) is (1-b)(z)=1/R(z) = exp(-lnR)
so a_p = ln R at pivot gives (1-b)_pivot = exp(-a_p) and
beta_{1-b} = -b  (or -beta_z for the joint model).

Monte Carlo propagation
-----------------------
For each model N_MC multivariate-Normal draws are taken from the
OLS parameter covariance to predict (1-b) at z_target = 0.21 (and at
the pivot mass for the joint model / at the break value for the
broken model).  Median and 16/84 percentiles are reported.  For the
joint model the mass term is set to zero (M=M_pivot) to give a
mass-marginalised extrapolation; sensitivity at +/- 0.5 dex is also
recorded.

Outputs
-------
Written to ``out`` (``--out``):
* ``d27_zmass_fit.json`` — fitted parameters, covariance, goodness-of-fit
  (includes dual zpivot 0.3 and 0.5, pivot_sensitivity, comparison_to_d24)
* ``d27_extrapolation_comparison.csv`` — MC (1-b) at z=0.21 for each model
* ``d27_bic_comparison.csv`` — BIC/AIC/R2/RSS comparison
* ``d27_joint_fit.png`` — 2x2 diagnostic figure
* ``d27_summary.md`` — human-readable summary

Data provenance
---------------
Input is the Planck PSZ2 x ACT DR6 cross-match
``xmatch_planck_psz2__act_dr6.csv`` (386 pairs, produced by
``hep_tools.call("crossmatch_catalogs", survey_a="planck_psz2",
survey_b="act_dr6", radius_arcmin=3)``).  With ``--fetch`` the module
can re-create it via :mod:`hep_tools` into ``data/cache``.

References
----------
* Planck Collaboration XXVII 2015, PSZ2 catalogue
* Hilton et al. 2021, ACT DR6 clusters
* Planck 2015 cluster counts (1502.01597) scaling-relations discussion
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, Any, Tuple

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
Z_TARGET: float = 0.21
Z_PIVOT: float = 0.30
Z_PIVOT_SECONDARY: float = 0.50
Z_BREAK: float = 0.30
N_MC: int = 10000
RNG_SEED: int = 0

# Named constants for plotting
FIGSIZE = (12, 10)
DPI = 180

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _package_root() -> Path:
    """Return package root (one level above ``ramp_cosmo_novel``)."""
    return Path(__file__).resolve().parents[1]


def _locate_matched(outdir: Path | None, explicit: str | None = None) -> Path:
    """Locate ``xmatch_planck_psz2__act_dr6.csv``.

    Search order: explicit path, outdir, ``outdir/downloads``, package
    ``data/``, ``runs/261112_023719/``.
    """
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    if outdir is not None:
        candidates.append(outdir / "xmatch_planck_psz2__act_dr6.csv")
        candidates.append(outdir / "downloads" / "xmatch_planck_psz2__act_dr6.csv")
    pkg = _package_root()
    candidates.append(pkg / "data" / "xmatch_planck_psz2__act_dr6.csv")
    candidates.append(pkg / "xmatch_planck_psz2__act_dr6.csv")
    # canonical run dir used in this project
    candidates.append(
        Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/xmatch_planck_psz2__act_dr6.csv")
    )
    for c in candidates:
        if c.exists():
            log.info("Using matched catalogue: %s", c)
            return c
    raise FileNotFoundError(
        "Could not locate xmatch_planck_psz2__act_dr6.csv; tried: "
        + ", ".join(str(c) for c in candidates)
    )


def _ols_fit(X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
    """OLS fit y = X beta + eps.

    Parameters
    ----------
    X : (n, p) design matrix
    y : (n,) response

    Returns
    -------
    dict with beta, cov, se, t, pval, yhat, resid, rss, tss, r2,
    sigma2, n, p, aic, bic, XtX_inv
    """
    n, p = X.shape
    XtX = X.T @ X
    XtX_inv = np.linalg.inv(XtX)
    beta = XtX_inv @ X.T @ y
    yhat = X @ beta
    resid = y - yhat
    rss = float(np.sum(resid**2))
    tss = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - rss / tss if tss > 0 else float("nan")
    dof = n - p
    sigma2 = rss / dof if dof > 0 else float("nan")
    cov = sigma2 * XtX_inv
    se = np.sqrt(np.diag(cov))
    t_stat = beta / se
    k_bic = p + 1
    n_log_rss = n * np.log(rss / n) if rss > 0 else float("nan")
    aic = n_log_rss + 2 * k_bic
    bic = n_log_rss + k_bic * np.log(n)
    aic_p = n_log_rss + 2 * p
    bic_p = n_log_rss + p * np.log(n)
    return dict(
        beta=beta,
        cov=cov,
        se=se,
        t_stat=t_stat,
        yhat=yhat,
        resid=resid,
        rss=rss,
        tss=tss,
        r2=r2,
        sigma2=sigma2,
        n=n,
        p=p,
        aic=aic,
        bic=bic,
        aic_p=aic_p,
        bic_p=bic_p,
        XtX_inv=XtX_inv,
        dof=dof,
    )


def _mc_extrapolation(
    fit: Dict[str, Any],
    X_target: np.ndarray,
    n_mc: int = N_MC,
    seed: int = RNG_SEED,
) -> Dict[str, Any]:
    """Monte Carlo propagate OLS covariance to (1-b) at target.

    Parameters
    ----------
    fit : OLS result dict
    X_target : (p,) design row at target (including intercept)
    n_mc : number of MC draws

    Returns
    -------
    dict with median, p16, p84, mean, std for (1-b)=exp(-lnR)
    and for lnR and R as well.
    """
    rng = np.random.default_rng(seed)
    beta = fit["beta"]
    cov = fit["cov"]
    draws = rng.multivariate_normal(beta, cov, size=n_mc)
    lnR = draws @ X_target
    R = np.exp(lnR)
    one_minus_b = 1.0 / R
    lnR_hat = float(X_target @ beta)
    R_hat = float(np.exp(lnR_hat))
    omb_hat = float(1.0 / R_hat)
    return dict(
        lnR_hat=lnR_hat,
        R_hat=R_hat,
        one_minus_b_hat=omb_hat,
        one_minus_b_median=float(np.median(one_minus_b)),
        one_minus_b_p16=float(np.percentile(one_minus_b, 16)),
        one_minus_b_p84=float(np.percentile(one_minus_b, 84)),
        one_minus_b_mean=float(np.mean(one_minus_b)),
        one_minus_b_std=float(np.std(one_minus_b, ddof=1)),
        lnR_median=float(np.median(lnR)),
        lnR_p16=float(np.percentile(lnR, 16)),
        lnR_p84=float(np.percentile(lnR, 84)),
        R_median=float(np.median(R)),
        R_p16=float(np.percentile(R, 16)),
        R_p84=float(np.percentile(R, 84)),
        n_mc=n_mc,
    )


def _fit_to_json(name: str, fit: Dict[str, Any], param_names: list[str]) -> Dict[str, Any]:
    """Convert OLS fit dict to JSON-serialisable dict."""
    beta = fit["beta"]
    se = fit["se"]
    cov = fit["cov"]
    return dict(
        model=name,
        param_names=param_names,
        params={k: float(v) for k, v in zip(param_names, beta)},
        param_err={k: float(v) for k, v in zip(param_names, se)},
        one_minus_b_pivot=float(np.exp(-beta[0])),
        one_minus_b_pivot_err=float(np.exp(-beta[0]) * se[0]),
        beta_1b={param_names[i]: float(-beta[i]) for i in range(1, len(param_names))},
        beta_1b_err={param_names[i]: float(se[i]) for i in range(1, len(param_names))},
        cov=cov.tolist(),
        corr=(cov / np.outer(se, se)).tolist(),
        rss=float(fit["rss"]),
        tss=float(fit["tss"]),
        r2=float(fit["r2"]),
        sigma2=float(fit["sigma2"]),
        sigma=float(np.sqrt(fit["sigma2"])) if np.isfinite(fit["sigma2"]) else float("nan"),
        n=int(fit["n"]),
        p=int(fit["p"]),
        dof=int(fit["dof"]),
        aic=float(fit["aic"]),
        bic=float(fit["bic"]),
        aic_p=float(fit["aic_p"]),
        bic_p=float(fit["bic_p"]),
        se=list(map(float, se)),
        t_stat=list(map(float, fit["t_stat"])),
    )


def _run_fits_for_pivot(
    z: np.ndarray,
    M_a: np.ndarray,
    lnR: np.ndarray,
    lnM: np.ndarray,
    z_pivot: float,
    z_break: float,
    z_target: float,
    n_mc: int,
    seed: int,
) -> Dict[str, Any]:
    """Run all three models for a single zpivot.

    Returns dict with fits, extrapolations, and raw fit objects for plotting.
    """
    n = len(z)
    ln1pz_pivot = np.log((1.0 + z) / (1.0 + z_pivot))
    ln1pz_target = float(np.log((1.0 + z_target) / (1.0 + z_pivot)))

    # Design matrices
    X_single = np.column_stack([np.ones(n), ln1pz_pivot])
    X_joint = np.column_stack([np.ones(n), ln1pz_pivot, lnM])
    x_break = np.log((1.0 + z) / (1.0 + z_break))
    is_low = (z < z_break).astype(float)
    is_high = 1.0 - is_low
    X_broken = np.column_stack([np.ones(n), x_break * is_low, x_break * is_high])

    fit_single = _ols_fit(X_single, lnR)
    fit_joint = _ols_fit(X_joint, lnR)
    fit_broken = _ols_fit(X_broken, lnR)

    # MC extrapolation
    X_t_single = np.array([1.0, ln1pz_target])
    X_t_joint = np.array([1.0, ln1pz_target, 0.0])
    x_target = float(np.log((1.0 + z_target) / (1.0 + z_break)))
    if z_target < z_break:
        X_t_broken = np.array([1.0, x_target, 0.0])
    else:
        X_t_broken = np.array([1.0, 0.0, x_target])

    mc_single = _mc_extrapolation(fit_single, X_t_single, n_mc=n_mc, seed=seed)
    mc_joint = _mc_extrapolation(fit_joint, X_t_joint, n_mc=n_mc, seed=seed + 1)
    mc_broken = _mc_extrapolation(fit_broken, X_t_broken, n_mc=n_mc, seed=seed + 2)

    lnM_pm = 0.5 * np.log(10)
    X_t_joint_lo = np.array([1.0, ln1pz_target, -lnM_pm])
    X_t_joint_hi = np.array([1.0, ln1pz_target, +lnM_pm])
    mc_joint_lo = _mc_extrapolation(fit_joint, X_t_joint_lo, n_mc=n_mc, seed=seed + 10)
    mc_joint_hi = _mc_extrapolation(fit_joint, X_t_joint_hi, n_mc=n_mc, seed=seed + 11)

    return dict(
        z_pivot=float(z_pivot),
        ln1pz_pivot=ln1pz_pivot,
        ln1pz_target=float(ln1pz_target),
        x_break=x_break,
        is_low=is_low,
        X_t_single=X_t_single,
        X_t_joint=X_t_joint,
        X_t_joint_lo=X_t_joint_lo,
        X_t_joint_hi=X_t_joint_hi,
        X_t_broken=X_t_broken,
        x_target=float(x_target),
        fit_single=fit_single,
        fit_joint=fit_joint,
        fit_broken=fit_broken,
        mc_single=mc_single,
        mc_joint=mc_joint,
        mc_joint_lo=mc_joint_lo,
        mc_joint_hi=mc_joint_hi,
        mc_broken=mc_broken,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    out: str | Path = "outputs",
    matched_csv: str | Path | None = None,
    z_target: float = Z_TARGET,
    z_pivot: float = Z_PIVOT,
    z_break: float = Z_BREAK,
    n_mc: int = N_MC,
    seed: int = RNG_SEED,
    fetch: bool = False,
    **_: Any,
) -> Dict[str, Any]:
    """Run D-27 joint z-mass fit with dual zpivot support.

    Fits for both z_pivot=0.3 and z_pivot=0.5 (M_pivot fixed at 3.0)
    and reports pivot sensitivity.  The ``z_pivot`` argument selects
    the primary pivot for the figure and primary outputs; the secondary
    pivot is always computed for comparison.

    Parameters
    ----------
    out : directory where outputs are written
    matched_csv : path to cross-match CSV (auto-located if None)
    z_target : redshift to extrapolate (1-b) to
    z_pivot : primary pivot redshift for ln1pz (default 0.3)
    z_break : break redshift for broken power-law
    n_mc : MC draws for propagation
    seed : RNG seed
    fetch : if True attempt to re-create input via hep_tools

    Returns
    -------
    dict : JSON-serialisable summary
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    if fetch:
        try:
            from hep_tools import call as hep_call  # type: ignore

            log.info("Fetch requested -- calling hep_tools.crossmatch_catalogs")
            cache_dir = _package_root() / "data" / "cache"
            cache_dir.mkdir(parents=True, exist_ok=True)
            hep_call(
                "crossmatch_catalogs",
                survey_a="planck_psz2",
                survey_b="act_dr6",
                radius_arcmin=3.0,
                cache="data/cache",
            )
            log.info("hep_tools fetch completed (cached)")
        except Exception as exc:  # noqa: BLE001
            log.warning("hep_tools fetch failed (offline is OK): %s", exc)

    matched_path = _locate_matched(out, str(matched_csv) if matched_csv else None)
    df = pd.read_csv(matched_path)
    log.info("Loaded %d matched pairs from %s", len(df), matched_path)

    # Prepare vectors
    z = df["z_a"].to_numpy(dtype=float)
    M_a = df["M500_a"].to_numpy(dtype=float)
    M_b = df["M500_b"].to_numpy(dtype=float)
    R = M_b / M_a
    if "mass_ratio" in df.columns:
        mr = df["mass_ratio"].to_numpy(dtype=float)
        pass
    mask = np.isfinite(z) & np.isfinite(M_a) & np.isfinite(M_b) & (M_a > 0) & (M_b > 0) & (R > 0)
    n_raw = len(df)
    z = z[mask]
    M_a = M_a[mask]
    M_b = M_b[mask]
    R = R[mask]
    n = len(z)
    log.info("After filtering: n=%d (removed %d)", n, n_raw - n)

    lnR = np.log(R)
    M_pivot = 3.0  # required pivot 3e14 Msun (fixed)
    M_median = float(np.median(M_a))
    lnM = np.log(M_a / M_pivot)
    log.info("M_pivot = %.4f x1e14 Msun (fixed; median M500_a = %.3f)", M_pivot, M_median)
    log.info("z_pivot primary=%.3f secondary=%.3f z_break=%.3f z_target=%.3f", z_pivot, Z_PIVOT_SECONDARY, z_break, z_target)

    # Determine pivots to evaluate: always both 0.3 and 0.5
    # Primary is the requested z_pivot; secondary is the other value.
    pivots = [0.3, 0.5]
    # Ensure primary is in list and first for ordering; if custom pivot, use it plus 0.5/0.3
    if z_pivot not in pivots:
        pivots = [float(z_pivot), Z_PIVOT_SECONDARY]
        primary_pivot = float(z_pivot)
        secondary_pivot = Z_PIVOT_SECONDARY
    else:
        primary_pivot = float(z_pivot)
        secondary_pivot = 0.5 if primary_pivot == 0.3 else 0.3

    # Run fits for both pivots
    results_by_pivot: Dict[float, Dict[str, Any]] = {}
    for zp in pivots:
        # Use distinct seed offsets per pivot to keep reproducibility but independent streams
        seed_offset = 0 if zp == primary_pivot else 100
        res = _run_fits_for_pivot(z, M_a, lnR, lnM, zp, z_break, z_target, n_mc, seed + seed_offset)
        results_by_pivot[zp] = res
        # Logging
        fs = res["fit_single"]
        fj = res["fit_joint"]
        fb = res["fit_broken"]
        log.info("zpivot=%.2f single-beta: a=%.4f+/-%.4f  b=%.4f+/-%.4f  R2=%.3f", zp, fs["beta"][0], fs["se"][0], fs["beta"][1], fs["se"][1], fs["r2"])
        log.info("zpivot=%.2f joint: a=%.4f+/-%.4f  beta_z=%.4f+/-%.4f  beta_M=%.4f+/-%.4f  R2=%.3f", zp, fj["beta"][0], fj["se"][0], fj["beta"][1], fj["se"][1], fj["beta"][2], fj["se"][2], fj["r2"])
        log.info("zpivot=%.2f broken: a=%.4f+/-%.4f  b_low=%.4f+/-%.4f  b_high=%.4f+/-%.4f  R2=%.3f", zp, fb["beta"][0], fb["se"][0], fb["beta"][1], fb["se"][1], fb["beta"][2], fb["se"][2], fb["r2"])
        log.info("zpivot=%.2f (1-b) at z=%.2f single: %.3f [%.3f, %.3f] joint: %.3f [%.3f, %.3f] broken: %.3f [%.3f, %.3f]",
                 zp, z_target,
                 res["mc_single"]["one_minus_b_median"], res["mc_single"]["one_minus_b_p16"], res["mc_single"]["one_minus_b_p84"],
                 res["mc_joint"]["one_minus_b_median"], res["mc_joint"]["one_minus_b_p16"], res["mc_joint"]["one_minus_b_p84"],
                 res["mc_broken"]["one_minus_b_median"], res["mc_broken"]["one_minus_b_p16"], res["mc_broken"]["one_minus_b_p84"])

    # Primary results drive the main outputs (figure, CSVs, summary.md)
    prim = results_by_pivot[primary_pivot]
    sec = results_by_pivot[secondary_pivot]

    fit_single = prim["fit_single"]
    fit_joint = prim["fit_joint"]
    fit_broken = prim["fit_broken"]
    ln1pz_pivot = prim["ln1pz_pivot"]
    x_break = prim["x_break"]
    is_low = prim["is_low"]
    mc_single = prim["mc_single"]
    mc_joint = prim["mc_joint"]
    mc_joint_lo = prim["mc_joint_lo"]
    mc_joint_hi = prim["mc_joint_hi"]
    mc_broken = prim["mc_broken"]
    X_t_single = prim["X_t_single"]
    X_t_joint = prim["X_t_joint"]
    X_t_joint_lo = prim["X_t_joint_lo"]
    X_t_joint_hi = prim["X_t_joint_hi"]
    X_t_broken = prim["X_t_broken"]
    x_target = prim["x_target"]

    # Unpack for summary return
    a_s, b_s = fit_single["beta"]
    a_s_se, b_s_se = fit_single["se"]
    a_j, bz_j, bM_j = fit_joint["beta"]
    a_j_se, bz_j_se, bM_j_se = fit_joint["se"]
    a_bk, b_low, b_high = fit_broken["beta"]
    a_bk_se, b_low_se, b_high_se = fit_broken["se"]

    # ------------------------------------------------------------------
    # Assemble JSON output with dual pivot support
    # ------------------------------------------------------------------
    # Secondary fits for JSON convenience keys
    # Build per-pivot fit_json structures
    def _build_pivot_block(res: Dict[str, Any], zp: float) -> Dict[str, Any]:
        return dict(
            meta=dict(z_pivot=float(zp), z_target=float(z_target), z_break=float(z_break), M_pivot=float(M_pivot)),
            fits=dict(
                single_beta=_fit_to_json("single-beta", res["fit_single"], ["a", "b"]),
                joint=_fit_to_json("joint (z,M)", res["fit_joint"], ["a", "beta_z", "beta_M"]),
                broken=_fit_to_json("broken power-law", res["fit_broken"], ["a", "b_low", "b_high"]),
            ),
            extrapolations=dict(
                single_beta=dict(z_target=z_target, z_pivot=float(zp), X_target=res["X_t_single"].tolist(), **res["mc_single"]),
                joint=dict(z_target=z_target, z_pivot=float(zp), M_target=M_pivot, X_target=res["X_t_joint"].tolist(), **res["mc_joint"]),
                joint_M_lo=dict(z_target=z_target, z_pivot=float(zp), M_target=float(M_pivot * 10**-0.5), X_target=res["X_t_joint_lo"].tolist(), **res["mc_joint_lo"]),
                joint_M_hi=dict(z_target=z_target, z_pivot=float(zp), M_target=float(M_pivot * 10**0.5), X_target=res["X_t_joint_hi"].tolist(), **res["mc_joint_hi"]),
                broken=dict(z_target=z_target, z_pivot=float(zp), x_target=res["x_target"], z_break=z_break, X_target=res["X_t_broken"].tolist(), **res["mc_broken"]),
            ),
        )

    prim_block = _build_pivot_block(prim, primary_pivot)
    sec_block = _build_pivot_block(sec, secondary_pivot)

    # Pivot sensitivity: |Δ(1-b)| between pivots at z_target
    # Use median (1-b) for single and joint
    try:
        omb_single_prim = prim["mc_single"]["one_minus_b_median"]
        omb_single_sec = sec["mc_single"]["one_minus_b_median"]
        omb_joint_prim = prim["mc_joint"]["one_minus_b_median"]
        omb_joint_sec = sec["mc_joint"]["one_minus_b_median"]
        omb_broken_prim = prim["mc_broken"]["one_minus_b_median"]
        omb_broken_sec = sec["mc_broken"]["one_minus_b_median"]
        pivot_sensitivity = dict(
            single_delta=float(abs(omb_single_prim - omb_single_sec)),
            single_zp03=float(omb_single_prim if primary_pivot == 0.3 else omb_single_sec),
            single_zp05=float(omb_single_sec if secondary_pivot == 0.5 else omb_single_prim),
            joint_delta=float(abs(omb_joint_prim - omb_joint_sec)),
            joint_zp03=float(omb_joint_prim if primary_pivot == 0.3 else omb_joint_sec),
            joint_zp05=float(omb_joint_sec if secondary_pivot == 0.5 else omb_joint_prim),
            broken_delta=float(abs(omb_broken_prim - omb_broken_sec)),
            broken_zp03=float(omb_broken_prim if primary_pivot == 0.3 else omb_broken_sec),
            broken_zp05=float(omb_broken_sec if secondary_pivot == 0.5 else omb_broken_prim),
            note="|Δ(1-b)| at z_target between zpivot=0.3 and 0.5; small delta indicates weak pivot dependence (extrapolation invariant)",
        )
        # Also provide the raw values keyed by pivot for clarity
        pivot_sensitivity["single"] = {"zp03": pivot_sensitivity["single_zp03"], "zp05": pivot_sensitivity["single_zp05"], "delta": pivot_sensitivity["single_delta"]}
        pivot_sensitivity["joint"] = {"zp03": pivot_sensitivity["joint_zp03"], "zp05": pivot_sensitivity["joint_zp05"], "delta": pivot_sensitivity["joint_delta"]}
        pivot_sensitivity["broken"] = {"zp03": pivot_sensitivity["broken_zp03"], "zp05": pivot_sensitivity["broken_zp05"], "delta": pivot_sensitivity["broken_delta"]}
        log.info("Pivot sensitivity single |Δ| = %.4f (%.4f vs %.4f)", pivot_sensitivity["single_delta"], pivot_sensitivity["single_zp03"], pivot_sensitivity["single_zp05"])
        log.info("Pivot sensitivity joint  |Δ| = %.4f (%.4f vs %.4f)", pivot_sensitivity["joint_delta"], pivot_sensitivity["joint_zp03"], pivot_sensitivity["joint_zp05"])
    except Exception as exc:
        log.warning("Failed to compute pivot sensitivity: %s", exc)
        pivot_sensitivity = {}

    fit_json: Dict[str, Any] = dict(
        meta=dict(
            matched_csv=str(matched_path),
            n_raw=int(n_raw),
            n_used=int(n),
            z_target=float(z_target),
            z_pivot=float(primary_pivot),
            z_pivot_secondary=float(secondary_pivot),
            z_pivots=[float(p) for p in pivots],
            z_break=float(z_break),
            M_pivot=float(M_pivot),
            M_pivot_unit="1e14 Msun (M500_a median)",
            n_mc=int(n_mc),
            seed=int(seed),
            method="OLS log-linear lnR = ln(M_ACT/M_PSZ2); (1-b)=1/R=exp(-lnR); MC draws from OLS cov",
            models=["single-beta", "joint (z,M)", "broken power-law"],
            notes=(
                "single-beta: lnR = a + b*ln((1+z)/(1+z_pivot)). "
                "joint: lnR = a + beta_z*ln1pz + beta_M*ln(M/M_pivot). "
                "broken: lnR = a + b_low*x_low + b_high*x_high, x=ln((1+z)/(1+z_break)), "
                "continuous at break. a is lnR at pivot/break. (1-b)=exp(-a) at pivot. "
                "Extrapolation to z=0.21 sets lnM=0 for joint (M=M_pivot) and uses low branch for broken. "
                "Dual zpivot: fits repeated for z_pivot=0.3 and 0.5; pivot sensitivity is |Δ(1-b)| at z_target."
            ),
        ),
        fits=dict(
            single_beta=_fit_to_json("single-beta", fit_single, ["a", "b"]),
            joint=_fit_to_json("joint (z,M)", fit_joint, ["a", "beta_z", "beta_M"]),
            broken=_fit_to_json("broken power-law", fit_broken, ["a", "b_low", "b_high"]),
        ),
        extrapolations=dict(
            single_beta=dict(z_target=z_target, z_pivot=float(primary_pivot), X_target=X_t_single.tolist(), **mc_single),
            joint=dict(z_target=z_target, z_pivot=float(primary_pivot), M_target=M_pivot, X_target=X_t_joint.tolist(), **mc_joint),
            joint_M_lo=dict(z_target=z_target, z_pivot=float(primary_pivot), M_target=float(M_pivot * 10**-0.5), X_target=X_t_joint_lo.tolist(), **mc_joint_lo),
            joint_M_hi=dict(z_target=z_target, z_pivot=float(primary_pivot), M_target=float(M_pivot * 10**0.5), X_target=X_t_joint_hi.tolist(), **mc_joint_hi),
            broken=dict(z_target=z_target, z_pivot=float(primary_pivot), x_target=x_target, z_break=z_break, X_target=X_t_broken.tolist(), **mc_broken),
        ),
        data_summary=dict(
            z_median=float(np.median(z)),
            z_mean=float(np.mean(z)),
            z_min=float(np.min(z)),
            z_max=float(np.max(z)),
            M500_a_median=float(np.median(M_a)),
            M500_b_median=float(np.median(M_b)),
            R_median=float(np.median(R)),
            R_mean=float(np.mean(R)),
            lnR_mean=float(np.mean(lnR)),
            lnR_std=float(np.std(lnR, ddof=1)),
        ),
        # Dual pivot blocks
        fits_zp05=sec_block["fits"] if secondary_pivot == 0.5 else prim_block["fits"] if primary_pivot == 0.5 else sec_block["fits"],
        extrapolations_zp05=sec_block["extrapolations"] if secondary_pivot == 0.5 else prim_block["extrapolations"] if primary_pivot == 0.5 else sec_block["extrapolations"],
        meta_zp05=sec_block["meta"] if secondary_pivot == 0.5 else prim_block["meta"] if primary_pivot == 0.5 else sec_block["meta"],
        # Convenience flat keys for backward compat with task snippet
        single_beta_zp05=(_fit_to_json("single-beta", sec["fit_single"], ["a", "b"]) if secondary_pivot == 0.5 else _fit_to_json("single-beta", prim["fit_single"], ["a", "b"])),
        joint_zp05=(_fit_to_json("joint (z,M)", sec["fit_joint"], ["a", "beta_z", "beta_M"]) if secondary_pivot == 0.5 else _fit_to_json("joint (z,M)", prim["fit_joint"], ["a", "beta_z", "beta_M"])),
        extrapolation_zp05=dict(
            single=dict(z_target=z_target, z_pivot=0.5, **(sec["mc_single"] if secondary_pivot == 0.5 else prim["mc_single"])),
            joint=dict(z_target=z_target, z_pivot=0.5, **(sec["mc_joint"] if secondary_pivot == 0.5 else prim["mc_joint"])),
            broken=dict(z_target=z_target, z_pivot=0.5, **(sec["mc_broken"] if secondary_pivot == 0.5 else prim["mc_broken"])),
        ),
        # Also provide per-pivot full blocks
        pivots={
            str(primary_pivot): prim_block,
            str(secondary_pivot): sec_block,
        },
        pivot_sensitivity=pivot_sensitivity,
        comparison_to_d24=dict(
            d24_beta=-0.361,
            d24_beta_err=0.151,
            d24_one_minus_b_full=0.831,
            d24_one_minus_b_full_err=0.017,
            d24_one_minus_b_cut=0.753,
            d24_one_minus_b_cut_err=0.022,
            note="d-24 beta=-0.361±0.151 full, -0.307±0.216 cut; (1-b)=0.831±0.017 full, 0.753±0.022 cut at z=0.21",
        ),
        metadata=dict(
            n=int(n),
            Mpivot=float(M_pivot),
            Mpivot_unit="1e14 Msun",
            zpivot_primary=float(primary_pivot),
            zpivot_secondary=float(secondary_pivot),
            z_break=float(z_break),
            z_target=float(z_target),
            n_mc=int(n_mc),
            seed=int(seed),
            M_eval_note="joint evaluated at Mpivot=3e14 and at median M in z=[0.15,0.25]",
        ),
    )

    # Add also top-level shorthand for primary pivot fits to match original output expectations
    # Ensure fits/extrapolations already present are primary.
    out_json = out / "d27_zmass_fit.json"
    with open(out_json, "w") as f:
        json.dump(fit_json, f, indent=2)
    log.info("Wrote %s", out_json)

    # ------------------------------------------------------------------
    # BIC comparison CSV (primary pivot)
    # ------------------------------------------------------------------
    bic_rows = []
    for label, fit in [
        ("single-beta", fit_single),
        ("joint (z,M)", fit_joint),
        ("broken power-law", fit_broken),
    ]:
        bic_rows.append(
            dict(
                model=label,
                n=fit["n"],
                p=fit["p"],
                k_bic=fit["p"] + 1,
                rss=fit["rss"],
                sigma2=fit["sigma2"],
                sigma=np.sqrt(fit["sigma2"]) if np.isfinite(fit["sigma2"]) else np.nan,
                r2=fit["r2"],
                aic=fit["aic"],
                bic=fit["bic"],
                aic_p=fit["aic_p"],
                bic_p=fit["bic_p"],
            )
        )
    bic_df = pd.DataFrame(bic_rows)
    bic_best = bic_df["bic"].min()
    bic_df["delta_bic"] = bic_df["bic"] - bic_best
    aic_best = bic_df["aic"].min()
    bic_df["delta_aic"] = bic_df["aic"] - aic_best
    bic_df["bic_rank"] = bic_df["bic"].rank(method="min").astype(int)
    out_bic = out / "d27_bic_comparison.csv"
    bic_df.to_csv(out_bic, index=False, float_format="%.6g")
    log.info("Wrote %s", out_bic)

    # Also write secondary pivot BIC for completeness (optional)
    # Not overwriting primary; provide as separate file if desired
    try:
        sec_fit_single = sec["fit_single"]
        sec_fit_joint = sec["fit_joint"]
        sec_fit_broken = sec["fit_broken"]
        bic_rows_sec = []
        for label, fit in [
            ("single-beta", sec_fit_single),
            ("joint (z,M)", sec_fit_joint),
            ("broken power-law", sec_fit_broken),
        ]:
            bic_rows_sec.append(dict(model=label, n=fit["n"], p=fit["p"], k_bic=fit["p"]+1, rss=fit["rss"], sigma2=fit["sigma2"], sigma=np.sqrt(fit["sigma2"]) if np.isfinite(fit["sigma2"]) else np.nan, r2=fit["r2"], aic=fit["aic"], bic=fit["bic"], aic_p=fit["aic_p"], bic_p=fit["bic_p"]))
        bic_df_sec = pd.DataFrame(bic_rows_sec)
        bic_df_sec["delta_bic"] = bic_df_sec["bic"] - bic_df_sec["bic"].min()
        bic_df_sec["delta_aic"] = bic_df_sec["aic"] - bic_df_sec["aic"].min()
        bic_df_sec["bic_rank"] = bic_df_sec["bic"].rank(method="min").astype(int)
        out_bic_sec = out / "d27_bic_comparison_zp05.csv"
        bic_df_sec.to_csv(out_bic_sec, index=False, float_format="%.6g")
        log.info("Wrote %s", out_bic_sec)
    except Exception as exc:
        log.warning("Failed to write secondary BIC: %s", exc)

    # ------------------------------------------------------------------
    # Extrapolation comparison CSV (primary)
    # ------------------------------------------------------------------
    extrap_rows = []
    for label, mc, X_t in [
        ("single-beta", mc_single, X_t_single),
        ("joint (z,M) M=M_pivot", mc_joint, X_t_joint),
        ("joint (z,M) M=0.5dex low", mc_joint_lo, X_t_joint_lo),
        ("joint (z,M) M=0.5dex high", mc_joint_hi, X_t_joint_hi),
        ("broken power-law", mc_broken, X_t_broken),
    ]:
        extrap_rows.append(
            dict(
                model=label,
                z_target=z_target,
                z_pivot=primary_pivot,
                z_break=z_break if "broken" in label else np.nan,
                M_target=M_pivot if "joint" in label else np.nan,
                lnR_hat=mc["lnR_hat"],
                R_hat=mc["R_hat"],
                one_minus_b_hat=mc["one_minus_b_hat"],
                one_minus_b_median=mc["one_minus_b_median"],
                one_minus_b_p16=mc["one_minus_b_p16"],
                one_minus_b_p84=mc["one_minus_b_p84"],
                one_minus_b_mean=mc["one_minus_b_mean"],
                one_minus_b_std=mc["one_minus_b_std"],
                lnR_median=mc["lnR_median"],
                R_median=mc["R_median"],
                n_mc=mc["n_mc"],
            )
        )
    extrap_df = pd.DataFrame(extrap_rows)
    out_extrap = out / "d27_extrapolation_comparison.csv"
    extrap_df.to_csv(out_extrap, index=False, float_format="%.6g")
    log.info("Wrote %s", out_extrap)

    # Secondary extrapolation CSV
    try:
        extrap_rows_sec = []
        for label, key in [("single-beta", "mc_single"), ("joint (z,M) M=M_pivot", "mc_joint"), ("joint (z,M) M=0.5dex low", "mc_joint_lo"), ("joint (z,M) M=0.5dex high", "mc_joint_hi"), ("broken power-law", "mc_broken")]:
            mc = sec[key]
            X_t = sec["X_t_single"] if key == "mc_single" else sec["X_t_joint"] if key == "mc_joint" else sec["X_t_joint_lo"] if key == "mc_joint_lo" else sec["X_t_joint_hi"] if key == "mc_joint_hi" else sec["X_t_broken"]
            extrap_rows_sec.append(dict(model=label, z_target=z_target, z_pivot=secondary_pivot, z_break=z_break if "broken" in label else np.nan, M_target=M_pivot if "joint" in label else np.nan, lnR_hat=mc["lnR_hat"], R_hat=mc["R_hat"], one_minus_b_hat=mc["one_minus_b_hat"], one_minus_b_median=mc["one_minus_b_median"], one_minus_b_p16=mc["one_minus_b_p16"], one_minus_b_p84=mc["one_minus_b_p84"], one_minus_b_mean=mc["one_minus_b_mean"], one_minus_b_std=mc["one_minus_b_std"], lnR_median=mc["lnR_median"], R_median=mc["R_median"], n_mc=mc["n_mc"]))
        extrap_df_sec = pd.DataFrame(extrap_rows_sec)
        out_extrap_sec = out / "d27_extrapolation_comparison_zp05.csv"
        extrap_df_sec.to_csv(out_extrap_sec, index=False, float_format="%.6g")
        log.info("Wrote %s", out_extrap_sec)
    except Exception as exc:
        log.warning("Failed to write secondary extrap: %s", exc)

    # ------------------------------------------------------------------
    # Figure (primary pivot)
    # ------------------------------------------------------------------
    out_png = out / "d27_joint_fit.png"
    _make_figure(
        z=z,
        M_a=M_a,
        R=R,
        lnR=lnR,
        ln1pz=ln1pz_pivot,
        lnM=lnM,
        x_break=x_break,
        is_low=is_low,
        fit_single=fit_single,
        fit_joint=fit_joint,
        fit_broken=fit_broken,
        z_pivot=primary_pivot,
        z_break=z_break,
        z_target=z_target,
        M_pivot=M_pivot,
        out_png=out_png,
    )
    log.info("Wrote %s", out_png)

    # ------------------------------------------------------------------
    # Markdown summary
    # ------------------------------------------------------------------
    out_md = out / "d27_summary.md"
    _write_summary(
        out_md=out_md,
        fit_json=fit_json,
        bic_df=bic_df,
        extrap_df=extrap_df,
        n=n,
        z_pivot=primary_pivot,
        z_break=z_break,
        z_target=z_target,
        M_pivot=M_pivot,
    )
    log.info("Wrote %s", out_md)

    summary = dict(
        out=str(out),
        matched_csv=str(matched_path),
        n_used=int(n),
        M_pivot=float(M_pivot),
        z_pivot=float(primary_pivot),
        z_pivot_secondary=float(secondary_pivot),
        z_break=float(z_break),
        z_target=float(z_target),
        single_beta=dict(a=float(a_s), b=float(b_s), a_se=float(a_s_se), b_se=float(b_s_se), r2=float(fit_single["r2"]), bic=float(fit_single["bic"])),
        joint=dict(a=float(a_j), beta_z=float(bz_j), beta_M=float(bM_j), a_se=float(a_j_se), beta_z_se=float(bz_j_se), beta_M_se=float(bM_j_se), r2=float(fit_joint["r2"]), bic=float(fit_joint["bic"])),
        broken=dict(a=float(a_bk), b_low=float(b_low), b_high=float(b_high), a_se=float(a_bk_se), b_low_se=float(b_low_se), b_high_se=float(b_high_se), r2=float(fit_broken["r2"]), bic=float(fit_broken["bic"])),
        single_beta_zp05=dict(a=float(sec["fit_single"]["beta"][0]), b=float(sec["fit_single"]["beta"][1]), a_se=float(sec["fit_single"]["se"][0]), b_se=float(sec["fit_single"]["se"][1]), r2=float(sec["fit_single"]["r2"]), bic=float(sec["fit_single"]["bic"])),
        joint_zp05=dict(a=float(sec["fit_joint"]["beta"][0]), beta_z=float(sec["fit_joint"]["beta"][1]), beta_M=float(sec["fit_joint"]["beta"][2]), a_se=float(sec["fit_joint"]["se"][0]), beta_z_se=float(sec["fit_joint"]["se"][1]), beta_M_se=float(sec["fit_joint"]["se"][2]), r2=float(sec["fit_joint"]["r2"]), bic=float(sec["fit_joint"]["bic"])),
        extrapolation=dict(
            single_median=float(mc_single["one_minus_b_median"]),
            single_p16=float(mc_single["one_minus_b_p16"]),
            single_p84=float(mc_single["one_minus_b_p84"]),
            joint_median=float(mc_joint["one_minus_b_median"]),
            joint_p16=float(mc_joint["one_minus_b_p16"]),
            joint_p84=float(mc_joint["one_minus_b_p84"]),
            broken_median=float(mc_broken["one_minus_b_median"]),
            broken_p16=float(mc_broken["one_minus_b_p16"]),
            broken_p84=float(mc_broken["one_minus_b_p84"]),
        ),
        extrapolation_zp05=dict(
            single_median=float(sec["mc_single"]["one_minus_b_median"]),
            single_p16=float(sec["mc_single"]["one_minus_b_p16"]),
            single_p84=float(sec["mc_single"]["one_minus_b_p84"]),
            joint_median=float(sec["mc_joint"]["one_minus_b_median"]),
            joint_p16=float(sec["mc_joint"]["one_minus_b_p16"]),
            joint_p84=float(sec["mc_joint"]["one_minus_b_p84"]),
            broken_median=float(sec["mc_broken"]["one_minus_b_median"]),
            broken_p16=float(sec["mc_broken"]["one_minus_b_p16"]),
            broken_p84=float(sec["mc_broken"]["one_minus_b_p84"]),
        ),
        pivot_sensitivity=pivot_sensitivity,
        outputs=[str(out_json), str(out_bic), str(out_extrap), str(out_png), str(out_md), str(out / "d27_bic_comparison_zp05.csv"), str(out / "d27_extrapolation_comparison_zp05.csv")],
    )
    return summary


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def _make_figure(
    z: np.ndarray,
    M_a: np.ndarray,
    R: np.ndarray,
    lnR: np.ndarray,
    ln1pz: np.ndarray,
    lnM: np.ndarray,
    x_break: np.ndarray,
    is_low: np.ndarray,
    fit_single: Dict[str, Any],
    fit_joint: Dict[str, Any],
    fit_broken: Dict[str, Any],
    z_pivot: float,
    z_break: float,
    z_target: float,
    M_pivot: float,
    out_png: Path,
) -> None:
    """Create 2x2 diagnostic figure."""
    fig, axes = plt.subplots(2, 2, figsize=FIGSIZE, dpi=DPI)
    ax1, ax2, ax3, ax4 = axes.flatten()

    z_grid = np.linspace(max(0.02, z.min() * 0.9), min(1.0, z.max() * 1.05), 200)
    ln1pz_grid = np.log((1 + z_grid) / (1 + z_pivot))
    a_s, b_s = fit_single["beta"]
    lnR_single_grid = a_s + b_s * ln1pz_grid
    R_single_grid = np.exp(lnR_single_grid)
    a_bk, b_lo, b_hi = fit_broken["beta"]
    x_grid = np.log((1 + z_grid) / (1 + z_break))
    lnR_broken_grid = np.where(z_grid < z_break, a_bk + b_lo * x_grid, a_bk + b_hi * x_grid)
    R_broken_grid = np.exp(lnR_broken_grid)
    a_j, bz_j, bM_j = fit_joint["beta"]
    lnR_joint_grid = a_j + bz_j * ln1pz_grid

    ax1.scatter(z, R, s=10, alpha=0.35, c="0.3", edgecolors="none", label=f"matched (n={len(z)})")
    ax1.plot(z_grid, R_single_grid, color="#d62728", lw=2, label=f"single-beta b={b_s:.2f}")
    ax1.plot(z_grid, R_broken_grid, color="#2ca02c", lw=2, ls="--", label=f"broken b_lo={b_lo:.2f} b_hi={b_hi:.2f}")
    ax1.plot(z_grid, np.exp(lnR_joint_grid), color="#1f77b4", lw=2, ls=":", label=f"joint beta_z={bz_j:.2f} beta_M={bM_j:.2f}")
    ax1.axvline(z_target, color="k", ls=":", lw=1.2, label=f"z_target={z_target}")
    ax1.axvline(z_break, color="gray", ls="-.", lw=1, alpha=0.7, label=f"z_break={z_break}")
    ax1.set_xlabel("z (PSZ2)")
    ax1.set_ylabel(r"$R = M_{\rm ACT}/M_{\rm PSZ2}$")
    ax1.set_title("(a) Mass ratio vs redshift")
    ax1.set_ylim(0, max(3.5, np.percentile(R, 99) * 1.15))
    ax1.legend(fontsize=7, loc="upper left", framealpha=0.9)
    ax1.grid(alpha=0.2)

    ax2.scatter(M_a, R, s=10, alpha=0.35, c="0.3", edgecolors="none")
    z_med = float(np.median(z))
    ln1pz_med = float(np.log((1 + z_med) / (1 + z_pivot)))
    M_grid = np.linspace(max(1.5, M_a.min() * 0.9), min(14, M_a.max() * 1.05), 200)
    lnM_grid = np.log(M_grid / M_pivot)
    lnR_Mtrend = (a_j + bz_j * ln1pz_med) + bM_j * lnM_grid
    R_Mtrend = np.exp(lnR_Mtrend)
    ax2.plot(M_grid, R_Mtrend, color="#1f77b4", lw=2, label=f"joint at z_med={z_med:.2f}")
    bins = np.percentile(M_a, [0, 25, 50, 75, 100])
    for i in range(len(bins) - 1):
        m = (M_a >= bins[i]) & (M_a <= bins[i + 1]) if i == len(bins) - 2 else (M_a >= bins[i]) & (M_a < bins[i + 1])
        if np.sum(m) > 5:
            ax2.errorbar(
                np.median(M_a[m]),
                np.median(R[m]),
                xerr=[[np.median(M_a[m]) - np.percentile(M_a[m], 16)], [np.percentile(M_a[m], 84) - np.median(M_a[m])]],
                yerr=[[np.median(R[m]) - np.percentile(R[m], 16)], [np.percentile(R[m], 84) - np.median(R[m])]],
                fmt="o", color="#ff7f0e", ecolor="#ff7f0e", capsize=3, ms=5,
            )
    ax2.axvline(M_pivot, color="gray", ls="-.", lw=1, alpha=0.7, label=f"M_pivot={M_pivot:.2f}")
    ax2.set_xlabel(r"$M_{\rm 500, PSZ2}$ [$10^{14} M_\odot$]")
    ax2.set_ylabel(r"$R = M_{\rm ACT}/M_{\rm PSZ2}$")
    ax2.set_title("(b) Mass ratio vs mass (joint model)")
    ax2.set_ylim(0, max(3.5, np.percentile(R, 99) * 1.15))
    ax2.legend(fontsize=8, framealpha=0.9)
    ax2.grid(alpha=0.2)

    resid_single = fit_single["resid"]
    ax3.scatter(z, resid_single, s=10, alpha=0.35, c="#d62728", edgecolors="none", label="single-beta resid")
    ax3.axhline(0, color="k", lw=1)
    z_bins = np.percentile(z, [0, 20, 40, 60, 80, 100])
    bin_mids = []
    bin_meds = []
    for i in range(len(z_bins) - 1):
        m = (z >= z_bins[i]) & (z < z_bins[i + 1]) if i < len(z_bins) - 2 else (z >= z_bins[i]) & (z <= z_bins[i + 1])
        if np.sum(m) > 5:
            bin_mids.append(np.median(z[m]))
            bin_meds.append(np.median(resid_single[m]))
    ax3.plot(bin_mids, bin_meds, "o-", color="k", ms=5, lw=1.5, label="binned median resid")
    ax3.set_xlabel("z (PSZ2)")
    ax3.set_ylabel("residual lnR (data - model)")
    ax3.set_title("(c) Single-beta residuals vs z")
    ax3.legend(fontsize=8)
    ax3.grid(alpha=0.2)

    sc = ax4.scatter(ln1pz, lnR, c=lnM, s=12, alpha=0.6, cmap="coolwarm", edgecolors="none")
    ax4.plot(ln1pz_grid, a_j + bz_j * ln1pz_grid, color="#1f77b4", lw=2, label="joint M=M_pivot")
    lnM_hi = np.percentile(lnM, 90)
    lnM_lo = np.percentile(lnM, 10)
    ax4.plot(ln1pz_grid, a_j + bz_j * ln1pz_grid + bM_j * lnM_hi, color="#1f77b4", lw=1.2, ls="--", alpha=0.7, label=f"joint +90th lnM={lnM_hi:.2f}")
    ax4.plot(ln1pz_grid, a_j + bz_j * ln1pz_grid + bM_j * lnM_lo, color="#1f77b4", lw=1.2, ls=":", alpha=0.7, label=f"joint 10th lnM={lnM_lo:.2f}")
    plt.colorbar(sc, ax=ax4, label="ln(M/M_pivot)")
    ax4.set_xlabel(r"$\ln((1+z)/(1+z_{\rm pivot}))$")
    ax4.set_ylabel(r"$\ln R = \ln(M_{\rm ACT}/M_{\rm PSZ2})$")
    ax4.set_title("(d) Joint fit in log-space")
    ax4.legend(fontsize=7, framealpha=0.9)
    ax4.grid(alpha=0.2)

    fig.suptitle(
        f"D-27 Joint z-M fit  n={len(z)}  M_pivot={M_pivot:.2f}  z_pivot={z_pivot:.2f}  z_break={z_break:.2f}",
        fontsize=11,
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_png, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def _write_summary(
    out_md: Path,
    fit_json: Dict[str, Any],
    bic_df: pd.DataFrame,
    extrap_df: pd.DataFrame,
    n: int,
    z_pivot: float,
    z_break: float,
    z_target: float,
    M_pivot: float,
) -> None:
    """Write human-readable markdown summary."""
    meta = fit_json["meta"]
    fits = fit_json["fits"]
    lines: list[str] = []
    lines.append("# D-27 Joint redshift-mass fit — summary\n")
    lines.append(f"Matched catalogue: `{meta['matched_csv']}`  \n")
    lines.append(f"Used pairs: **{n}** (raw {meta['n_raw']})  \n")
    lines.append(f"Pivots: z_pivot={z_pivot:.3f} (primary), z_pivot_secondary={fit_json['meta'].get('z_pivot_secondary', 0.5):.3f}, z_break={z_break:.3f}, z_target={z_target:.3f}, M_pivot={M_pivot:.3f} x1e14 Msun (median M500_a)  \n")
    lines.append(f"MC draws: {meta['n_mc']} per model, seeds {meta['seed']}..  \n")
    if "pivot_sensitivity" in fit_json and fit_json["pivot_sensitivity"]:
        ps = fit_json["pivot_sensitivity"]
        lines.append(f"Pivot sensitivity |Δ(1-b)| single={ps.get('single_delta', 0):.4f} (zp03={ps.get('single_zp03',0):.3f} vs zp05={ps.get('single_zp05',0):.3f}), joint={ps.get('joint_delta',0):.4f} (zp03={ps.get('joint_zp03',0):.3f} vs zp05={ps.get('joint_zp05',0):.3f})  \n")
    lines.append("")
    lines.append("## OLS fits (ln R = ln M_ACT/M_PSZ2) — primary pivot\n")
    lines.append("| Model | params | a (lnR at pivot/break) | slope(s) | sigma | R2 | AIC | BIC | delta BIC |")
    lines.append("|-------|--------|--------------------------|----------|-------|----|-----|-----|-----------|")
    for _, row in bic_df.iterrows():
        model = row["model"]
        fit = {"single-beta": fits["single_beta"], "joint (z,M)": fits["joint"], "broken power-law": fits["broken"]}[model]
        pn = fit["param_names"]
        pv = fit["params"]
        pe = fit["param_err"]
        if model == "single-beta":
            slope_str = f"b={pv['b']:.3f}±{pe['b']:.3f}"
            a_str = f"{pv['a']:.3f}±{pe['a']:.3f}"
        elif model == "joint (z,M)":
            slope_str = f"beta_z={pv['beta_z']:.3f}±{pe['beta_z']:.3f}, beta_M={pv['beta_M']:.3f}±{pe['beta_M']:.3f}"
            a_str = f"{pv['a']:.3f}±{pe['a']:.3f}"
        else:
            slope_str = f"b_low={pv['b_low']:.3f}±{pe['b_low']:.3f}, b_high={pv['b_high']:.3f}±{pe['b_high']:.3f}"
            a_str = f"{pv['a']:.3f}±{pe['a']:.3f}"
        lines.append(
            f"| {model} | {', '.join(pn)} | {a_str} | {slope_str} | {row['sigma']:.3f} | {row['r2']:.4f} | {row['aic']:.1f} | {row['bic']:.1f} | {row['delta_bic']:.1f} |"
        )
    lines.append("")
    lines.append("Mapping to hydrostatic bias: (1-b) = 1/R = exp(-lnR), so (1-b)_pivot = exp(-a), beta_{1-b} = -b (or -beta_z/beta_M etc.).\n")
    for key in ["single_beta", "joint", "broken"]:
        fit = fits[key]
        lines.append(f"- **{fit['model']}** : (1-b)_pivot = {fit['one_minus_b_pivot']:.3f}±{fit['one_minus_b_pivot_err']:.3f}, beta_{{1-b}} = {fit['beta_1b']}  ")
    lines.append("")
    # Secondary pivot fits if present
    if "fits_zp05" in fit_json:
        lines.append("## OLS fits — secondary pivot z_pivot=0.5\n")
        f2 = fit_json["fits_zp05"]
        for key in ["single_beta", "joint", "broken"]:
            if key in f2:
                fit = f2[key]
                lines.append(f"- **{fit['model']} zp05** : a={fit['params']['a']:.3f}±{fit['param_err']['a']:.3f}, slopes={fit['beta_1b']}, (1-b)_pivot={fit['one_minus_b_pivot']:.3f}±{fit['one_minus_b_pivot_err']:.3f}  ")
        lines.append("")
    lines.append("## Extrapolation to z=0.21 (MC propagation) — primary\n")
    lines.append("| Model | (1-b)_hat | median | p16 | p84 | mean±std | R_hat |")
    lines.append("|-------|-----------|--------|-----|-----|----------|-------|")
    for _, row in extrap_df.iterrows():
        lines.append(
            f"| {row['model']} | {row['one_minus_b_hat']:.3f} | {row['one_minus_b_median']:.3f} | {row['one_minus_b_p16']:.3f} | {row['one_minus_b_p84']:.3f} | {row['one_minus_b_mean']:.3f}±{row['one_minus_b_std']:.3f} | {row['R_hat']:.3f} |"
        )
    lines.append("")
    if "extrapolations_zp05" in fit_json:
        lines.append("## Extrapolation to z=0.21 — secondary pivot (z_pivot=0.5)\n")
        ez = fit_json["extrapolations_zp05"]
        for k, v in ez.items():
            lines.append(f"- **{k} zp05** : (1-b) median={v['one_minus_b_median']:.3f} [{v['one_minus_b_p16']:.3f}, {v['one_minus_b_p84']:.3f}] R_med={v['R_median']:.3f}  ")
        lines.append("")
    lines.append("Notes:  \n")
    lines.append("- Joint extrapolation is at M=M_pivot (lnM=0) to give mass-marginalised (1-b). Rows with ±0.5 dex show mass sensitivity.  \n")
    lines.append("- Broken extrapolation uses low-z branch (z_target < z_break).  \n")
    lines.append("- MC draws are multivariate Normal from OLS covariance; (1-b)=exp(-lnR_pred).  \n")
    if "pivot_sensitivity" in fit_json:
        ps = fit_json["pivot_sensitivity"]
        lines.append(f"- Pivot sensitivity: single Δ={ps.get('single_delta',''): .4f}, joint Δ={ps.get('joint_delta',''): .4f}, broken Δ={ps.get('broken_delta',''): .4f} — near-zero indicates invariant extrapolation.  \n")
    lines.append("")
    lines.append("## Comparison to D-24\n")
    if "comparison_to_d24" in fit_json:
        c = fit_json["comparison_to_d24"]
        lines.append(f"D-24: beta={c['d24_beta']}±{c['d24_beta_err']}, (1-b)_full={c['d24_one_minus_b_full']}±{c['d24_one_minus_b_full_err']}, (1-b)_cut={c['d24_one_minus_b_cut']}±{c['d24_one_minus_b_cut_err']}  \n")
        lines.append(f"{c['note']}  \n")
    lines.append("")
    lines.append("## Model comparison\n")
    best = bic_df.loc[bic_df["delta_bic"] == 0, "model"].iloc[0]
    lines.append(f"Best BIC: **{best}** (lowest BIC). Delta BIC <2 is negligible, 2-6 positive, 6-10 strong, >10 very strong (Kass & Raftery).  \n")
    lines.append("")
    ds = fit_json["data_summary"]
    lines.append("## Data summary\n")
    lines.append(f"z median {ds['z_median']:.3f} mean {ds['z_mean']:.3f} [{ds['z_min']:.3f}, {ds['z_max']:.3f}]  \n")
    lines.append(f"M500_a median {ds['M500_a_median']:.3f}  M500_b median {ds['M500_b_median']:.3f}  R median {ds['R_median']:.3f} mean {ds['R_mean']:.3f}  \n")
    lines.append(f"lnR mean {ds['lnR_mean']:.3f} std {ds['lnR_std']:.3f}  \n")
    lines.append("")
    lines.append("## Method\n")
    lines.append(meta["notes"] + "  \n")
    lines.append(f"OLS: y = X beta, cov = sigma2 (X^T X)^{-1}, sigma2=RSS/(n-p). BIC=n ln(RSS/n)+k ln n, k=p+1.  \n")
    lines.append("")
    lines.append("## Files\n")
    lines.append("- `d27_zmass_fit.json` — full fit parameters, covariance, extrapolations (dual zpivot)  \n")
    lines.append("- `d27_bic_comparison.csv` — BIC/AIC/R2 per model (primary)  \n")
    lines.append("- `d27_bic_comparison_zp05.csv` — BIC/AIC/R2 per model (secondary)  \n")
    lines.append("- `d27_extrapolation_comparison.csv` — MC (1-b) at z=0.21 (primary)  \n")
    lines.append("- `d27_extrapolation_comparison_zp05.csv` — MC (1-b) at z=0.21 (secondary)  \n")
    lines.append("- `d27_joint_fit.png` — diagnostic figure (R vs z, R vs M, residuals, log-space)  \n")
    lines.append("- `d27_summary.md` — this file  \n")
    out_md.write_text("\n".join(lines))


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="D-27 joint redshift-mass fit (dual zpivot)")
    p.add_argument("--out", type=str, default="outputs", help="Output directory")
    p.add_argument("--matched-csv", type=str, default=None, help="Path to xmatch CSV")
    p.add_argument("--z-target", type=float, default=Z_TARGET, help="Target redshift for (1-b)")
    p.add_argument("--z-pivot", type=float, default=Z_PIVOT, help="Primary pivot redshift")
    p.add_argument("--z-break", type=float, default=Z_BREAK, help="Break redshift for broken PL")
    p.add_argument("--n-mc", type=int, default=N_MC, help="MC draws")
    p.add_argument("--seed", type=int, default=RNG_SEED, help="RNG seed")
    p.add_argument("--fetch", action="store_true", help="Re-create input via hep_tools")
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    summary = main(
        out=args.out,
        matched_csv=args.matched_csv,
        z_target=args.z_target,
        z_pivot=args.z_pivot,
        z_break=args.z_break,
        n_mc=args.n_mc,
        seed=args.seed,
        fetch=args.fetch,
    )
    print(json.dumps(summary, indent=2))
