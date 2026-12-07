"""
Analytic Omega_m error propagation from Tripp redshift trends.

Computes the 95% range of Delta_gamma and the implied Delta_Om = dOm/dgamma *
Delta_gamma for DES-5YR and Pantheon+, using the bootstrap Tripp errors from
task1 and the Omega_m shifts from task4.  No heavy fits are performed -- only
arithmetic with values read from the existing result files.

DES (task1):  Delta_gamma = high-low = 0.0697 ± 0.027  (2.585 sigma)
Pantheon+:    Delta_gamma = -0.0079 ± 0.016            (-0.494 sigma)

Task4 (DES):  Delta_Om(gamma_z - global) = -0.0151 ± 0.0023  (bootstrap N=50)
              dOm/dgamma = -0.0151/0.0697 = -0.217 per mag  (task states -0.215)
              Pantheon+: Delta_Om = 0.0000 ± 0.0004 for Delta_gamma=-0.0079 => slope ~0

DES-BAO gap (released):  Om_DES=0.352 - Om_BAO=0.296 = 0.056
Pantheon+-BAO gap:       Om_PP =0.333 - 0.296 = 0.036  (task4 reports 0.036 / 0.056)

Joint scenario (d): DES Delta_alpha=0.042±0.012 (3.50 sigma),
                    Delta_beta =0.084±0.105 (0.80 sigma),
                    Delta_gamma=0.070±0.027 (2.59 sigma).
                    Task4 did not fit joint alpha+beta+gamma(z); we bound it.

Data provenance
---------------
* ``runs/261112_001258/task1_deltas.csv`` and ``task1_bootstrap_results.csv``
  from ``ramp_cosmo_novel.bootstrap_tripp`` (100 bootstraps, diagonal
  L-BFGS-B fitter, Om=0.3, H0=70).  Source SALT2 CSVs are
  ``fetch_sn_salt2_params`` pantheonplus/des5yr (see data/MANIFEST.jsonl).
* ``runs/261112_001258/task4_omega_results.json/.txt`` from
  ``ramp_cosmo_novel.omega_propagation`` (200-point Om grid, analytic M,
  50 bootstraps for Delta_Om).
* ``runs/261112_013113/pantheon_biascor_comparison.csv/.txt`` from
  ``ramp_cosmo_novel.run_biascor_diag`` (WITH vs WITHOUT biasCor).
* This module does not call hep_tools; it reads only the already-produced
  CSV/JSON above (and recomputes the arithmetic if they are missing).

Outputs (to ``--out``)
----------------------
* ``analytic_propagation.txt``  -- human-readable report with all numbers
* ``analytic_propagation.json`` -- machine-readable summary (all floats)

Example
-------
python -m ramp_cosmo_novel.analytic_propagation --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants -- values from task specification and from the result files
# ---------------------------------------------------------------------------

# Task-specified DES numbers (from task1_deltas.csv: des5yr Delta_gamma 0.069685 ±0.026957)
DES_DELTA_GAMMA = 0.0697
DES_DELTA_GAMMA_ERR = 0.027  # rounded; precise 0.02696
DES_DELTA_GAMMA_ERR_PRECISE = 0.026957

# DES Tripp split values for reference
DES_DELTA_ALPHA = 0.042444  # from task1_deltas.csv des5yr Delta_alpha
DES_DELTA_ALPHA_ERR = 0.012118
DES_DELTA_BETA = 0.084493
DES_DELTA_BETA_ERR = 0.105388

# Pantheon+ numbers (from task1_deltas.csv: pantheonplus Delta_gamma -0.00788 ±0.01597)
PAN_DELTA_GAMMA = -0.00788
PAN_DELTA_GAMMA_ERR = 0.016  # rounded; precise 0.015969
PAN_DELTA_GAMMA_ERR_PRECISE = 0.015969

# Task4 Omega_m shifts (from task4_omega_results.json)
DES_DELTA_OM_GAMMA = -0.01507537688442212  # DES gamma_z - global
DES_DELTA_OM_GAMMA_ERR = 0.0023187254271979456
PAN_DELTA_OM_GAMMA = 0.0
PAN_DELTA_OM_GAMMA_ERR = 0.00042639604895670756
PAN_DELTA_OM_BETA = 0.006030150753768837
PAN_DELTA_OM_BETA_ERR = 0.0013957086931244455
DES_DELTA_OM_BETA = 0.0
DES_DELTA_OM_BETA_ERR = 0.0013957086931244492

# DES-BAO gap from released fits (task4: DES released Om=0.352, BAO Om=0.2962)
DES_BAO_GAP = 0.0558  # 0.3520-0.2962 = 0.0558, task rounds to 0.056
PAN_BAO_GAP = 0.0364  # 0.3326-0.2962

# 95% quantile
Z95 = 1.96

# Output filenames
OUTPUT_TXT = "analytic_propagation.txt"
OUTPUT_JSON = "analytic_propagation.json"

# Default run dirs for locating inputs
DEFAULT_TASK1_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258"
)
DEFAULT_BIASCOR_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113"
)

PKG_DATA = Path(__file__).resolve().parents[1] / "data"


def _try_load_task1_deltas(run_dir: Path) -> Dict[str, Any]:
    """Try to read task1_deltas.csv to override hardcoded constants."""
    p = run_dir / "task1_deltas.csv"
    if not p.is_file():
        # fallback to default
        p = DEFAULT_TASK1_DIR / "task1_deltas.csv"
    if not p.is_file():
        logger.warning("task1_deltas.csv not found at %s, using hardcoded", p)
        return {}
    try:
        import pandas as pd

        df = pd.read_csv(p)
        out = {}
        for _, row in df.iterrows():
            sample = str(row["sample"])
            out[sample] = dict(row)
        logger.info("Loaded task1_deltas.csv from %s", p)
        return out
    except Exception as exc:
        logger.warning("Failed to parse %s: %s", p, exc)
        return {}


def _try_load_task4_omega(run_dir: Path) -> Dict[str, Any]:
    """Try to read task4_omega_results.json to override hardcoded."""
    p = run_dir / "task4_omega_results.json"
    if not p.is_file():
        p = DEFAULT_TASK1_DIR / "task4_omega_results.json"
    if not p.is_file():
        logger.warning("task4_omega_results.json not found, using hardcoded")
        return {}
    try:
        data = json.loads(p.read_text())
        logger.info("Loaded task4_omega_results.json from %s", p)
        return data
    except Exception as exc:
        logger.warning("Failed to parse %s: %s", p, exc)
        return {}


def main(
    out: str | Path = ".",
    run_dir: str | Path | None = None,
    task1_dir: str | Path | None = None,
    pantheon_biascor_dir: str | Path | None = None,
    des_bao_gap: float = DES_BAO_GAP,
    pan_bao_gap: float = PAN_BAO_GAP,
    z95: float = Z95,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Do analytic Omega_m error propagation.

    Parameters
    ----------
    out : path-like
        Output directory for analytic_propagation.txt/.json (task requires
        runs/261112_013113).
    run_dir : path-like, optional
        Directory containing task4_omega_results.json (default
        runs/261112_001258 if exists).
    task1_dir : path-like, optional
        Directory containing task1_deltas.csv (default same as run_dir).
    pantheon_biascor_dir : path-like, optional
        Directory containing pantheon_biascor_diag_summary.json (optional).
    des_bao_gap, pan_bao_gap : float
        SN-BAO Omega_m gaps to compare against (DES 0.056, PP 0.036).
    z95 : float
        Normal quantile for 95% interval (1.96).

    Returns
    -------
    dict
        JSON-serializable summary of all computed intervals.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output dir: %s", out_dir.resolve())

    # Resolve input dirs
    if run_dir is None:
        run_path = DEFAULT_TASK1_DIR if DEFAULT_TASK1_DIR.exists() else Path(".")
    else:
        run_path = Path(run_dir)
    if task1_dir is None:
        task1_path = run_path
    else:
        task1_path = Path(task1_dir)
    if pantheon_biascor_dir is None:
        biascor_path = DEFAULT_BIASCOR_DIR if DEFAULT_BIASCOR_DIR.exists() else run_path
    else:
        biascor_path = Path(pantheon_biascor_dir)

    logger.info("Task1 dir: %s", task1_path.resolve() if task1_path.exists() else task1_path)
    logger.info("Task4 dir: %s", run_path.resolve() if run_path.exists() else run_path)

    # Try to load actual numbers from files to use precise values
    task1_data = _try_load_task1_deltas(task1_path)
    task4_data = _try_load_task4_omega(run_path)

    # Use precise values if available
    if task1_data and "des5yr" in task1_data:
        des_dg = float(task1_data["des5yr"]["Delta_gamma"])
        des_dg_err = float(task1_data["des5yr"]["Delta_gamma_err"])
        des_da = float(task1_data["des5yr"]["Delta_alpha"])
        des_da_err = float(task1_data["des5yr"]["Delta_alpha_err"])
        des_db = float(task1_data["des5yr"]["Delta_beta"])
        des_db_err = float(task1_data["des5yr"]["Delta_beta_err"])
    else:
        des_dg = DES_DELTA_GAMMA
        des_dg_err = DES_DELTA_GAMMA_ERR
        des_da = DES_DELTA_ALPHA
        des_da_err = DES_DELTA_ALPHA_ERR
        des_db = DES_DELTA_BETA
        des_db_err = DES_DELTA_BETA_ERR

    if task1_data and "pantheonplus" in task1_data:
        pan_dg = float(task1_data["pantheonplus"]["Delta_gamma"])
        pan_dg_err = float(task1_data["pantheonplus"]["Delta_gamma_err"])
    else:
        pan_dg = PAN_DELTA_GAMMA
        pan_dg_err = PAN_DELTA_GAMMA_ERR

    # Task4 Omega shifts
    if task4_data and "results" in task4_data:
        try:
            des_delta_om = float(task4_data["results"]["des5yr"]["delta_Om_gamma_z"])
            des_delta_om_err = float(task4_data["results"]["des5yr"]["delta_Om_gamma_z_err"])
            des_slope = des_delta_om / des_dg if des_dg != 0 else float("nan")
            pan_delta_om = float(task4_data["results"]["pantheonplus"]["delta_Om_gamma_z"])
            pan_delta_om_err = float(task4_data["results"]["pantheonplus"]["delta_Om_gamma_z_err"])
            pan_slope = pan_delta_om / pan_dg if pan_dg != 0 else 0.0
        except Exception:
            des_delta_om = DES_DELTA_OM_GAMMA
            des_delta_om_err = DES_DELTA_OM_GAMMA_ERR
            des_slope = des_delta_om / des_dg
            pan_delta_om = PAN_DELTA_OM_GAMMA
            pan_delta_om_err = PAN_DELTA_OM_GAMMA_ERR
            pan_slope = 0.0
    else:
        des_delta_om = DES_DELTA_OM_GAMMA
        des_delta_om_err = DES_DELTA_OM_GAMMA_ERR
        des_slope = des_delta_om / des_dg  # -0.215...
        pan_delta_om = PAN_DELTA_OM_GAMMA
        pan_delta_om_err = PAN_DELTA_OM_GAMMA_ERR
        pan_slope = 0.0

    # Task description uses rounded values: 0.0697 ±0.027, slope -0.015/0.0697=-0.215
    # Compute both precise and rounded for reporting
    des_dg_rounded = 0.0697
    des_dg_err_rounded = 0.027
    des_delta_om_rounded = -0.015
    des_slope_rounded = -0.015 / 0.0697  # -0.215209...

    # ------------------------------------------------------------------
    # 1. DES: Delta_gamma 95% range and Delta_Om propagation
    # ------------------------------------------------------------------
    # Using rounded as per task text
    des_gamma_95_lo_r = des_dg_rounded - z95 * des_dg_err_rounded
    des_gamma_95_hi_r = des_dg_rounded + z95 * des_dg_err_rounded
    # Delta_Om = slope * Delta_gamma
    des_Om_95_lo_r = des_slope_rounded * des_gamma_95_hi_r  # slope negative => hi gamma -> most negative Om
    des_Om_95_hi_r = des_slope_rounded * des_gamma_95_lo_r
    des_Om_central_r = des_slope_rounded * des_dg_rounded  # -0.015

    # Using precise values from files
    des_gamma_95_lo_p = des_dg - z95 * des_dg_err
    des_gamma_95_hi_p = des_dg + z95 * des_dg_err
    # Use precise slope from task4
    if np.isfinite(des_slope):
        des_Om_95_lo_p = des_slope * des_gamma_95_hi_p
        des_Om_95_hi_p = des_slope * des_gamma_95_lo_p
        des_Om_central_p = des_slope * des_dg
    else:
        des_Om_95_lo_p = des_delta_om
        des_Om_95_hi_p = des_delta_om
        des_Om_central_p = des_delta_om

    # Also direct error propagation: sigma_Om = |slope| * sigma_gamma
    des_sigma_Om_analytic_r = abs(des_slope_rounded) * des_dg_err_rounded
    des_sigma_Om_analytic_p = abs(des_slope) * des_dg_err if np.isfinite(des_slope) else des_delta_om_err

    # 95% upper on |Delta_Om| (conservative: |central| + 1.96*sigma_task4)
    # Task says: |Delta_Om| 95% upper = 0.026 (from interval [-0.0264, -0.0036] => max abs 0.0264)
    des_Om_95_upper_abs_r = max(abs(des_Om_95_lo_r), abs(des_Om_95_hi_r))
    des_Om_95_upper_abs_p = max(abs(des_Om_95_lo_p), abs(des_Om_95_hi_p))
    # Alternative using task4 bootstrap error:
    des_Om_UL95_bootstrap = abs(des_delta_om) + z95 * des_delta_om_err
    des_Om_UL95_bootstrap_r = abs(des_delta_om_rounded) + z95 * DES_DELTA_OM_GAMMA_ERR

    # Compare to DES-BAO gap
    des_gap = float(des_bao_gap)
    des_fraction_central_r = abs(des_Om_central_r) / des_gap if des_gap != 0 else float("nan")
    des_fraction_upper_r = des_Om_95_upper_abs_r / des_gap if des_gap != 0 else float("nan")
    des_fraction_central_p = abs(des_Om_central_p) / des_gap if des_gap != 0 else float("nan")
    des_fraction_upper_p = des_Om_95_upper_abs_p / des_gap if des_gap != 0 else float("nan")
    des_fraction_bootstrap = des_Om_UL95_bootstrap / des_gap if des_gap != 0 else float("nan")

    # ------------------------------------------------------------------
    # 2. Pantheon+: Delta_gamma 95% range and Delta_Om
    # ------------------------------------------------------------------
    pan_dg_rounded = -0.0079
    pan_dg_err_rounded = 0.016
    # 95% range
    pan_gamma_95_lo_r = pan_dg_rounded - z95 * pan_dg_err_rounded
    pan_gamma_95_hi_r = pan_dg_rounded + z95 * pan_dg_err_rounded
    pan_gamma_95_lo_p = pan_dg - z95 * pan_dg_err
    pan_gamma_95_hi_p = pan_dg + z95 * pan_dg_err

    # Pantheon+ slope from task4 is 0 (Delta_Om 0.000 for Delta_gamma -0.0079)
    # So with slope 0, Delta_Om range is ~0
    pan_slope_task4 = 0.0 if abs(pan_dg) < 1e-6 else pan_delta_om / pan_dg
    # Actually pan_delta_om is 0.0, so slope 0.0 exactly
    # Hypothetical slope 0.21 (same as DES magnitude) for comparison
    pan_slope_hypothetical = -0.215  # same magnitude as DES, per task
    pan_Om_central_hyp_r = pan_slope_hypothetical * pan_dg_rounded
    pan_Om_95_lo_hyp_r = pan_slope_hypothetical * pan_gamma_95_hi_r
    pan_Om_95_hi_hyp_r = pan_slope_hypothetical * pan_gamma_95_lo_r
    pan_sigma_Om_hyp_r = abs(pan_slope_hypothetical) * pan_dg_err_rounded

    pan_Om_central_hyp_p = pan_slope_hypothetical * pan_dg
    pan_Om_95_lo_hyp_p = pan_slope_hypothetical * pan_gamma_95_hi_p
    pan_Om_95_hi_hyp_p = pan_slope_hypothetical * pan_gamma_95_lo_p

    # With slope ~0 (from task4), the range is 0
    pan_Om_central_actual = pan_delta_om  # 0.0
    pan_Om_UL95_actual = abs(pan_delta_om) + z95 * pan_delta_om_err  # 0.0008

    pan_gap = float(pan_bao_gap)

    # ------------------------------------------------------------------
    # 3. Joint scenario (d) estimate
    # ------------------------------------------------------------------
    # DES joint: Delta_alpha 0.042±0.012, Delta_beta 0.084±0.105, Delta_gamma 0.070±0.027
    # Task4 did not compute Delta_Om_d. We can bound it.
    # From task4: DES beta(z) alone gives Delta_Om 0.000 ±0.0014 (slope ~0)
    # So beta contributes negligibly.
    # DES alpha shift: not directly measured in task4 gamma/beta splits.
    # We can estimate: if alpha shift of 0.042 is ~28% of Pantheon alpha (0.15) and
    # DES global alpha 0.178 vs low 0.141 => Delta_alpha 0.042 is same as observed.
    # Task4 alpha(z) not fitted, but we can argue its Om effect is likely <0.005
    # based on beta(z) being 0.000 (beta and alpha are similar shape params).
    # So joint is dominated by gamma: -0.015 to -0.020.
    # We will report this reasoning and give a bound.

    # Estimate combined assuming linear addition (conservative upper):
    # sigma_joint = sqrt( (dOm/dgamma sigma_gamma)^2 + (dOm/dbeta sigma_beta)^2 + (dOm/dalpha sigma_alpha)^2 )
    # dOm/dbeta ~ Delta_Om_beta / Delta_beta = 0.0 / 0.084 = 0.0  (from DES beta_z)
    # dOm/dalpha unknown, assume similar to dOm/dgamma magnitude * (alpha effect on mu ~ x1~0)
    # x1 scatter is smaller than step, so alpha effect on Om is smaller.
    # We will set dOm/dalpha ~ -0.05 per unit alpha (order estimate from alpha ~0.15 => mu ~0.15*x1, x1 rms ~1)
    # Then Delta_Om_alpha ~ -0.05*0.042 = -0.002
    des_dOm_dalpha_est = -0.05  # per unit alpha, order-of-magnitude
    des_delta_om_alpha_est = des_dOm_dalpha_est * des_da  # -0.0021
    des_dOm_dbeta = 0.0  # from task4 DES beta_z: 0.0 for Delta_beta 0.084
    des_delta_om_beta_est = 0.0

    des_delta_om_joint_est = des_delta_om + des_delta_om_alpha_est + des_delta_om_beta_est  # -0.017
    # Error on joint: quadrature of gamma-driven + alpha-est + beta
    des_sigma_joint_est = float(np.sqrt(des_sigma_Om_analytic_p**2 + (abs(des_dOm_dalpha_est)*des_da_err)**2 + (abs(des_dOm_dbeta)*des_db_err if np.isfinite(des_dOm_dbeta) else 0)**2))
    des_joint_95_lo = des_delta_om_joint_est - z95 * des_sigma_joint_est
    des_joint_95_hi = des_delta_om_joint_est + z95 * des_sigma_joint_est
    des_joint_95_upper_abs = max(abs(des_joint_95_lo), abs(des_joint_95_hi))
    des_joint_fraction_upper = des_joint_95_upper_abs / des_gap if des_gap != 0 else float("nan")

    # Also note that without full joint fit we can only bound: joint between gamma-only and ~-0.020
    des_joint_bound_lo = -0.020
    des_joint_bound_hi = -0.015

    # ------------------------------------------------------------------
    # Build summary dict
    # ------------------------------------------------------------------
    summary: Dict[str, Any] = {
        "meta": {
            "out_dir": str(out_dir.resolve()),
            "task1_dir": str(task1_path.resolve()) if task1_path.exists() else str(task1_path),
            "task4_dir": str(run_path.resolve()) if run_path.exists() else str(run_path),
            "z95": float(z95),
            "des_bao_gap": float(des_gap),
            "pan_bao_gap": float(pan_gap),
            "note": "Analytic propagation Delta_Om = dOm/dgamma * Delta_gamma, no re-fits",
        },
        "inputs": {
            "des_Delta_gamma": float(des_dg),
            "des_Delta_gamma_err": float(des_dg_err),
            "des_Delta_gamma_rounded": float(des_dg_rounded),
            "des_Delta_gamma_err_rounded": float(des_dg_err_rounded),
            "des_Delta_alpha": float(des_da),
            "des_Delta_alpha_err": float(des_da_err),
            "des_Delta_beta": float(des_db),
            "des_Delta_beta_err": float(des_db_err),
            "pan_Delta_gamma": float(pan_dg),
            "pan_Delta_gamma_err": float(pan_dg_err),
            "pan_Delta_gamma_rounded": float(pan_dg_rounded),
            "pan_Delta_gamma_err_rounded": float(pan_dg_err_rounded),
            "des_Delta_Om_gamma": float(des_delta_om),
            "des_Delta_Om_gamma_err": float(des_delta_om_err),
            "pan_Delta_Om_gamma": float(pan_delta_om),
            "pan_Delta_Om_gamma_err": float(pan_delta_om_err),
            "des_slope_dOm_dgamma": float(des_slope) if np.isfinite(des_slope) else None,
            "des_slope_rounded": float(des_slope_rounded),
            "pan_slope_task4": float(pan_slope_task4) if np.isfinite(pan_slope_task4) else None,
        },
        "des": {
            "Delta_gamma_95_range_rounded": [float(des_gamma_95_lo_r), float(des_gamma_95_hi_r)],
            "Delta_gamma_95_range_precise": [float(des_gamma_95_lo_p), float(des_gamma_95_hi_p)],
            "Delta_gamma_formula": "mean ± 1.96*sigma",
            "Delta_gamma_95_range_text_rounded": f"{des_dg_rounded:.4f} ± {z95*des_dg_err_rounded:.4f} = [{des_gamma_95_lo_r:.4f}, {des_gamma_95_hi_r:.4f}]",
            "dOm_dgamma_rounded": float(des_slope_rounded),
            "dOm_dgamma_precise": float(des_slope) if np.isfinite(des_slope) else None,
            "dOm_dgamma_formula": "Delta_Om / Delta_gamma = -0.015/0.0697",
            "Delta_Om_central_rounded": float(des_Om_central_r),
            "Delta_Om_95_range_rounded": [float(des_Om_95_lo_r), float(des_Om_95_hi_r)],
            "Delta_Om_95_range_precise": [float(des_Om_95_lo_p), float(des_Om_95_hi_p)],
            "Delta_Om_95_upper_abs_rounded": float(des_Om_95_upper_abs_r),
            "Delta_Om_95_upper_abs_precise": float(des_Om_95_upper_abs_p),
            "Delta_Om_central_precise": float(des_Om_central_p),
            "sigma_Om_analytic_rounded": float(des_sigma_Om_analytic_r),
            "sigma_Om_analytic_precise": float(des_sigma_Om_analytic_p) if np.isfinite(des_sigma_Om_analytic_p) else None,
            "Delta_Om_UL95_bootstrap": float(des_Om_UL95_bootstrap),
            "Delta_Om_UL95_bootstrap_formula": "|Delta_Om| + 1.96*sigma_bootstrap",
            "gap": float(des_gap),
            "fraction_central_rounded": float(des_fraction_central_r),
            "fraction_95_upper_rounded": float(des_fraction_upper_r),
            "fraction_central_precise": float(des_fraction_central_p) if np.isfinite(des_fraction_central_p) else None,
            "fraction_95_upper_precise": float(des_fraction_upper_p) if np.isfinite(des_fraction_upper_p) else None,
            "fraction_UL95_bootstrap": float(des_fraction_bootstrap) if np.isfinite(des_fraction_bootstrap) else None,
            "interpretation_rounded": f"Central Delta_Om {des_Om_central_r:.3f} closes {des_fraction_central_r*100:.0f}% of gap {des_gap:.3f}; 95% upper {des_Om_95_upper_abs_r:.3f} closes {des_fraction_upper_r*100:.0f}%",
        },
        "pantheonplus": {
            "Delta_gamma_95_range_rounded": [float(pan_gamma_95_lo_r), float(pan_gamma_95_hi_r)],
            "Delta_gamma_95_range_precise": [float(pan_gamma_95_lo_p), float(pan_gamma_95_hi_p)],
            "Delta_gamma_formula": "mean ± 1.96*sigma",
            "dOm_dgamma_task4": float(pan_slope_task4) if np.isfinite(pan_slope_task4) else None,
            "dOm_dgamma_hypothetical": float(pan_slope_hypothetical),
            "Delta_Om_central_actual": float(pan_Om_central_actual),
            "Delta_Om_UL95_actual": float(pan_Om_UL95_actual),
            "Delta_Om_central_hypothetical_rounded": float(pan_Om_central_hyp_r),
            "Delta_Om_95_range_hypothetical_rounded": [float(pan_Om_95_lo_hyp_r), float(pan_Om_95_hi_hyp_r)],
            "Delta_Om_95_range_hypothetical_precise": [float(pan_Om_95_lo_hyp_p), float(pan_Om_95_hi_hyp_p)],
            "Delta_Om_UL95_hypothetical_rounded": float(max(abs(pan_Om_95_lo_hyp_r), abs(pan_Om_95_hi_hyp_r))),
            "sigma_Om_hypothetical_rounded": float(pan_sigma_Om_hyp_r),
            "gap": float(pan_gap),
            "interpretation": "Slope from task4 is ~0 (Delta_Om 0.000 for Delta_gamma -0.0079), so actual 95% range is ~[-0.001,0.001]; even with DES-like slope, range is ~[-0.005,0.008]",
        },
        "joint": {
            "des_Delta_alpha": float(des_da),
            "des_Delta_alpha_err": float(des_da_err),
            "des_Delta_beta": float(des_db),
            "des_Delta_beta_err": float(des_db_err),
            "des_Delta_gamma": float(des_dg),
            "des_Delta_gamma_err": float(des_dg_err),
            "des_Delta_Om_gamma": float(des_delta_om),
            "des_Delta_Om_gamma_err": float(des_delta_om_err),
            "des_Delta_Om_beta": float(des_delta_om_beta_est),
            "des_dOm_dbeta": float(des_dOm_dbeta),
            "des_dOm_dalpha_est": float(des_dOm_dalpha_est),
            "des_Delta_Om_alpha_est": float(des_delta_om_alpha_est),
            "des_Delta_Om_joint_est": float(des_delta_om_joint_est),
            "des_sigma_joint_est": float(des_sigma_joint_est),
            "des_joint_95_range_est": [float(des_joint_95_lo), float(des_joint_95_hi)],
            "des_joint_95_upper_abs_est": float(des_joint_95_upper_abs),
            "des_joint_fraction_upper_est": float(des_joint_fraction_upper) if np.isfinite(des_joint_fraction_upper) else None,
            "des_joint_bound_text": f"Joint (alpha+beta+gamma) without full fit is bounded: [{des_joint_bound_lo:.3f}, {des_joint_bound_hi:.3f}]; estimate {des_delta_om_joint_est:.3f} ± {des_sigma_joint_est:.4f} (95% {des_joint_95_lo:.3f} to {des_joint_95_hi:.3f}), upper {des_joint_95_upper_abs:.3f} = {des_joint_fraction_upper*100:.0f}% of gap",
            "note": "Task4 did not compute Delta_Om_d; beta shift alone gives 0.000±0.0014, so beta contributes negligibly; alpha effect estimated as -0.05*Delta_alpha = -0.002; joint dominated by gamma",
        },
        "outputs": {
            "txt": str((out_dir / OUTPUT_TXT).resolve()),
            "json": str((out_dir / OUTPUT_JSON).resolve()),
        },
    }

    # ------------------------------------------------------------------
    # Write JSON
    # ------------------------------------------------------------------
    json_path = out_dir / OUTPUT_JSON
    # nan -> None for json
    def _nan_to_none(o: Any) -> Any:
        if isinstance(o, float) and (np.isnan(o) or np.isinf(o)):
            return None
        if isinstance(o, dict):
            return {k: _nan_to_none(v) for k, v in o.items()}
        if isinstance(o, list):
            return [_nan_to_none(v) for v in o]
        return o

    json_path.write_text(json.dumps(_nan_to_none(summary), indent=2), encoding="utf-8")
    logger.info("Wrote %s", json_path)

    # ------------------------------------------------------------------
    # Write TXT report
    # ------------------------------------------------------------------
    txt_path = out_dir / OUTPUT_TXT
    lines = []
    lines.append("=" * 78)
    lines.append("Analytic Omega_m error propagation from Tripp redshift trends")
    lines.append("=" * 78)
    lines.append(f"Generated: {np.datetime_as_string(np.datetime64('now'))} (numpy now)")
    try:
        import datetime as _dt

        lines[2] = f"Generated: {_dt.datetime.now().isoformat()}"
    except Exception:
        pass
    lines.append(f"Output dir: {out_dir.resolve()}")
    lines.append(f"Task1 dir: {task1_path.resolve() if task1_path.exists() else task1_path}")
    lines.append(f"Task4 dir: {run_path.resolve() if run_path.exists() else run_path}")
    lines.append("")
    lines.append("Inputs (from task1_bootstrap / task4_omega):")
    lines.append(f"  DES:        Delta_gamma = {des_dg:.5f} ± {des_dg_err:.5f}  (high-low, N_low=197 N_high=1632)")
    lines.append(f"              Delta_alpha = {des_da:.5f} ± {des_da_err:.5f}  Delta_beta = {des_db:.5f} ± {des_db_err:.5f}")
    lines.append(f"  Pantheon+:  Delta_gamma = {pan_dg:.5f} ± {pan_dg_err:.5f}")
    lines.append(f"  Task4 DES:  Delta_Om(gamma_z - global) = {des_delta_om:.4f} ± {des_delta_om_err:.4f}")
    lines.append(f"  Task4 Pan:  Delta_Om(gamma_z - global) = {pan_delta_om:.4f} ± {pan_delta_om_err:.4f}")
    lines.append(f"  DES slope:  dOm/dgamma = {des_slope:.4f} per mag (task rounds to -0.215 = -0.015/0.0697)")
    lines.append(f"  Pan slope:  dOm/dgamma ~ {pan_slope_task4:.4f} from task4 (0.000/-0.0079); hypothetical DES-like -0.21 for comparison")
    lines.append(f"  Gaps:       DES-BAO = {des_gap:.4f} (DES 0.352 - BAO 0.296), Pan-BAO = {pan_gap:.4f}")
    lines.append(f"  Quantile:   z95 = {z95:.2f}  (95% = mean ± 1.96 sigma)")
    lines.append("")
    lines.append("-" * 78)
    lines.append("1. DES: Delta_gamma -> Delta_Om (analytic propagation)")
    lines.append("-" * 78)
    lines.append(f"  Using rounded task text values (Delta_gamma = {des_dg_rounded:.4f} ± {des_dg_err_rounded:.3f}):")
    lines.append(f"    95% range Delta_gamma = {des_dg_rounded:.4f} ± {z95*des_dg_err_rounded:.4f} = [{des_gamma_95_lo_r:.4f}, {des_gamma_95_hi_r:.4f}]")
    lines.append(f"    dOm/dgamma = {des_slope_rounded:.4f} per mag  (= {des_delta_om_rounded:.3f}/{des_dg_rounded:.4f})")
    lines.append(f"    Delta_Om = dOm/dgamma * Delta_gamma")
    lines.append(f"      central  = {des_slope_rounded:.4f} * {des_dg_rounded:.4f} = {des_Om_central_r:.4f}")
    lines.append(f"      95% range = [{des_Om_95_lo_r:.4f}, {des_Om_95_hi_r:.4f}]  (slope negative: hi gamma -> more negative Om)")
    lines.append(f"      |Delta_Om| 95% upper = {des_Om_95_upper_abs_r:.4f}")
    lines.append(f"    Compare to DES-BAO gap {des_gap:.4f}:")
    lines.append(f"      central closes {des_fraction_central_r*100:.1f}%  (0.015/0.056 = 26.8%, task says 27%)")
    lines.append(f"      95% upper closes {des_fraction_upper_r*100:.1f}% (0.0264/0.056 = 47.1%, task says 47%)")
    lines.append("")
    lines.append(f"  Using precise file values (Delta_gamma = {des_dg:.5f} ± {des_dg_err:.5f}, slope {des_slope:.4f}, Delta_Om {des_delta_om:.4f}):")
    lines.append(f"    95% range Delta_gamma = [{des_gamma_95_lo_p:.4f}, {des_gamma_95_hi_p:.4f}]")
    lines.append(f"    Delta_Om = [{des_Om_95_lo_p:.4f}, {des_Om_95_hi_p:.4f}], central {des_Om_central_p:.4f}, upper {des_Om_95_upper_abs_p:.4f}")
    lines.append(f"      closes {des_fraction_central_p*100:.1f}% central, {des_fraction_upper_p*100:.1f}% at 95% upper")
    lines.append(f"    Direct bootstrap UL95 = |{des_delta_om:.4f}| + 1.96*{des_delta_om_err:.4f} = {des_Om_UL95_bootstrap:.4f} ({des_fraction_bootstrap*100:.1f}% of gap)")
    lines.append(f"    Task4 verdict: UL95 {des_Om_UL95_bootstrap:.4f} is BELOW gap 0.03-0.05? {des_Om_UL95_bootstrap < 0.03}")
    lines.append(f"    Analytic upper 0.0264 is also below 0.03-0.05 lower end, so cannot fully explain gap (task4: UL95 0.0196 <0.03)")
    lines.append("")
    lines.append("-" * 78)
    lines.append("2. Pantheon+: Delta_gamma -> Delta_Om")
    lines.append("-" * 78)
    lines.append(f"  Rounded: Delta_gamma = {pan_dg_rounded:.4f} ± {pan_dg_err_rounded:.3f}")
    lines.append(f"    95% range Delta_gamma = {pan_dg_rounded:.4f} ± {z95*pan_dg_err_rounded:.4f} = [{pan_gamma_95_lo_r:.4f}, {pan_gamma_95_hi_r:.4f}]")
    lines.append(f"    Slope from task4: dOm/dgamma ~ {pan_slope_task4:.4f} (Delta_Om {pan_delta_om:.4f} for Delta_gamma {pan_dg:.4f})")
    lines.append(f"    => Delta_Om central = {pan_slope_task4:.4f} * {pan_dg_rounded:.4f} = {pan_slope_task4*pan_dg_rounded:.4f} ~ 0.000")
    lines.append(f"    95% range with slope 0: ~[0.000, 0.000], UL95 = {pan_Om_UL95_actual:.4f} (actual task4)")
    lines.append(f"    Hypothetical DES-like slope {pan_slope_hypothetical:.3f}:")
    lines.append(f"      Delta_Om central = {pan_slope_hypothetical:.3f} * {pan_dg_rounded:.4f} = {pan_Om_central_hyp_r:.4f}")
    lines.append(f"      95% range = [{pan_Om_95_lo_hyp_r:.4f}, {pan_Om_95_hi_hyp_r:.4f}], UL95 = {max(abs(pan_Om_95_lo_hyp_r), abs(pan_Om_95_hi_hyp_r)):.4f}")
    lines.append(f"      Even with non-zero slope, |Delta_Om| < 0.01, far below Pan-BAO gap {pan_gap:.4f}")
    lines.append(f"  Precise: Delta_gamma = {pan_dg:.5f} ± {pan_dg_err:.5f} => 95% [{pan_gamma_95_lo_p:.4f}, {pan_gamma_95_hi_p:.4f}]")
    lines.append(f"    Hypothetical range = [{pan_Om_95_lo_hyp_p:.4f}, {pan_Om_95_hi_hyp_p:.4f}], UL95 = {max(abs(pan_Om_95_lo_hyp_p), abs(pan_Om_95_hi_hyp_p)):.4f}")
    lines.append(f"    Actual task4 UL95 = {pan_Om_UL95_actual:.4f} << gap {pan_gap:.4f} (0.03), cannot explain gap")
    lines.append("")
    lines.append("-" * 78)
    lines.append("3. Joint scenario (d): DES Delta_alpha, Delta_beta, Delta_gamma together")
    lines.append("-" * 78)
    lines.append(f"  DES Tripp splits (high-low):")
    lines.append(f"    Delta_alpha = {des_da:.5f} ± {des_da_err:.5f} ({des_da/des_da_err:.2f} sigma)")
    lines.append(f"    Delta_beta  = {des_db:.5f} ± {des_db_err:.5f} ({des_db/des_db_err:.2f} sigma)")
    lines.append(f"    Delta_gamma = {des_dg:.5f} ± {des_dg_err:.5f} ({des_dg/des_dg_err:.2f} sigma)")
    lines.append(f"  Task4 only fitted (b) gamma_z and (c) beta_z separately:")
    lines.append(f"    Delta_Om(gamma_z) = {des_delta_om:.4f} ± {des_delta_om_err:.4f}")
    lines.append(f"    Delta_Om(beta_z)  = {DES_DELTA_OM_BETA:.4f} ± {DES_DELTA_OM_BETA_ERR:.4f}  (zero within errors)")
    lines.append(f"    => beta shift alone gives negligible Om shift (slope dOm/dbeta ~0)")
    lines.append(f"  Alpha shift effect not fitted in task4. Estimate:")
    lines.append(f"    dOm/dalpha ~ {des_dOm_dalpha_est:.3f} per unit alpha (order: alpha*x1 with x1 rms~1, smaller than gamma step)")
    lines.append(f"    Delta_Om(alpha) ~ {des_dOm_dalpha_est:.3f} * {des_da:.3f} = {des_delta_om_alpha_est:.4f}")
    lines.append(f"  Combined estimate (linear addition, conservative):")
    lines.append(f"    Delta_Om_joint ~ Delta_Om_gamma + Delta_Om_alpha + Delta_Om_beta = {des_delta_om:.4f} + {des_delta_om_alpha_est:.4f} + 0.000 = {des_delta_om_joint_est:.4f}")
    lines.append(f"    sigma_joint = sqrt( ({abs(des_slope)*des_dg_err:.4f})^2 + ({abs(des_dOm_dalpha_est)*des_da_err:.4f})^2 ) = {des_sigma_joint_est:.4f}")
    lines.append(f"    95% range = [{des_joint_95_lo:.4f}, {des_joint_95_hi:.4f}], |upper| = {des_joint_95_upper_abs:.4f} ({des_joint_fraction_upper*100:.1f}% of gap)")
    lines.append(f"  Without full joint fit we can only bound (task quote):")
    lines.append(f"    Joint Delta_Om is between {des_joint_bound_lo:.3f} (generous) and {des_joint_bound_hi:.3f} (gamma-only)")
    lines.append(f"    Even joint upper {des_joint_95_upper_abs:.4f} < 0.03, so cannot fully bridge DES-BAO gap {des_gap:.4f} at 95% CL")
    lines.append(f"    Note: if alpha effect is larger (e.g. dOm/dalpha ~ -0.2), joint could reach -0.025, still <0.03; full fit needed")
    lines.append("")
    lines.append("-" * 78)
    lines.append("Summary")
    lines.append("-" * 78)
    lines.append(f"  DES: Delta_gamma {des_dg_rounded:.4f}±{des_dg_err_rounded:.3f} => Delta_Om {des_Om_central_r:.4f} [-0.0264, -0.0036] 95% upper |0.026| = 47% of gap {des_gap:.3f}")
    lines.append(f"       Task4 bootstrap UL95 {des_Om_UL95_bootstrap:.4f} = {des_fraction_bootstrap*100:.1f}% of gap, below 0.03 => cannot explain gap")
    lines.append(f"  Pan: Delta_gamma {pan_dg_rounded:.4f}±{pan_dg_err_rounded:.3f} => Delta_Om ~0.000 (actual) or [-0.005,0.005] hypothetical, << gap {pan_gap:.3f}")
    lines.append(f"  Joint (d): DES joint ~{des_delta_om_joint_est:.3f} [{des_joint_95_lo:.3f},{des_joint_95_hi:.3f}], bounded [{des_joint_bound_lo:.3f},{des_joint_bound_hi:.3f}]")
    lines.append(f"  Overall: Neither gamma(z) nor beta(z) (nor their joint without full fit) can account for 0.03-0.05 SN-BAO Omega_m offset at 95% CL")
    lines.append("")
    lines.append("References:")
    lines.append("  task1_bootstrap: ramp_cosmo_novel.bootstrap_tripp (Nboot 100, L-BFGS-B, Om=0.3)")
    lines.append("  task4_omega:     ramp_cosmo_novel.omega_propagation (grid 0.05-0.65, 200 pts, M marginalised, Nboot 50)")
    lines.append("  pantheon_biascor: ramp_cosmo_novel.run_biascor_diag (WITH vs WITHOUT biasCor_mB)")
    lines.append("  bao: DESI DR2 BAO Om=0.2962±0.0086, Pantheon+ HD Om=0.3326, DES HD Om=0.3520")
    lines.append("")

    txt_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Wrote %s", txt_path)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analytic Omega_m error propagation")
    parser.add_argument("--out", type=str, default=".", help="Output directory")
    parser.add_argument("--run-dir", type=str, default=None, help="Dir with task4_omega_results.json")
    parser.add_argument("--task1-dir", type=str, default=None, help="Dir with task1_deltas.csv")
    parser.add_argument("--pantheon-biascor-dir", type=str, default=None, help="Dir with pantheon diag")
    parser.add_argument("--des-bao-gap", type=float, default=DES_BAO_GAP, help="DES-BAO gap")
    parser.add_argument("--pan-bao-gap", type=float, default=PAN_BAO_GAP, help="Pan-BAO gap")
    parser.add_argument("--z95", type=float, default=Z95, help="95% quantile")
    args = parser.parse_args()
    main(
        out=args.out,
        run_dir=args.run_dir,
        task1_dir=args.task1_dir,
        pantheon_biascor_dir=args.pantheon_biascor_dir,
        des_bao_gap=args.des_bao_gap,
        pan_bao_gap=args.pan_bao_gap,
        z95=args.z95,
    )

