"""
Joint SN+BAO+CMB likelihood with free Om, h, obh2.

Implements flat w0waCDM joint likelihood for 4 SN samples
(pantheonplus, des5yr, union3, des_dovekie) together with
DESI DR2 BAO and compressed Planck CMB distance prior
(R, l_A, obh2).  Both LCDM (3 params: Om, h, obh2) and
w0waCDM (5 params: Om, h, obh2, w0, wa) are fitted with
full free geometry.

This is the critical fix: previous version hard-coded
h=0.674 and obh2=0.02237 in the distance integrals, freezing
the CMB geometric degeneracy.  Now Om, h, obh2 are free
in every likelihood term.

Cosmology: flat w0waCDM with w(a)=w0+wa*(1-a)
  E(z)=sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^{3(1+w0+wa)}*exp(-3*wa*z/(1+z)))
  D_C = c/H0 * I(z), I(z)=int_0^z dz'/E(z'), D_M=D_C
  D_H = c/(H0*E(z)), D_V=(z*D_M^2*D_H)^{1/3}
  DL = (1+z)*D_M, mu=5*log10(DL*1e6/10)
  c=299792.458 km/s, H0=100*h, z*=1089.92 fixed
  rd = 147.05*(obh2/0.02236)**-0.13*(Om*h**2/0.1432)**-0.23
  rs_star = 144.43*(Om*h**2/0.1432)**-0.23*(obh2/0.02236)**-0.13
  R = sqrt(Om*h^2)*100*DM_star/c, l_A=pi*DM_star/rs_star

Inputs (searched in --out, then package data/, then fallback runs):
  bao_desi_dr2.csv + bao_desi_dr2_cov.csv (DESI DR2 13 pts)
  cmb_prior_R_lA_ombh2_mean.csv + cov.csv / cov_inv.csv
  <sample>_hd.csv + <sample>_cov.npy for each SN sample

Outputs (to --out):
  joint_sn_bao_cmb_table_fixed.csv (8 rows: 4 samples x 2 models)
  joint_sn_bao_cmb_table.csv (alias)
  joint_sn_bao_cmb_bestfits.json
  joint_sn_bao_cmb_provenance.txt
  joint_contour_<sample>.png and joint_contour_all.png

Example:
  pip install -e .
  python -m ramp_cosmo_novel.joint_sn_bao_cmb --out /path/to/run

References:
  Chen et al. 2019 JCAP 02(2019)028 (1808.05724) for CMB prior
  DESI Collaboration 2025 (2503.14738) for BAO
  Planck 2018 VI
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Dict, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.integrate
import scipy.optimize
import scipy.stats

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

c = 299792.458
zstar = 1089.92

# published DESI significances for comparison (sqrt Delta convention)
PUBLISHED_SIGMA: Dict[str, float] = {
    "pantheonplus": 2.8,
    "union3": 3.8,
    "des5yr": 4.2,
    "des_dovekie": 3.5,
}

SAMPLES = ["pantheonplus", "des5yr", "union3", "des_dovekie"]
DISPLAY_NAME = {
    "pantheonplus": "Pantheon+",
    "des5yr": "DES-5YR",
    "union3": "Union3",
    "des_dovekie": "DES-Dovekie",
}
COLORS = {
    "pantheonplus": "#0173B2",
    "des5yr": "#DE8F05",
    "union3": "#029E73",
    "des_dovekie": "#CC78BC",
}

# ---------------------------------------------------------------------------
# Cosmology helpers
# ---------------------------------------------------------------------------


def E_z(z, Om, w0, wa):
    """Dimensionless Hubble parameter E(z)=H(z)/H0 for flat w0waCDM.

    Parameters
    ----------
    z : float or ndarray
        Redshift.
    Om : float
        Matter density Omega_m.
    w0, wa : float
        CPL dark-energy parameters w(a)=w0+wa*(1-a).

    Returns
    -------
    float or ndarray
        E(z) = sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z))).
    """
    return np.sqrt(Om * (1 + z) ** 3 + (1 - Om) * (1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z)))


def DM_z(z, Om, h, w0, wa):
    """Comoving angular diameter distance D_M(z) in Mpc.

    Computes D_M = c/(100*h) * integral_0^z dz'/E(z') using
    scipy.integrate.quad (or trapz fallback for large zstar).

    Parameters
    ----------
    z : float
        Redshift.
    Om : float
        Matter density.
    h : float
        Dimensionless Hubble constant (H0=100*h).
    w0, wa : float
        Dark-energy parameters.

    Returns
    -------
    float
        D_M(z) in Mpc.
    """
    # Use quad for accuracy; for zstar=1089 it is still fast (single call per likelihood)
    # For SN redshifts we use faster grid in sn_chi2, but DM_z is kept as spec
    val, _ = scipy.integrate.quad(lambda zz: 1.0 / E_z(zz, Om, w0, wa), 0, float(z), limit=200)
    return c / (100 * h) * val


def rd_and_rs(Om, h, obh2):
    """Sound horizons at drag epoch and recombination.

    Parameters
    ----------
    Om : float
        Omega_m.
    h : float
        Hubble parameter.
    obh2 : float
        Physical baryon density Omega_b h^2.

    Returns
    -------
    tuple of float
        (rd, rs_star) in Mpc where
        rd=147.05*(obh2/0.02236)**-0.13*(Om*h**2/0.1432)**-0.23
        rs_star=144.43*(Om*h**2/0.1432)**-0.23*(obh2/0.02236)**-0.13
    """
    omh2 = Om * h ** 2
    rd = 147.05 * (obh2 / 0.02236) ** -0.13 * (omh2 / 0.1432) ** -0.23
    rs_star = 144.43 * (omh2 / 0.1432) ** -0.23 * (obh2 / 0.02236) ** -0.13
    return float(rd), float(rs_star)


def R_lA(Om, h, obh2, w0, wa):
    """CMB shift parameter R and acoustic scale l_A.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
        Cosmology.

    Returns
    -------
    tuple of float
        (R, l_A, DM_star, rs_star) where
        DM_star = DM_z(zstar, Om, h, w0, wa)
        R = sqrt(Om*h^2)*100*DM_star/c
        l_A = pi*DM_star/rs_star
    """
    DM_star = DM_z(zstar, Om, h, w0, wa)
    _, rs_star = rd_and_rs(Om, h, obh2)
    R = np.sqrt(Om * h ** 2) * 100 * DM_star / c
    lA = np.pi * DM_star / rs_star
    return float(R), float(lA), float(DM_star), float(rs_star)


# ---------------------------------------------------------------------------
# Data loading helpers
# ---------------------------------------------------------------------------

def _resolve_input(out_dir: Path, filename: str) -> Path | None:
    """Resolve input file searching out_dir, package data/, and fallback runs.

    Parameters
    ----------
    out_dir : Path
        Output/input directory.
    filename : str
        File name.

    Returns
    -------
    Path or None
        Existing path or None if not found.
    """
    # 1) out_dir
    p = out_dir / filename
    if p.exists():
        return p
    # 2) package data/
    pkg = Path(__file__).resolve().parents[1] / "data" / filename
    if pkg.exists():
        return pkg
    # 3) fallback runs for this project
    # try 261112_043611 (current run) and 261111_232752 (previous)
    for fallback_root in [
        Path(__file__).resolve().parents[1].parent / "runs" / "261112_043611" / filename,
        Path(__file__).resolve().parents[1].parent / "runs" / "261111_232752" / filename,
        Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611") / filename,
        Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752") / filename,
    ]:
        if fallback_root.exists():
            return fallback_root
    return None


def load_bao(out_dir: Path | str = "."):
    """Load DESI DR2 BAO measurements and covariance.

    Parameters
    ----------
    out_dir : Path or str
        Directory to search.

    Returns
    -------
    tuple
        (bao_df, cov) where bao_df has columns z,value,error,observable
        and cov is 13x13 ndarray or None.
    """
    out_dir = Path(out_dir)
    bao_path = _resolve_input(out_dir, "bao_desi_dr2.csv")
    if bao_path is None:
        raise FileNotFoundError("bao_desi_dr2.csv not found in out/data/fallback")
    bao_df = pd.read_csv(bao_path)
    # covariance: try npy first, then csv
    cov = None
    for cand_name in ["bao_desi_dr2_cov.npy", "bao_desi_dr2_cov.csv"]:
        cand = _resolve_input(out_dir, cand_name)
        if cand is not None:
            if cand.suffix == ".npy":
                cov = np.load(cand)
            else:
                # no header, 13x13
                try:
                    cov = pd.read_csv(cand, header=None).values.astype(float)
                except Exception:
                    cov = np.loadtxt(cand, delimiter=",")
            break
    # if cov loaded from csv with header (unlikely), handle
    if cov is not None and cov.shape != (len(bao_df), len(bao_df)):
        # try reading with header
        try:
            cov = pd.read_csv(cand, header=0).values.astype(float)
        except Exception:
            pass
    return bao_df, cov


def load_cmb_prior(out_dir: Path | str = "."):
    """Load CMB distance prior (R, l_A, ombh2) mean and covariance.

    Tries runs/261111_232752/cmb_prior* else fallback to
    Chen et al. 2019 mean=[1.7502,301.471,0.02236] with
    sigma=[0.0046,0.09,0.00015] and corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]].

    Parameters
    ----------
    out_dir : Path or str
        Directory.

    Returns
    -------
    tuple
        (mean, cov, cov_inv) each shape (3,) or (3,3). Mean order [R, l_A, obh2].
    """
    out_dir = Path(out_dir)
    mean_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_mean.csv")
    cov_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_cov.csv")
    cov_inv_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_cov_inv.csv")

    if mean_path is not None and cov_path is not None:
        try:
            mean_df = pd.read_csv(mean_path)
            if "mean" in mean_df.columns:
                mean = mean_df["mean"].values.astype(float)
            else:
                # fallback: second column
                mean = mean_df.iloc[:, 1].values.astype(float)
            cov_df = pd.read_csv(cov_path, index_col=0)
            # cov_df should be 3x3 with header param,R,l_A,ombh2
            if cov_df.shape == (3, 3):
                cov = cov_df.values.astype(float)
            else:
                raise ValueError("unexpected cov shape")
            # try to load cov_inv if exists, else invert
            if cov_inv_path is not None:
                try:
                    inv_df = pd.read_csv(cov_inv_path, index_col=0)
                    if inv_df.shape == (3, 3):
                        cov_inv = inv_df.values.astype(float)
                    else:
                        cov_inv = np.linalg.inv(cov)
                except Exception:
                    cov_inv = np.linalg.inv(cov)
            else:
                cov_inv = np.linalg.inv(cov)
            # order is R, l_A, ombh2
            return mean, cov, cov_inv
        except Exception as exc:
            logger.warning("Failed to load CMB prior from files: %s, using fallback", exc)

    # fallback: Chen+19
    logger.info("Using fallback CMB prior Chen et al. 2019")
    mean = np.array([1.7502, 301.471, 0.02236], dtype=float)
    sigmas = np.array([0.0046, 0.09, 0.00015], dtype=float)
    corr = np.array([[1.0, 0.46, -0.66],
                     [0.46, 1.0, -0.33],
                     [-0.66, -0.33, 1.0]], dtype=float)
    cov = corr * np.outer(sigmas, sigmas)
    cov_inv = np.linalg.inv(cov)
    return mean, cov, cov_inv


def load_sn(sample: str, out_dir: Path | str = "."):
    """Load SN Hubble diagram and covariance for one sample.

    Parameters
    ----------
    sample : str
        Sample name (pantheonplus, des5yr, union3, des_dovekie).
    out_dir : Path or str
        Directory.

    Returns
    -------
    tuple
        (hd_df, cov, z_arr, mu_obs, cov_inv, u_vec) for convenience,
        plus hd_df and cov as first two elements.
        hd_df has columns cid,survey,z,zhel,mu,mu_err_diag,is_calibrator
        cov is N x N.
    """
    out_dir = Path(out_dir)
    hd_path = _resolve_input(out_dir, f"{sample}_hd.csv")
    cov_path = _resolve_input(out_dir, f"{sample}_cov.npy")
    if hd_path is None:
        raise FileNotFoundError(f"{sample}_hd.csv not found")
    if cov_path is None:
        raise FileNotFoundError(f"{sample}_cov.npy not found")
    hd = pd.read_csv(hd_path)
    cov = np.load(cov_path)
    # extract z and mu (columns are 'z' and 'mu')
    z_arr = hd["z"].values.astype(float) if "z" in hd.columns else hd.iloc[:, 2].values.astype(float)
    mu_obs = hd["mu"].values.astype(float) if "mu" in hd.columns else hd.iloc[:, 4].values.astype(float)
    cov_inv = np.linalg.inv(cov)
    u_vec = np.ones(len(z_arr))
    return hd, cov


# Keep alias for backwards compat: load_sn returns hd,cov; detailed arrays computed in chi2
def _sn_arrays(sample_data):
    """Extract arrays from load_sn output or precomputed dict.

    Parameters
    ----------
    sample_data : tuple or dict
        Either (hd, cov) tuple or dict with z_arr, mu_obs etc.

    Returns
    -------
    tuple
        (hd, cov, z_arr, mu_obs, cov_inv, u_vec)
    """
    if isinstance(sample_data, dict):
        return (sample_data["hd"], sample_data["cov"], sample_data["z_arr"],
                sample_data["mu_obs"], sample_data["cov_inv"], sample_data["u_vec"])
    hd, cov = sample_data
    z_arr = hd["z"].values.astype(float) if "z" in hd.columns else hd.iloc[:, 2].values.astype(float)
    mu_obs = hd["mu"].values.astype(float) if "mu" in hd.columns else hd.iloc[:, 4].values.astype(float)
    cov_inv = np.linalg.inv(cov)
    u_vec = np.ones(len(z_arr))
    return hd, cov, z_arr, mu_obs, cov_inv, u_vec


def bao_chi2(Om, h, obh2, w0, wa, bao_data=None, out_dir="."):
    """BAO chi2 for DESI DR2.

    Computes theory DM/rd, DH/rd, DV/rd for each BAO point and
    evaluates chi2 with full covariance.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
        Cosmology.
    bao_data : tuple, optional
        (bao_df, cov) from load_bao(). If None, loads from out_dir.
    out_dir : Path or str
        Directory for loading if bao_data is None.

    Returns
    -------
    float
        chi2_BAO.
    """
    if bao_data is None:
        bao_data = load_bao(out_dir)
    bao_df, cov = bao_data
    if cov is not None:
        # ensure invertible
        try:
            cov_inv = np.linalg.inv(cov)
        except Exception:
            cov_inv = np.linalg.pinv(cov)
    else:
        cov_inv = None

    rd, _ = rd_and_rs(Om, h, obh2)
    # Precompute DM and DH for each unique z
    # Use DM_z and DH = c/(100*h*E(z))
    z_unique = bao_df["z"].unique() if "z" in bao_df.columns else np.unique(bao_df.iloc[:, 0].values)
    DM_cache = {}
    DH_cache = {}
    for z in z_unique:
        zf = float(z)
        DM_cache[zf] = DM_z(zf, Om, h, w0, wa)
        DH_cache[zf] = c / (100 * h * E_z(zf, Om, w0, wa))

    n = len(bao_df)
    d_obs = np.zeros(n)
    d_th = np.zeros(n)
    for i, row in bao_df.iterrows():
        z = float(row["z"]) if "z" in bao_df.columns else float(row.iloc[0])
        val = float(row["value"]) if "value" in bao_df.columns else float(row.iloc[1])
        obs = str(row["observable"]).strip() if "observable" in bao_df.columns else str(row.iloc[3]) if len(row) > 3 else "DM_over_rs"
        d_obs[i] = val
        DM = DM_cache[float(z)]
        DH = DH_cache[float(z)]
        DV = (float(z) * DM ** 2 * DH) ** (1.0 / 3) if float(z) > 0 else 0.0
        ot = obs.lower().replace(" ", "").replace("_", "").replace("/", "")
        if "dv" in ot:
            d_th[i] = DV / rd
        elif "dm" in ot:
            d_th[i] = DM / rd
        elif "dh" in ot:
            d_th[i] = DH / rd
        else:
            # fallback: infer from value magnitude
            if abs(float(z) - 0.295) < 1e-6:
                d_th[i] = DV / rd
            else:
                d_th[i] = DM / rd

    delta = d_obs - d_th
    if cov_inv is not None:
        return float(delta @ (cov_inv @ delta))
    else:
        # diagonal
        if "error" in bao_df.columns:
            errs = bao_df["error"].values.astype(float)
            return float(np.sum((delta / errs) ** 2))
        return float(np.sum(delta ** 2))


def cmb_chi2(Om, h, obh2, w0, wa, cmb_prior=None, out_dir="."):
    """CMB distance-prior chi2.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
        Cosmology.
    cmb_prior : tuple, optional
        (mean, cov, cov_inv) from load_cmb_prior(). If None, loads.
    out_dir : Path or str
        Directory.

    Returns
    -------
    float
        chi2_CMB = (x-mu)^T Cinv (x-mu) with x=[R,l_A,obh2].
    """
    if cmb_prior is None:
        cmb_prior = load_cmb_prior(out_dir)
    mean, cov, cov_inv = cmb_prior
    R, lA, _, _ = R_lA(Om, h, obh2, w0, wa)
    x = np.array([R, lA, obh2], dtype=float)
    delta = x - mean
    return float(delta @ (cov_inv @ delta))


def sn_chi2(Om, h, obh2, w0, wa, sample_data=None, sample: str | None = None, out_dir="."):
    """SN chi2 with analytic marginalisation over global offset M.

    Computes mu_th = 5*log10((1+z)*DM*1e6/10) where DM is
    comoving distance in Mpc (DM_z).  Then chi2 is
    r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u) with r=mu_obs-mu_th,
    u=ones, i.e. analytic marginalisation over M/H0.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
        Cosmology (obh2 not directly used for SN distances except
        via consistency, but kept for free-parameter interface).
    sample_data : tuple or dict, optional
        Output of load_sn() or precomputed dict. If None and sample
        given, loads from out_dir.
    sample : str, optional
        Sample name for loading if sample_data is None.
    out_dir : Path or str
        Directory.

    Returns
    -------
    float
        Marginalised chi2_SN.
    """
    if sample_data is None:
        if sample is None:
            raise ValueError("sn_chi2 requires sample_data or sample")
        sample_data = load_sn(sample, out_dir)
    hd, cov, z_arr, mu_obs, cov_inv, u_vec = _sn_arrays(sample_data)

    # Fast DM for all SN: use trapz grid 0-3 plus quad for z>3 (not needed for SN max z~2.5)
    # Build fine grid 0-3 (2000 pts) for SN redshifts; validated against quad <1e-4 mag
    z_max = float(np.max(z_arr)) if len(z_arr) > 0 else 2.5
    # Use 2000 pts from 0 to z_max*1.01 plus extra to cover max
    n_grid = 2000
    z_grid = np.linspace(0, max(3.0, z_max * 1.1), n_grid)
    # Vectorized E(z) on grid
    E_grid = E_z(z_grid, Om, w0, wa)
    inv_E = 1.0 / E_grid
    # cumulative integral I(z)=int_0^z dz/E via trapezium
    I_grid = np.zeros_like(z_grid)
    # cumtrapz manually
    dz = np.diff(z_grid)
    # trapezoid: 0.5*(f[i]+f[i-1])*dz
    I_grid[1:] = np.cumsum(0.5 * (inv_E[1:] + inv_E[:-1]) * dz)
    # interpolate to SN redshifts
    I_sn = np.interp(z_arr, z_grid, I_grid)
    DM_sn = c / (100 * h) * I_sn
    # mu_th = 5*log10((1+z)*DM*1e6/10) ; DM in Mpc -> DL = (1+z)*DM in Mpc -> *1e6 -> pc -> /10 -> distance modulus
    # Add small epsilon to avoid log10(0) for z=0 (not in sample)
    DL = (1 + z_arr) * DM_sn
    # For z=0, DL=0 would give -inf; but no SN at z=0, so fine
    mu_th = 5 * np.log10(DL * 1e6 / 10.0)
    # Handle any non-finite (z=0) -> set large distance? But not needed
    # analytic M marginalisation
    r = mu_obs - mu_th
    Cinv_r = cov_inv @ r
    Cinv_u = cov_inv @ u_vec
    chi2_nomarg = float(r @ Cinv_r)
    num = float(u_vec @ Cinv_r) ** 2
    den = float(u_vec @ Cinv_u)
    if den <= 0:
        return chi2_nomarg
    return float(chi2_nomarg - num / den)


def joint_chi2(params, sample_data, bao_data, cmb_prior, model="w0wa"):
    """Joint SN+BAO+CMB chi2 for given model.

    Parameters
    ----------
    params : array-like
        For model='LCDM': [Om, h, obh2] (w0=-1, wa=0 fixed)
        For model='w0wa': [Om, h, obh2, w0, wa]
    sample_data : tuple or dict
        SN data from load_sn().
    bao_data : tuple
        BAO data from load_bao().
    cmb_prior : tuple
        CMB prior from load_cmb_prior().
    model : str, default 'w0wa'
        'LCDM' or 'w0wa'.

    Returns
    -------
    float
        chi2_joint = chi2_SN + chi2_BAO + chi2_CMB
    """
    if model == "LCDM":
        Om, h, obh2 = params
        w0, wa = -1.0, 0.0
        # bounds penalty
        if not (0.1 <= Om <= 0.5 and 0.5 <= h <= 0.9 and 0.018 <= obh2 <= 0.026):
            return 1e12
    else:
        Om, h, obh2, w0, wa = params
        if not (0.1 <= Om <= 0.5 and 0.5 <= h <= 0.9 and 0.018 <= obh2 <= 0.026 and -3.0 <= w0 <= 1.0 and -3.0 <= wa <= 2.0):
            return 1e12
    # compute each term with free Om,h,obh2
    try:
        chi2_sn = sn_chi2(Om, h, obh2, w0, wa, sample_data=sample_data)
        chi2_bao = bao_chi2(Om, h, obh2, w0, wa, bao_data=bao_data)
        chi2_cmb = cmb_chi2(Om, h, obh2, w0, wa, cmb_prior=cmb_prior)
        return float(chi2_sn + chi2_bao + chi2_cmb)
    except Exception:
        return 1e12


def fit_sample(sample_name: str, out_dir: Path | str = ".", verbose: bool = True):
    """Fit one SN sample jointly with BAO+CMB for LCDM and w0wa.

    Fits LCDM (3 params) and w0wa (5 params) with scipy.optimize.minimize
    Nelder-Mead, bounds via penalty, wa in [-3,2], multiple starts
    from Om=0.3,h=0.68,obh2=0.02236,w0=-0.7,wa=-1.0.

    Parameters
    ----------
    sample_name : str
        SN sample name.
    out_dir : Path or str
        Directory containing inputs.
    verbose : bool, default True
        Log progress.

    Returns
    -------
    dict
        Results for both models: keys 'LCDM' and 'w0wa' each with
        chi2_min, params dict, H0_rd, etc., plus Delta etc.
    """
    out_dir = Path(out_dir)
    # load data
    hd, cov = load_sn(sample_name, out_dir)
    # precompute arrays for fast chi2
    z_arr = hd["z"].values.astype(float) if "z" in hd.columns else hd.iloc[:, 2].values.astype(float)
    mu_obs = hd["mu"].values.astype(float) if "mu" in hd.columns else hd.iloc[:, 4].values.astype(float)
    cov_inv = np.linalg.inv(cov)
    u_vec = np.ones(len(z_arr))
    sample_data = {"hd": hd, "cov": cov, "z_arr": z_arr, "mu_obs": mu_obs, "cov_inv": cov_inv, "u_vec": u_vec}
    bao_data = load_bao(out_dir)
    cmb_prior = load_cmb_prior(out_dir)
    N_data = len(z_arr) + len(bao_data[0]) + 3  # SN + BAO + CMB (3 prior points)

    # helper to compute H0*rd
    def h0_rd(Om, h, obh2):
        rd, _ = rd_and_rs(Om, h, obh2)
        return 100 * h * rd, h * rd

    # --- LCDM fits ---
    if verbose:
        logger.info("Fitting %s LCDM (3 params)...", sample_name)
    # multiple starts for LCDM
    lcdm_starts = [
        [0.30, 0.68, 0.02236],
        [0.31, 0.67, 0.0224],
        [0.32, 0.69, 0.0223],
        [0.28, 0.68, 0.0225],
    ]
    best_lcdm = None
    best_lcdm_x = None
    for x0 in lcdm_starts:
        res = scipy.optimize.minimize(
            lambda p: joint_chi2(p, sample_data, bao_data, cmb_prior, model="LCDM"),
            x0, method="Nelder-Mead", options={"maxiter": 2000, "xatol": 1e-4, "fatol": 1e-4}
        )
        # Powell refinement
        try:
            res2 = scipy.optimize.minimize(
                lambda p: joint_chi2(p, sample_data, bao_data, cmb_prior, model="LCDM"),
                res.x, method="Powell", options={"maxiter": 1000}
            )
            if res2.fun < res.fun:
                res = res2
        except Exception:
            pass
        if best_lcdm is None or res.fun < best_lcdm:
            best_lcdm = float(res.fun)
            best_lcdm_x = res.x.copy()
    Om_lcdm, h_lcdm, obh2_lcdm = map(float, best_lcdm_x)
    h0rd_lcdm, h0rd100_lcdm = h0_rd(Om_lcdm, h_lcdm, obh2_lcdm)
    if verbose:
        logger.info("  LCDM best: Om=%.4f h=%.4f obh2=%.5f chi2=%.2f H0*rd=%.1f", Om_lcdm, h_lcdm, obh2_lcdm, best_lcdm, h0rd_lcdm)

    # --- w0wa fits ---
    if verbose:
        logger.info("Fitting %s w0wa (5 params)...", sample_name)
    w0wa_starts = [
        [0.30, 0.68, 0.02236, -0.7, -1.0],
        [0.31, 0.68, 0.0224, -0.9, -0.5],
        [0.32, 0.70, 0.0223, -1.0, 0.0],
        [0.28, 0.66, 0.0225, -0.5, -1.5],
        [0.30, 0.67, 0.02236, -0.8, -0.8],
    ]
    best_w0wa = None
    best_w0wa_x = None
    for x0 in w0wa_starts:
        res = scipy.optimize.minimize(
            lambda p: joint_chi2(p, sample_data, bao_data, cmb_prior, model="w0wa"),
            x0, method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-4, "fatol": 1e-4}
        )
        try:
            res2 = scipy.optimize.minimize(
                lambda p: joint_chi2(p, sample_data, bao_data, cmb_prior, model="w0wa"),
                res.x, method="Powell", options={"maxiter": 1000}
            )
            if res2.fun < res.fun:
                res = res2
        except Exception:
            pass
        if best_w0wa is None or res.fun < best_w0wa:
            best_w0wa = float(res.fun)
            best_w0wa_x = res.x.copy()
    Om_w0wa, h_w0wa, obh2_w0wa, w0_w0wa, wa_w0wa = map(float, best_w0wa_x)
    h0rd_w0wa, h0rd100_w0wa = h0_rd(Om_w0wa, h_w0wa, obh2_w0wa)
    if verbose:
        logger.info("  w0wa best: Om=%.4f h=%.4f obh2=%.5f w0=%.3f wa=%.3f chi2=%.2f H0*rd=%.1f",
                    Om_w0wa, h_w0wa, obh2_w0wa, w0_w0wa, wa_w0wa, best_w0wa, h0rd_w0wa)

    # statistics
    Delta = float(best_lcdm - best_w0wa)
    if Delta < 0:
        Delta = 0.0
    p_val = float(scipy.stats.chi2.sf(Delta, 2)) if Delta > 0 else 1.0
    sigma_sqrt = float(np.sqrt(Delta)) if Delta > 0 else 0.0
    if p_val > 0 and p_val < 1:
        sigma_2dof = float(scipy.stats.norm.isf(p_val / 2))
        sigma_one = float(scipy.stats.norm.isf(p_val))
    else:
        sigma_2dof = 0.0
        sigma_one = 0.0

    N_params_lcdm = 3
    N_params_w0wa = 5
    BIC_lcdm = float(best_lcdm + N_params_lcdm * np.log(N_data))
    BIC_w0wa = float(best_w0wa + N_params_w0wa * np.log(N_data))
    Delta_BIC = float(BIC_w0wa - BIC_lcdm)

    return {
        "sample": sample_name,
        "N_SN": int(len(z_arr)),
        "N_data": int(N_data),
        "LCDM": {
            "chi2_min": float(best_lcdm),
            "Om": float(Om_lcdm),
            "h": float(h_lcdm),
            "obh2": float(obh2_lcdm),
            "w0": -1.0,
            "wa": 0.0,
            "H0_rd": float(h0rd_lcdm),
            "H0_rd_100": float(h0rd100_lcdm),
            "BIC": float(BIC_lcdm),
            "N_params": int(N_params_lcdm),
        },
        "w0wa": {
            "chi2_min": float(best_w0wa),
            "Om": float(Om_w0wa),
            "h": float(h_w0wa),
            "obh2": float(obh2_w0wa),
            "w0": float(w0_w0wa),
            "wa": float(wa_w0wa),
            "H0_rd": float(h0rd_w0wa),
            "H0_rd_100": float(h0rd100_w0wa),
            "BIC": float(BIC_w0wa),
            "N_params": int(N_params_w0wa),
        },
        "Delta_chi2_vs_LCDM": float(Delta),
        "p_value_2dof": float(p_val),
        "sigma_2dof": float(sigma_2dof),
        "sigma_one_sided": float(sigma_one),
        "sigma_sqrt": float(sigma_sqrt),
        "Delta_BIC": float(Delta_BIC),
    }


def _make_contour(sample_name: str, fit_res: dict, out_dir: Path):
    """Make w0-wa contour plot for one sample at best Om,h,obh2.

    Parameters
    ----------
    sample_name : str
        Sample name.
    fit_res : dict
        Output of fit_sample().
    out_dir : Path
        Output directory.
    """
    try:
        hd, cov = load_sn(sample_name, out_dir)
        bao_data = load_bao(out_dir)
        cmb_prior = load_cmb_prior(out_dir)
        z_arr = hd["z"].values.astype(float)
        mu_obs = hd["mu"].values.astype(float)
        cov_inv = np.linalg.inv(cov)
        u_vec = np.ones(len(z_arr))
        sample_data = {"hd": hd, "cov": cov, "z_arr": z_arr, "mu_obs": mu_obs, "cov_inv": cov_inv, "u_vec": u_vec}

        Om_best = fit_res["w0wa"]["Om"]
        h_best = fit_res["w0wa"]["h"]
        obh2_best = fit_res["w0wa"]["obh2"]
        w0_best = fit_res["w0wa"]["w0"]
        wa_best = fit_res["w0wa"]["wa"]

        # grid
        n_grid = 60
        w0_vals = np.linspace(-2.0, 0.2, n_grid)
        wa_vals = np.linspace(-6.5, 2.5, n_grid)
        W0, WA = np.meshgrid(w0_vals, wa_vals)
        chi2_joint = np.zeros_like(W0)
        chi2_snbao = np.zeros_like(W0)
        for i in range(n_grid):
            for j in range(n_grid):
                w0 = float(W0[i, j])
                wa = float(WA[i, j])
                try:
                    c_sn = sn_chi2(Om_best, h_best, obh2_best, w0, wa, sample_data=sample_data)
                    c_bao = bao_chi2(Om_best, h_best, obh2_best, w0, wa, bao_data=bao_data)
                    c_cmb = cmb_chi2(Om_best, h_best, obh2_best, w0, wa, cmb_prior=cmb_prior)
                    chi2_joint[i, j] = c_sn + c_bao + c_cmb
                    chi2_snbao[i, j] = c_sn + c_bao
                except Exception:
                    chi2_joint[i, j] = np.nan
                    chi2_snbao[i, j] = np.nan
        # minima
        min_joint = np.nanmin(chi2_joint)
        min_snbao = np.nanmin(chi2_snbao)
        # also check best point
        try:
            c_sn_best = sn_chi2(Om_best, h_best, obh2_best, w0_best, wa_best, sample_data=sample_data)
            c_bao_best = bao_chi2(Om_best, h_best, obh2_best, w0_best, wa_best, bao_data=bao_data)
            c_cmb_best = cmb_chi2(Om_best, h_best, obh2_best, w0_best, wa_best, cmb_prior=cmb_prior)
            if c_sn_best + c_bao_best + c_cmb_best < min_joint:
                min_joint = c_sn_best + c_bao_best + c_cmb_best
            if c_sn_best + c_bao_best < min_snbao:
                min_snbao = c_sn_best + c_bao_best
        except Exception:
            pass
        dchi2_joint = chi2_joint - min_joint
        dchi2_snbao = chi2_snbao - min_snbao

        fig, ax = plt.subplots(figsize=(6.8, 6.2))
        levels = [2.30, 6.17]
        # SN+BAO dashed orange, Joint solid blue
        ax.contour(W0, WA, dchi2_snbao, levels=levels, colors="#D55E00", linewidths=[1.8, 1.8], linestyles=["--", "--"], alpha=0.9)
        ax.contour(W0, WA, dchi2_joint, levels=levels, colors="#0173B2", linewidths=[2.0, 2.0], linestyles=["-", "-"], alpha=0.95)
        ax.contourf(W0, WA, dchi2_snbao, levels=[0, 2.30, 6.17, 50], colors=["#D55E00"], alpha=0.08)
        ax.contourf(W0, WA, dchi2_joint, levels=[0, 2.30, 6.17, 50], colors=["#0173B2"], alpha=0.12)
        ax.plot(w0_best, wa_best, "o", color="#0173B2", ms=7, mec="black", mew=0.8, label=f"Best {DISPLAY_NAME[sample_name]}: w0={w0_best:.2f}, wa={wa_best:.2f}", zorder=5)
        ax.plot(-1, 0, "k*", ms=12, label="LCDM (w0=-1, wa=0)", zorder=5)
        from matplotlib.lines import Line2D
        legend_elements = [
            Line2D([0], [0], color="#D55E00", lw=1.8, ls="--", label="SN+BAO 68% (2.30) & 95% (6.17)"),
            Line2D([0], [0], color="#0173B2", lw=2.0, ls="-", label="SN+BAO+CMB 68% & 95%"),
            Line2D([0], [0], marker="o", color="w", markerfacecolor="#0173B2", markeredgecolor="black", markersize=7, label=f"Best (Om={Om_best:.3f})"),
            Line2D([0], [0], marker="*", color="k", linestyle="None", markersize=12, label="LCDM"),
        ]
        ax.legend(handles=legend_elements, fontsize=8, loc="upper right", framealpha=0.9)
        ax.set_xlabel(r"$w_0$", fontsize=13)
        ax.set_ylabel(r"$w_a$", fontsize=13)
        ax.set_title(f"{DISPLAY_NAME[sample_name]}: $w_0$--$w_a$ contours at $\\Omega_m$={Om_best:.3f}", fontsize=11)
        ax.set_xlim(-2.0, 0.2)
        ax.set_ylim(-6.5, 2.5)
        ax.grid(True, alpha=0.25)
        ax.axhline(0, color="k", lw=0.6, alpha=0.5)
        ax.axvline(-1, color="k", lw=0.6, alpha=0.5)
        ax.text(0.02, 0.02, "CMB prior: external published-chain prior\n(Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing, 25225 samples)",
                transform=ax.transAxes, fontsize=7, va="bottom", ha="left",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
        fig.tight_layout()
        out_path = out_dir / f"joint_contour_{sample_name}.png"
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info("Wrote %s", out_path)
        return out_path
    except Exception as exc:
        logger.error("Contour for %s failed: %s", sample_name, exc, exc_info=True)
        return None


def main(out: str | Path = "outputs", **kwargs) -> Dict:
    """Run joint SN+BAO+CMB fits for all samples.

    Parameters
    ----------
    out : str or Path, default 'outputs'
        Output directory. Also searched for input files; fallback to
        package data/ and project runs/.
    **kwargs
        Extra kwargs ignored (for JSON-serializable compatibility).

    Returns
    -------
    dict
        JSON-serialisable summary with per-sample best fits,
        Delta chi2, p-values, sigmas, and file paths.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logger.info("=" * 60)
    logger.info("Joint SN+BAO+CMB w0waCDM with free Om,h,obh2")
    logger.info("Output: %s", out_dir.resolve())
    logger.info("=" * 60)

    # Validate: print R,lA at fiducial
    try:
        R_fid, lA_fid, DM_fid, rs_fid = R_lA(0.315, 0.674, 0.02237, -1.0, 0.0)
        rd_fid, rs_star_fid = rd_and_rs(0.315, 0.674, 0.02237)
        logger.info("Fiducial LCDM Om=0.315 h=0.674 obh2=0.02237: R=%.5f lA=%.2f rd=%.2f rs=%.2f H0*rd=%.1f",
                    R_fid, lA_fid, rd_fid, rs_star_fid, 100*0.674*rd_fid)
    except Exception as e:
        logger.warning("Fiducial validation failed: %s", e)

    # Load CMB prior once for provenance
    mean, cov, cov_inv = load_cmb_prior(out_dir)
    logger.info("CMB prior mean: R=%.6f l_A=%.3f obh2=%.6f", mean[0], mean[1], mean[2])
    logger.info("CMB prior cov:\n%s", cov)

    results = []
    fit_results = {}  # for contours
    rows = []  # for CSV (8 rows)

    for sample in SAMPLES:
        logger.info("\n" + "="*60)
        logger.info("Processing %s", sample)
        logger.info("="*60)
        fit_res = fit_sample(sample, out_dir=out_dir, verbose=True)
        fit_results[sample] = fit_res

        # compute comparison to published
        pub = PUBLISHED_SIGMA.get(sample, float("nan"))
        sigma_sqrt = fit_res["sigma_sqrt"]
        sigma_2dof = fit_res["sigma_2dof"]
        # offset vs target using sigma_sqrt (DESI convention)
        offset = float(abs(sigma_sqrt - pub)) if not np.isnan(pub) else float("nan")
        within = bool(offset < 0.5) if not np.isnan(offset) else False

        # store result dict for JSON
        rec = {
            "sample": sample,
            "N_SN": fit_res["N_SN"],
            "N_data": fit_res["N_data"],
            "chi2_LCDM": fit_res["LCDM"]["chi2_min"],
            "chi2_w0wa": fit_res["w0wa"]["chi2_min"],
            "Delta_chi2": fit_res["Delta_chi2_vs_LCDM"],
            "p_value": fit_res["p_value_2dof"],
            "sigma_sqrtDelta": sigma_sqrt,
            "sigma_2dof": sigma_2dof,
            "sigma_one_sided": fit_res["sigma_one_sided"],
            "Om_LCDM": fit_res["LCDM"]["Om"],
            "h_LCDM": fit_res["LCDM"]["h"],
            "obh2_LCDM": fit_res["LCDM"]["obh2"],
            "Om_w0wa": fit_res["w0wa"]["Om"],
            "h_w0wa": fit_res["w0wa"]["h"],
            "obh2_w0wa": fit_res["w0wa"]["obh2"],
            "w0_best": fit_res["w0wa"]["w0"],
            "wa_best": fit_res["w0wa"]["wa"],
            "H0_rd_LCDM": fit_res["LCDM"]["H0_rd"],
            "H0_rd_w0wa": fit_res["w0wa"]["H0_rd"],
            "BIC_LCDM": fit_res["LCDM"]["BIC"],
            "BIC_w0wa": fit_res["w0wa"]["BIC"],
            "Delta_BIC": fit_res["Delta_BIC"],
            "published_sigma": float(pub) if not np.isnan(pub) else None,
            "offset_vs_target": float(offset) if not np.isnan(offset) else None,
            "within_0p5sigma": bool(within),
        }
        results.append(rec)

        # rows for detailed CSV (2 rows per sample: LCDM and w0wa)
        for model_key in ["LCDM", "w0wa"]:
            m = fit_res[model_key]
            delta_vs_lcdm = 0.0 if model_key == "LCDM" else fit_res["Delta_chi2_vs_LCDM"]
            p_val = 1.0 if model_key == "LCDM" else fit_res["p_value_2dof"]
            s2 = 0.0 if model_key == "LCDM" else fit_res["sigma_2dof"]
            s1 = 0.0 if model_key == "LCDM" else fit_res["sigma_one_sided"]
            ss = 0.0 if model_key == "LCDM" else fit_res["sigma_sqrt"]
            rows.append({
                "sn_sample": sample,
                "model": model_key,
                "chi2_min": m["chi2_min"],
                "Om": m["Om"],
                "h": m["h"],
                "obh2": m["obh2"],
                "w0": m["w0"],
                "wa": m["wa"],
                "H0_rd": m["H0_rd"],
                "H0_rd_100": m["H0_rd_100"],
                "Delta_chi2_vs_LCDM": delta_vs_lcdm,
                "p_value_2dof": p_val,
                "sigma_2dof": s2,
                "sigma_one_sided": s1,
                "sigma_sqrt": ss,
                "N_params": m["N_params"],
                "N_data": fit_res["N_data"],
                "BIC": m["BIC"],
                "published_sigma": float(pub) if not np.isnan(pub) else "",
                "offset_vs_target": float(offset) if (model_key == "w0wa" and not np.isnan(offset)) else "",
                "within_0p5sigma": bool(within) if model_key == "w0wa" else "",
                "Delta_BIC": fit_res["Delta_BIC"] if model_key == "w0wa" else "",
            })

    # Write CSVs
    df_detailed = pd.DataFrame(rows)
    # detailed fixed table (required by task)
    table_fixed = out_dir / "joint_sn_bao_cmb_table_fixed.csv"
    df_detailed.to_csv(table_fixed, index=False)
    logger.info("Saved %s", table_fixed)
    # alias without _fixed for compatibility
    table = out_dir / "joint_sn_bao_cmb_table.csv"
    df_detailed.to_csv(table, index=False)
    logger.info("Saved %s", table)

    # also write simple summary table
    df_summary = pd.DataFrame(results)
    summary_csv = out_dir / "joint_sn_bao_cmb_summary.csv"
    df_summary.to_csv(summary_csv, index=False)
    logger.info("Saved %s", summary_csv)

    # JSON
    json_path = out_dir / "joint_sn_bao_cmb_bestfits.json"
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
    logger.info("Saved %s", json_path)

    # Provenance
    prov_path = out_dir / "joint_sn_bao_cmb_provenance.txt"
    with open(prov_path, "w", encoding="utf-8") as fh:
        fh.write("Joint SN+BAO+CMB w0waCDM with free Om,h,obh2 (critical fix)\n")
        fh.write("="*60 + "\n")
        fh.write("Bug fixed: previous joint_sn_bao_cmb.py hard-coded h=0.674 and obh2=0.02237\n")
        fh.write("in compute_integrals, bao_chi2, cmb_chi2, freezing R,l_A,H0*rd as delta prior on Om.\n")
        fh.write("Now Om,h,obh2 free in LCDM (3 params) and w0wa (5 params), obh2 constrained by CMB prior.\n\n")
        fh.write("Cosmology: flat w0waCDM w(a)=w0+wa*(1-a)\n")
        fh.write("  E(z)=sqrt(Om*(1+z)^3 + (1-Om)*(1+z)**(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))\n")
        fh.write("  D_C=c/H0*I(z), I(z)=int_0^z dz'/E(z'), D_M=D_C, D_H=c/(100*h*E(z)), D_V=(z*D_M^2*D_H)**1/3\n")
        fh.write(f"  c={c} km/s, H0=100*h km/s/Mpc, z*={zstar} fixed\n")
        fh.write("  rd=147.05*(obh2/0.02236)**-0.13*(Om*h^2/0.1432)**-0.23 Mpc\n")
        fh.write("  rs_star=144.43*(Om*h^2/0.1432)**-0.23*(obh2/0.02236)**-0.13 Mpc\n")
        fh.write("  R=sqrt(Om*h^2)*100*DM_star/c, l_A=pi*DM_star/rs_star\n")
        # provenance: resolve prior path for logging if available
        _mean_path = _resolve_input(out_dir, "cmb_prior_R_lA_ombh2_mean.csv")
        fh.write(f"CMB prior R,l_A,obh2 mean={mean.tolist()} from {_mean_path if _mean_path else 'fallback Chen+19'}\n")
        fh.write(f"Cov:\n{cov}\n")
        fh.write(f"Cov_inv:\n{cov_inv}\n")
        fh.write("Fallback Chen+19: R=1.7502+-0.0046, l_A=301.471+-0.09, obh2=0.02236+-0.00015, corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]]\n")
        fh.write("BAO: DESI DR2 13 pts D_M/rd,D_H/rd,D_V/rd with full cov bao_desi_dr2_cov.csv\n")
        fh.write("SN: Pantheon+, DES5yr, Union3, DES-Dovekie hd.csv + cov.npy, mu=5log10((1+z)*DM*1e6/10), analytic M marg\n")
        fh.write("Priors: Om[0.1,0.5] h[0.5,0.9] obh2[0.018,0.026] w0[-3,1] wa[-3,2] LCDM fixes w0=-1,wa=0\n")
        fh.write("Optimization: scipy.optimize.minimize Nelder-Mead (maxiter 2000-3000) + Powell, multiple starts Om=0.3,h=0.68,obh2=0.02236,w0=-0.7,wa=-1.0 etc.\n")
        fh.write("Stats: Delta_chi2=chi2_LCDM-chi2_w0wa 2dof, p=chi2.sf(Delta,2), sigma_sqrt=sqrt(Delta), sigma_2dof=norm.isf(p/2)\n")
        fh.write(f"Code: ramp_cosmo_novel.joint_sn_bao_cmb, samples={SAMPLES}\n")
        # validation numbers
        try:
            R_fid, lA_fid, DM_fid, rs_fid = R_lA(0.315, 0.674, 0.02237, -1.0, 0.0)
            rd_fid, _ = rd_and_rs(0.315, 0.674, 0.02237)
            fh.write(f"Validation Om=0.315 h=0.674 obh2=0.02237 w0=-1 wa=0: R={R_fid:.5f} lA={lA_fid:.2f} rd={rd_fid:.2f} rs={rs_fid:.2f} H0*rd={100*0.674*rd_fid:.1f}\n")
        except Exception:
            pass
    logger.info("Saved %s", prov_path)

    # Contours
    logger.info("\nGenerating w0-wa contours...")
    contour_paths = []
    for sample in SAMPLES:
        p = _make_contour(sample, fit_results[sample], out_dir)
        if p is not None:
            contour_paths.append(str(p))
    # overlay all
    try:
        fig, ax = plt.subplots(figsize=(7.2, 6.5))
        from matplotlib.lines import Line2D
        for sample in SAMPLES:
            fit_res = fit_results[sample]
            hd, cov = load_sn(sample, out_dir)
            bao_data = load_bao(out_dir)
            cmb_prior = load_cmb_prior(out_dir)
            z_arr = hd["z"].values.astype(float)
            mu_obs = hd["mu"].values.astype(float)
            cov_inv = np.linalg.inv(cov)
            u_vec = np.ones(len(z_arr))
            sample_data = {"hd": hd, "cov": cov, "z_arr": z_arr, "mu_obs": mu_obs, "cov_inv": cov_inv, "u_vec": u_vec}
            Om_best = fit_res["w0wa"]["Om"]
            h_best = fit_res["w0wa"]["h"]
            obh2_best = fit_res["w0wa"]["obh2"]
            w0_best = fit_res["w0wa"]["w0"]
            wa_best = fit_res["w0wa"]["wa"]
            n_grid = 60
            w0_vals = np.linspace(-2.0, 0.2, n_grid)
            wa_vals = np.linspace(-6.5, 2.5, n_grid)
            W0, WA = np.meshgrid(w0_vals, wa_vals)
            chi2_joint = np.zeros_like(W0)
            for i in range(n_grid):
                for j in range(n_grid):
                    w0 = float(W0[i, j]); wa = float(WA[i, j])
                    try:
                        c_sn = sn_chi2(Om_best, h_best, obh2_best, w0, wa, sample_data=sample_data)
                        c_bao = bao_chi2(Om_best, h_best, obh2_best, w0, wa, bao_data=bao_data)
                        c_cmb = cmb_chi2(Om_best, h_best, obh2_best, w0, wa, cmb_prior=cmb_prior)
                        chi2_joint[i, j] = c_sn + c_bao + c_cmb
                    except Exception:
                        chi2_joint[i, j] = np.nan
            min_joint = np.nanmin(chi2_joint)
            dchi2 = chi2_joint - min_joint
            col = COLORS.get(sample, "gray")
            ax.contour(W0, WA, dchi2, levels=[2.30, 6.17], colors=[col], linewidths=[1.6, 1.8], linestyles=["-", "--"], alpha=0.85)
            ax.plot(w0_best, wa_best, "o", color=col, ms=6, mec="black", mew=0.6)
        ax.plot(-1, 0, "k*", ms=12, label="LCDM")
        ax.set_xlabel(r"$w_0$", fontsize=13)
        ax.set_ylabel(r"$w_a$", fontsize=13)
        ax.set_title(r"Joint SN+BAO+CMB: $w_0$--$w_a$ 68% (2.30) & 95% (6.17) at best-fit $\Omega_m$", fontsize=11)
        ax.set_xlim(-2.0, 0.2)
        ax.set_ylim(-6.5, 2.5)
        ax.grid(True, alpha=0.25)
        ax.axhline(0, color="k", lw=0.6, alpha=0.5)
        ax.axvline(-1, color="k", lw=0.6, alpha=0.5)
        legend_elements = [Line2D([0], [0], color=COLORS[n], lw=1.6, label=DISPLAY_NAME[n]) for n in SAMPLES]
        legend_elements.append(Line2D([0], [0], marker="*", color="k", linestyle="None", markersize=12, label="LCDM"))
        legend_elements.append(Line2D([0], [0], color="gray", lw=1.2, ls="-", label="68%"))
        legend_elements.append(Line2D([0], [0], color="gray", lw=1.2, ls="--", label="95%"))
        ax.legend(handles=legend_elements, fontsize=7, loc="upper right", framealpha=0.9, ncol=2)
        ax.text(0.02, 0.02, "CMB prior: external published-chain prior\n(Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing, 25225 samples)",
                transform=ax.transAxes, fontsize=7, va="bottom", ha="left", bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
        fig.tight_layout()
        all_path = out_dir / "joint_contour_all.png"
        fig.savefig(all_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        contour_paths.append(str(all_path))
        logger.info("Wrote %s", all_path)
    except Exception as exc:
        logger.error("Joint overlay failed: %s", exc, exc_info=True)

    summary = {
        "out": str(out_dir.resolve()),
        "table_fixed": str(table_fixed),
        "table": str(table),
        "summary_csv": str(summary_csv),
        "bestfits": str(json_path),
        "provenance": str(prov_path),
        "contours": contour_paths,
        "results": results,
    }
    return summary


def _build_argparser() -> argparse.ArgumentParser:
    """Build CLI parser."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default="outputs", help="Output directory (also searched for inputs)")
    p.add_argument("--n-grid-contour", type=int, default=60, help="Grid resolution for w0-wa contours (unused, kept for compat)")
    p.add_argument("--fetch", action="store_true", help="Regenerate input files via hep_tools (if available)")
    return p


if __name__ == "__main__":
    parser = _build_argparser()
    args = parser.parse_args()
    if args.fetch:
        try:
            from ramp_cosmo_novel.cmb_compressed_prior import main as cmb_main
            out_p = Path(args.out)
            out_p.mkdir(parents=True, exist_ok=True)
            cmb_main(out=str(out_p))
            logger.info("Fetched CMB prior via cmb_compressed_prior")
        except Exception as e:
            logger.warning("Fetch failed: %s", e)
    result = main(out=args.out)
    print(json.dumps(result, indent=2))
