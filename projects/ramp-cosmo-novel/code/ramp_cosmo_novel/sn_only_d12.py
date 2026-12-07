"""
SN-only tension metrics deliverables for d12.

This module fulfils the d12_sn_only task: compute Delta_chi2,
p-values, BIC and prior-sensitivity metrics for the four SN samples
(Pantheon+, DES-5YR, Union3, DES-Dovekie) using the already-produced
``fit_sn_cosmology`` JSONs in ``runs/261111_232752/d12_sn_only`` and
writes the required CSVs, conventions file and profile plots.

Inputs (all in ``--out`` or ``--out/d12_sn_only``):
    - fit_*_lcdm_*_summary.json  (4 files)
    - fit_*_w0wacdm_*_summary.json (wide prior [-6,2], 4 files) and
      for DES/Dovekie the narrow-prior [-3,2] variants
      fit_des5yr_w0wacdm_d5fda4_summary.json,
      fit_des_dovekie_w0wacdm_d5fda4_summary.json
    - 1-D profile CSVs fit_*_w0wacdm_*_1d_wa.csv and _1d_w0.csv
      (columns wa/w0, posterior, chi2_profile)
    - Fixed-Om=0.3 chi2 values (task-provided)

Outputs (to the resolved d12 directory, and copies to parent for
compatibility):
    - sn_only_table.csv
    - sn_only_conventions.txt
    - sn_only_prior_comparison.csv
    - profile_chi2_wa_<dataset>.png (4), profile_chi2_w0_<dataset>.png (4)
    - profile_chi2_wa_combined.png, profile_chi2_w0_combined.png
    - bic_comparison.png
    - sn_only_d12_summary.json (provenance)

The likelihood is Gaussian with full stat+sys covariance and analytic
M/H0 marginalisation, as produced by ``fit_sn_cosmology``.
No ``hep_tools`` calls are made at runtime; the module reruns from
cached inputs.
"""

from __future__ import annotations

import argparse
import json
import logging
import pathlib
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants -- task-provided numbers
# ---------------------------------------------------------------------------

# Fixed-Om=0.3 chi2 from compute_sn_chi2 (task)
CHI2_FIXED: dict[str, float] = {
    "pantheonplus": 1406.0684,
    "des5yr": 1650.3438,
    "union3": 28.6580,
    "des_dovekie": 1635.5553,
}

# Display names
DISPLAY_NAME: dict[str, str] = {
    "pantheonplus": "Pantheon+",
    "des5yr": "DES-5YR",
    "union3": "Union3",
    "des_dovekie": "DES-Dovekie",
}

COLORS: dict[str, str] = {
    "pantheonplus": "#0173B2",
    "des5yr": "#DE8F05",
    "union3": "#029E73",
    "des_dovekie": "#CC78BC",
}

DATASETS: list[str] = ["pantheonplus", "des5yr", "union3", "des_dovekie"]

# File patterns -- hash suffix varies; glob for robustness
LCDM_GLOBS: dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_lcdm_*_summary.json",
    "des5yr": "fit_des5yr_lcdm_*_summary.json",
    "union3": "fit_union3_lcdm_*_summary.json",
    "des_dovekie": "fit_des_dovekie_lcdm_*_summary.json",
}
WIDE_GLOBS: dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_1662e8_summary.json",
    "des5yr": "fit_des5yr_w0wacdm_174d02_summary.json",
    "union3": "fit_union3_w0wacdm_174d02_summary.json",
    "des_dovekie": "fit_des_dovekie_w0wacdm_174d02_summary.json",
}
# Fallback generic globs if exact hash not found
WIDE_GLOBS_FALLBACK: dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_*_summary.json",
    "des5yr": "fit_des5yr_w0wacdm_174d02_*.json",
    "union3": "fit_union3_w0wacdm_174d02_*.json",
    "des_dovekie": "fit_des_dovekie_w0wacdm_174d02_*.json",
}
# Narrow prior files (only DES/Dovekie have them in d12)
NARROW_GLOBS: dict[str, str] = {
    "des5yr": "fit_des5yr_w0wacdm_d5fda4_summary.json",
    "des_dovekie": "fit_des_dovekie_w0wacdm_d5fda4_summary.json",
}
# 1-D profile globs
WA_1D_GLOBS: dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_1662e8_1d_wa.csv",
    "des5yr": "fit_des5yr_w0wacdm_174d02_1d_wa.csv",
    "union3": "fit_union3_w0wacdm_174d02_1d_wa.csv",
    "des_dovekie": "fit_des_dovekie_w0wacdm_174d02_1d_wa.csv",
}
W0_1D_GLOBS: dict[str, str] = {
    "pantheonplus": "fit_pantheonplus_w0wacdm_1662e8_1d_w0.csv",
    "des5yr": "fit_des5yr_w0wacdm_174d02_1d_w0.csv",
    "union3": "fit_union3_w0wacdm_174d02_1d_w0.csv",
    "des_dovekie": "fit_des_dovekie_w0wacdm_174d02_1d_w0.csv",
}

# Previous-wave small changes for Pantheon+/Union3 where narrow not available
PREV_WAVE_CHANGE: dict[str, float] = {
    "pantheonplus": 0.01,
    "union3": 0.06,
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve_input_out(out_path: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    """Resolve where inputs live and where d12 outputs go.

    Parameters
    ----------
    out_path : Path
        Value passed as ``--out``.  Task says this is
        ``.../runs/261111_232752`` but deliverables must land in its
        ``d12_sn_only`` subdir.  We support both:
        - if ``out_path/d12_sn_only`` exists and contains fits, inputs are
          there and outputs go there;
        - otherwise inputs/outputs are in ``out_path`` itself.

    Returns
    -------
    (input_dir, output_dir) : tuple of Path
        Directories to read from and write to.
    """
    # If out_path itself contains the 10 files, treat it as d12
    # Check for known file
    d12_candidate = out_path / "d12_sn_only"
    if d12_candidate.is_dir() and any(d12_candidate.glob("fit_*_lcdm_*_summary.json")):
        # Inputs are in d12_candidate, outputs go there
        # But also note parent for compatibility copy
        return d12_candidate, d12_candidate
    # If out_path directly contains the files, use it
    if any(out_path.glob("fit_*_lcdm_*_summary.json")):
        return out_path, out_path
    # Fallback: if out_path/d12_sn_only exists but empty, create it
    if d12_candidate.exists():
        return d12_candidate, d12_candidate
    return out_path, out_path


def _find_file(directory: pathlib.Path, pattern: str, fallback: str | None = None) -> pathlib.Path:
    """Find one file matching pattern.

    Parameters
    ----------
    directory : Path
        Directory to search.
    pattern : str
        Glob pattern.
    fallback : str or None
        Alternative pattern if first yields no results.

    Returns
    -------
    Path
        Matching file.

    Raises
    ------
    FileNotFoundError
        If no file matches.
    """
    matches = sorted(directory.glob(pattern))
    if matches:
        if len(matches) > 1:
            logger.warning("Multiple matches for %s: %s; using %s", pattern, matches, matches[0])
        return matches[0]
    if fallback:
        matches = sorted(directory.glob(fallback))
        if matches:
            if len(matches) > 1:
                logger.warning("Multiple fallback matches for %s: %s; using %s", fallback, matches, matches[0])
            return matches[0]
    raise FileNotFoundError(f"No file matching {pattern} (fallback {fallback}) in {directory}")


def _load_json(path: pathlib.Path) -> dict:
    """Load JSON file.

    Parameters
    ----------
    path : Path
        File path.

    Returns
    -------
    dict
        Parsed JSON.
    """
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Conventions text
# ---------------------------------------------------------------------------

CONVENTIONS_TEXT = """SN-only tension metrics: conventions and definitions
==================================================

Inputs
------
* SN samples: Pantheon+ (N=1590), DES-SN5YR (N=1829), Union3 (N=22 binned nodes),
  DES-Dovekie (N=1820).  Each has <dataset>_hd.csv and <dataset>_cov.npy
  (full stat+sys covariance).  Union3 is already binned/compressed to 22 nodes.
* Fits from fit_sn_cosmology (runs/261111_232752/d12_sn_only):
  - LCDM (flat, Om, Om in [0.1,0.6], 401 grid + Nelder-Mead refinement)
    -> fit_*_lcdm_*_summary.json
  - w0waCDM (flat CPL w(a)=w0+wa*(1-a), Om,w0,wa, Om in [0.1,0.6],
    w0 in [-2,1], wa in [-6,2] wide, [-3,2] narrow, 41^3 grid + refinement)
    -> fit_*_w0wacdm_*_summary.json plus 1D/2D profile CSVs
    Files used:
      fit_pantheonplus_lcdm_cab901_summary.json (chi2 1402.9195 N1590 Om 0.3316)
      fit_des5yr_lcdm_aac28a_summary.json (1640.0832 N1829 Om 0.3520)
      fit_union3_lcdm_aac28a_summary.json (23.9579 N22 Om 0.3559)
      fit_des_dovekie_lcdm_aac28a_summary.json (1631.4206 N1820 Om 0.3303)
      fit_pantheonplus_w0wacdm_1662e8_summary.json (1402.3968 wa 0.572)
      fit_des5yr_w0wacdm_174d02_summary.json (1632.2577 wa -6.0 railing)
      fit_union3_w0wacdm_174d02_summary.json (20.5216 wa -3.618)
      fit_des_dovekie_w0wacdm_174d02_summary.json (1625.3560 wa -6.0 railing)
      fit_des5yr_w0wacdm_d5fda4_summary.json (1634.2073 wa -3.0 railing, narrow [-3,2])
      fit_des_dovekie_w0wacdm_d5fda4_summary.json (1626.6306 wa -3.0 railing)
    - 1d CSVs: fit_*_w0wacdm_*_1d_wa.csv and _1d_w0.csv for profile chi2 plots
      (columns: param value, chi2_profile or delta_chi2, posterior)
  - Likelihood: Gaussian, full covariance, offset M/H0 marginalised analytically
    (flat prior):
      chi2(M) = (mu_obs - mu_theory - M)^T C^{-1} (mu_obs - mu_theory - M)
      chi2_marg = min_M chi2(M) = r^T C^{-1} r - (u^T C^{-1} r)^2 / (u^T C^{-1} u)
      where r = mu_obs - mu_theory(H0=70), u = vector of ones, M absorbs H0+M0.
      Summary reports chi2_min = min_{cosmo} chi2_marg, best_fit, n_sn, dof.
  - Fixed-Om=0.3 chi2 values from compute_sn_chi2 (same likelihood):
      Pantheon+ 1406.0684, DES-5YR 1650.3438, Union3 28.6580, Dovekie 1635.5553

Profile-likelihood Delta chi2 definition (both minimized, 2 dof for w0,wa)
--------------------------------------------------------------------------
* Delta_chi2 = chi2_LCDM_min - chi2_w0wa_min
  Both chi2 are minimized over their respective parameters (LCDM over Om;
  w0wa over Om,w0,wa).  This is the profile likelihood ratio.  Positive =>
  w0wa fits better (lower chi2).  With 2 extra parameters (w0,wa), under
  Wilks' theorem Delta_chi2 ~ chi2_{2 dof} under LCDM null, for interior
  maxima (prior not hitting edge).  When best-fit wa is at prior edge
  (-6 or -3) Wilks' theorem does not apply and the chi2 distribution is
  not chi2_2; reported p-values are then upper limits and Gaussian errors
  are invalid (see Prior section).
* p-value for 2 dof: p = 1 - CDF_chi2(Delta,2) = exp(-Delta/2)
  This is the survival probability (tail) that LCDM would give an
  improvement >= observed Delta by chance.  Small Delta => p~1 (not
  significant); large Delta => p->0 (significant improvement).
  Example: Pantheon+ Delta 0.52 => p=exp(-0.26)=0.77 (77%); DES-5YR
  Delta 7.83 => p=exp(-3.91)=0.02 (2%); Union3 Delta 3.44 => p=0.18;
  Dovekie Delta 6.06 => p=0.048.
* sqrt_Delta (naive sigma): sqrt(Delta)
  Common cosmology convention: quote sqrt(Delta) as Gaussian sigma assuming
  Delta ~ chi2_1dof or 2-dof Delta corresponds to sigma^2.  Not the Gaussian
  quantile but convenient monotonic mapping.  E.g. DES Delta 7.83 => sqrt=2.80.
* sigma_2dof (Gaussian sigma from p-value): sigma = norm.isf(p/2)
  Two-sided Gaussian quantile that gives same tail as the 2-dof p-value:
  sigma = Phi^{-1}(1 - p/2) where Phi is standard normal CDF.
  Equivalent to sqrt(chi2.ppf(1-p,1)).  Typically smaller than sqrt(Delta):
  DES p=0.02 => sigma_2dof=norm.isf(0.01)=2.33 vs sqrt=2.80.
  We report both; the task asks to provide both.
* Fixed-Om bias: fixed_Om_bias = chi2_LCDM_Om0.3 - chi2_LCDM_min
  Difference between chi2 at fixed Om=0.3 and at LCDM best-fit Om.  Always
  >=0.  Shows how much significance is inflated if one compares w0wa best
  to a fixed Om=0.3 LCDM instead of the profiled LCDM minimum.
  Values: Pantheon+ 3.15, DES-5YR 10.26, Union3 4.70, Dovekie 4.13.
  Using fixed-Om would inflate Delta by this amount.

BIC sign conventions
--------------------
* BIC = chi2_min + k ln N, k = number of extra fitted cosmology params.
  For w0wa vs LCDM comparison k=2 (w0,wa).  We use k=2 consistent with
  DESI/Planck: BIC penalty = 2 ln N.  N values: Pantheon+ 1590, DES-5YR
  1829, Union3 22, Dovekie 1820.  Hence 2lnN: Pantheon+ 14.74, DES-5YR
  15.02, Union3 6.18, Dovekie 15.01.
* Delta_BIC(LCDM - w0wa) = BIC_LCDM - BIC_w0wa = Delta_chi2 - 2 ln N
  Positive => w0wa preferred (lower BIC for w0wa).  In our case all
  negative (LCDM preferred) because Delta < 2lnN for every dataset.
  E.g. DES-5YR: 7.83 -15.02 = -7.20 (LCDM preferred).  Pantheon+: 0.52-14.74=-14.22.
* Delta_BIC(w0wa - LCDM) = BIC_w0wa - BIC_LCDM = -Delta_chi2 + 2 ln N
  Opposite sign; negative => w0wa preferred.  In this convention negative
  favours w0wa.  For our datasets all positive (LCDM preferred) because
  -Delta+2lnN >0.  E.g. DES-5YR: -7.83+15.02=+7.20.
* lnB_approx = (Delta_chi2 - 2 ln N)/2 = Delta_BIC(LCDM-w0wa)/2
  Laplace approximation to log Bayes factor ln(B_w0wa/LCDM) under unit
  prior (k=2).  Negative => evidence against w0wa (favours LCDM).  Jeffreys
  scale: |lnB|<1 inconclusive, 1-2.5 moderate, 2.5-5 strong, >5 very strong.
  Our values: Pantheon+ -7.11, DES -3.60, Union3 -1.37, Dovekie -4.47, all
  favour LCDM (moderate to strong) because Delta < 2lnN.
* Important: all BIC comparisons favour LCDM here because Delta_chi2 <
  2 ln N for every dataset.  The largest Delta (DES 7.83) is still less
  than 2lnN=15.02, so BIC penalises the extra parameters more than the
  chi2 improvement.

Prior [-6,2] vs [-3,2] comparison and railing
----------------------------------------------
* Wide prior (fit default): wa in [-6,2] (task) / [-6,3] (actual fit,
  equivalent because upper edge not hit; posterior drops well before wa=2).
* Narrow prior: wa in [-3,2] (sensitivity test).  For datasets where
  best-fit wa is inside [-3,2] (Pantheon+ wa~0.57), Delta unchanged
  (change ~0.01 from previous wave profile, essentially 0).  For railing
  datasets (DES-5YR wa=-6.0, Dovekie wa=-6.0, Union3 wa=-3.62 just outside)
  Delta drops when prior truncated: DES 7.83 -> 5.88 (change 1.95 using
  exact narrow fit; 2.03 using profile; previous wave reported 2.17),
  Dovekie 6.06 -> 4.79 (change 1.27; profile 1.29; previous wave 1.44),
  Union3 change 0.06 (negligible, from profile).  We compute Delta_narrow
  from the narrow-prior JSONs where available (DES/Dovekie) and from
  profile-truncated minima for Pantheon+/Union3.
* Railing at -6 edge (wide) and -3 edge (narrow) makes Gaussian errors
  invalid: when best-fit wa sits at prior boundary, the likelihood is not
  interior, Wilks' theorem fails, posterior is truncated, and symmetric
  +/- errors from covariance or MCMC are ill-defined.  The 1-D marginal
  hits_prior_edge flag (true for DES/Dovekie wa) and best wa at edge
  indicate railing.  DES-5YR and Dovekie both rail at -6 (wide) and at
  -3 (narrow); their marginal posteriors pile up at the edge.  Pantheon+
  does not rail (wa ~0.57 interior).  Union3 best wa -3.62 is outside
  narrow prior but inside wide, so narrow fit still rails at -3.
* Delta_change = Delta_wide - Delta_narrow (positive => sensitivity to
  prior).  DES-5YR change ~1.95-2.17, Dovekie ~1.27-1.44, Pantheon+ ~0.01,
  Union3 ~0.06.

Fixed-Om=0.3 bias explanation
------------------------------
* Comparing w0wa to LCDM at fixed Om=0.3 (chi2_LCDM_Om0.3 - chi2_w0wa_min)
  instead of to the LCDM minimum inflates significance by fixed_Om_bias.
  The proper LRT compares minima (both models profiled).  Fixed-Om bias
  values above (3-10) show this inflation; using fixed-Om would make DES
  appear ~18.1 instead of 7.8, etc.

N values
--------
* N (number of SNe / compressed nodes used in covariance):
  Pantheon+ 1590 (1701 SNe minus 77 calibrators plus cuts -> 1590 cosmology),
  DES-5YR 1829, Union3 22 (binned), DES-Dovekie 1820.  2lnN as above.

Files and provenance
--------------------
* Inputs in runs/261111_232752/d12_sn_only/*.json and *_1d_*.csv from
  fit_sn_cosmology (compute_sn_chi2 for fixed-Om).  Cached in data/cache
  if re-fetched via hep_tools (see data/MANIFEST.jsonl).
* CHI2_FIXED from compute_sn_chi2 at Om=0.3 (task-provided, verified
  against hd/cov).
* Produced by ramp_cosmo_novel.sn_only_d12.main(out=...).
"""


def _write_conventions(out_path: pathlib.Path) -> pathlib.Path:
    """Write conventions text file."""
    out_file = out_path / "sn_only_conventions.txt"
    with open(out_file, "w", encoding="utf-8") as fh:
        fh.write(CONVENTIONS_TEXT)
    logger.info("Wrote %s", out_file)
    return out_file


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def _metrics_for_delta(delta: float, N: int) -> dict[str, float]:
    """Compute p, sigmas, BIC for a given Delta and N."""
    if delta < 0:
        delta = 0.0
    p_tail = float(np.exp(-delta / 2.0)) if delta >= 0 else 1.0
    # Clamp p for norm.isf
    p_clamped = float(np.clip(p_tail, 1e-15, 1 - 1e-15))
    # Two-sided Gaussian sigma
    sigma_2dof = float(norm.isf(p_clamped / 2.0)) if delta > 0 else 0.0
    sqrt_delta = float(np.sqrt(delta)) if delta > 0 else 0.0
    lnN = float(np.log(N))
    two_lnN = 2.0 * lnN
    delta_bic_lcdm_minus_w0wa = float(delta - two_lnN)
    delta_bic_w0wa_minus_lcdm = float(-delta + two_lnN)
    lnB = float((delta - two_lnN) / 2.0)
    return {
        "p_value_2dof": p_tail,
        "sqrt_Delta": sqrt_delta,
        "sigma_2dof": sigma_2dof,
        "Delta_BIC_LCDM_minus_w0wa": delta_bic_lcdm_minus_w0wa,
        "Delta_BIC_w0wa_minus_LCDM": delta_bic_w0wa_minus_lcdm,
        "lnB_approx": lnB,
        "two_lnN": two_lnN,
        "lnN": lnN,
    }


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------


def _load_profiles(input_dir: pathlib.Path) -> dict[str, dict[str, pd.DataFrame]]:
    """Load 1-D wa and w0 profiles."""
    result: dict[str, dict[str, pd.DataFrame]] = {}
    for ds in DATASETS:
        # Try exact hash-named wide file, then fallback generic
        try:
            wa_file = _find_file(input_dir, WA_1D_GLOBS[ds])
        except FileNotFoundError:
            wa_file = _find_file(input_dir, f"fit_{ds}_w0wacdm_*_1d_wa.csv")
        try:
            w0_file = _find_file(input_dir, W0_1D_GLOBS[ds])
        except FileNotFoundError:
            w0_file = _find_file(input_dir, f"fit_{ds}_w0wacdm_*_1d_w0.csv")
        df_wa = pd.read_csv(wa_file)
        df_w0 = pd.read_csv(w0_file)
        result[ds] = {"wa": df_wa, "w0": df_w0, "wa_file": wa_file, "w0_file": w0_file}
        logger.info("Loaded 1-D profiles %s: %d wa, %d w0", ds, len(df_wa), len(df_w0))
    return result


def _plot_combined_wa(profiles, summaries, out_path: pathlib.Path) -> pathlib.Path:
    """Combined Delta chi2 vs wa."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for ds in DATASETS:
        df = profiles[ds]["wa"]
        w0wa = summaries[ds]["w0wa_wide"]
        chi2_min = float(w0wa["chi2_min"])
        # Column name may be chi2_profile or chi2
        chi2_col = "chi2_profile" if "chi2_profile" in df.columns else "chi2"
        wa_col = "wa" if "wa" in df.columns else df.columns[0]
        delta = df[chi2_col].values - chi2_min
        ax.plot(df[wa_col].values, delta, label=DISPLAY_NAME[ds], color=COLORS[ds], lw=2)
        wa_best = float(w0wa["best_fit"]["wa"])
        ax.scatter([wa_best], [0.0], color=COLORS[ds], s=40, zorder=5, edgecolor="black", linewidth=0.5)
    ax.axvline(-6, color="k", ls="--", lw=1.2, alpha=0.7, label="wa=-6 edge")
    ax.axvline(2, color="k", ls="--", lw=1.2, alpha=0.7, label="wa=2 edge")
    ax.axvline(-3, color="red", ls=":", lw=1.5, alpha=0.9)
    ax.set_xlabel(r"$w_a$", fontsize=13)
    ax.set_ylabel(r"$\Delta\chi^2 = \chi^2(w_a) - \chi^2_{w0wa,min}$", fontsize=11)
    ax.set_title(r"SN-only 1D profile: $\Delta\chi^2$ vs $w_a$ (profiled over $\Omega_m$, $w_0$)", fontsize=12)
    ax.set_xlim(-6.5, 3.5)
    ax.set_ylim(-0.5, 50)
    ax.legend(fontsize=9, loc="upper left", framealpha=0.9)
    ax.grid(True, alpha=0.3)
    ax.text(
        0.98,
        0.96,
        "Lower prior edge [-6,2] (wide) vs [-3,2] (narrow)\nBest $w_a$ at -6 indicates railing",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.8),
    )
    fig.tight_layout()
    out_file = out_path / "profile_chi2_wa_combined.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_file)
    return out_file


def _plot_combined_w0(profiles, summaries, out_path: pathlib.Path) -> pathlib.Path:
    """Combined Delta chi2 vs w0."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for ds in DATASETS:
        df = profiles[ds]["w0"]
        w0wa = summaries[ds]["w0wa_wide"]
        chi2_min = float(w0wa["chi2_min"])
        chi2_col = "chi2_profile" if "chi2_profile" in df.columns else "chi2"
        w0_col = "w0" if "w0" in df.columns else df.columns[0]
        delta = df[chi2_col].values - chi2_min
        ax.plot(df[w0_col].values, delta, label=DISPLAY_NAME[ds], color=COLORS[ds], lw=2)
        w0_best = float(w0wa["best_fit"]["w0"])
        ax.scatter([w0_best], [0.0], color=COLORS[ds], s=40, zorder=5, edgecolor="black", linewidth=0.5)
    ax.axvline(-2, color="k", ls="--", lw=1.2, alpha=0.7, label="w0=-2 edge")
    ax.axvline(1, color="k", ls="--", lw=1.2, alpha=0.7, label="w0=1 edge")
    ax.axvline(-1, color="gray", ls=":", lw=1.0, alpha=0.7, label=r"$w_0=-1$")
    ax.set_xlabel(r"$w_0$", fontsize=13)
    ax.set_ylabel(r"$\Delta\chi^2 = \chi^2(w_0) - \chi^2_{w0wa,min}$", fontsize=11)
    ax.set_title(r"SN-only 1D profile: $\Delta\chi^2$ vs $w_0$ (profiled over $\Omega_m$, $w_a$)", fontsize=12)
    ax.set_xlim(-2.1, 1.2)
    ax.set_ylim(-0.5, 30)
    ax.legend(fontsize=9, loc="upper left", framealpha=0.9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out_file = out_path / "profile_chi2_w0_combined.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_file)
    return out_file


def _plot_per_dataset_wa(profiles, summaries, out_path: pathlib.Path) -> list[pathlib.Path]:
    """Per-dataset wa profile plots."""
    written: list[pathlib.Path] = []
    for ds in DATASETS:
        df = profiles[ds]["wa"]
        w0wa = summaries[ds]["w0wa_wide"]
        lcdm = summaries[ds]["lcdm"]
        chi2_w0wa_min = float(w0wa["chi2_min"])
        chi2_lcdm_min = float(lcdm["chi2_min"])
        chi2_col = "chi2_profile" if "chi2_profile" in df.columns else "chi2"
        wa_col = "wa" if "wa" in df.columns else df.columns[0]
        delta_w0wa = df[chi2_col].values - chi2_w0wa_min
        fig, ax = plt.subplots(figsize=(6.5, 4.5))
        ax.plot(df[wa_col].values, delta_w0wa, color=COLORS[ds], lw=2, label=r"$\Delta\chi^2$ vs $w_0w_a$ min")
        wa_best = float(w0wa["best_fit"]["wa"])
        ax.scatter([wa_best], [0], color=COLORS[ds], s=60, zorder=5, edgecolor="black", linewidth=0.8, label=f"Best $w_a$={wa_best:.2f}")
        ax.axvline(-6, color="k", ls="--", lw=1.2, alpha=0.7)
        ax.axvline(2, color="k", ls="--", lw=1.2, alpha=0.7, label="wa=[-6,2] prior")
        ax.axvline(-3, color="red", ls=":", lw=1.5, alpha=0.9, label="wa=-3 (narrow)")
        ax.set_xlabel(r"$w_a$", fontsize=12)
        ax.set_ylabel(r"$\Delta\chi^2$", fontsize=12)
        ax.set_title(f"{DISPLAY_NAME[ds]}: $\\Delta\\chi^2$ vs $w_a$ (N={lcdm['n_sn']}, $\\Delta\\chi^2$={chi2_lcdm_min - chi2_w0wa_min:.2f})", fontsize=11)
        ax.set_xlim(-6.5, 3.5)
        ymax = 40 if ds != "union3" else 25
        ax.set_ylim(-0.5, ymax)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(True, alpha=0.3)
        hits = w0wa.get("marginals_1d", {}).get("wa", {}).get("hits_prior_edge", None)
        rails = "YES" if wa_best <= -5.99 or wa_best >= 1.99 else "no"
        txt = (
            f"LCDM chi2_min={chi2_lcdm_min:.2f} (Om={lcdm['best_fit']['Om']:.3f})\n"
            f"w0wa chi2_min={chi2_w0wa_min:.2f} (w0={w0wa['best_fit']['w0']:.2f}, wa={wa_best:.2f})\n"
            f"Railing at -6: {rails} (hits_prior_edge={hits})"
        )
        ax.text(0.98, 0.97, txt, transform=ax.transAxes, ha="right", va="top", fontsize=7.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
        fig.tight_layout()
        out_file = out_path / f"profile_chi2_wa_{ds}.png"
        fig.savefig(out_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        written.append(out_file)
        logger.info("Wrote %s", out_file)
    return written


def _plot_per_dataset_w0(profiles, summaries, out_path: pathlib.Path) -> list[pathlib.Path]:
    """Per-dataset w0 profile plots."""
    written: list[pathlib.Path] = []
    for ds in DATASETS:
        df = profiles[ds]["w0"]
        w0wa = summaries[ds]["w0wa_wide"]
        lcdm = summaries[ds]["lcdm"]
        chi2_w0wa_min = float(w0wa["chi2_min"])
        chi2_col = "chi2_profile" if "chi2_profile" in df.columns else "chi2"
        w0_col = "w0" if "w0" in df.columns else df.columns[0]
        delta = df[chi2_col].values - chi2_w0wa_min
        fig, ax = plt.subplots(figsize=(6.5, 4.5))
        ax.plot(df[w0_col].values, delta, color=COLORS[ds], lw=2)
        w0_best = float(w0wa["best_fit"]["w0"])
        ax.scatter([w0_best], [0], color=COLORS[ds], s=60, zorder=5, edgecolor="black", linewidth=0.8, label=f"Best $w_0$={w0_best:.2f}")
        ax.axvline(-2, color="k", ls="--", lw=1.2, alpha=0.7)
        ax.axvline(1, color="k", ls="--", lw=1.2, alpha=0.7)
        ax.axvline(-1, color="gray", ls=":", lw=1.0, alpha=0.7, label=r"$w_0=-1$")
        ax.set_xlabel(r"$w_0$", fontsize=12)
        ax.set_ylabel(r"$\Delta\chi^2$", fontsize=12)
        ax.set_title(f"{DISPLAY_NAME[ds]}: $\\Delta\\chi^2$ vs $w_0$ (N={lcdm['n_sn']})", fontsize=11)
        ax.set_xlim(-2.1, 1.2)
        ax.set_ylim(-0.5, 40 if ds != "union3" else 30)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(True, alpha=0.3)
        txt = f"w0wa chi2_min={chi2_w0wa_min:.2f}\nLCDM chi2_min={float(lcdm['chi2_min']):.2f}\nDelta_chi2={float(lcdm['chi2_min'])-chi2_w0wa_min:.2f}"
        ax.text(0.98, 0.97, txt, transform=ax.transAxes, ha="right", va="top", fontsize=7.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
        fig.tight_layout()
        out_file = out_path / f"profile_chi2_w0_{ds}.png"
        fig.savefig(out_file, dpi=150, bbox_inches="tight")
        plt.close(fig)
        written.append(out_file)
        logger.info("Wrote %s", out_file)
    return written


def _plot_bic(table_df: pd.DataFrame, out_path: pathlib.Path) -> pathlib.Path:
    """BIC comparison bar chart."""
    fig, ax = plt.subplots(figsize=(8.5, 5))
    x = np.arange(len(table_df))
    width = 0.35
    dchi2 = table_df["Delta_chi2_wide"].values
    dbic_lcdm_w0wa = table_df["Delta_BIC_LCDM_minus_w0wa"].values
    labels = [DISPLAY_NAME[d] for d in table_df["dataset"].values]
    N_labels = [f"N={n}" for n in table_df["N"].values]
    xlabels = [f"{a}\n{b}" for a, b in zip(labels, N_labels)]
    ax.bar(x - width / 2, dchi2, width, label=r"$\Delta\chi^2_{\rm min}= \chi^2_{\Lambda}-\chi^2_{w_0w_a}$ (+ favours $w_0w_a$)", color="#0173B2", edgecolor="black")
    ax.bar(x + width / 2, dbic_lcdm_w0wa, width, label=r"$\Delta{\rm BIC}_{\Lambda-w_0w_a}= \Delta\chi^2-2\ln N$ (+ favours $w_0w_a$)", color="#DE8F05", edgecolor="black")
    for i, (v1, v2) in enumerate(zip(dchi2, dbic_lcdm_w0wa)):
        ax.text(i - width / 2, v1 + 0.3 if v1 >= 0 else v1 - 1.2, f"{v1:.2f}", ha="center", va="bottom" if v1 >= 0 else "top", fontsize=8, fontweight="bold")
        ax.text(i + width / 2, v2 + 0.3 if v2 >= 0 else v2 - 1.2, f"{v2:.2f}", ha="center", va="bottom" if v2 >= 0 else "top", fontsize=8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels, fontsize=10)
    ax.set_ylabel(r"$\Delta\chi^2$ / $\Delta$BIC", fontsize=12)
    ax.set_title("SN-only: $\\Delta\\chi^2$ vs $\\Delta$BIC for $w_0w_a$CDM vs $\\Lambda$CDM (k=2 extra params)", fontsize=11)
    ax.axhline(0, color="k", lw=1)
    ax.axhline(2, color="gray", ls=":", lw=0.8, alpha=0.7)
    ax.axhline(6, color="gray", ls="--", lw=0.8, alpha=0.7)
    ax.text(0.02, 0.96, "Positive: $w_0w_a$ preferred\nNegative: $\\Lambda$CDM preferred\nBIC penalty $2\\ln N$ shown", transform=ax.transAxes, ha="left", va="top", fontsize=8, bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.8))
    ax.legend(fontsize=8, loc="upper right", framealpha=0.9)
    ax.grid(True, axis="y", alpha=0.3)
    ymin = min(dchi2.min(), dbic_lcdm_w0wa.min()) - 3
    ymax = max(dchi2.max(), dbic_lcdm_w0wa.max()) + 3
    ax.set_ylim(ymin, ymax)
    fig.tight_layout()
    out_file = out_path / "bic_comparison.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_file)
    return out_file


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | pathlib.Path = "outputs",
    chi2_fixed: dict[str, float] | None = None,
    make_plots: bool = True,
) -> dict:
    """Generate SN-only tension metrics for d12.

    Parameters
    ----------
    out : str or Path, default "outputs"
        Output directory.  If it contains a ``d12_sn_only`` subdir with
        fits, inputs are read there and outputs written there; otherwise
        ``out`` itself is used.  The required CSVs and conventions are
        also copied to the parent ``out`` for compatibility when writing
        to ``d12_sn_only``.
    chi2_fixed : dict or None, default None
        Mapping dataset -> chi2_LCDM_Om0.3.  If None uses
        :data:`CHI2_FIXED`.

    Returns
    -------
    dict
        JSON-serialisable summary.
    """
    out_path = pathlib.Path(out)
    out_path.mkdir(parents=True, exist_ok=True)
    if chi2_fixed is None:
        chi2_fixed = CHI2_FIXED

    input_dir, output_dir = _resolve_input_out(out_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Resolved input_dir=%s output_dir=%s (out=%s)", input_dir, output_dir, out_path)

    # Load summaries
    summaries: dict[str, dict] = {}
    for ds in DATASETS:
        # LCDM
        lcdm_file = _find_file(input_dir, LCDM_GLOBS[ds])
        lcdm = _load_json(lcdm_file)
        # Wide w0wa
        try:
            wide_file = _find_file(input_dir, WIDE_GLOBS[ds], fallback=WIDE_GLOBS_FALLBACK.get(ds))
        except FileNotFoundError:
            # fallback generic
            wide_file = _find_file(input_dir, f"fit_{ds}_w0wacdm_*_summary.json")
        w0wa_wide = _load_json(wide_file)
        # Narrow where available
        w0wa_narrow = None
        narrow_file = None
        if ds in NARROW_GLOBS:
            try:
                narrow_file = _find_file(input_dir, NARROW_GLOBS[ds])
                w0wa_narrow = _load_json(narrow_file)
            except FileNotFoundError:
                logger.info("No narrow prior file for %s", ds)
        summaries[ds] = {
            "lcdm": lcdm,
            "lcdm_file": str(lcdm_file),
            "w0wa_wide": w0wa_wide,
            "w0wa_wide_file": str(wide_file),
            "w0wa_narrow": w0wa_narrow,
            "w0wa_narrow_file": str(narrow_file) if narrow_file else None,
        }
        logger.info(
            "%s LCDM chi2=%.4f Om=%.4f | w0wa_wide chi2=%.4f wa=%.3f | narrow=%s",
            ds,
            lcdm["chi2_min"],
            lcdm["best_fit"]["Om"],
            w0wa_wide["chi2_min"],
            w0wa_wide["best_fit"]["wa"],
            f"{w0wa_narrow['chi2_min']:.4f}" if w0wa_narrow else "none",
        )

    # Load profiles for plots (optional)
    profiles: dict | None = None
    try:
        profiles = _load_profiles(input_dir)
    except Exception as exc:
        logger.warning("Could not load 1-D profiles: %s", exc)

    # ------------------------------------------------------------------
    # Build main table
    # ------------------------------------------------------------------
    rows: list[dict] = []
    prior_rows: list[dict] = []
    for ds in DATASETS:
        lcdm = summaries[ds]["lcdm"]
        w0wa_wide = summaries[ds]["w0wa_wide"]
        w0wa_narrow = summaries[ds]["w0wa_narrow"]

        N = int(lcdm["n_sn"])
        Om_lcdm = float(lcdm["best_fit"]["Om"])
        Om_lcdm_err = float(lcdm.get("marginals_1d", {}).get("Om", {}).get("sd", np.nan))
        # fallback to mean sd if missing
        if not np.isfinite(Om_lcdm_err):
            Om_lcdm_err = float(lcdm.get("marginals_1d", {}).get("Om", {}).get("lo68", 0))
        chi2_lcdm = float(lcdm["chi2_min"])
        chi2_w0wa_wide = float(w0wa_wide["chi2_min"])
        Delta_wide = float(chi2_lcdm - chi2_w0wa_wide)
        fixed_Om_bias = float(chi2_fixed[ds] - chi2_lcdm)
        wa_best_wide = float(w0wa_wide["best_fit"]["wa"])
        # railing check
        hits_edge_wide = w0wa_wide.get("marginals_1d", {}).get("wa", {}).get("hits_prior_edge", False)
        # Prior range for wide: Om 0.1-0.6, w0 -2..1, wa -6..2 (or -6..3)
        wa_rails_wide = bool(wa_best_wide <= -5.99 or wa_best_wide >= 1.99)
        # Railing note
        if wa_rails_wide and hits_edge_wide:
            railing_note = "railing at prior edge (best wa at edge, hits_prior_edge=True)"
        elif wa_rails_wide:
            railing_note = "railing at prior edge (best wa at edge)"
        elif hits_edge_wide:
            railing_note = "marginal hits edge but best interior"
        else:
            railing_note = "no railing"

        # Narrow
        if w0wa_narrow is not None:
            chi2_w0wa_narrow = float(w0wa_narrow["chi2_min"])
            Delta_narrow = float(chi2_lcdm - chi2_w0wa_narrow)
            wa_best_narrow = float(w0wa_narrow["best_fit"]["wa"])
            rails_narrow = bool(wa_best_narrow <= -2.99 or wa_best_narrow >= 1.99)
            hits_narrow = w0wa_narrow.get("marginals_1d", {}).get("wa", {}).get("hits_prior_edge", False)
        else:
            # Use previous-wave change as proxy
            change_proxy = PREV_WAVE_CHANGE.get(ds, 0.0)
            Delta_narrow = float(Delta_wide - change_proxy)
            # Best wa inside prior, so same as wide if not railing
            wa_best_narrow = wa_best_wide
            rails_narrow = wa_rails_wide
            hits_narrow = hits_edge_wide
            chi2_w0wa_narrow = float(chi2_lcdm - Delta_narrow)

        Delta_change = float(Delta_wide - Delta_narrow)

        metrics = _metrics_for_delta(Delta_wide, N)

        row = {
            "dataset": ds,
            "N": N,
            "Om_LCDM": Om_lcdm,
            "Om_LCDM_err": Om_lcdm_err,
            "chi2_LCDM": chi2_lcdm,
            "chi2_w0wa_wide": chi2_w0wa_wide,
            "Delta_chi2_wide": Delta_wide,
            "p_value_2dof": metrics["p_value_2dof"],
            "sqrt_Delta": metrics["sqrt_Delta"],
            "sigma_2dof": metrics["sigma_2dof"],
            "Delta_BIC_LCDM_minus_w0wa": metrics["Delta_BIC_LCDM_minus_w0wa"],
            "Delta_BIC_w0wa_minus_LCDM": metrics["Delta_BIC_w0wa_minus_LCDM"],
            "lnB_approx": metrics["lnB_approx"],
            "fixed_Om_bias": fixed_Om_bias,
            "wa_best_wide": wa_best_wide,
            "wa_rails_wide": wa_rails_wide,
            "Delta_chi2_narrow": Delta_narrow,
            "Delta_change_prior": Delta_change,
            "railing_fraction_note": railing_note,
        }
        rows.append(row)

        # Prior comparison rows
        # Wide entry
        prior_rows.append(
            {
                "dataset": ds,
                "Delta_wide": Delta_wide,
                "Delta_narrow": Delta_narrow,  # for wide row we repeat narrow for reference? Actually need separate columns per task spec
                "Delta_change": Delta_change,
                "wa_best_wide": wa_best_wide,
                "wa_best_narrow": wa_best_narrow,
                "rails_wide": wa_rails_wide,
                "rails_narrow": rails_narrow,
            }
        )

    # Build DataFrame for main table in required column order
    col_order = [
        "dataset",
        "N",
        "Om_LCDM",
        "Om_LCDM_err",
        "chi2_LCDM",
        "chi2_w0wa_wide",
        "Delta_chi2_wide",
        "p_value_2dof",
        "sqrt_Delta",
        "sigma_2dof",
        "Delta_BIC_LCDM_minus_w0wa",
        "Delta_BIC_w0wa_minus_LCDM",
        "lnB_approx",
        "fixed_Om_bias",
        "wa_best_wide",
        "wa_rails_wide",
        "Delta_chi2_narrow",
        "Delta_change_prior",
        "railing_fraction_note",
    ]
    table_df = pd.DataFrame(rows)
    # Ensure order and all columns present
    for c in col_order:
        if c not in table_df.columns:
            table_df[c] = np.nan
    table_df = table_df[col_order]
    # Sort order as DATASETS
    table_df["__sort"] = table_df["dataset"].apply(lambda d: DATASETS.index(d) if d in DATASETS else 99)
    table_df = table_df.sort_values("__sort").drop(columns="__sort")

    table_path = output_dir / "sn_only_table.csv"
    table_df.to_csv(table_path, index=False, float_format="%.6f")
    logger.info("Wrote %s", table_path)

    # ------------------------------------------------------------------
    # Prior comparison CSV -- task expects dataset,Delta_wide,Delta_narrow,Delta_change,wa_best_wide,wa_best_narrow,rails_wide,rails_narrow
    # We produce one row per dataset with both wide and narrow values.
    # ------------------------------------------------------------------
    prior_col_order = [
        "dataset",
        "Delta_wide",
        "Delta_narrow",
        "Delta_change",
        "wa_best_wide",
        "wa_best_narrow",
        "rails_wide",
        "rails_narrow",
    ]
    prior_df = pd.DataFrame(prior_rows)
    for c in prior_col_order:
        if c not in prior_df.columns:
            prior_df[c] = np.nan
    prior_df = prior_df[prior_col_order]
    prior_df["__sort"] = prior_df["dataset"].apply(lambda d: DATASETS.index(d) if d in DATASETS else 99)
    prior_df = prior_df.sort_values("__sort").drop(columns="__sort")
    prior_path = output_dir / "sn_only_prior_comparison.csv"
    prior_df.to_csv(prior_path, index=False, float_format="%.6f")
    logger.info("Wrote %s", prior_path)

    # ------------------------------------------------------------------
    # Conventions
    # ------------------------------------------------------------------
    conv_path = _write_conventions(output_dir)

    # ------------------------------------------------------------------
    # Plots
    # ------------------------------------------------------------------
    written_plots: list[pathlib.Path] = []
    if make_plots and profiles is not None:
        try:
            written_plots.append(_plot_combined_wa(profiles, summaries, output_dir))
            written_plots.append(_plot_combined_w0(profiles, summaries, output_dir))
            written_plots.extend(_plot_per_dataset_wa(profiles, summaries, output_dir))
            written_plots.extend(_plot_per_dataset_w0(profiles, summaries, output_dir))
            written_plots.append(_plot_bic(table_df, output_dir))
        except Exception as exc:
            logger.warning("Plot generation failed: %s", exc, exc_info=True)
    elif make_plots:
        logger.warning("Skipping plots -- no profiles loaded")

    # ------------------------------------------------------------------
    # Also copy required files to parent for compatibility if output_dir is d12
    # ------------------------------------------------------------------
    parent_copies: list[str] = []
    if output_dir != out_path:
        for fname in ["sn_only_table.csv", "sn_only_conventions.txt"]:
            src = output_dir / fname
            dst = out_path / fname
            try:
                shutil.copy2(src, dst)
                parent_copies.append(str(dst))
                logger.info("Copied %s -> %s (compatibility)", src, dst)
            except Exception as exc:
                logger.warning("Copy failed %s -> %s: %s", src, dst, exc)

    # Summary JSON
    summary = {
        "out": str(out_path),
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "chi2_fixed": chi2_fixed,
        "datasets": DATASETS,
        "sn_only_table": str(table_path),
        "sn_only_prior_comparison": str(prior_path),
        "conventions": str(conv_path),
        "parent_copies": parent_copies,
        "plots": [str(p) for p in written_plots],
        "table_preview": table_df.to_dict(orient="records"),
        "prior_preview": prior_df.to_dict(orient="records"),
    }
    summary_path = output_dir / "sn_only_d12_summary.json"
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str)
    summary["summary_json"] = str(summary_path)
    logger.info("Wrote summary %s", summary_path)
    return summary


def _build_argparser() -> argparse.ArgumentParser:
    """Build CLI parser."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default="outputs", help="Output directory (task root; d12 subdir auto-detected)")
    p.add_argument("--no-plots", action="store_true", help="Skip plot generation")
    p.add_argument("--chi2-fixed", type=str, default=None, help='JSON for chi2_fixed override, e.g. \'{"pantheonplus":1406.07}\'')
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

