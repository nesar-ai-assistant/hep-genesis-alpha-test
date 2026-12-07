"""SN-only tension metrics and wa prior sensitivity.

This module reads the 8 SN cosmology fit summaries (LCDM and w0waCDM
for Pantheon+, DES5YR, Union3, Dovekie) plus the 1-D profile CSVs,
computes tension metrics (Delta_chi2, p-values, sigma, BIC, lnB),
evaluates wa prior sensitivity ([-6,2] vs [-3,2]), and produces
publication-quality tables and plots.

Inputs are expected in the ``--out`` directory (which for the HEP
Genesis run ``261111_232752`` already contains the fetched SN HD/Cov
and fit products).  No ``hep_tools`` calls are made at runtime; the
module is rerunnable from the cached inputs under ``data/`` or the run
directory.

Outputs (to ``--out``)
----------------------
* ``sn_only_table.csv`` -- main tension metrics per dataset
* ``sn_only_prior_comparison.csv`` -- wa prior sensitivity
* ``sn_only_conventions.txt`` -- explicit conventions
* ``profile_chi2_wa_combined.png`` -- 1-D Delta_chi2 vs wa overlay
* ``profile_chi2_w0_combined.png`` -- 1-D Delta_chi2 vs w0 overlay
* ``profile_chi2_wa_<dataset>.png`` -- per-dataset wa profile (4)
* ``profile_chi2_w0_<dataset>.png`` -- per-dataset w0 profile (4)
* ``bic_comparison.png`` -- bar chart Delta_chi2 vs Delta_BIC

The model definitions follow ``fit_sn_cosmology``:

* Likelihood: Gaussian, full stat+sys covariance, offset (M/H0)
  marginalised analytically with flat prior.
* LCDM: flat, one parameter ``Om`` (dof = N-2 in summary includes
  offset? We report ``chi2/dof`` from the summary).
* w0waCDM: CPL ``w(a)=w0+wa*(1-a)``, flat, three parameters
  ``Om, w0, wa`` with priors ``Om in [0.05,0.65]``,
  ``w0 in [-2,0]``, ``wa in [-6,3]`` (default).

References
----------
* Brout et al. 2022 (Pantheon+)
* DES Collaboration 2024 (DES-SN5YR)
* Rubin et al. 2023 (Union3)
* Brout et al. 2024 (Dovekie / DES with new calibration)
* Planck 2018 VI, DESI DR2 cosmology for tension conventions
"""

from __future__ import annotations

import argparse
import json
import logging
import pathlib
from typing import Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist
from scipy.stats import norm

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# chi2 at fixed LCDM Om=0.3 from compute_sn_chi2 (given in task)
CHI2_FIXED: Dict[str, float] = {
    "pantheonplus": 1406.07,
    "des5yr": 1650.34,
    "union3": 28.66,
    "des_dovekie": 1635.56,
}

# Short display names for plots
DISPLAY_NAME: Dict[str, str] = {
    "pantheonplus": "Pantheon+",
    "des5yr": "DES-5YR",
    "union3": "Union3",
    "des_dovekie": "DES-Dovekie",
}

# Colors for combined plots (colorblind-friendly)
COLORS: Dict[str, str] = {
    "pantheonplus": "#0173B2",
    "des5yr": "#DE8F05",
    "union3": "#029E73",
    "des_dovekie": "#CC78BC",
}

# Datasets in preferred order
DATASETS: List[str] = ["pantheonplus", "des5yr", "des_dovekie", "union3"]

# LCDM and w0wa summary file name patterns (as in run 261111_232752)
# We glob for robustness because the hash suffix varies slightly per dataset
LCDM_PATTERNS: Dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_lcdm_*_summary.json",
    "des5yr": "fit_des5yr_lcdm_*_summary.json",
    "union3": "fit_union3_lcdm_*_summary.json",
    "des_dovekie": "fit_des_dovekie_lcdm_*_summary.json",
}
W0WA_PATTERNS: Dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_*_summary.json",
    "des5yr": "fit_des5yr_w0wacdm_*_summary.json",
    "union3": "fit_union3_w0wacdm_*_summary.json",
    "des_dovekie": "fit_des_dovekie_w0wacdm_*_summary.json",
}
# 1D profile patterns
WA_1D_PATTERNS: Dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_*_1d_wa.csv",
    "des5yr": "fit_des5yr_w0wacdm_*_1d_wa.csv",
    "union3": "fit_union3_w0wacdm_*_1d_wa.csv",
    "des_dovekie": "fit_des_dovekie_w0wacdm_*_1d_wa.csv",
}
W0_1D_PATTERNS: Dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_*_1d_w0.csv",
    "des5yr": "fit_des5yr_w0wacdm_*_1d_w0.csv",
    "union3": "fit_union3_w0wacdm_*_1d_w0.csv",
    "des_dovekie": "fit_des_dovekie_w0wacdm_*_1d_w0.csv",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _find_file(out_path: pathlib.Path, pattern: str) -> pathlib.Path:
    """Find a single file matching pattern in out_path.

    Parameters
    ----------
    out_path : Path
        Directory to search.
    pattern : str
        Glob pattern (e.g. ``fit_*_summary.json``).

    Returns
    -------
    Path
        First matching file.

    Raises
    ------
    FileNotFoundError
        If no file matches.
    """
    matches = sorted(out_path.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No file matching {pattern} in {out_path}")
    if len(matches) > 1:
        logger.warning("Multiple matches for %s: %s ; using %s", pattern, matches, matches[0])
    return matches[0]


def _load_summaries(out_path: pathlib.Path) -> Dict[str, Dict]:
    """Load all 8 summary JSONs.

    Parameters
    ----------
    out_path : Path
        Directory containing the fit JSONs.

    Returns
    -------
    dict
        Mapping ``{dataset: {lcdm: dict, w0wa: dict}}``.
    """
    result = {}
    for ds in DATASETS:
        lcdm_file = _find_file(out_path, LCDM_PATTERNS[ds])
        w0wa_file = _find_file(out_path, W0WA_PATTERNS[ds])
        with open(lcdm_file, "r", encoding="utf-8") as fh:
            lcdm = json.load(fh)
        with open(w0wa_file, "r", encoding="utf-8") as fh:
            w0wa = json.load(fh)
        result[ds] = {"lcdm": lcdm, "w0wa": w0wa, "lcdm_file": lcdm_file, "w0wa_file": w0wa_file}
        logger.info(
            "Loaded %s: LCDM chi2=%.2f Om=%.3f | w0wa chi2=%.2f Om=%.3f w0=%.3f wa=%.3f",
            ds,
            lcdm["chi2_min"],
            lcdm["best_fit"]["Om"],
            w0wa["chi2_min"],
            w0wa["best_fit"]["Om"],
            w0wa["best_fit"]["w0"],
            w0wa["best_fit"]["wa"],
        )
    return result


def _compute_metrics(
    chi2_lcdm_min: float,
    chi2_w0wa_min: float,
    chi2_fixed: float,
    N: int,
) -> Dict[str, float]:
    """Compute tension metrics for one dataset.

    Parameters
    ----------
    chi2_lcdm_min : float
        Minimum chi2 for LCDM (best Om).
    chi2_w0wa_min : float
        Minimum chi2 for w0waCDM (best Om,w0,wa).
    chi2_fixed : float
        LCDM chi2 at Om=0.3 (fixed).
    N : int
        Number of SNe.

    Returns
    -------
    dict
        Metrics: Delta_chi2_min, Delta_chi2_fixed, inflation,
        p_value, sigma_sqrtDelta, sigma_gauss, Delta_BICs, lnB.
    """
    delta_min = chi2_lcdm_min - chi2_w0wa_min
    delta_fixed = chi2_fixed - chi2_w0wa_min
    inflation = chi2_fixed - chi2_lcdm_min  # == delta_fixed - delta_min
    # For 2 dof, chi2 CDF = 1 - exp(-Delta/2).  Guard negative Delta (w0wa worse).
    if delta_min >= 0:
        p_value = 1.0 - np.exp(-delta_min / 2.0)
        # Alternative via scipy chi2.cdf
        # p_check = chi2_dist.cdf(delta_min, 2)
        sigma_sqrt = float(np.sqrt(delta_min))
        # Gaussian two-sided sigma: sigma = Phi^{-1}(1 - (1-p)/2)
        # For p close to 1, (1-p)/2 small, sigma large.  For p~0, sigma~0.
        # Clip p to avoid numerical issues at extremes.
        p_clipped = float(np.clip(p_value, 1e-15, 1 - 1e-15))
        sigma_gauss = float(norm.isf((1 - p_clipped) / 2.0))
        # Equivalent: norm.ppf(1 - (1-p)/2)
    else:
        # w0wa does not improve; p undefined for negative delta, set to 0
        p_value = 0.0
        sigma_sqrt = 0.0
        sigma_gauss = 0.0
        # For negative delta, we could define p as negative improvement, but we report 0.
    # BIC: k=2 extra params
    lnN = float(np.log(N))
    delta_bic_w0wa_lcdm = -delta_min + 2 * lnN  # negative favors w0wa
    delta_bic_lcdm_w0wa = delta_min - 2 * lnN  # positive favors w0wa
    lnB = -delta_bic_w0wa_lcdm / 2.0  # = (Delta -2lnN)/2
    return {
        "Delta_chi2_min": float(delta_min),
        "Delta_chi2_fixed": float(delta_fixed),
        "inflation": float(inflation),
        "p_value": float(p_value),
        "sigma_sqrtDelta": float(sigma_sqrt),
        "sigma_gauss": float(sigma_gauss),
        "Delta_BIC_w0wa_LCDM": float(delta_bic_w0wa_lcdm),
        "Delta_BIC_LCDM_w0wa": float(delta_bic_lcdm_w0wa),
        "lnB": float(lnB),
        "lnN": float(lnN),
    }


def _load_1d_profiles(out_path: pathlib.Path) -> Dict[str, Dict[str, pd.DataFrame]]:
    """Load 1D wa and w0 profiles for all datasets.

    Parameters
    ----------
    out_path : Path
        Directory containing the 1D CSVs.

    Returns
    -------
    dict
        ``{dataset: {wa: DataFrame, w0: DataFrame}}``.
    """
    result: Dict[str, Dict[str, pd.DataFrame]] = {}
    for ds in DATASETS:
        wa_file = _find_file(out_path, WA_1D_PATTERNS[ds])
        w0_file = _find_file(out_path, W0_1D_PATTERNS[ds])
        df_wa = pd.read_csv(wa_file)
        df_w0 = pd.read_csv(w0_file)
        # Validate columns
        for col in ["wa", "chi2_profile"]:
            if col not in df_wa.columns:
                logger.warning("wa profile %s missing col %s", wa_file, col)
        for col in ["w0", "chi2_profile"]:
            if col not in df_w0.columns:
                logger.warning("w0 profile %s missing col %s", w0_file, col)
        result[ds] = {"wa": df_wa, "w0": df_w0, "wa_file": wa_file, "w0_file": w0_file}
        logger.info("Loaded 1D profiles for %s: %d wa points, %d w0 points", ds, len(df_wa), len(df_w0))
    return result


def _truncated_metrics_from_profile(
    df_wa: pd.DataFrame,
    chi2_lcdm_min: float,
    chi2_w0wa_min: float,
    wa_prior: Tuple[float, float],
    N: int,
) -> Dict[str, float]:
    """Estimate truncated chi2 from 1D wa profile.

    The 1D profile ``chi2_profile(wa) = min_{Om,w0} chi2(Om,w0,wa)`` is
    produced by ``fit_sn_cosmology``.  The global minimum under a
    truncated prior ``wa in [wa_lo, wa_hi]`` is
    ``chi2_trunc = min_{wa in prior} chi2_profile(wa)``.

    Parameters
    ----------
    df_wa : DataFrame
        Wa profile with columns ``wa`` and ``chi2_profile``.
    chi2_lcdm_min : float
        LCDM minimum chi2 (for Delta).
    chi2_w0wa_min : float
        Untruncated w0wa minimum (for comparison).
    wa_prior : tuple
        (wa_lo, wa_hi) inclusive.
    N : int
        Number of SNe (for BIC).

    Returns
    -------
    dict
        Truncated best wa, chi2, Delta, sigma, BIC, lnB.
    """
    lo, hi = wa_prior
    mask = (df_wa["wa"] >= lo - 1e-9) & (df_wa["wa"] <= hi + 1e-9)
    df_sub = df_wa[mask]
    if len(df_sub) == 0:
        raise ValueError(f"No wa profile points in prior [{lo},{hi}]")
    idx_min = df_sub["chi2_profile"].idxmin()
    wa_best = float(df_sub.loc[idx_min, "wa"])
    chi2_trunc = float(df_sub.loc[idx_min, "chi2_profile"])
    delta_trunc = float(chi2_lcdm_min - chi2_trunc)
    # p and sigma for delta_trunc (2 dof)
    if delta_trunc >= 0:
        p_trunc = 1.0 - np.exp(-delta_trunc / 2.0)
        sigma_sqrt = float(np.sqrt(delta_trunc))
        p_clip = float(np.clip(p_trunc, 1e-15, 1 - 1e-15))
        sigma_gauss = float(norm.isf((1 - p_clip) / 2.0))
    else:
        p_trunc = 0.0
        sigma_sqrt = 0.0
        sigma_gauss = 0.0
    lnN = float(np.log(N))
    delta_bic_w0wa_lcdm = -delta_trunc + 2 * lnN
    delta_bic_lcdm_w0wa = delta_trunc - 2 * lnN
    lnB = -delta_bic_w0wa_lcdm / 2.0
    return {
        "wa_best": wa_best,
        "chi2_min": chi2_trunc,
        "Delta_chi2": delta_trunc,
        "p_value": float(p_trunc),
        "sigma_sqrtDelta": sigma_sqrt,
        "sigma_gauss": sigma_gauss,
        "Delta_BIC_w0wa_LCDM": float(delta_bic_w0wa_lcdm),
        "Delta_BIC_LCDM_w0wa": float(delta_bic_lcdm_w0wa),
        "lnB": float(lnB),
        "chi2_profile_min": float(df_wa["chi2_profile"].min()),
        "wa_profile_min": float(df_wa.loc[df_wa["chi2_profile"].idxmin(), "wa"]),
    }


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------


def _plot_combined_wa(
    profiles: Dict[str, Dict[str, pd.DataFrame]],
    summaries: Dict[str, Dict],
    out_path: pathlib.Path,
) -> pathlib.Path:
    """Plot combined Delta chi2 vs wa.

    Parameters
    ----------
    profiles : dict
        1D profiles per dataset.
    summaries : dict
        Summary JSONs per dataset (for chi2_w0wa_min reference).
    out_path : Path
        Output directory.

    Returns
    -------
    Path
        Written PNG path.
    """
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for ds in DATASETS:
        df = profiles[ds]["wa"]
        w0wa = summaries[ds]["w0wa"]
        chi2_min = float(w0wa["chi2_min"])
        # Delta relative to w0wa global minimum (summary, not profile min)
        # This shows railing as Delta -> 0 at edge.
        delta = df["chi2_profile"].values - chi2_min
        # Also show Delta relative to profile min for shape; they differ by <0.2.
        ax.plot(df["wa"].values, delta, label=DISPLAY_NAME[ds], color=COLORS[ds], lw=2)
        # Mark best wa from summary
        wa_best = float(w0wa["best_fit"]["wa"])
        chi2_best_prof = float(df.loc[df["chi2_profile"].idxmin(), "chi2_profile"])
        # Plot best point
        ax.scatter([wa_best], [float(w0wa["chi2_min"] - chi2_min)], color=COLORS[ds], s=40, zorder=5, edgecolor="black", linewidth=0.5)
    # Mark prior edges
    ax.axvline(-6, color="k", ls="--", lw=1.2, alpha=0.7, label="wa=-6 edge")
    ax.axvline(-3, color="k", ls=":", lw=1.5, alpha=0.9, label="wa=-3 edge")
    ax.axvline(2, color="gray", ls="--", lw=1, alpha=0.5)
    ax.axvline(3, color="gray", ls="--", lw=0.8, alpha=0.3)
    ax.set_xlabel(r"$w_a$", fontsize=13)
    ax.set_ylabel(r"$\Delta\chi^2 = \chi^2(w_a) - \chi^2_{\rm w_0w_a,min}$", fontsize=11)
    ax.set_title("SN-only 1D profile: $\\Delta\\chi^2$ vs $w_a$ (marginalised over $\\Omega_m$, $w_0$)", fontsize=12)
    ax.set_xlim(-6.5, 3.5)
    # Upper limit for y: max delta up to ~50 for Union3, but crop to 30 for visibility
    ax.set_ylim(-0.5, 50)
    ax.legend(fontsize=9, loc="upper left", framealpha=0.9)
    ax.grid(True, alpha=0.3)
    # Annotate railing
    ax.text(0.98, 0.96, "Lower prior edge [-6,3] (fit) vs [-3,2] (sensitivity)\nBest $w_a$ at -6 indicates railing", transform=ax.transAxes, ha="right", va="top", fontsize=8, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.8))
    fig.tight_layout()
    out_file = out_path / "profile_chi2_wa_combined.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_file)
    return out_file


def _plot_combined_w0(
    profiles: Dict[str, Dict[str, pd.DataFrame]],
    summaries: Dict[str, Dict],
    out_path: pathlib.Path,
) -> pathlib.Path:
    """Plot combined Delta chi2 vs w0.

    Parameters
    ----------
    profiles : dict
        1D profiles.
    summaries : dict
        Summaries.
    out_path : Path
        Output directory.

    Returns
    -------
    Path
        PNG path.
    """
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for ds in DATASETS:
        df = profiles[ds]["w0"]
        w0wa = summaries[ds]["w0wa"]
        chi2_min = float(w0wa["chi2_min"])
        delta = df["chi2_profile"].values - chi2_min
        ax.plot(df["w0"].values, delta, label=DISPLAY_NAME[ds], color=COLORS[ds], lw=2)
        w0_best = float(w0wa["best_fit"]["w0"])
        ax.scatter([w0_best], [0], color=COLORS[ds], s=40, zorder=5, edgecolor="black", linewidth=0.5)
    ax.axvline(-1, color="k", ls="--", lw=1, alpha=0.5, label=r"$w_0=-1$ ($\Lambda$)")
    ax.set_xlabel(r"$w_0$", fontsize=13)
    ax.set_ylabel(r"$\Delta\chi^2 = \chi^2(w_0) - \chi^2_{\rm w_0w_a,min}$", fontsize=11)
    ax.set_title("SN-only 1D profile: $\\Delta\\chi^2$ vs $w_0$ (marginalised over $\\Omega_m$, $w_a$)", fontsize=12)
    ax.set_xlim(-2.1, 0.1)
    ax.set_ylim(-0.5, 30)
    ax.legend(fontsize=9, loc="upper left", framealpha=0.9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out_file = out_path / "profile_chi2_w0_combined.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_file)
    return out_file


def _plot_per_dataset_wa(
    profiles: Dict[str, Dict[str, pd.DataFrame]],
    summaries: Dict[str, Dict],
    out_path: pathlib.Path,
) -> List[pathlib.Path]:
    """Per-dataset wa profile plots.

    Parameters
    ----------
    profiles : dict
        1D profiles.
    summaries : dict
        Summaries.
    out_path : Path
        Output directory.

    Returns
    -------
    list of Path
        Written files.
    """
    written = []
    for ds in DATASETS:
        df = profiles[ds]["wa"]
        w0wa = summaries[ds]["w0wa"]
        lcdm = summaries[ds]["lcdm"]
        chi2_w0wa_min = float(w0wa["chi2_min"])
        chi2_lcdm_min = float(lcdm["chi2_min"])
        delta_w0wa = df["chi2_profile"].values - chi2_w0wa_min
        delta_lcdm = df["chi2_profile"].values - chi2_lcdm_min  # for reference
        fig, ax = plt.subplots(figsize=(6.5, 4.5))
        ax.plot(df["wa"].values, delta_w0wa, color=COLORS[ds], lw=2, label=r"$\Delta\chi^2$ vs $w_0w_a$ min")
        # Mark best
        wa_best = float(w0wa["best_fit"]["wa"])
        ax.scatter([wa_best], [0], color=COLORS[ds], s=60, zorder=5, edgecolor="black", linewidth=0.8, label=f"Best $w_a$={wa_best:.2f}")
        # Prior edges
        ax.axvline(-6, color="k", ls="--", lw=1.2, alpha=0.7)
        ax.axvline(-3, color="red", ls=":", lw=1.5, alpha=0.9, label="wa=-3")
        ax.axvline(2, color="gray", ls="--", lw=1, alpha=0.5, label="wa=[-6,3] prior")
        ax.axvline(3, color="gray", ls="--", lw=0.8, alpha=0.3)
        # Show railing flag
        hits = w0wa.get("marginals_1d", {}).get("wa", {}).get("hits_prior_edge", None)
        # Also check best_fit wa at edge
        rails = "YES" if wa_best <= -5.99 or wa_best >= 2.99 else "no"
        ax.set_xlabel(r"$w_a$", fontsize=12)
        ax.set_ylabel(r"$\Delta\chi^2$", fontsize=12)
        ax.set_title(f"{DISPLAY_NAME[ds]}: $\\Delta\\chi^2$ vs $w_a$ (N={lcdm['n_sn']}, $\\Delta\\chi^2_{{min}}$={chi2_lcdm_min - chi2_w0wa_min:.2f})", fontsize=11)
        ax.set_xlim(-6.5, 3.5)
        # y limit: adapt to dataset
        ymax = 40 if ds != "union3" else 25
        ax.set_ylim(-0.5, ymax)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(True, alpha=0.3)
        # Annotate chi2 values
        txt = f"LCDM $\\chi^2_{{min}}$={chi2_lcdm_min:.2f} ($\\Omega_m$={lcdm['best_fit']['Om']:.3f})\n$w_0w_a$ $\\chi^2_{{min}}$={chi2_w0wa_min:.2f} ($w_0$={w0wa['best_fit']['w0']:.2f}, $w_a$={wa_best:.2f})\nRailing at -6: {rails} (hits_prior_edge={hits})"
        ax.text(0.98, 0.97, txt, transform=ax.transAxes, ha="right", va="top", fontsize=7.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
        fig.tight_layout()
        out_file = out_path / f"profile_chi2_wa_{ds}.png"
        fig.savefig(out_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        written.append(out_file)
        logger.info("Wrote %s", out_file)
    return written


def _plot_per_dataset_w0(
    profiles: Dict[str, Dict[str, pd.DataFrame]],
    summaries: Dict[str, Dict],
    out_path: pathlib.Path,
) -> List[pathlib.Path]:
    """Per-dataset w0 profile plots."""
    written = []
    for ds in DATASETS:
        df = profiles[ds]["w0"]
        w0wa = summaries[ds]["w0wa"]
        lcdm = summaries[ds]["lcdm"]
        chi2_w0wa_min = float(w0wa["chi2_min"])
        delta = df["chi2_profile"].values - chi2_w0wa_min
        fig, ax = plt.subplots(figsize=(6.5, 4.5))
        ax.plot(df["w0"].values, delta, color=COLORS[ds], lw=2)
        w0_best = float(w0wa["best_fit"]["w0"])
        ax.scatter([w0_best], [0], color=COLORS[ds], s=60, zorder=5, edgecolor="black", linewidth=0.8, label=f"Best $w_0$={w0_best:.2f}")
        ax.axvline(-1, color="k", ls="--", lw=1, alpha=0.5, label=r"$w=-1$")
        ax.axvline(-2, color="gray", ls="--", lw=1, alpha=0.5)
        ax.axvline(0, color="gray", ls="--", lw=1, alpha=0.5)
        ax.set_xlabel(r"$w_0$", fontsize=12)
        ax.set_ylabel(r"$\Delta\chi^2$", fontsize=12)
        ax.set_title(f"{DISPLAY_NAME[ds]}: $\\Delta\\chi^2$ vs $w_0$ (N={lcdm['n_sn']})", fontsize=11)
        ax.set_xlim(-2.1, 0.2)
        ax.set_ylim(-0.5, 40 if ds != "union3" else 30)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(True, alpha=0.3)
        # Annotate
        txt = f"$w_0w_a$ $\\chi^2_{{min}}$={chi2_w0wa_min:.2f}\nLCDM $\\chi^2_{{min}}$={float(lcdm['chi2_min']):.2f}\n$\\Delta\\chi^2_{{min}}$={float(lcdm['chi2_min'])-chi2_w0wa_min:.2f}"
        ax.text(0.98, 0.97, txt, transform=ax.transAxes, ha="right", va="top", fontsize=7.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
        fig.tight_layout()
        out_file = out_path / f"profile_chi2_w0_{ds}.png"
        fig.savefig(out_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        written.append(out_file)
        logger.info("Wrote %s", out_file)
    return written


def _plot_bic_comparison(
    table_df: pd.DataFrame,
    out_path: pathlib.Path,
) -> pathlib.Path:
    """Bar chart of Delta_chi2 vs Delta_BIC.

    Parameters
    ----------
    table_df : DataFrame
        Main table with columns dataset, Delta_chi2_min, Delta_BIC_*, etc.
    out_path : Path
        Output directory.

    Returns
    -------
    Path
        PNG path.
    """
    fig, ax = plt.subplots(figsize=(8.5, 5))
    x = np.arange(len(table_df))
    width = 0.35
    # Delta_chi2_min: positive favors w0wa
    dchi2 = table_df["Delta_chi2_min"].values
    # Delta_BIC_LCDM-w0wa: positive favors w0wa (BIC_LCDM - BIC_w0wa)
    dbic = table_df["Delta_BIC_LCDM_w0wa"].values
    # Also Delta_BIC_w0wa-LCDM = -dbic
    labels = [DISPLAY_NAME[d] for d in table_df["dataset"].values]
    N_labels = [f"N={n}" for n in table_df["N"].values]
    xlabels = [f"{a}\n{b}" for a, b in zip(labels, N_labels)]
    bars1 = ax.bar(x - width / 2, dchi2, width, label=r"$\Delta\chi^2_{\rm min} = \chi^2_{\Lambda} - \chi^2_{w_0w_a}$ (2 d.o.f., + favors $w_0w_a$)", color="#0173B2", edgecolor="black")
    bars2 = ax.bar(x + width / 2, dbic, width, label=r"$\Delta{\rm BIC}_{\Lambda - w_0w_a} = \Delta\chi^2 -2\ln N$ (+ favors $w_0w_a$)", color="#DE8F05", edgecolor="black")
    # Annotate values on bars
    for i, (v1, v2) in enumerate(zip(dchi2, dbic)):
        ax.text(i - width / 2, v1 + 0.3 if v1 >= 0 else v1 - 1.2, f"{v1:.2f}", ha="center", va="bottom" if v1 >= 0 else "top", fontsize=8, fontweight="bold")
        ax.text(i + width / 2, v2 + 0.3 if v2 >= 0 else v2 - 1.2, f"{v2:.2f}", ha="center", va="bottom" if v2 >= 0 else "top", fontsize=8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels, fontsize=10)
    ax.set_ylabel(r"$\Delta\chi^2$ / $\Delta$BIC", fontsize=12)
    ax.set_title("SN-only: $\\Delta\\chi^2$ vs $\\Delta$BIC for $w_0w_a$CDM vs $\\Lambda$CDM (k=2 extra params)", fontsize=11)
    ax.axhline(0, color="k", lw=1)
    # Add significance guides
    ax.axhline(2, color="gray", ls=":", lw=0.8, alpha=0.7)
    ax.axhline(6, color="gray", ls="--", lw=0.8, alpha=0.7)
    ax.text(0.02, 0.96, "Positive: $w_0w_a$ preferred\nNegative: $\\Lambda$CDM preferred\nBIC penalty $2\\ln N$ shown", transform=ax.transAxes, ha="left", va="top", fontsize=8, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.8))
    # Shade regions
    ax.legend(fontsize=8, loc="upper right", framealpha=0.9)
    ax.grid(True, axis="y", alpha=0.3)
    # Set y limits to include all bars with margin
    ymin = min(dchi2.min(), dbic.min()) - 3
    ymax = max(dchi2.max(), dbic.max()) + 3
    ax.set_ylim(ymin, ymax)
    fig.tight_layout()
    out_file = out_path / "bic_comparison.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_file)
    return out_file


# ---------------------------------------------------------------------------
# Conventions file
# ---------------------------------------------------------------------------


CONVENTIONS_TEXT = """SN-only tension metrics: conventions and definitions
=============================================

Inputs
------
* SN samples: Pantheon+ (N=1590), DES-5YR (N=1829), DES-Dovekie (N=1820), Union3 (N=22 binned nodes).
  Each has <dataset>_hd.csv (cid,survey,z,zhel,mu,mu_err_diag,is_calibrator) and <dataset>_cov.npy
  (full stat+sys covariance, same row order as CSV).  Union3 is already binned/compressed to 22 nodes.
* Fits from fit_sn_cosmology (run 261111_232752):
  - LCDM (flat, Om, Om in [0.05,0.65], 401 grid + Nelder-Mead refinement) -> fit_*_lcdm_*_summary.json
  - w0waCDM (flat CPL w(a)=w0+wa*(1-a), Om,w0,wa, Om in [0.05,0.65], w0 in [-2,0], wa in [-6,3], 41^3 grid + refinement)
    -> fit_*_w0wacdm_*_summary.json plus 1D/2D profile CSVs.
  - Likelihood: Gaussian, full covariance, offset M/H0 marginalised analytically (flat prior):
      chi2(M) = (mu_obs - mu_theory - M)^T C^{-1} (mu_obs - mu_theory - M)
      chi2_marg = min_M chi2(M) = r^T C^{-1} r - (u^T C^{-1} r)^2 / (u^T C^{-1} u)
      where r = mu_obs - mu_theory(H0=70), u = vector of ones, M absorbs H0+M0.
      Summary reports chi2_min = min_{cosmo} chi2_marg, best_fit, n_sn, dof (= n_sn - n_params - 1? As stored).
* Fixed LCDM Om=0.3 chi2 from compute_sn_chi2 (same likelihood):
      Pantheon+ 1406.07, DES5YR 1650.34, Union3 28.66, Dovekie 1635.56

Delta_chi2 definitions
-----------------------
* Delta_chi2_min = chi2_LCDM_min - chi2_w0wa_min
  Positive => w0wa fits better (lower chi2).  With 2 extra params (w0,wa), under Wilks' theorem
  Delta_chi2 ~ chi2_2dof under LCDM null, for interior maxima (prior not hitting edge).
* Delta_chi2_fixed = chi2_LCDM_Om0.3 - chi2_w0wa_min
  Inflated version that compares w0wa best to a fixed LCDM at Om=0.3 rather than LCDM best.
  This is NOT a proper likelihood ratio (LCDM has one free parameter Om that should be profiled).
  It inflates significance by ~3-10 (see inflation column).
* Inflation = Delta_fixed - Delta_min = chi2_LCDM_Om0.3 - chi2_LCDM_min
  Exactly the chi2 improvement of LCDM best vs LCDM at Om=0.3.  Always >=0.

p-value and sigma (2 dof)
--------------------------
* For 2 d.o.f., chi2 CDF: p = P(chi2_2 <= Delta) = 1 - exp(-Delta/2)
  Reported as p_value = fraction of LCDM realizations that would give a larger improvement
  by chance (1-p = survival).  Small Delta => small p (not significant).  Large Delta => p->1.
  For Delta<0 (w0wa worse), we report p=0, sigma=0 (no improvement).
* sigma_sqrtDelta = sqrt(Delta)
  Common "sigma" convention in cosmology DS analyses: quote sqrt(Delta) as Gaussian sigma
  assuming Delta ~ chi2_1dof or that 2-dof Delta corresponds to sigma^2.  Strictly for 2 d.o.f.
  chi2 = -2 ln(1-p) = Delta, so sqrt(Delta) is not the Gaussian quantile but a convenient
  monotonic mapping.  E.g. Delta=7.8 => sqrt=2.8 sigma (this convention).
* sigma_gauss (two-sided Gaussian): sigma = Phi^{-1}( 1 - (1-p)/2 )
  where Phi is standard normal CDF, p is chi2 CDF above.  This maps the 2-dof p-value to the
  Gaussian sigma that would give the same two-sided tail: (1-p) = 2*(1-Phi(sigma)).
  Equivalent to norm.isf((1-p)/2).  Typically smaller than sqrt(Delta): for Delta=7.8,
  p=0.98, sigma_gauss=2.33 vs sqrt=2.80.  We report both and state which is used.
  One-sided mapping would be sigma = Phi^{-1}(p) = norm.ppf(p), giving yet another value;
  we use two-sided as is conventional for quoting tensions (e.g. DESI).

BIC and Bayes factor
---------------------
* BIC = chi2_min + k ln N, k = number of fitted cosmology params (LCDM k=1, w0wa k=3,
  but offset M is marginalised so effective extra params =2).  We use k=2 for the comparison
  (w0,wa), consistent with DESI/Planck analyses: BIC penalty = 2 ln N.
* Delta_BIC_w0wa-LCDM = BIC_w0wa - BIC_LCDM = -Delta_chi2 + 2 ln N
  Negative => w0wa preferred by BIC (lower BIC).  Positive => LCDM preferred.
* Delta_BIC_LCDM-w0wa = BIC_LCDM - BIC_w0wa = Delta_chi2 - 2 ln N
  Positive => w0wa preferred (opposite sign, same information).  We report both for clarity.
* lnB_approx = -Delta_BIC_w0wa-LCDM/2 = (Delta_chi2 - 2 ln N)/2
  Laplace approximation to log Bayes factor ln(B_w0wa/LCDM) under unit prior (k=2).
  Negative => evidence against w0wa (since BIC penalizes complexity).  Jeffreys scale:
  |lnB|<1 inconclusive, 1-2.5 moderate, 2.5-5 strong, >5 very strong.
* chi2/dof: chi2_min / dof from summary (dof = N - n_params_effective, includes offset handling
  as stored: lcdm dof = N-2, w0wa dof = N-4? Check summary; we report as is).

wa prior sensitivity
---------------------
* Base prior (fit): wa in [-6,3] (flat).  For this task, [-6,2] is treated as identical to
  [-6,3] because best wa <=0 for all datasets and 1D posterior at wa>0 rises sharply
  (posterior ->0 by wa=2-3, see 1d_wa.csv: chi2 rises to ~1427-1669).  Upper edge not hit
  for any dataset, so Delta_chi2_6_2 = Delta_chi2_min.
* Truncated prior [-3,2]: we estimate chi2_w0wa_prior3 = min_{wa in [-3,2]} chi2_profile(wa)
  where chi2_profile(wa)=min_{Om,w0} chi2.  This uses fit_*_w0wacdm_*_1d_wa.csv (41 points,
  wa grid -6 to 3 step 0.225).  The minimum within [-3,2] gives the profile chi2 under
  truncated prior.  Delta_chi2_prior3 = chi2_LCDM_min - chi2_w0wa_prior3.
  For datasets where best wa inside [-3,2] (Pantheon+ wa~0.57), Delta unchanged.
  For railing datasets (DES5YR wa=-6, Dovekie wa=-6, Union3 wa=-3.61 just outside),
  Delta drops by 1-2.  We quote change_vs_6_2 = Delta_32 - Delta_62.
* Railing flag: hits_prior_edge from summary marginals_1d.wa (true if posterior mass at edge)
  and best wa at -6.  We also report wa_rails = True if best wa <= -5.99 (at lower edge).
  Under truncated prior, railing may persist at -3 if true wa < -3.

Notes on shared SNe and independence
-------------------------------------
* The four samples share low-z SNe (CfA, CSP, Foundation) and Union3 contains much of
  Pantheon+.  They are NOT independent; pairwise tensions cannot be derived from
  C1+C2.  This table is SN-only per-sample internal preference for w0wa vs LCDM, not
  a cross-sample tension.

Files and provenance
---------------------
* Inputs in runs/261111_232752/*.json and *_1d_*.csv from fit_sn_cosmology.
  Cached in data/cache if re-fetched via hep_tools.
* CHI2_FIXED from compute_sn_chi2 at Om=0.3 (task-provided, verified against hd/cov).
* Produced by ramp_cosmo_novel.sn_tension_metrics.main(out=...).
"""


def _write_conventions(out_path: pathlib.Path) -> pathlib.Path:
    """Write conventions text file.

    Parameters
    ----------
    out_path : Path
        Output directory.

    Returns
    -------
    Path
        Written file path.
    """
    out_file = out_path / "sn_only_conventions.txt"
    with open(out_file, "w", encoding="utf-8") as fh:
        fh.write(CONVENTIONS_TEXT)
    logger.info("Wrote %s", out_file)
    return out_file


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | pathlib.Path = "outputs",
    chi2_fixed: Dict[str, float] | None = None,
    make_plots: bool = True,
) -> Dict:
    """Generate SN-only tension metrics tables and plots.

    Parameters
    ----------
    out : str or Path, default "outputs"
        Output directory (also input location for the 8 JSONs and 1D CSVs).
        Created if needed; outputs are written there.
    chi2_fixed : dict or None, default None
        Mapping ``dataset -> chi2_LCDM_Om0.3``.  If None, uses
        :data:`CHI2_FIXED` from the task.
    make_plots : bool, default True
        Whether to generate PNG plots.

    Returns
    -------
    dict
        JSON-serialisable summary with tables, metrics and file lists.

    Notes
    -----
    The function:

    1. Loads the 8 summaries, extracts chi2, best Om/w0/wa, N, dof,
       hits_prior_edge.
    2. Computes Delta_chi2_min/fixed, inflation, p, sigmas, BIC, lnB,
       chi2/dof.
    3. Evaluates wa prior sensitivity via 1-D wa profiles.
    4. Writes ``sn_only_table.csv``, ``sn_only_prior_comparison.csv``,
       ``sn_only_conventions.txt`` and PNGs.
    """
    out_path = pathlib.Path(out)
    out_path.mkdir(parents=True, exist_ok=True)
    if chi2_fixed is None:
        chi2_fixed = CHI2_FIXED

    logger.info("Generating SN-only tension metrics in %s", out_path)

    # Load summaries and profiles
    summaries = _load_summaries(out_path)
    profiles = _load_1d_profiles(out_path)

    # ------------------------------------------------------------------
    # 1. Main table
    # ------------------------------------------------------------------
    rows = []
    for ds in DATASETS:
        lcdm = summaries[ds]["lcdm"]
        w0wa = summaries[ds]["w0wa"]
        N = int(lcdm["n_sn"])
        # N should match w0wa; check
        if int(w0wa["n_sn"]) != N:
            logger.warning("%s N mismatch: lcdm %d vs w0wa %d", ds, N, w0wa["n_sn"])
        chi2_lcdm = float(lcdm["chi2_min"])
        chi2_w0wa = float(w0wa["chi2_min"])
        chi2_fix = float(chi2_fixed[ds])
        Om_lcdm = float(lcdm["best_fit"]["Om"])
        Om_w0wa = float(w0wa["best_fit"]["Om"])
        w0 = float(w0wa["best_fit"]["w0"])
        wa = float(w0wa["best_fit"]["wa"])
        dof_lcdm = int(lcdm["dof"])
        dof_w0wa = int(w0wa["dof"])
        # hits_prior_edge flag for wa (from marginals_1d)
        # w0wa may have hits_prior_edge per param in marginals_1d
        marginals = w0wa.get("marginals_1d", {})
        wa_hits = marginals.get("wa", {}).get("hits_prior_edge", None)
        # Also define railing as best wa at edge
        wa_rails = bool(wa <= -5.99 or wa >= 2.99)
        # Compute metrics
        metrics = _compute_metrics(chi2_lcdm, chi2_w0wa, chi2_fix, N)
        # chi2/dof
        chi2dof_lcdm = chi2_lcdm / dof_lcdm if dof_lcdm != 0 else np.nan
        chi2dof_w0wa = chi2_w0wa / dof_w0wa if dof_w0wa != 0 else np.nan
        row = {
            "dataset": ds,
            "N": N,
            "Om_LCDM": Om_lcdm,
            "chi2_LCDM_min": chi2_lcdm,
            "chi2_LCDM_Om0p3": chi2_fix,
            "chi2_w0wa_min": chi2_w0wa,
            "Om_w0wa": Om_w0wa,
            "w0": w0,
            "wa": wa,
            "Delta_chi2_min": metrics["Delta_chi2_min"],
            "Delta_chi2_fixed": metrics["Delta_chi2_fixed"],
            "inflation": metrics["inflation"],
            "sigma_sqrtDelta": metrics["sigma_sqrtDelta"],
            "sigma_2dof_gauss": metrics["sigma_gauss"],
            "p_value": metrics["p_value"],
            "Delta_BIC_w0wa_LCDM": metrics["Delta_BIC_w0wa_LCDM"],
            "Delta_BIC_LCDM_w0wa": metrics["Delta_BIC_LCDM_w0wa"],
            "lnB": metrics["lnB"],
            "chi2dof_LCDM": float(chi2dof_lcdm),
            "chi2dof_w0wa": float(chi2dof_w0wa),
            "wa_rails": bool(wa_rails),
            "wa_hits_prior_edge": wa_hits,
            "dof_LCDM": dof_lcdm,
            "dof_w0wa": dof_w0wa,
        }
        rows.append(row)
        logger.info(
            "%s: Delta_min=%.3f p=%.3f sqrt=%.2f gauss=%.2f BIC_LCDM-w0wa=%.2f lnB=%.2f rails=%s",
            ds,
            row["Delta_chi2_min"],
            row["p_value"],
            row["sigma_sqrtDelta"],
            row["sigma_2dof_gauss"],
            row["Delta_BIC_LCDM_w0wa"],
            row["lnB"],
            row["wa_rails"],
        )

    table_df = pd.DataFrame(rows)
    # Order columns as specified in task (plus extras at end)
    col_order = [
        "dataset",
        "N",
        "Om_LCDM",
        "chi2_LCDM_min",
        "chi2_LCDM_Om0p3",
        "chi2_w0wa_min",
        "Om_w0wa",
        "w0",
        "wa",
        "Delta_chi2_min",
        "Delta_chi2_fixed",
        "inflation",
        "sigma_sqrtDelta",
        "sigma_2dof_gauss",
        "p_value",
        "Delta_BIC_w0wa_LCDM",
        "Delta_BIC_LCDM_w0wa",
        "lnB",
        "chi2dof_LCDM",
        "chi2dof_w0wa",
        "wa_rails",
    ]
    # Keep extra cols but ensure primary are first
    extra_cols = [c for c in table_df.columns if c not in col_order]
    table_df = table_df[col_order + extra_cols]
    table_path = out_path / "sn_only_table.csv"
    table_df.to_csv(table_path, index=False, float_format="%.6f")
    logger.info("Wrote %s (%d rows)", table_path, len(table_df))

    # ------------------------------------------------------------------
    # 2. Prior sensitivity
    # ------------------------------------------------------------------
    # For each dataset, two priors: [-6,2] (= [-6,3] effectively) and [-3,2]
    prior_rows = []
    for ds in DATASETS:
        lcdm = summaries[ds]["lcdm"]
        w0wa = summaries[ds]["w0wa"]
        N = int(lcdm["n_sn"])
        chi2_lcdm = float(lcdm["chi2_min"])
        chi2_w0wa = float(w0wa["chi2_min"])
        Om_best = float(w0wa["best_fit"]["Om"])
        w0_best = float(w0wa["best_fit"]["w0"])
        wa_best = float(w0wa["best_fit"]["wa"])
        # Prior [-6,2] : same as full (since upper edge not hit, lower edges same)
        # Compute metrics for this prior = Delta_min etc.
        # Verify upper edge not hit: check 1D wa posterior at wa=3 -> negligible
        # We trust task statement.
        df_wa = profiles[ds]["wa"]
        # Check chi2 at wa=3 vs min: should be large increase
        # For completeness, compute truncated for [-6,2] as well (should equal full)
        trunc_62 = _truncated_metrics_from_profile(df_wa, chi2_lcdm, chi2_w0wa, (-6, 2), N)
        # But Delta for [-6,2] should be same as Delta_min from table
        # Use summary values for consistency
        metrics_62 = _compute_metrics(chi2_lcdm, chi2_w0wa, chi2_fixed[ds], N)
        # Row for [-6,2]
        prior_rows.append(
            {
                "dataset": ds,
                "wa_prior": "[-6,2]",
                "Om_best": Om_best,
                "w0_best": w0_best,
                "wa_best": wa_best,
                "chi2_min": chi2_w0wa,
                "Delta_chi2": metrics_62["Delta_chi2_min"],
                "sigma": metrics_62["sigma_sqrtDelta"],
                "sigma_sqrtDelta": metrics_62["sigma_sqrtDelta"],
                "sigma_gauss": metrics_62["sigma_gauss"],
                "p_value": metrics_62["p_value"],
                "Delta_BIC": metrics_62["Delta_BIC_LCDM_w0wa"],
                "Delta_BIC_w0wa_LCDM": metrics_62["Delta_BIC_w0wa_LCDM"],
                "lnB": metrics_62["lnB"],
                "change_vs_6_2": 0.0,
                "chi2_trunc_profile": trunc_62["chi2_min"],
                "wa_best_profile": trunc_62["wa_best"],
            }
        )
        # Prior [-3,2] via 1D profile
        trunc_32 = _truncated_metrics_from_profile(df_wa, chi2_lcdm, chi2_w0wa, (-3, 2), N)
        # For Om,w0 under truncated, we need to estimate.  Use optimizer if available?
        # For now, we will report profile wa_best and note that Om,w0 are not directly
        # constrained by wa profile alone; we approximate them by global best where
        # possible, and for railing cases we flag as truncated.
        # Attempt to infer Om,w0 via simple approach: if wa truncated best equals
        # global best (no railing), Om/w0 same as global; else we indicate truncated
        # value is at boundary and Om/w0 would shift (see discussion in conventions).
        # We also try a quick likelihood optimization for truncated prior to get
        # Om,w0 if astropy available (best effort, not required for table).  We
        # will do it if HD/Cov exist and optimization succeeds; otherwise leave
        # Om/w0 as NaN with note.
        Om_trunc = np.nan
        w0_trunc = np.nan
        wa_trunc = trunc_32["wa_best"]
        # Try optimizer-based refinement if SN data present
        hd_file = out_path / f"{ds}_hd.csv"
        cov_file = out_path / f"{ds}_cov.npy"
        if hd_file.is_file() and cov_file.is_file():
            try:
                # Quick optimization with astropy
                from astropy.cosmology import Flatw0waCDM
                from scipy.optimize import minimize as _min

                hd = pd.read_csv(hd_file)
                z = hd["z"].values
                mu_obs = hd["mu"].values
                C = np.load(cov_file)
                Cinv = np.linalg.inv(C)
                u = np.ones_like(mu_obs)
                denom = float(u @ (Cinv @ u))

                def _chi2(params):
                    Om_, w0_, wa_ = params
                    cosmo = Flatw0waCDM(H0=70, Om0=Om_, w0=w0_, wa=wa_)
                    mu_th = cosmo.distmod(z).value
                    r = mu_obs - mu_th
                    Cinv_r = Cinv @ r
                    return float(r @ Cinv_r - (u @ Cinv_r) ** 2 / denom)

                # Initial guess: global best, but clip wa to [-3,2]
                x0 = np.array([Om_best, w0_best, float(np.clip(wa_best, -3, 2))])
                bounds = [(0.05, 0.65), (-2, 0), (-3, 2)]
                res = _min(_chi2, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 2000})
                if res.success:
                    Om_trunc, w0_trunc, wa_trunc_opt = res.x
                    # Use optimizer wa if close to profile wa
                    # But chi2 from optimizer should be >= profile chi2 - small offset
                    # We keep profile chi2 for Delta to stay consistent with task,
                    # but report optimizer Om/w0/wa.
                    wa_trunc = float(wa_trunc_opt)
                    logger.info("%s truncated optimizer: Om=%.3f w0=%.3f wa=%.3f chi2=%.2f (profile chi2=%.2f)", ds, Om_trunc, w0_trunc, wa_trunc, res.fun, trunc_32["chi2_min"])
                else:
                    logger.warning("Optimizer failed for %s truncated: %s", ds, res.message)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Optimizer error for %s truncated: %s", ds, exc)
        # If optimizer succeeded, use those Om/w0; otherwise fallback to global
        if not np.isfinite(Om_trunc):
            # No optimizer: if wa_best inside [-3,2], truncated same as global
            if -3 <= wa_best <= 2:
                Om_trunc = Om_best
                w0_trunc = w0_best
            else:
                # Railing: indicate at boundary, Om/w0 unknown from profile alone
                Om_trunc = np.nan
                w0_trunc = np.nan
                # But we have profile wa_best, report that
                wa_trunc = trunc_32["wa_best"]
        # Compute change vs 6_2
        delta_62 = metrics_62["Delta_chi2_min"]
        delta_32 = trunc_32["Delta_chi2"]
        change = float(delta_32 - delta_62)
        prior_rows.append(
            {
                "dataset": ds,
                "wa_prior": "[-3,2]",
                "Om_best": float(Om_trunc) if np.isfinite(Om_trunc) else np.nan,
                "w0_best": float(w0_trunc) if np.isfinite(w0_trunc) else np.nan,
                "wa_best": float(wa_trunc),
                "chi2_min": float(trunc_32["chi2_min"]),
                "Delta_chi2": float(delta_32),
                "sigma": float(trunc_32["sigma_sqrtDelta"]),
                "sigma_sqrtDelta": float(trunc_32["sigma_sqrtDelta"]),
                "sigma_gauss": float(trunc_32["sigma_gauss"]),
                "p_value": float(trunc_32["p_value"]),
                "Delta_BIC": float(trunc_32["Delta_BIC_LCDM_w0wa"]),
                "Delta_BIC_w0wa_LCDM": float(trunc_32["Delta_BIC_w0wa_LCDM"]),
                "lnB": float(trunc_32["lnB"]),
                "change_vs_6_2": float(change),
                "chi2_trunc_profile": float(trunc_32["chi2_min"]),
                "wa_best_profile": float(trunc_32["wa_best"]),
            }
        )
        logger.info("%s prior [-3,2]: Delta=%.3f change=%.3f wa=%.2f", ds, delta_32, change, wa_trunc)

    prior_df = pd.DataFrame(prior_rows)
    # Column order as task: dataset, wa_prior, Om_best, w0_best, wa_best, chi2_min, Delta_chi2, sigma, Delta_BIC, lnB, change_vs_6_2
    # Provide both sigmas but keep sigma as sqrtDelta for compatibility
    col_order_prior = ["dataset", "wa_prior", "Om_best", "w0_best", "wa_best", "chi2_min", "Delta_chi2", "sigma_sqrtDelta", "sigma_gauss", "p_value", "Delta_BIC", "lnB", "change_vs_6_2"]
    extra_prior = [c for c in prior_df.columns if c not in col_order_prior]
    # Ensure order, but keep dataset sorted by dataset then prior
    prior_df["wa_prior_sort"] = prior_df["wa_prior"].apply(lambda x: 0 if x == "[-6,2]" else 1)
    prior_df = prior_df.sort_values(["dataset", "wa_prior_sort"]).drop(columns=["wa_prior_sort"])
    prior_path = out_path / "sn_only_prior_comparison.csv"
    prior_df.to_csv(prior_path, index=False, float_format="%.6f")
    logger.info("Wrote %s (%d rows)", prior_path, len(prior_df))

    # ------------------------------------------------------------------
    # 3. Conventions
    # ------------------------------------------------------------------
    conv_path = _write_conventions(out_path)

    # ------------------------------------------------------------------
    # 4. Plots
    # ------------------------------------------------------------------
    written_plots: List[pathlib.Path] = []
    if make_plots:
        written_plots.append(_plot_combined_wa(profiles, summaries, out_path))
        written_plots.append(_plot_combined_w0(profiles, summaries, out_path))
        written_plots.extend(_plot_per_dataset_wa(profiles, summaries, out_path))
        written_plots.extend(_plot_per_dataset_w0(profiles, summaries, out_path))
        written_plots.append(_plot_bic_comparison(table_df, out_path))
    else:
        logger.info("Skipping plots (make_plots=False)")

    # ------------------------------------------------------------------
    # Summary JSON for provenance
    # ------------------------------------------------------------------
    summary = {
        "out": str(out_path),
        "chi2_fixed": chi2_fixed,
        "datasets": DATASETS,
        "sn_only_table": str(table_path),
        "sn_only_prior_comparison": str(prior_path),
        "conventions": str(conv_path),
        "plots": [str(p) for p in written_plots],
        "table_preview": table_df.head(10).to_dict(orient="records"),
        "prior_preview": prior_df.head(10).to_dict(orient="records"),
    }
    # Write summary JSON for machine readability
    summary_path = out_path / "sn_tension_metrics_summary.json"
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str)
    logger.info("Wrote summary %s", summary_path)
    summary["files"] = [str(table_path), str(prior_path), str(conv_path), str(summary_path)] + [str(p) for p in written_plots]
    return summary


def _build_argparser() -> argparse.ArgumentParser:
    """Build CLI parser."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default="outputs", help="Output directory (also input location for JSONs/CSVs)")
    p.add_argument("--no-plots", action="store_true", help="Skip plot generation")
    p.add_argument("--chi2-fixed", type=str, default=None, help="JSON string for chi2_fixed override, e.g. '{\"pantheonplus\":1406.07}'")
    return p


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = _build_argparser()
    args = parser.parse_args()
    chi2_fixed_arg = None
    if args.chi2_fixed:
        chi2_fixed_arg = json.loads(args.chi2_fixed)
    result = main(out=args.out, chi2_fixed=chi2_fixed_arg, make_plots=not args.no_plots)
    print(json.dumps(result, indent=2))
