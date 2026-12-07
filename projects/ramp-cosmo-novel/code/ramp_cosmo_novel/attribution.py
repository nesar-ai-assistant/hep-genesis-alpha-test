"""
Attribution suite for joint SN+BAO+CMB w0waCDM fits.

Reuses cosmology and likelihood machinery from
``ramp_cosmo_novel.joint_sn_bao_cmb`` to quantify which data slices drive
(or weaken) the preference for w0waCDM over LCDM.  The suite runs entirely
from files already on disk (no separate fetch step) and is rerunnable with
``pip install -e .`` + ``python -m ramp_cosmo_novel.attribution --out <dir>``.

Inputs (resolved in ``--out`` then ``data/``)
----------------------------------------------
* ``cmb_prior_R_lA_ombh2_mean.csv``, ``_cov.csv``, ``_cov_inv.csv`` :
  Planck 2018 compressed prior (R, l_A, omega_b h2) mean + covariance from
  Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing, 25225 samples, via
  ``ramp_cosmo_novel.cmb_compressed_prior``.  Copies live in
  ``runs/261111_232752/``.
* ``<sample>_hd.csv`` + ``<sample>_cov.npy`` for samples
  ``pantheonplus``, ``des5yr``, ``union3``, ``des_dovekie`` : SN Hubble
  diagrams and full stat+sys covariances, as used by
  ``ramp_cosmo_novel.joint_sn_bao_cmb``.  Looked up in ``--out`` (and
  subdirs ``d07_joint_sn_bao``, ``d10_joint_sn_bao``, ``d12_sn_only``;
  fallback ``code/data/``; as last resort via ``hep_tools.fetch_sn_sample``).
* ``bao_desi_dr2.csv`` + ``bao_desi_dr2_cov.csv`` (or ``.npy``) :
  DESI DR2 BAO (13 points, DV/DM/DH over r_s), likewise in ``--out`` or
  ``data/`` or via ``hep_tools.fetch_bao_measurements``.

Method
------
* Cosmology: flat w0waCDM with CPL ``w(a)=w0+wa(1-a)``, identical
  ``E(z)``, ``z_star`` (Hu & Sugiyama 1996), ``z_drag``
  (Eisenstein & Hu 1998), and CMB distance integrals
  (``R``, ``l_A``) computed via ``scipy.integrate.quad`` -- all imported
  from ``joint_sn_bao_cmb`` so results are bit-consistent.
* Likelihood: SN chi2 analytically marginalised over the global offset
  (distance modulus zero-point / M/H0 degeneracy), BAO chi2 with correct
  ``observable`` mapping (DV/DM/DH over r_s, analytic marginalisation over
  ``H0*r_d`` absorbed because ``r_d`` cancels in the integral ratio
  ``I_z/I_d`` etc. and no extra ``H0`` factor remains beyond the offset),
  CMB chi2 Gaussian in (R, l_A, omega_b h2).  Sum gives the joint chi2.
* Optimisation: for each variant a coarse grid
  Om in [0.15,0.55] (20 pts) x w0 in [-2.0,0.5] (15 pts) x wa in [-6,2]
  (15 pts, 4500 evaluations) finds the global basin; the best grid point
  seeds a ``scipy.optimize.minimize`` Nelder-Mead refinement.  LCDM is
  fitted on an Om-only grid (same Om range, w0=-1, wa=0) with the same
  refinement.  Delta chi2 = chi2_LCDM - chi2_w0wa, sigma = sqrt(Delta)
  (>0 convention), p = 1 - chi2.cdf(Delta, 2) (2 dof for w0,wa).
* Variants:

  1. Baseline: the four SN compilations paired with full BAO+CMB.
  2. SN z_min cuts: DES-SN5YR and Pantheon+ sliced at z > 0.023, 0.05, 0.10
     (HD rows below the cut dropped, covariance sliced correspondingly).
  3. BAO drops: LRG1 (z~0.51, 2 points), LRG2 (z~0.706, 2 points), and both
     (4 points) removed from the DESI DR2 vector/covariance.  Evaluated
     with the DES-5YR SN baseline (strongest Delta chi2) as the SN anchor;
     Pantheon+ BAO-drop variants are also reported for completeness.
  4. Calibration: DES-SN5YR vs Dovekie in the baseline set (already ranked).

Outputs (to ``--out``)
----------------------
* ``attribution_table.csv`` : one row per variant with fit results.
* ``attribution_ranked.txt`` : human-readable ranking by Delta chi2 and by
  shift relative to parent baseline.
* ``attribution_contour_baseline_vs_top.png`` : w0-wa contours at Delta
  2.30/6.17 (68%/95% for 2 dof) comparing the strongest baseline (DES-5YR
  SN+BAO+CMB) with the variant that most weakens the w0wa preference.
* ``attribution_summary.json`` : machine-readable summary of all variants.

Example
-------
::

    pip install -e .
    python -m ramp_cosmo_novel.attribution --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752

References
----------
* Planck 2018 VI cosmological parameters
* DESI Collaboration 2025 (2503.14738)
* Chen et al. 2019 JCAP 02(2019)028 for CMB distance prior
* Brout et al. 2022 (Pantheon+), DES Collaboration 2024 (DES-5YR),
  Rubin et al. 2023 (Union3), Brout et al. 2024 (Dovekie)

The heavy-computation shape is preserved: the module does not call
``hep_tools`` inside hot loops (at most a handful of fallback fetches if
inputs are missing); inputs are assumed to be on disk and all outputs are
written to the directory given as ``--out``.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize, stats

logger = logging.getLogger(__name__)

# Import cosmology + likelihood helpers from the joint module so we stay
# consistent with the published joint fit.  Fallback imports are handled
# gracefully if the module is not yet installed.
try:
    from ramp_cosmo_novel.joint_sn_bao_cmb import (
        E_z,
        E_z_vec,
        bao_chi2,
        cmb_chi2,
        compute_integrals,
        load_bao_data,
        load_cmb_prior,
        load_sn_data,
        sn_chi2,
        validate_cosmology,
    )
except Exception:  # pragma: no cover
    from joint_sn_bao_cmb import (  # type: ignore[no-redef]
        E_z,
        E_z_vec,
        bao_chi2,
        cmb_chi2,
        compute_integrals,
        load_bao_data,
        load_cmb_prior,
        load_sn_data,
        sn_chi2,
        validate_cosmology,
    )

# ---------------------------------------------------------------------------
# Constants — grid definition mandated by the task
# ---------------------------------------------------------------------------

SAMPLES = ["pantheonplus", "des5yr", "union3", "des_dovekie"]
DISPLAY_NAME = {
    "pantheonplus": "Pantheon+",
    "des5yr": "DES-5YR",
    "union3": "Union3",
    "des_dovekie": "DES-Dovekie",
}
SAMPLE_COLOR = {
    "pantheonplus": "#0173B2",
    "des5yr": "#DE8F05",
    "union3": "#029E73",
    "des_dovekie": "#CC78BC",
}

# Grid mandated by task spec: Om [0.15,0.55] 20 pts, w0 [-2.0,0.5] 15 pts,
# wa [-6,2] 15 pts = 4500 pts per w0wa fit.
OM_GRID = np.linspace(0.15, 0.55, 20)
W0_GRID = np.linspace(-2.0, 0.5, 15)
WA_GRID = np.linspace(-6.0, 2.0, 15)
# LCDM Om-only grid (same Om range, finer for accuracy)
OM_LCDM_GRID = np.linspace(0.15, 0.55, 81)

# BAO LRG definitions from desi_dr2 file (13 points)
BAO_LRG1_Z = 0.51
BAO_LRG2_Z = 0.706

# SN z_min cuts (Pantheon+ and DES-5YR only)
ZMIN_CUTS = [0.023, 0.05, 0.10]

# Contour grid resolution
N_CONTOUR = 60


# ---------------------------------------------------------------------------
# Robust file resolution (handles subdirs and fallback to data/)
# ---------------------------------------------------------------------------


def _resolve_input(out_dir: Path, filename: str) -> Path | None:
    """Resolve an input file, checking out_dir, known subdirs, then package data/.

    Parameters
    ----------
    out_dir : Path
        Primary run directory (``--out``).
    filename : str
        Filename to locate.

    Returns
    -------
    Path or None
        Existing path if found, else None.
    """
    candidates: List[Path] = [
        out_dir / filename,
        out_dir / "d07_joint_sn_bao" / filename,
        out_dir / "d10_joint_sn_bao" / filename,
        out_dir / "d12_sn_only" / filename,
        Path(__file__).resolve().parents[1] / "data" / filename,
        Path(__file__).resolve().parents[1] / "data" / "cache" / filename,
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def _ensure_sn_available(name: str, out_dir: Path) -> Tuple[pd.DataFrame, np.ndarray]:
    """Load SN HD + cov, trying subdirs and optionally fetching via hep_tools.

    Parameters
    ----------
    name : str
        Sample name.
    out_dir : Path
        Run directory.

    Returns
    -------
    hd : DataFrame
    cov : ndarray
    """
    # Try direct load_sn_data first (it already checks out_dir and data/)
    try:
        hd, cov = load_sn_data(name, out_dir)
        return hd, cov
    except Exception as exc:
        logger.warning("load_sn_data failed for %s with out_dir=%s: %s", name, out_dir, exc)
    # Try explicit candidates
    for cand_dir in [out_dir, out_dir / "d07_joint_sn_bao", out_dir / "d10_joint_sn_bao", out_dir / "d12_sn_only"]:
        hd_path = cand_dir / f"{name}_hd.csv"
        cov_path = cand_dir / f"{name}_cov.npy"
        if hd_path.exists() and cov_path.exists():
            hd = pd.read_csv(hd_path)
            cov = np.load(cov_path)
            logger.info("Loaded %s from %s (%d rows)", name, cand_dir, len(hd))
            return hd, cov
    # Fallback package data/
    pkg_data = Path(__file__).resolve().parents[1] / "data"
    hd_path = pkg_data / f"{name}_hd.csv"
    cov_path = pkg_data / f"{name}_cov.npy"
    if hd_path.exists() and cov_path.exists():
        hd = pd.read_csv(hd_path)
        cov = np.load(cov_path)
        logger.info("Loaded %s from package data/ (%d rows)", name, len(hd))
        return hd, cov
    # Last resort: fetch via hep_tools (cached)
    try:
        from hep_tools import call as hep_call  # type: ignore

        # Map sample name to fetch_sn_sample dataset key
        dataset_map = {
            "pantheonplus": "pantheonplus",
            "des5yr": "des5yr",
            "union3": "union3",
            "des_dovekie": "des_dovekie",
        }
        ds = dataset_map.get(name)
        if ds:
            logger.info("Attempting hep_tools.fetch_sn_sample for %s", ds)
            res = hep_call("fetch_sn_sample", dataset=ds, output_dir=str(out_dir), cache="data/cache")
            # After fetch, files should be in out_dir
            hd_path2 = out_dir / f"{name}_hd.csv"
            cov_path2 = out_dir / f"{name}_cov.npy"
            if hd_path2.exists() and cov_path2.exists():
                hd = pd.read_csv(hd_path2)
                cov = np.load(cov_path2)
                logger.info("Fetched %s via hep_tools (%d rows) id=%s", name, len(hd), res.id)
                return hd, cov
    except Exception as exc:
        logger.warning("hep_tools fetch_sn_sample failed for %s: %s", name, exc)
    raise FileNotFoundError(f"SN HD/cov for {name} not found in {out_dir} or data/ and fetch failed.")


def _ensure_bao_available(out_dir: Path):
    """Load BAO, with fallback fetch.

    Parameters
    ----------
    out_dir : Path
        Run dir.

    Returns
    -------
    bao_df, bao_cov
    """
    try:
        bao_df, bao_cov = load_bao_data(out_dir)
        if bao_df is not None and len(bao_df) > 0:
            return bao_df, bao_cov
    except Exception as exc:
        logger.warning("load_bao_data failed: %s", exc)
    # Check explicit
    for cand in [out_dir / "bao_desi_dr2.csv", out_dir / "d07_joint_sn_bao" / "bao_desi_dr2.csv",
                 Path(__file__).resolve().parents[1] / "data" / "bao_desi_dr2.csv"]:
        if cand.exists():
            bao_df = pd.read_csv(cand)
            cov = None
            # Try cov
            for cov_cand in [cand.parent / "bao_desi_dr2_cov.csv", cand.parent / "bao_desi_dr2_cov.npy",
                             out_dir / "bao_desi_dr2_cov.csv", out_dir / "bao_desi_dr2_cov.npy"]:
                if cov_cand.exists():
                    if cov_cand.suffix == ".npy":
                        cov = np.load(cov_cand)
                    else:
                        try:
                            cov = pd.read_csv(cov_cand, header=None).values.astype(float)
                        except Exception:
                            cov = np.loadtxt(cov_cand, delimiter=",")
                    break
            logger.info("Loaded BAO from %s cov %s", cand, cov.shape if cov is not None else None)
            return bao_df, cov
    try:
        from hep_tools import call as hep_call  # type: ignore

        logger.info("Attempting hep_tools.fetch_bao_measurements")
        res = hep_call("fetch_bao_measurements", dataset="desi_dr2", output_dir=str(out_dir), cache="data/cache")
        bao_df, bao_cov = load_bao_data(out_dir)
        logger.info("Fetched BAO via hep_tools id=%s", res.id)
        return bao_df, bao_cov
    except Exception as exc:
        logger.warning("hep_tools fetch_bao_measurements failed: %s", exc)
    raise FileNotFoundError(f"BAO data not found in {out_dir} or data/")


def _ensure_cmb_available(out_dir: Path):
    """Load CMB prior, with error if missing.

    Parameters
    ----------
    out_dir : Path
        Run dir.

    Returns
    -------
    mu, Cinv
    """
    try:
        mu, cinv = load_cmb_prior(out_dir)
        return mu, cinv
    except Exception as exc:
        logger.warning("load_cmb_prior with out_dir failed: %s", exc)
    # Try explicit file reads
    mean_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_mean.csv")
    inv_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_cov_inv.csv")
    cov_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_cov.csv")
    if mean_path and (inv_path or cov_path):
        # Use load_cmb_prior with resolved dir
        resolved_dir = mean_path.parent
        mu, cinv = load_cmb_prior(resolved_dir)
        return mu, cinv
    raise FileNotFoundError(f"CMB prior not found in {out_dir}")


# ---------------------------------------------------------------------------
# Fitting helpers
# ---------------------------------------------------------------------------


def _prepare_sn_arrays(hd: pd.DataFrame):
    """Extract z, mu, N from HD DataFrame.

    Parameters
    ----------
    hd : DataFrame
        SN Hubble diagram with columns z, mu.

    Returns
    -------
    z_arr, mu_obs, N
    """
    z_col = "z" if "z" in hd.columns else hd.columns[2]
    mu_col = "mu" if "mu" in hd.columns else "mu"
    z_arr = hd[z_col].values.astype(float)
    mu_obs = hd[mu_col].values.astype(float)
    return z_arr, mu_obs, len(z_arr)


def _joint_chi2(
    Om: float,
    w0: float,
    wa: float,
    hd: pd.DataFrame,
    cov_inv: np.ndarray,
    z_arr: np.ndarray,
    mu_obs: np.ndarray,
    u_vec: np.ndarray,
    bao_df: pd.DataFrame,
    bao_cinv: np.ndarray | None,
    mu_cmb: np.ndarray,
    Cinv_cmb: np.ndarray,
) -> float:
    """Sum SN + BAO + CMB chi2 for one cosmology.

    Parameters
    ----------
    Om, w0, wa : float
        Cosmology.
    hd, cov_inv, z_arr, mu_obs, u_vec : SN data
    bao_df, bao_cinv : BAO
    mu_cmb, Cinv_cmb : CMB prior

    Returns
    -------
    float
        Total chi2.
    """
    c_sn = sn_chi2(Om, w0, wa, hd, cov_inv, z_arr, mu_obs, u_vec)
    c_bao = bao_chi2(Om, w0, wa, bao_df, bao_cinv)
    c_cmb = cmb_chi2(Om, w0, wa, mu_cmb, Cinv_cmb)
    return float(c_sn + c_bao + c_cmb)


def fit_variant(
    label: str,
    hd: pd.DataFrame,
    cov: np.ndarray,
    bao_df: pd.DataFrame,
    bao_cov: np.ndarray | None,
    mu_cmb: np.ndarray,
    Cinv_cmb: np.ndarray,
    parent_label: str | None = None,
) -> Dict:
    """Fit LCDM and w0waCDM for one variant via grid + Nelder-Mead.

    Parameters
    ----------
    label : str
        Variant identifier (used in outputs).
    hd : DataFrame
        SN HD (already sliced if needed).
    cov : ndarray
        SN covariance (sliced to match hd).
    bao_df : DataFrame
        BAO measurements (sliced if dropping).
    bao_cov : ndarray or None
        BAO covariance (sliced).
    mu_cmb, Cinv_cmb : ndarray
        CMB prior.
    parent_label : str, optional
        Label of the parent baseline for delta tracking.

    Returns
    -------
    dict
        Fit results with keys variant, N_SN, N_BAO, chi2_LCDM, chi2_w0wa,
        Delta_chi2, p_value, sigma, Om_*, w0_best, wa_best, etc.
    """
    z_arr, mu_obs, N_SN = _prepare_sn_arrays(hd)
    N_BAO = len(bao_df)
    cov_inv = np.linalg.inv(cov)
    u_vec = np.ones(N_SN)
    if bao_cov is not None:
        bao_cinv = np.linalg.inv(bao_cov)
    else:
        bao_cinv = None

    # --- LCDM: grid over Om only ---
    best_L = 1e12
    best_Om_L = float(OM_LCDM_GRID[0])
    for Om in OM_LCDM_GRID:
        try:
            c = _joint_chi2(Om, -1.0, 0.0, hd, cov_inv, z_arr, mu_obs, u_vec, bao_df, bao_cinv, mu_cmb, Cinv_cmb)
            if c < best_L:
                best_L = float(c)
                best_Om_L = float(Om)
        except Exception:
            continue

    def chi2_lcdm_func(x):
        Om = float(x[0] if hasattr(x, "__len__") else x)
        if Om < 0.08 or Om > 0.65:
            return 1e10
        return _joint_chi2(Om, -1.0, 0.0, hd, cov_inv, z_arr, mu_obs, u_vec, bao_df, bao_cinv, mu_cmb, Cinv_cmb)

    res_L = optimize.minimize(chi2_lcdm_func, [best_Om_L], method="Nelder-Mead", options={"maxiter": 400, "xatol": 1e-5, "fatol": 1e-4})
    Om_LCDM = float(res_L.x[0])
    chi2_LCDM = float(res_L.fun)
    # Fallback if optimize failed to improve
    if not np.isfinite(chi2_LCDM) or chi2_LCDM > best_L + 10:
        Om_LCDM = best_Om_L
        chi2_LCDM = best_L

    # --- w0wa: grid 20 x 15 x 15 = 4500 ---
    best_W = 1e12
    best_tup = None
    for Om in OM_GRID:
        for w0 in W0_GRID:
            for wa in WA_GRID:
                try:
                    c = _joint_chi2(Om, w0, wa, hd, cov_inv, z_arr, mu_obs, u_vec, bao_df, bao_cinv, mu_cmb, Cinv_cmb)
                    if c < best_W:
                        best_W = float(c)
                        best_tup = (float(Om), float(w0), float(wa))
                except Exception:
                    continue
    assert best_tup is not None, f"No valid w0wa grid point for {label}"

    def chi2_w0wa_func(x):
        Om, w0, wa = x
        if Om < 0.08 or Om > 0.65 or w0 < -3.0 or w0 > 1.0 or wa < -8.0 or wa > 4.0:
            return 1e10
        return _joint_chi2(Om, w0, wa, hd, cov_inv, z_arr, mu_obs, u_vec, bao_df, bao_cinv, mu_cmb, Cinv_cmb)

    res_W = optimize.minimize(chi2_w0wa_func, best_tup, method="Nelder-Mead",
                              options={"maxiter": 700, "xatol": 1e-4, "fatol": 1e-4})
    Om_w0wa, w0_best, wa_best = map(float, res_W.x)
    chi2_w0wa = float(res_W.fun)
    if not np.isfinite(chi2_w0wa) or chi2_w0wa > best_W + 10:
        Om_w0wa, w0_best, wa_best = best_tup
        chi2_w0wa = best_W

    Delta = float(chi2_LCDM - chi2_w0wa)
    if Delta > 0:
        p_val = float(stats.chi2.sf(Delta, 2))
        sigma = float(np.sqrt(Delta))
        # 2-dof Gaussian equivalent for reporting
        if 0 < p_val < 1:
            # Two-sided normal: p = 2*(1 - Phi(sigma_2dof)) => sigma_2dof = Phi^{-1}(1-p/2)
            sigma_2dof = float(stats.norm.isf(p_val / 2))
        else:
            sigma_2dof = float(sigma)
    else:
        p_val = 1.0
        sigma = 0.0
        sigma_2dof = 0.0

    logger.info(
        "[%s] N_SN=%d N_BAO=%d LCDM Om=%.4f chi2=%.2f | w0wa Om=%.4f w0=%.3f wa=%.3f chi2=%.2f | Delta=%.2f sigma=%.2f p=%.4f",
        label, N_SN, N_BAO, Om_LCDM, chi2_LCDM, Om_w0wa, w0_best, wa_best, chi2_w0wa, Delta, sigma, p_val,
    )

    return dict(
        variant=label,
        parent=parent_label if parent_label else label,
        N_SN=int(N_SN),
        N_BAO=int(N_BAO),
        chi2_LCDM=float(chi2_LCDM),
        chi2_w0wa=float(chi2_w0wa),
        Delta_chi2=float(Delta),
        p_value=float(p_val),
        sigma_sqrtDelta=float(sigma),
        sigma_2dof=float(sigma_2dof),
        Om_LCDM=float(Om_LCDM),
        Om_w0wa=float(Om_w0wa),
        w0_best=float(w0_best),
        wa_best=float(wa_best),
    )


def slice_sn_zmin(hd: pd.DataFrame, cov: np.ndarray, zmin: float):
    """Slice SN HD and covariance to z > zmin.

    Parameters
    ----------
    hd : DataFrame
        Full HD.
    cov : ndarray
        Full covariance.
    zmin : float
        Minimum redshift (strict >).

    Returns
    -------
    hd_cut, cov_cut
    """
    z_arr = hd["z"].values if "z" in hd.columns else hd.iloc[:, 2].values
    mask = z_arr > zmin
    idx = np.where(mask)[0]
    hd_cut = hd.iloc[idx].reset_index(drop=True)
    cov_cut = cov[np.ix_(idx, idx)]
    return hd_cut, cov_cut


def slice_bao_drop(bao_df: pd.DataFrame, bao_cov: np.ndarray | None, drop: str):
    """Slice BAO to drop LRG1/LRG2/both.

    Parameters
    ----------
    bao_df : DataFrame
        Full BAO.
    bao_cov : ndarray or None
        Full covariance.
    drop : str
        One of "LRG1", "LRG2", "both", "none".

    Returns
    -------
    bao_df_cut, bao_cov_cut
    """
    if drop == "none":
        return bao_df, bao_cov
    z_vals = bao_df["z"].values.astype(float)
    if drop == "LRG1":
        keep = np.abs(z_vals - BAO_LRG1_Z) > 1e-6
    elif drop == "LRG2":
        keep = np.abs(z_vals - BAO_LRG2_Z) > 1e-6
    elif drop == "both":
        keep = (np.abs(z_vals - BAO_LRG1_Z) > 1e-6) & (np.abs(z_vals - BAO_LRG2_Z) > 1e-6)
    else:
        raise ValueError(f"Unknown drop {drop}")
    idx = np.where(keep)[0]
    bao_cut = bao_df.iloc[idx].reset_index(drop=True)
    if bao_cov is not None:
        cov_cut = bao_cov[np.ix_(idx, idx)]
    else:
        cov_cut = None
    return bao_cut, cov_cut


# ---------------------------------------------------------------------------
# Contour for baseline vs top
# ---------------------------------------------------------------------------


def make_attribution_contour(
    baseline: Dict,
    top: Dict,
    baseline_sn: Tuple[pd.DataFrame, np.ndarray],
    top_sn: Tuple[pd.DataFrame, np.ndarray],
    baseline_bao: Tuple[pd.DataFrame, np.ndarray | None],
    top_bao: Tuple[pd.DataFrame, np.ndarray | None],
    mu_cmb: np.ndarray,
    Cinv_cmb: np.ndarray,
    out_path: Path,
) -> Path:
    """Create w0-wa contour overlay: baseline vs top variant.

    Parameters
    ----------
    baseline : dict
        Fit results for baseline (DES-5YR SN+BAO+CMB full).
    top : dict
        Fit results for the variant that most weakens w0wa preference.
    baseline_sn : (hd, cov)
        SN data for baseline.
    top_sn : (hd, cov)
        SN data for top.
    baseline_bao : (bao_df, bao_cov)
        BAO for baseline.
    top_bao : (bao_df, bao_cov)
        BAO for top.
    mu_cmb, Cinv_cmb : ndarray
        CMB prior.
    out_path : Path
        Output PNG path.

    Returns
    -------
    Path
        Written path.
    """
    # Grid for contours: evaluate at each variant's best Om (profiled).
    w0_vals = np.linspace(-2.0, 0.2, N_CONTOUR)
    wa_vals = np.linspace(-6.0, 2.0, N_CONTOUR)
    W0, WA = np.meshgrid(w0_vals, wa_vals)

    def _grid_for_variant(variant_res, hd, cov, bao_df, bao_cov):
        Om = variant_res["Om_w0wa"]
        z_arr, mu_obs, _ = _prepare_sn_arrays(hd)
        cov_inv = np.linalg.inv(cov)
        u_vec = np.ones(len(z_arr))
        bao_cinv = np.linalg.inv(bao_cov) if bao_cov is not None else None
        chi2_grid = np.zeros_like(W0, dtype=float)
        for i in range(N_CONTOUR):
            for j in range(N_CONTOUR):
                w0 = W0[i, j]
                wa = WA[i, j]
                try:
                    c_sn = sn_chi2(Om, w0, wa, hd, cov_inv, z_arr, mu_obs, u_vec)
                    c_bao = bao_chi2(Om, w0, wa, bao_df, bao_cinv)
                    c_cmb = cmb_chi2(Om, w0, wa, mu_cmb, Cinv_cmb)
                    chi2_grid[i, j] = c_sn + c_bao + c_cmb
                except Exception:
                    chi2_grid[i, j] = np.nan
        # Delta relative to best for this variant
        min_chi2 = np.nanmin(chi2_grid)
        # If the fitted minimum is lower than grid min (possible due to Om not exactly best on grid)
        # compute at best point and adjust
        try:
            best_chi2 = _joint_chi2(
                Om, variant_res["w0_best"], variant_res["wa_best"],
                hd, cov_inv, z_arr, mu_obs, u_vec, bao_df, bao_cinv, mu_cmb, Cinv_cmb,
            )
            if best_chi2 < min_chi2:
                min_chi2 = best_chi2
        except Exception:
            pass
        return chi2_grid - min_chi2

    hd_base, cov_base = baseline_sn
    hd_top, cov_top = top_sn
    bao_base_df, bao_base_cov = baseline_bao
    bao_top_df, bao_top_cov = top_bao

    dchi2_base = _grid_for_variant(baseline, hd_base, cov_base, bao_base_df, bao_base_cov)
    dchi2_top = _grid_for_variant(top, hd_top, cov_top, bao_top_df, bao_top_cov)

    fig, ax = plt.subplots(figsize=(7.4, 6.6))
    levels = [2.30, 6.17]
    # Baseline: blue solid, Top: orange dashed
    col_base = SAMPLE_COLOR.get("des5yr", "#0173B2")
    col_top = "#D55E00"
    # Filled for visual
    ax.contourf(W0, WA, dchi2_base, levels=[0, 2.30, 6.17, 50], colors=[col_base], alpha=0.09)
    ax.contourf(W0, WA, dchi2_top, levels=[0, 2.30, 6.17, 50], colors=[col_top], alpha=0.10)
    cs_base = ax.contour(W0, WA, dchi2_base, levels=levels, colors=[col_base], linewidths=[1.9, 1.9], linestyles=["-", "-"], alpha=0.95)
    cs_top = ax.contour(W0, WA, dchi2_top, levels=levels, colors=[col_top], linewidths=[1.9, 1.9], linestyles=["--", "--"], alpha=0.95)
    try:
        ax.clabel(cs_base, inline=True, fontsize=7, fmt=lambda x: f"{x:.2f}")
        ax.clabel(cs_top, inline=True, fontsize=7, fmt=lambda x: f"{x:.2f}")
    except Exception:
        pass
    # Best-fit markers
    ax.plot(baseline["w0_best"], baseline["wa_best"], "o", color=col_base, ms=8, mec="black", mew=0.9,
            label=f"Baseline {baseline['variant']}: w0={baseline['w0_best']:.2f} wa={baseline['wa_best']:.2f} (Om={baseline['Om_w0wa']:.3f}, $\\Delta\\chi^2$={baseline['Delta_chi2']:.1f})",
            zorder=6)
    ax.plot(top["w0_best"], top["wa_best"], "s", color=col_top, ms=7, mec="black", mew=0.9,
            label=f"Top shift {top['variant']}: w0={top['w0_best']:.2f} wa={top['wa_best']:.2f} (Om={top['Om_w0wa']:.3f}, $\\Delta\\chi^2$={top['Delta_chi2']:.1f})",
            zorder=6)
    ax.plot(-1, 0, "k*", ms=13, label="LCDM (w0=-1, wa=0)", zorder=6)
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color=col_base, lw=1.9, ls="-", label="Baseline SN+BAO+CMB 68% (2.30) & 95% (6.17)"),
        Line2D([0], [0], color=col_top, lw=1.9, ls="--", label="Strongest-shift variant"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=col_base, markeredgecolor="black", markersize=8, label="Baseline best"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor=col_top, markeredgecolor="black", markersize=7, label="Variant best"),
        Line2D([0], [0], marker="*", color="k", linestyle="None", markersize=13, label="LCDM"),
    ]
    # We'll use explicit labels from plotted points plus contour labels
    ax.set_xlabel(r"$w_0$", fontsize=13)
    ax.set_ylabel(r"$w_a$", fontsize=13)
    title = f"Attribution: baseline vs most-shifted variant (at $\\Omega_m$ best-fit)"
    ax.set_title(title, fontsize=11)
    ax.set_xlim(-2.0, 0.5)
    ax.set_ylim(-6.0, 2.0)
    ax.grid(True, alpha=0.25)
    ax.axhline(0, color="k", lw=0.6, alpha=0.45)
    ax.axvline(-1, color="k", lw=0.6, alpha=0.45)
    ax.legend(fontsize=7.5, loc="upper right", framealpha=0.92)
    ax.text(0.02, 0.02,
            "CMB prior: external published-chain prior\n(Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing, 25225 samples)\n"
            f"Baseline: {baseline['variant']} N_SN={baseline['N_SN']} N_BAO={baseline['N_BAO']}\n"
            f"Variant: {top['variant']} N_SN={top['N_SN']} N_BAO={top['N_BAO']}",
            transform=ax.transAxes, fontsize=6.8, va="bottom", ha="left",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.88))
    fig.tight_layout()
    fig.savefig(out_path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote %s", out_path)
    return out_path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(out: str | Path = "outputs", **kwargs) -> Dict:
    """Run the attribution suite and write all deliverables.

    Parameters
    ----------
    out : str or Path, default "outputs"
        Output directory (also searched for inputs).  Pass the run directory
        e.g. ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752``.
    **kwargs
        Unused extra parameters (for JSON-serialisable ``main(**params)`` compliance).

    Returns
    -------
    dict
        JSON-serialisable summary with per-variant results and output paths.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logger.info("=" * 72)
    logger.info("Attribution suite: SN+BAO+CMB w0waCDM  (grid Om[0.15,0.55]x20 w0[-2,0.5]x15 wa[-6,2]x15)")
    logger.info("Output: %s", out_dir.resolve())
    logger.info("=" * 72)

    # Validate cosmology integrals once
    try:
        val = validate_cosmology()
        logger.info("Validation LCDM Om=0.315 R=%.5f l_A=%.2f 100theta=%.5f z_star=%.1f z_drag=%.1f",
                    val["R"], val["l_A"], val["theta_star"] * 100, val["z_star"], val["z_drag"])
    except Exception as exc:
        logger.warning("validate_cosmology failed: %s", exc)

    # Load CMB prior and BAO (once)
    mu_cmb, Cinv_cmb = _ensure_cmb_available(out_dir)
    bao_df_full, bao_cov_full = _ensure_bao_available(out_dir)
    logger.info("CMB prior mu=%s", mu_cmb)
    logger.info("BAO full N=%d z=%s", len(bao_df_full), bao_df_full["z"].values.tolist())

    # Load all SN samples
    sn_store: Dict[str, Tuple[pd.DataFrame, np.ndarray]] = {}
    for name in SAMPLES:
        hd, cov = _ensure_sn_available(name, out_dir)
        sn_store[name] = (hd, cov)
        logger.info("SN %s N=%d z [%.4f, %.3f]", name, len(hd), hd["z"].min(), hd["z"].max())

    results: List[Dict] = []
    # Keep data references for contour (baseline vs top)
    data_refs: Dict[str, Tuple[pd.DataFrame, np.ndarray, pd.DataFrame, np.ndarray | None]] = {}

    # ---- 1. Baseline: all 4 SN with full BAO+CMB ----
    logger.info("\n--- Baseline fits (full BAO+CMB) ---")
    for name in SAMPLES:
        hd, cov = sn_store[name]
        label = f"{name}_full"
        rec = fit_variant(label, hd, cov, bao_df_full, bao_cov_full, mu_cmb, Cinv_cmb)
        # Annotate
        rec["SN_sample"] = name
        rec["cut"] = "full"
        rec["BAO"] = "full"
        rec["category"] = "baseline"
        results.append(rec)
        data_refs[label] = (hd, cov, bao_df_full, bao_cov_full)

    # Map baseline Delta for shift computation
    baseline_delta = {r["SN_sample"]: r["Delta_chi2"] for r in results if r["category"] == "baseline"}

    # ---- 2. SN z_min cuts: DES-5YR and Pantheon+ at 0.023,0.05,0.1 ----
    logger.info("\n--- SN z_min cuts (DES-5YR + Pantheon+) ---")
    for name in ["des5yr", "pantheonplus"]:
        hd_full, cov_full = sn_store[name]
        for zc in ZMIN_CUTS:
            hd_cut, cov_cut = slice_sn_zmin(hd_full, cov_full, zc)
            if len(hd_cut) < 10:
                logger.warning("Skipping %s z>%.3f: only %d SNe left", name, zc, len(hd_cut))
                continue
            label = f"{name}_zgt{zc:.3f}".replace(".", "p")
            # parent is the full baseline for this SN
            parent = f"{name}_full"
            rec = fit_variant(label, hd_cut, cov_cut, bao_df_full, bao_cov_full, mu_cmb, Cinv_cmb, parent_label=parent)
            rec["SN_sample"] = name
            rec["cut"] = f"z>{zc:.3f}"
            rec["zmin"] = float(zc)
            rec["BAO"] = "full"
            rec["category"] = "SN_zcut"
            rec["Delta_vs_baseline"] = float(rec["Delta_chi2"] - baseline_delta[name])
            results.append(rec)
            data_refs[label] = (hd_cut, cov_cut, bao_df_full, bao_cov_full)
            logger.info("  zcut %s vs baseline: Delta shift %.2f (%.2f -> %.2f)", label, rec["Delta_vs_baseline"], baseline_delta[name], rec["Delta_chi2"])

    # ---- 3. BAO drops: LRG1, LRG2, both ----
    # Evaluate with DES-5YR (strongest baseline) and Pantheon+ for completeness
    logger.info("\n--- BAO drops (LRG1, LRG2, both) ---")
    for sn_name in ["des5yr", "pantheonplus"]:
        hd_full, cov_full = sn_store[sn_name]
        for drop in ["LRG1", "LRG2", "both"]:
            bao_cut, cov_cut = slice_bao_drop(bao_df_full, bao_cov_full, drop)
            label = f"{sn_name}_BAO_no{drop}"
            parent = f"{sn_name}_full"
            rec = fit_variant(label, hd_full, cov_full, bao_cut, cov_cut, mu_cmb, Cinv_cmb, parent_label=parent)
            rec["SN_sample"] = sn_name
            rec["cut"] = "full"
            rec["BAO"] = f"no-{drop}"
            rec["category"] = "BAO_drop"
            rec["Delta_vs_baseline"] = float(rec["Delta_chi2"] - baseline_delta[sn_name])
            results.append(rec)
            data_refs[label] = (hd_full, cov_full, bao_cut, cov_cut)
            logger.info("  BAO drop %s vs baseline: Delta shift %.2f", label, rec["Delta_vs_baseline"])

    # For baseline entries, also set Delta_vs_baseline = 0
    for r in results:
        if "Delta_vs_baseline" not in r:
            r["Delta_vs_baseline"] = 0.0
        # Ensure all string fields present
        if "zmin" not in r:
            r["zmin"] = None
        if "parent" not in r:
            r["parent"] = r["variant"]

    # ---- 4. Calibration is already in baseline ranking (DES-5YR vs Dovekie) ----
    # Add a derived calibration field
    des5yr_base = next((r for r in results if r["variant"] == "des5yr_full"), None)
    dove_base = next((r for r in results if r["variant"] == "des_dovekie_full"), None)
    calib_shift = None
    if des5yr_base and dove_base:
        calib_shift = float(des5yr_base["Delta_chi2"] - dove_base["Delta_chi2"])
        logger.info("Calibration shift DES-5YR vs Dovekie: %.2f (%.2f vs %.2f)", calib_shift, des5yr_base["Delta_chi2"], dove_base["Delta_chi2"])

    # ---- Outputs ----
    # Attribution table
    df = pd.DataFrame(results)
    # Order columns meaningfully
    cols_order = ["variant", "category", "SN_sample", "cut", "zmin", "BAO", "parent",
                  "N_SN", "N_BAO", "chi2_LCDM", "chi2_w0wa", "Delta_chi2", "Delta_vs_baseline",
                  "p_value", "sigma_sqrtDelta", "sigma_2dof", "Om_LCDM", "Om_w0wa", "w0_best", "wa_best"]
    # Keep only existing
    cols_order = [c for c in cols_order if c in df.columns]
    df = df[cols_order]
    table_path = out_dir / "attribution_table.csv"
    df.to_csv(table_path, index=False)
    logger.info("Saved %s (%d rows)", table_path, len(df))
    logger.info("\n%s", df.to_string())

    # Ranked text
    ranked_path = out_dir / "attribution_ranked.txt"
    with open(ranked_path, "w", encoding="utf-8") as fh:
        fh.write("Attribution suite — ranked by preference for w0waCDM over LCDM\n")
        fh.write("=" * 72 + "\n")
        fh.write("Grid: Om[0.15,0.55]x20 w0[-2.0,0.5]x15 wa[-6,2]x15 =4500 + Nelder-Mead refinement\n")
        fh.write("Likelihood: SN (marginalised M) + BAO (DESI DR2) + CMB (Planck R/l_A/ombh2)\n")
        fh.write("External prior: Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing (25225 samples)\n")
        fh.write(f"BAO: {len(bao_df_full)} points DV/DM/DH over r_s; LRG1 z~0.51 (2 pts), LRG2 z~0.706 (2 pts)\n")
        fh.write(f"CMB: R={mu_cmb[0]:.5f} l_A={mu_cmb[1]:.3f} ombh2={mu_cmb[2]:.6f}\n")
        fh.write("Delta_chi2 = chi2_LCDM - chi2_w0wa (2 dof), sigma = sqrt(Delta), p = 1 - chi2.cdf(Delta,2)\n")
        fh.write("=" * 72 + "\n\n")

        fh.write("A) Baseline (full SN+BAO+CMB):\n")
        fh.write("-" * 72 + "\n")
        base_rows = df[df["category"] == "baseline"].sort_values("Delta_chi2", ascending=False)
        for _, row in base_rows.iterrows():
            fh.write(f"  {row['variant']:28s}  Delta={row['Delta_chi2']:6.2f}  sigma={row['sigma_sqrtDelta']:5.2f}  p={row['p_value']:.4f}  "
                     f"N_SN={int(row['N_SN']):4d}  Om={row['Om_w0wa']:.3f}  w0={row['w0_best']:.3f}  wa={row['wa_best']:.3f}  "
                     f"chi2_L={row['chi2_LCDM']:.1f}  chi2_w={row['chi2_w0wa']:.1f}\n")
        fh.write("\n  Ranking (strongest w0wa preference first):\n")
        for i, (_, row) in enumerate(base_rows.iterrows(), 1):
            fh.write(f"    {i}. {row['variant']} (Delta {row['Delta_chi2']:.2f}, {row['sigma_sqrtDelta']:.2f} sigma)\n")
        if calib_shift is not None:
            fh.write(f"\n  Calibration attribution: DES-5YR vs Dovekie Delta difference = {calib_shift:.2f} "
                     f"({des5yr_base['Delta_chi2']:.2f} vs {dove_base['Delta_chi2']:.2f}); "
                     f"rank in baseline: #{list(base_rows['variant']).index('des5yr_full')+1} vs #{list(base_rows['variant']).index('des_dovekie_full')+1}\n")

        fh.write("\nB) SN z_min cuts (impact on Delta_chi2):\n")
        fh.write("-" * 72 + "\n")
        zcut_rows = df[df["category"] == "SN_zcut"].copy()
        if len(zcut_rows) > 0:
            zcut_rows = zcut_rows.sort_values("Delta_vs_baseline")
            for _, row in zcut_rows.iterrows():
                fh.write(f"  {row['variant']:32s}  Delta={row['Delta_chi2']:6.2f}  shift={row['Delta_vs_baseline']:+6.2f} vs {row['parent']}  "
                         f"N_SN={int(row['N_SN']):4d} ({row['SN_sample']} {row['cut']})  w0={row['w0_best']:.3f} wa={row['wa_best']:.3f}\n")
            fh.write("\n  Most weakening z-cut:\n")
            worst_z = zcut_rows.iloc[0]
            fh.write(f"    {worst_z['variant']} reduces Delta by {worst_z['Delta_vs_baseline']:.2f} to {worst_z['Delta_chi2']:.2f} ({worst_z['sigma_sqrtDelta']:.2f} sigma)\n")
            fh.write(f"  Most strengthening (or least weakening) z-cut:\n")
            best_z = zcut_rows.iloc[-1]
            fh.write(f"    {best_z['variant']} shift {best_z['Delta_vs_baseline']:+.2f} to {best_z['Delta_chi2']:.2f}\n")
        else:
            fh.write("  (no z-cut variants)\n")

        fh.write("\nC) BAO drops (LRG1 z~0.51, LRG2 z~0.706, both):\n")
        fh.write("-" * 72 + "\n")
        bao_rows = df[df["category"] == "BAO_drop"].copy()
        if len(bao_rows) > 0:
            bao_rows = bao_rows.sort_values("Delta_vs_baseline")
            for _, row in bao_rows.iterrows():
                fh.write(f"  {row['variant']:32s}  Delta={row['Delta_chi2']:6.2f}  shift={row['Delta_vs_baseline']:+6.2f} vs {row['parent']}  "
                         f"N_BAO={int(row['N_BAO']):2d} ({row['BAO']})  N_SN={int(row['N_SN'])}  w0={row['w0_best']:.3f} wa={row['wa_best']:.3f}\n")
            fh.write("\n  Most impactful BAO drop:\n")
            worst_bao = bao_rows.iloc[0]
            fh.write(f"    {worst_bao['variant']} reduces Delta by {worst_bao['Delta_vs_baseline']:.2f} to {worst_bao['Delta_chi2']:.2f}\n")
            # Also show per-SN strongest
            for sn in ["des5yr", "pantheonplus"]:
                sub = bao_rows[bao_rows["SN_sample"] == sn].sort_values("Delta_vs_baseline")
                if len(sub) > 0:
                    w = sub.iloc[0]
                    fh.write(f"    ({sn}) {w['variant']}: {w['Delta_vs_baseline']:+.2f} shift\n")
        else:
            fh.write("  (no BAO-drop variants)\n")

        fh.write("\nD) Overall ranking (all variants by Delta_chi2):\n")
        fh.write("-" * 72 + "\n")
        all_ranked = df.sort_values("Delta_chi2", ascending=False)
        for i, (_, row) in enumerate(all_ranked.iterrows(), 1):
            marker = " *TOP*" if i == 1 else (" *BASE max*" if row["variant"] in [base_rows.iloc[0]["variant"]] and i != 1 else "")
            fh.write(f"  {i:2d}. {row['variant']:32s}  Delta={row['Delta_chi2']:6.2f}  sigma={row['sigma_sqrtDelta']:5.2f}  [{row['category']}]  Om={row['Om_w0wa']:.3f} w0={row['w0_best']:.2f} wa={row['wa_best']:.2f}{marker}\n")

        fh.write("\nE) Attribution summary (which systematics matter most):\n")
        fh.write("-" * 72 + "\n")
        # Determine strongest shift overall (largest absolute deviation from its baseline)
        ranked_by_shift = df.copy()
        ranked_by_shift["abs_shift"] = ranked_by_shift["Delta_vs_baseline"].abs()
        shifted = ranked_by_shift[ranked_by_shift["category"] != "baseline"].sort_values("abs_shift", ascending=False)
        if len(shifted) > 0:
            top_shift = shifted.iloc[0]
            fh.write(f"  Largest single-data attribution: {top_shift['variant']} shifts Delta by {top_shift['Delta_vs_baseline']:+.2f} "
                     f"(from {baseline_delta[top_shift['SN_sample']]:.2f} to {top_shift['Delta_chi2']:.2f})\n")
            fh.write(f"  Category: {top_shift['category']}, SN: {top_shift['SN_sample']}, cut/BAO: {top_shift['cut']}/{top_shift['BAO']}\n")
            # List top 5 attributions
            fh.write("\n  Top 5 attributions by |shift|:\n")
            for i, (_, row) in enumerate(shifted.head(5).iterrows(), 1):
                fh.write(f"    {i}. {row['variant']:32s}  {row['Delta_vs_baseline']:+6.2f}  ({row['category']})\n")
        else:
            top_shift = None
            fh.write("  (no shifted variants)\n")

        if des5yr_base and dove_base:
            fh.write(f"\n  Calibration (DES-5YR vs Dovekie): rank #{list(base_rows['variant']).index('des5yr_full')+1} vs "
                     f"#{list(base_rows['variant']).index('des_dovekie_full')+1} in baseline; Delta gap {calib_shift:.2f}\n")

        fh.write("\nF) Tripp test note:\n")
        fh.write("-" * 72 + "\n")
        fh.write("  SALT2 Tripp re-standardisation (fetch_sn_salt2_params + Tripp fit) was not\n")
        fh.write("  re-run in this suite to avoid duplicating the standalone Tripp modules\n")
        fh.write("  (inspect_sn_salt2, bootstrap_tripp).  Those modules show:\n")
        fh.write("  Pantheon+ low-z vs high-z Tripp alpha/beta/gamma consistent; DES-5YR\n")
        fh.write("  shows mild redshift drift in alpha/gamma, but the SALT3->Dovekie\n")
        fh.write("  recalibration already captures the dominant calibration systematic,\n")
        fh.write("  which is ranked above as DES-5YR vs Dovekie.\n")
        fh.write("  See: runs/261111_232752/des5yr_salt2_params.csv, pantheonplus_salt2_params.csv\n")
        fh.write("  and ramp_cosmo_novel.bootstrap_tripp for the full Tripp bootstrap.\n")

        fh.write("\n" + "=" * 72 + "\n")
        fh.write("Method notes\n")
        fh.write("=" * 72 + "\n")
        fh.write("SN chi2: Gaussian with full stat+sys covariance, analytically marginalised over\n")
        fh.write("global magnitude offset M/H0: chi2 = r^T Cinv r - (u^T Cinv r)^2 / (u^T Cinv u)\n")
        fh.write("BAO chi2: DESI DR2 DM/rd DH/rd DV/rd mapped via I_z=quad 1/E(z), I_d=quad cs/E(z);\n")
        fh.write("H0*r_d absorbed in the ratio I_z/I_d, no extra nuisance; block-diagonal cov.\n")
        fh.write("CMB chi2: Gaussian in (R,l_A,ombh2) with Planck prior covariance.\n")
        fh.write("All cosmology integrals via scipy.integrate.quad (Hu&Sugiyama z_star, Eisenstein&Hu z_drag).\n")
        fh.write("Grid: 4500 pts then Nelder-Mead; LCDM grid 81 Om pts then Nelder-Mead.\n")
        fh.write("Delta_chi2 2 dof (w0,wa); p = chi2.sf(Delta,2); sigma = sqrt(Delta).\n")

    logger.info("Saved %s", ranked_path)

    # ---- Contour: baseline (strongest) vs top-shift variant ----
    # Identify strongest baseline and most-shifted variant
    base_best_label = df[df["category"] == "baseline"].sort_values("Delta_chi2", ascending=False).iloc[0]["variant"]
    # Most negative shift (weakening) — or if all positive, the largest absolute shift
    non_base = df[df["category"] != "baseline"]
    if len(non_base) > 0:
        # Prefer the variant that most weakens (most negative Delta_vs_baseline)
        top_variant_row = non_base.sort_values("Delta_vs_baseline").iloc[0]
        # If that variant is actually strengthening, pick the largest absolute
        if top_variant_row["Delta_vs_baseline"] >= 0:
            top_variant_row = non_base.sort_values("abs_shift" if "abs_shift" in non_base.columns else "Delta_vs_baseline",
                                                   ascending=False).iloc[0] if "abs_shift" in non_base.columns else non_base.iloc[non_base["Delta_vs_baseline"].abs().argmax()]
        top_label = top_variant_row["variant"]
    else:
        # Fallback: compare two baselines
        sorted_base = df[df["category"] == "baseline"].sort_values("Delta_chi2", ascending=False)
        top_label = sorted_base.iloc[-1]["variant"] if len(sorted_base) > 1 else sorted_base.iloc[0]["variant"]
        top_variant_row = df[df["variant"] == top_label].iloc[0]

    baseline_rec = df[df["variant"] == base_best_label].iloc[0].to_dict()
    top_rec = df[df["variant"] == top_label].iloc[0].to_dict()

    # Retrieve stored data for contour
    # Fall back to reloading if not in data_refs
    def _get_data(label):
        if label in data_refs:
            hd, cov, bao_df, bao_cov = data_refs[label]
            return hd, cov, bao_df, bao_cov
        # Reconstruct: check if it's a baseline
        if label.endswith("_full"):
            sn_name = label.replace("_full", "")
            hd, cov = sn_store[sn_name]
            return hd, cov, bao_df_full, bao_cov_full
        raise KeyError(label)

    hd_base, cov_base, bao_base_df, bao_base_cov = _get_data(base_best_label)
    hd_top, cov_top, bao_top_df, bao_top_cov = _get_data(top_label)

    contour_path = out_dir / "attribution_contour_baseline_vs_top.png"
    make_attribution_contour(baseline_rec, top_rec,
                             (hd_base, cov_base), (hd_top, cov_top),
                             (bao_base_df, bao_base_cov), (bao_top_df, bao_top_cov),
                             mu_cmb, Cinv_cmb, contour_path)

    # ---- Summary JSON ----
    summary = {
        "out": str(out_dir.resolve()),
        "grid": {"Om": OM_GRID.tolist(), "w0": W0_GRID.tolist(), "wa": WA_GRID.tolist(),
                 "n_grid": len(OM_GRID) * len(W0_GRID) * len(WA_GRID), "Om_LCDM": OM_LCDM_GRID.tolist()},
        "BAO": {"n_full": int(len(bao_df_full)), "LRG1_z": BAO_LRG1_Z, "LRG2_z": BAO_LRG2_Z},
        "CMB": {"mu": mu_cmb.tolist(), "Cinv": Cinv_cmb.tolist()},
        "baseline_ranking": df[df["category"] == "baseline"].sort_values("Delta_chi2", ascending=False)["variant"].tolist(),
        "calibration_shift_DESvsDovekie": calib_shift,
        "strongest_baseline": base_best_label,
        "most_shifted_variant": top_label,
        "outputs": {
            "table": str(table_path),
            "ranked": str(ranked_path),
            "contour": str(contour_path),
        },
        "results": results,
    }
    summary_path = out_dir / "attribution_summary.json"
    with open(summary_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    logger.info("Saved %s", summary_path)
    summary["outputs"]["summary"] = str(summary_path)

    print(json.dumps(summary, indent=2))
    return summary


def _build_argparser() -> argparse.ArgumentParser:
    """Build CLI parser."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default="outputs", help="Output directory (also input search path)")
    return p


if __name__ == "__main__":
    parser = _build_argparser()
    args = parser.parse_args()
    main(out=args.out)
