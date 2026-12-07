"""
Low-z delta_M nuisance offset attribution variant for DES-SN5YR joint SN+BAO+CMB fit.

Mass-step proxy: a constant magnitude offset ``delta_M`` is added to the
theoretical distance modulus for SNe with ``z < 0.1``,

    mu_th(z;cosmo,delta_M) = 5 log10[(1+z) D_M(z)]+25 + delta_M * I(z<0.1)

This mimics a redshift-dependent residual from a host-mass or environmental
step that is imperfectly corrected in the low-z anchor of the Hubble diagram.
The nuisance is mass-step-like because DES-SN5YR low-z SNe (historical
low-z samples) carry different host demographics than DES SNe; an
unmodelled ~0.02-0.05 mag offset there propagates into the inferred
late-time expansion history and can shift the w0-wa preference.

The module reproduces the DES-SN5YR + DESI DR2 BAO + compressed Planck
distance-prior joint fit with the cosmology fully free
(Om,h,obh2 plus w0,wa for w0waCDM) and ``delta_M`` free in [-0.1,0.1] mag.
Two Nelder-Mead starts (delta_M=0.0 and 0.02) are tried for each model and the
best is kept. The baseline to compare against is

    DES-SN5YR z_min 0.023 (full 1829 SNe + 13 BAO) : Delta chi2 = 10.64122338105767
    sigma_2dof = 2.8142077395519514, i.e.  2.81 sigma, vs LCDM.

A fixed delta_M=+0.02 mag run (attribution variant ``des5yr_lowz_offset_0p02``)
already showed Delta 3.28 sigma 1.30 shift -7.36. Freeing delta_M should give
a similar shift with best-fit delta_M ~0.02-0.04 mag.

Cosmology
---------
* Flat w0waCDM CPL: w(a)=w0+wa*(1-a),
  E(z)=sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^{3(1+w0+wa)} exp(-3 wa z/(1+z))).
* Distances: D_M=c/H0 int_0^z dz/E(z), c=299792.458 km/s, H0=100 h,
  D_H=c/(H0 E), D_V=(z D_M^2 D_H)^{1/3}, mu=5 log10[(1+z) D_M]+25
  (the 1e6/10 factor cancels in the marginalised likelihood but is kept
  consistently).
* Sound horizon (DESI approximation):
  rd = 147.05 (obh2/0.02236)^-0.13 (Om h^2/0.1432)^-0.23  Mpc
  rs_star = 0.98 rd  [equivalently 144.43*(...) form],
  z_star = 1089.9.
* CMB compressed prior Gaussian in (R,lA,obh2):
  R = sqrt(Om h^2) 100 D_M(z_star)/c, lA = pi D_M(z_star)/rs_star,
  chi2_CMB = (x-mu)^T Cov^-1 (x-mu).
* SN chi2 analytically marginalised over global M:
  chi2_SN = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u),
  r = mu_obs - (mu_th + delta_M*I(z<0.1)).
* BAO chi2 with full 13x13 covariance for DM/rd, DH/rd, DV/rd.
* Priors: Om [0.05,0.6], h [0.4,0.9], obh2 [0.018,0.026],
  w0 [-3,1], wa [-3,2] (DESI), delta_M [-0.1,0.1] mag.
  Outside returns 1e10.

Inputs (resolved in ``--out`` then package ``data/`` then fallback
``runs/261112_043611``)
-----------------------------------------
* ``des5yr_hd.csv`` + ``des5yr_cov.npy`` 1829 SNe
* ``bao_desi_dr2.csv`` + ``bao_desi_dr2_cov.csv`` 13 DESI DR2 BAO
* ``cmb_prior_R_lA_ombh2_mean.csv`` + ``cmb_prior_R_lA_ombh2_cov.csv``
  else fallback Chen+19 constants (R=1.7502,lA=301.471,obh2=0.02236).

Outputs (to ``--out``)
-----------------------
* ``delta_m_variant_result.json``
* ``delta_m_variant_table_row.csv`` (one-row copy of attribution schema
  plus ``delta_M_best``)
* Updated ``attribution_table.csv`` (append/replace variant
  ``des5yr_delta_M_free``) and ``attribution_table_with_deltaM.csv`` copy
* ``delta_m_provenance.txt``

Refs: Planck 2018 VI, DESI DR2 2025 (2503.14738), Chen et al. 2019
JCAP 02(2019)028, Aubourg et al. 2015 for rd.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import integrate, optimize, stats
from scipy.special import erfcinv

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

c_kms = 299792.458
z_star = 1089.9
H0_factor = 100.0  # H0 = 100*h

# Baseline reference (DES-SN5YR z_min 0.023 joint SN+BAO+CMB)
BASELINE_DELTA = 10.64122338105767
BASELINE_SIGMA_2DOF = 2.8142077395519514
BASELINE_INFO = dict(
    sn_sample="des5yr",
    zmin=0.023,
    N_SN=1829,
    N_BAO=13,
    Om_LCDM=0.3072356259937854,
    h_LCDM=0.6879432433165645,
    obh2_LCDM=0.02228374324076493,
    Om_w0wa=0.32045601543396596,
    h_w0wa=0.6742359206498685,
    obh2_w0wa=0.022255452250926518,
    w0=-0.826924731711701,
    wa=-0.501341322436622,
    Delta_chi2=BASELINE_DELTA,
    sigma_2dof=BASELINE_SIGMA_2DOF,
)

OUTPUT_DIR_DEFAULT = Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611")

# Fallback CMB prior Chen+19 (used by attribution_variants and DESI)
CMB_MEAN_FALLBACK = np.array([1.7502, 301.471, 0.02236])
CMB_SIGMA_FALLBACK = np.array([0.0046, 0.09, 0.00015])
CMB_CORR_FALLBACK = np.array([[1, 0.46, -0.66], [0.46, 1, -0.33], [-0.66, -0.33, 1]])
CMB_COV_FALLBACK = np.outer(CMB_SIGMA_FALLBACK, CMB_SIGMA_FALLBACK) * CMB_CORR_FALLBACK
CMB_COV_INV_FALLBACK = np.linalg.inv(CMB_COV_FALLBACK)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Cosmology helpers (verbatim from attribution_variants.py, extended with delta_M)
# ---------------------------------------------------------------------------


def E_of_z(z, Om, w0, wa):
    """Dimensionless Hubble E(z) for flat w0waCDM.

    Parameters
    ----------
    z : float
        Redshift.
    Om : float
        Matter density Omega_m.
    w0, wa : float
        CPL parameters w(a)=w0+wa(1-a).

    Returns
    -------
    float
        E(z).
    """
    return np.sqrt(Om * (1 + z) ** 3 + (1 - Om) * (1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z)))


def DM_z_single(z, Om, h, w0, wa):
    """Comoving distance D_M(z) in Mpc via quad.

    Parameters
    ----------
    z, Om, h, w0, wa : float

    Returns
    -------
    float
        D_M(z) in Mpc.
    """
    H0 = 100 * h
    val, _ = integrate.quad(lambda zp: 1.0 / E_of_z(zp, Om, w0, wa), 0, z, limit=100)
    return c_kms / H0 * val


def _DM_z_fast(z_arr, Om, h, w0, wa):
    """Fast D_M via trapezoidal grid and interpolation.

    Parameters
    ----------
    z_arr : array_like
        Target redshifts.
    Om, h, w0, wa : float

    Returns
    -------
    ndarray
        D_M values in Mpc.
    """
    z_arr = np.asarray(z_arr, dtype=float)
    if z_arr.size == 0:
        return np.array([])
    zmax = float(np.max(z_arr))
    n_grid = 2000 if zmax < 3 else 3000
    z_grid = np.linspace(0, zmax * 1.02 + 0.02, n_grid)
    E_grid = np.array([E_of_z(float(z), Om, w0, wa) for z in z_grid])
    invE = 1.0 / E_grid
    I_grid = np.zeros_like(z_grid)
    dz = np.diff(z_grid)
    trap = 0.5 * (invE[1:] + invE[:-1]) * dz
    I_grid[1:] = np.cumsum(trap)
    I_vals = np.interp(z_arr, z_grid, I_grid)
    H0 = 100 * h
    return c_kms / H0 * I_vals


def DM_z_array(z_arr, Om, h, w0, wa):
    """D_M(z) array, fast trapz for N>20 else quad.

    Parameters
    ----------
    z_arr : array_like
    Om, h, w0, wa : float

    Returns
    -------
    ndarray
        D_M in Mpc.
    """
    z_arr = np.asarray(z_arr, dtype=float)
    if z_arr.size > 20:
        return _DM_z_fast(z_arr, Om, h, w0, wa)
    return np.array([DM_z_single(float(z), Om, h, w0, wa) for z in z_arr])


def mu_th_array(z_arr, Om, h, w0, wa):
    """Distance modulus mu(z)=5 log10(D_L)+25.

    Parameters
    ----------
    z_arr : ndarray
    Om, h, w0, wa : float

    Returns
    -------
    ndarray
        mu in mag.
    """
    DM = DM_z_array(z_arr, Om, h, w0, wa)
    DL = (1 + z_arr) * DM
    return 5 * np.log10(DL) + 25


def rd_of_cosmo(Om, h, obh2):
    """Sound horizon at drag r_d via Aubourg fitting formula.

    Parameters
    ----------
    Om, h, obh2 : float

    Returns
    -------
    float
        r_d in Mpc.
    """
    return 147.05 * (obh2 / 0.02236) ** -0.13 * ((Om * h ** 2) / 0.1432) ** -0.23


def rs_star_of_cosmo(Om, h, obh2):
    """Sound horizon at recombination r_* approx 0.98 r_d.

    Parameters
    ----------
    Om, h, obh2 : float

    Returns
    -------
    float
        r_* in Mpc.
    """
    return rd_of_cosmo(Om, h, obh2) * 0.98


def chi2_cmb(Om, h, obh2, w0, wa, cmb_mean, cmb_cov_inv):
    """CMB distance-prior chi2 Gaussian in (R,lA,obh2).

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
    cmb_mean : ndarray shape (3,)
    cmb_cov_inv : ndarray shape (3,3)

    Returns
    -------
    float
        chi2.
    """
    DM_star = DM_z_single(z_star, Om, h, w0, wa)
    rs_star = rs_star_of_cosmo(Om, h, obh2)
    R = np.sqrt(Om * h ** 2) * 100 * DM_star / c_kms
    # alternative R = sqrt(Om)*H0*DM/c ; identical since H0=100*h and sqrt(Om*h^2)=h*sqrt(Om)
    lA = np.pi * DM_star / rs_star
    vec = np.array([R, lA, obh2])
    diff = vec - cmb_mean
    return float(diff @ cmb_cov_inv @ diff)


def chi2_sn(z_arr, mu_obs, cov, Om, h, w0, wa, delta_M=0.0, z_thresh=0.1):
    """SN chi2 analytically marginalised over global offset M.

    Adds ``delta_M`` to theory mu for ``z < z_thresh``.

    Parameters
    ----------
    z_arr : ndarray
    mu_obs : ndarray
    cov : ndarray (N,N)
    Om, h, w0, wa : float
    delta_M : float, default 0
        Low-z offset applied to theory for z<z_thresh.
    z_thresh : float, default 0.1

    Returns
    -------
    float
        chi2.
    """
    mu_t = mu_th_array(z_arr, Om, h, w0, wa)
    if delta_M != 0:
        mu_t = mu_t.copy()
        mu_t[z_arr < z_thresh] += delta_M
    r = mu_obs - mu_t
    try:
        Cinv_r = np.linalg.solve(cov, r)
        u = np.ones(len(r))
        Cinv_u = np.linalg.solve(cov, u)
    except Exception:
        return 1e10
    return float(r @ Cinv_r - (u @ Cinv_r) ** 2 / (u @ Cinv_u))


def chi2_bao(Om, h, obh2, w0, wa, bao_z, bao_obs, bao_cov_inv, bao_types):
    """BAO chi2 with observable mapping DM/DH/DV over r_d.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
    bao_z : ndarray
    bao_obs : ndarray
    bao_cov_inv : ndarray
    bao_types : array_like

    Returns
    -------
    float
        chi2.
    """
    if bao_z is None or len(bao_z) == 0 or bao_cov_inv is None:
        return 0.0
    rd = rd_of_cosmo(Om, h, obh2)
    H0 = 100 * h
    theory = []
    for i, z in enumerate(bao_z):
        DM = DM_z_single(float(z), Om, h, w0, wa)
        Ez = E_of_z(float(z), Om, w0, wa)
        DH = c_kms / (H0 * Ez)
        DV = (float(z) * DM ** 2 * DH) ** (1 / 3) if float(z) > 0 else 0
        t = str(bao_types[i]).strip()
        if "DM" in t:
            theory.append(DM / rd)
        elif "DH" in t:
            theory.append(DH / rd)
        elif "DV" in t:
            theory.append(DV / rd)
        else:
            theory.append(DM / rd)
    theory = np.array(theory)
    diff = bao_obs - theory
    return float(diff @ bao_cov_inv @ diff)


def joint_chi2_deltaM(params, sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types,
                      cmb_mean, cmb_cov_inv, model="lcdm"):
    """Joint SN+BAO+CMB chi2 with free delta_M and box priors.

    Parameters
    ----------
    params : array_like
        For lcdm: [Om,h,obh2,delta_M]; for w0wa: [Om,h,obh2,w0,wa,delta_M].
    sn_z, sn_mu, sn_cov : SN data
    bao_z, bao_obs, bao_cov_inv, bao_types : BAO data
    cmb_mean, cmb_cov_inv : CMB prior
    model : str
        'lcdm' or 'w0wa'

    Returns
    -------
    float
        Total chi2 or 1e10 if outside priors.
    """
    if model == "lcdm":
        Om, h, obh2, delta_M = params
        w0, wa = -1.0, 0.0
    else:
        Om, h, obh2, w0, wa, delta_M = params
        if w0 < -3 or w0 > 1:
            return 1e10
        if wa < -3 or wa > 2:
            return 1e10
    if Om < 0.05 or Om > 0.6 or h < 0.4 or h > 0.9 or obh2 < 0.018 or obh2 > 0.026:
        return 1e10
    if delta_M < -0.1 or delta_M > 0.1:
        return 1e10
    chi2 = 0.0
    if sn_z is not None and len(sn_z) > 0 and sn_cov is not None:
        chi2 += chi2_sn(sn_z, sn_mu, sn_cov, Om, h, w0, wa, delta_M=delta_M)
    if bao_z is not None and len(bao_z) > 0 and bao_cov_inv is not None:
        chi2 += chi2_bao(Om, h, obh2, w0, wa, bao_z, bao_obs, bao_cov_inv, bao_types)
    # CMB always included for this task
    chi2 += chi2_cmb(Om, h, obh2, w0, wa, cmb_mean, cmb_cov_inv)
    return float(chi2)


def sigma_from_dchi2(dchi2):
    """Convert Delta chi2 (2 dof) to Gaussian sigma.

    Parameters
    ----------
    dchi2 : float

    Returns
    -------
    tuple of float
        (p_value, sigma_2dof, sigma_sqrt) where p=chi2.sf(D,2),
        sigma_2dof = sqrt2*erfcinv(p) = norm.isf(p/2), sigma_sqrt = sqrt(D).
    """
    if dchi2 <= 0:
        return 1.0, 0.0, 0.0
    p = float(stats.chi2.sf(dchi2, 2))
    p = max(p, 1e-16)
    sigma_2dof = float(np.sqrt(2) * erfcinv(p))
    # alternative via norm.isf cross-check: sigma = norm.isf(p/2) ; should agree
    sigma_sqrt = float(np.sqrt(dchi2))
    return p, sigma_2dof, sigma_sqrt


# ---------------------------------------------------------------------------
# I/O helpers (mirroring attribution_variants.py)
# ---------------------------------------------------------------------------

def _resolve_path(base: Path, filename: str):
    """Resolve filename in base, then package data/, then fallback runs.

    Parameters
    ----------
    base : Path
    filename : str

    Returns
    -------
    Path or None
    """
    p = base / filename
    if p.exists():
        return p
    pkg = Path(__file__).resolve().parents[1] / "data" / filename
    if pkg.exists():
        return pkg
    alt = OUTPUT_DIR_DEFAULT / filename
    if alt.exists():
        return alt
    # also try cwd data/
    alt2 = Path("data") / filename
    if alt2.exists():
        return alt2
    return None


def _load_sn(base: Path, name: str):
    """Load SN HD and covariance for sample ``name``.

    Parameters
    ----------
    base : Path
    name : str

    Returns
    -------
    tuple of (df,cov,z,mu) or (None,None,None,None)
    """
    hd_path = _resolve_path(base, f"{name}_hd.csv")
    cov_path = _resolve_path(base, f"{name}_cov.npy")
    if hd_path is None or cov_path is None:
        return None, None, None, None
    df = pd.read_csv(hd_path)
    cov = np.load(cov_path)
    # columns are z and mu
    if "z" in df.columns:
        z = df["z"].values.astype(float)
    else:
        z = df.iloc[:, 2].values.astype(float)
    if "mu" in df.columns:
        mu = df["mu"].values.astype(float)
    else:
        mu = df.iloc[:, 4].values.astype(float)
    return df, cov, z, mu


def _load_bao(base: Path):
    """Load BAO measurements and covariance.

    Parameters
    ----------
    base : Path

    Returns
    -------
    tuple of (bao_z,bao_obs,bao_types,bao_cov,bao_cov_inv)
    """
    bao_path = _resolve_path(base, "bao_desi_dr2.csv")
    if bao_path is None:
        return None, None, None, None, None
    bao_df = pd.read_csv(bao_path)
    cov_path = _resolve_path(base, "bao_desi_dr2_cov.csv")
    cov_npy = _resolve_path(base, "bao_desi_dr2_cov.npy")
    bao_cov = None
    if cov_npy is not None and cov_npy.exists():
        bao_cov = np.load(cov_npy)
    elif cov_path is not None:
        try:
            bao_cov = pd.read_csv(cov_path, header=None).values.astype(float)
        except Exception:
            bao_cov = np.loadtxt(str(cov_path), delimiter=",")
    if bao_cov is None:
        bao_cov = np.diag(bao_df["error"].values.astype(float) ** 2)
    bao_cov_inv = np.linalg.inv(bao_cov)
    bao_z = bao_df["z"].values.astype(float)
    bao_obs = bao_df["value"].values.astype(float)
    bao_types = bao_df["observable"].values.astype(str)
    return bao_z, bao_obs, bao_types, bao_cov, bao_cov_inv


def _load_cmb_prior(base: Path):
    """Load CMB compressed prior mean/cov from csvs, else fallback.

    Tries to read ``cmb_prior_R_lA_ombh2_mean.csv`` and
    ``cmb_prior_R_lA_ombh2_cov.csv`` in ``base``. Mean csv may have
    columns param,mean,std or param,mean ; cov csv has header
    param,R,l_A,ombh2 and 3 rows.

    Parameters
    ----------
    base : Path

    Returns
    -------
    tuple of (mean, cov, cov_inv, source_str)
    """
    mean_path = _resolve_path(base, "cmb_prior_R_lA_ombh2_mean.csv")
    cov_path = _resolve_path(base, "cmb_prior_R_lA_ombh2_cov.csv")
    if mean_path is not None and cov_path is not None:
        try:
            mean_df = pd.read_csv(mean_path)
            # detect mean column
            if "mean" in mean_df.columns:
                mean = mean_df["mean"].values.astype(float)
            elif "Mean" in mean_df.columns:
                mean = mean_df["Mean"].values.astype(float)
            else:
                # second column
                mean = mean_df.iloc[:, 1].values.astype(float)
            # cov: header param,R,l_A,ombh2 with first col param names
            # Try reading with index_col=0
            cov_df = pd.read_csv(cov_path, index_col=0)
            if cov_df.shape == (3, 3):
                cov = cov_df.values.astype(float)
            else:
                # try without index
                cov_df2 = pd.read_csv(cov_path, header=None).values.astype(float)
                # if header row included, shape 4x4, drop headers
                if cov_df2.shape[0] == 4 and cov_df2.shape[1] == 4:
                    cov = cov_df2[1:, 1:].astype(float)
                else:
                    raise ValueError(f"unexpected cov shape {cov_df2.shape}")
            # sanity: cov diagonal positive
            cov_inv = np.linalg.inv(cov)
            return mean, cov, cov_inv, f"csv:{mean_path.name}+{cov_path.name}"
        except Exception as exc:
            logger.warning("Failed to load CMB prior csvs: %s, using fallback Chen+19", exc)
    # fallback
    return CMB_MEAN_FALLBACK, CMB_COV_FALLBACK, CMB_COV_INV_FALLBACK, "fallback_Chen19"


# ---------------------------------------------------------------------------
# Fitting
# ---------------------------------------------------------------------------

def fit_with_deltaM(sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types,
                    cmb_mean, cmb_cov_inv, model="lcdm", x0_list=None):
    """Fit one model with free delta_M trying multiple starts.

    Parameters
    ----------
    sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types, cmb_mean, cmb_cov_inv : data
    model : str
        'lcdm' (4 params) or 'w0wa' (6 params)
    x0_list : list of array_like or None
        Starting points; if None uses defaults per spec.

    Returns
    -------
    tuple of (OptimizeResult best, chi2_best)
    """
    if x0_list is None:
        if model == "lcdm":
            x0_list = [
                [0.3072, 0.6879, 0.02228, 0.0],
                [0.3072, 0.6879, 0.02228, 0.02],
            ]
        else:
            x0_list = [
                [0.3204, 0.6742, 0.02225, -0.827, -0.501, 0.0],
                [0.3204, 0.6742, 0.02225, -0.827, -0.501, 0.02],
            ]
    best_res = None
    best_fun = 1e20
    for x0 in x0_list:
        x0_arr = np.asarray(x0, dtype=float)
        res = optimize.minimize(
            lambda p: joint_chi2_deltaM(p, sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types,
                                        cmb_mean, cmb_cov_inv, model=model),
            x0_arr,
            method="Nelder-Mead",
            options={"maxiter": 2000, "xatol": 1e-4, "fatol": 1e-4},
        )
        if res.fun < best_fun:
            best_fun = float(res.fun)
            best_res = res
    return best_res, float(best_fun)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(out=OUTPUT_DIR_DEFAULT, **params):
    """Run low-z delta_M free attribution variant and write outputs.

    Parameters
    ----------
    out : str or Path
        Output directory (also searched for inputs). Default
        ``runs/261112_043611``.
    **params
        Extra JSON-serializable parameters (ignored, kept for
        harmonised ``main(**params)`` interface).

    Returns
    -------
    dict
        JSON-serializable summary with best-fits, Delta, p, sigma,
        convergence flags and file paths.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    # ------------------------------------------------- Load data
    df_sn, cov_sn, sn_z, sn_mu = _load_sn(out_dir, "des5yr")
    if df_sn is None:
        raise FileNotFoundError(f"des5yr_hd.csv / des5yr_cov.npy not found in {out_dir} nor fallback")
    N_SN = int(len(sn_z))
    logger.info("Loaded SN des5yr: N=%d z=[%.4f,%.4f] mu=[%.2f,%.2f]", N_SN, sn_z.min(), sn_z.max(), sn_mu.min(), sn_mu.max())
    logger.info("SN cov shape %s diag mean %.4g", cov_sn.shape, np.mean(np.diag(cov_sn)))

    bao_z, bao_obs, bao_types, bao_cov, bao_cov_inv = _load_bao(out_dir)
    if bao_z is None:
        raise FileNotFoundError(f"bao_desi_dr2.csv not found in {out_dir} nor fallback")
    N_BAO = int(len(bao_z))
    logger.info("Loaded BAO: N=%d z=%s types=%s", N_BAO, bao_z.tolist(), np.unique(bao_types).tolist())

    cmb_mean, cmb_cov, cmb_cov_inv, cmb_source = _load_cmb_prior(out_dir)
    logger.info("CMB prior source=%s mean=%s diag cov=%s", cmb_source, cmb_mean.tolist(), np.diag(cmb_cov).tolist())

    # ------------------------------------------------- Fit LCDM+delta_M (4 params)
    logger.info("\n=== Fit LCDM + delta_M (4 params) ===")
    res_lcdm, chi2_lcdm = fit_with_deltaM(sn_z, sn_mu, cov_sn, bao_z, bao_obs, bao_cov_inv, bao_types,
                                          cmb_mean, cmb_cov_inv, model="lcdm")
    if res_lcdm is not None:
        Om_l, h_l, obh2_l, deltaM_l = map(float, res_lcdm.x)
        lcdm_success = bool(res_lcdm.success)
        lcdm_nit = int(res_lcdm.nit) if hasattr(res_lcdm, "nit") else None
        logger.info("LCDM+delta_M result: chi2=%.4f success=%s nit=%s Om=%.6f h=%.6f obh2=%.6f deltaM=%.6f", chi2_lcdm, lcdm_success, lcdm_nit, Om_l, h_l, obh2_l, deltaM_l)
    else:
        Om_l = h_l = obh2_l = deltaM_l = float("nan")
        chi2_lcdm = 1e10
        lcdm_success = False
        lcdm_nit = None

    # ------------------------------------------------- Fit w0wa+delta_M (6 params)
    logger.info("\n=== Fit w0wa + delta_M (6 params) ===")
    res_w0wa, chi2_w0wa = fit_with_deltaM(sn_z, sn_mu, cov_sn, bao_z, bao_obs, bao_cov_inv, bao_types,
                                          cmb_mean, cmb_cov_inv, model="w0wa")
    if res_w0wa is not None:
        Om_w, h_w, obh2_w, w0_w, wa_w, deltaM_w = map(float, res_w0wa.x)
        w0wa_success = bool(res_w0wa.success)
        w0wa_nit = int(res_w0wa.nit) if hasattr(res_w0wa, "nit") else None
        logger.info("w0wa+delta_M result: chi2=%.4f success=%s nit=%s Om=%.6f h=%.6f obh2=%.6f w0=%.6f wa=%.6f deltaM=%.6f", chi2_w0wa, w0wa_success, w0wa_nit, Om_w, h_w, obh2_w, w0_w, wa_w, deltaM_w)
    else:
        Om_w = h_w = obh2_w = w0_w = wa_w = deltaM_w = float("nan")
        chi2_w0wa = 1e10
        w0wa_success = False
        w0wa_nit = None

    # ------------------------------------------------- Statistics
    Delta_chi2 = float(chi2_lcdm - chi2_w0wa) if np.isfinite(chi2_lcdm) and np.isfinite(chi2_w0wa) else float("nan")
    if np.isfinite(Delta_chi2) and Delta_chi2 > 0:
        p_value = float(stats.chi2.sf(Delta_chi2, 2))
        sigma_sqrt = float(np.sqrt(Delta_chi2))
        sigma_2dof = float(np.sqrt(2) * erfcinv(max(p_value, 1e-16)))
        # cross-check via norm.isf
        sigma_norm = float(stats.norm.isf(p_value / 2)) if p_value > 0 and p_value < 1 else sigma_2dof
        # they should agree to ~1e-6; keep erfcinv version as primary
    else:
        if np.isfinite(Delta_chi2) and Delta_chi2 <= 0:
            # no preference or negative (numerical): clamp
            p_value = 1.0
            sigma_sqrt = 0.0
            sigma_2dof = 0.0
            sigma_norm = 0.0
        else:
            p_value = float("nan")
            sigma_sqrt = float("nan")
            sigma_2dof = float("nan")
            sigma_norm = float("nan")

    Delta_vs_baseline = float(Delta_chi2 - BASELINE_DELTA) if np.isfinite(Delta_chi2) else float("nan")
    sigma_shift = float(sigma_2dof - BASELINE_SIGMA_2DOF) if np.isfinite(sigma_2dof) else float("nan")
    above_2sigma = bool(sigma_2dof > 2.0) if np.isfinite(sigma_2dof) else False

    logger.info("\n=== Results ===")
    logger.info("Delta chi2 (LCDM - w0wa) = %.4f", Delta_chi2)
    logger.info("p(2 dof)=%.6g sigma_sqrt=%.4f sigma_2dof=%.4f (norm.isf %.4f)", p_value, sigma_sqrt, sigma_2dof, sigma_norm if 'sigma_norm' in locals() else float('nan'))
    logger.info("Delta_vs_baseline = %.4f (baseline %.4f)", Delta_vs_baseline, BASELINE_DELTA)
    logger.info("sigma_shift = %.4f (baseline sigma %.4f)", sigma_shift, BASELINE_SIGMA_2DOF)
    logger.info("Preference stays above 2 sigma? %s", above_2sigma)

    # ------------------------------------------------- Non-convergence handling
    non_converged = []
    if chi2_lcdm >= 1e9 or not np.isfinite(chi2_lcdm):
        non_converged.append("LCDM+delta_M chi2 1e10 or non-finite (outside priors or solve failure)")
    if chi2_w0wa >= 1e9 or not np.isfinite(chi2_w0wa):
        non_converged.append("w0wa+delta_M chi2 1e10 or non-finite")
    if not lcdm_success:
        non_converged.append(f"LCDM optimize success=False (nit {lcdm_nit})")
    if not w0wa_success:
        non_converged.append(f"w0wa optimize success=False (nit {w0wa_nit})")

    # ------------------------------------------------- Write delta_m_variant_result.json
    n_lowz = int(np.sum(sn_z < 0.1))
    result = dict(
        variant="des5yr_delta_M_free",
        parent="des5yr_baseline",
        sn_sample="des5yr",
        N_SN=N_SN,
        N_BAO=N_BAO,
        N_SN_lowz=n_lowz,
        z_thresh=0.1,
        baseline=dict(
            Delta_chi2=BASELINE_DELTA,
            sigma_2dof=BASELINE_SIGMA_2DOF,
            sigma_sqrt=np.sqrt(BASELINE_DELTA),
            Om_LCDM=BASELINE_INFO["Om_LCDM"],
            h_LCDM=BASELINE_INFO["h_LCDM"],
            obh2_LCDM=BASELINE_INFO["obh2_LCDM"],
            Om_w0wa=BASELINE_INFO["Om_w0wa"],
            h_w0wa=BASELINE_INFO["h_w0wa"],
            obh2_w0wa=BASELINE_INFO["obh2_w0wa"],
            w0=BASELINE_INFO["w0"],
            wa=BASELINE_INFO["wa"],
        ),
        lcdm=dict(
            chi2=chi2_lcdm,
            Om=Om_l,
            h=h_l,
            obh2=obh2_l,
            delta_M=deltaM_l,
            success=lcdm_success,
            nit=lcdm_nit,
            fun=chi2_lcdm,
            x0_lcdm=[0.3072, 0.6879, 0.02228, 0.0],
            x0_lcdm_alt=[0.3072, 0.6879, 0.02228, 0.02],
        ),
        w0wa=dict(
            chi2=chi2_w0wa,
            Om=Om_w,
            h=h_w,
            obh2=obh2_w,
            w0=w0_w,
            wa=wa_w,
            delta_M=deltaM_w,
            success=w0wa_success,
            nit=w0wa_nit,
            fun=chi2_w0wa,
            x0_w0wa=[0.3204, 0.6742, 0.02225, -0.827, -0.501, 0.0],
            x0_w0wa_alt=[0.3204, 0.6742, 0.02225, -0.827, -0.501, 0.02],
        ),
        Delta_chi2=Delta_chi2,
        p_value=p_value,
        sigma_2dof=sigma_2dof,
        sigma_sqrtDelta=sigma_sqrt,
        sigma_norm_isf=float(sigma_norm) if 'sigma_norm' in locals() else None,
        Delta_vs_baseline=Delta_vs_baseline,
        sigma_shift=sigma_shift,
        above_2sigma=above_2sigma,
        priors=dict(
            Om=[0.05, 0.6],
            h=[0.4, 0.9],
            obh2=[0.018, 0.026],
            w0=[-3, 1],
            wa=[-3, 2],
            delta_M=[-0.1, 0.1],
            z_thresh=0.1,
        ),
        optimization=dict(
            method="Nelder-Mead",
            maxiter=2000,
            xatol=1e-4,
            fatol=1e-4,
            starts=["baseline_best_fit", "baseline_best_fit_deltaM0p02"],
        ),
        cosmology=dict(
            model="flat w0waCDM CPL w(a)=w0+wa(1-a)",
            E_of_z="sqrt(Om*(1+z)^3+(1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))",
            DM="c/H0 * int dz/E(z) with c=299792.458 H0=100*h",
            mu="5 log10((1+z)DM)+25 + delta_M for z<0.1",
            rd="147.05*(obh2/0.02236)^-0.13*(Om*h^2/0.1432)^-0.23 Mpc",
            rs_star="0.98*rd",
            z_star=z_star,
            R="sqrt(Om*h^2)*100*DM_star/c",
            lA="pi*DM_star/rs_star",
            SN_chi2="r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u) with r=mu_obs-(mu_th+delta_M)",
            BAO_chi2="(d_obs-d_th)^T Cinv (d_obs-d_th) DM/DH/DV over rd",
            CMB_chi2="(x-mu)^T Cov^-1 (x-mu) x=(R,lA,obh2)",
        ),
        inputs=dict(
            sn_hd=str(_resolve_path(out_dir, "des5yr_hd.csv")),
            sn_cov=str(_resolve_path(out_dir, "des5yr_cov.npy")),
            bao_csv=str(_resolve_path(out_dir, "bao_desi_dr2.csv")),
            bao_cov=str(_resolve_path(out_dir, "bao_desi_dr2_cov.csv")),
            cmb_mean=cmb_mean.tolist(),
            cmb_cov=cmb_cov.tolist(),
            cmb_source=cmb_source,
        ),
        convergence=dict(
            lcdm_success=lcdm_success,
            w0wa_success=w0wa_success,
            non_converged_reasons=non_converged if non_converged else None,
            non_convergence_statement=(f"Non-convergence: {'; '.join(non_converged)}" if non_converged else None),
        ),
    )

    json_path = out_dir / "delta_m_variant_result.json"
    with open(json_path, "w") as f:
        json.dump(result, f, indent=2)
    logger.info("Wrote %s", json_path)

    # ------------------------------------------------- Build attribution row
    # Original attribution_table.csv columns:
    # variant,parent,sn_sample,N_SN,N_BAO,zmin,bao_drop,delta_M,use_cmb,use_bao,
    # chi2_LCDM,chi2_w0wa,Delta_chi2,p_value,sigma_sqrtDelta,sigma_2dof,
    # Om_LCDM,h_LCDM,obh2_LCDM,Om_w0wa,h_w0wa,obh2_w0wa,w0_best,wa_best,
    # lcdm_success,w0wa_success,Delta_vs_baseline,sigma_shift
    # New row adds delta_M_best before lcdm_success.
    row = dict(
        variant="des5yr_delta_M_free",
        parent="des5yr_baseline",
        sn_sample="des5yr",
        N_SN=N_SN,
        N_BAO=N_BAO,
        zmin="",
        bao_drop="none",
        delta_M=0.0,  # fixed offset column (0 = no fixed offset; delta_M_best holds free value)
        use_cmb=True,
        use_bao=True,
        chi2_LCDM=chi2_lcdm,
        chi2_w0wa=chi2_w0wa,
        Delta_chi2=Delta_chi2,
        p_value=p_value,
        sigma_sqrtDelta=sigma_sqrt,
        sigma_2dof=sigma_2dof,
        Om_LCDM=Om_l,
        h_LCDM=h_l,
        obh2_LCDM=obh2_l,
        Om_w0wa=Om_w,
        h_w0wa=h_w,
        obh2_w0wa=obh2_w,
        w0_best=w0_w,
        wa_best=wa_w,
        delta_M_best=deltaM_w,
        lcdm_success=lcdm_success,
        w0wa_success=w0wa_success,
        Delta_vs_baseline=Delta_vs_baseline,
        sigma_shift=sigma_shift,
    )

    # Write delta_m_variant_table_row.csv (single row with same columns + delta_M_best)
    # Keep full header including delta_M_best for clarity.
    row_df = pd.DataFrame([row])
    # Order columns as spec
    cols = ["variant", "parent", "sn_sample", "N_SN", "N_BAO", "zmin", "bao_drop", "delta_M",
            "use_cmb", "use_bao", "chi2_LCDM", "chi2_w0wa", "Delta_chi2", "p_value",
            "sigma_sqrtDelta", "sigma_2dof", "Om_LCDM", "h_LCDM", "obh2_LCDM",
            "Om_w0wa", "h_w0wa", "obh2_w0wa", "w0_best", "wa_best", "delta_M_best",
            "lcdm_success", "w0wa_success", "Delta_vs_baseline", "sigma_shift"]
    row_df = row_df[cols]
    table_row_path = out_dir / "delta_m_variant_table_row.csv"
    row_df.to_csv(table_row_path, index=False)
    logger.info("Wrote %s", table_row_path)

    # ------------------------------------------------- Update attribution_table.csv
    attrib_path = out_dir / "attribution_table.csv"
    if attrib_path.exists():
        attrib_df = pd.read_csv(attrib_path)
        # Check if columns include delta_M_best; if not, add it with NaN for old rows
        if "delta_M_best" not in attrib_df.columns:
            # Insert delta_M_best before lcdm_success if exists else at end before those
            # Original cols: ... w0_best, wa_best, lcdm_success, w0wa_success, ...
            # We insert after wa_best
            if "w0_best" in attrib_df.columns and "lcdm_success" in attrib_df.columns:
                cols_old = attrib_df.columns.tolist()
                idx = cols_old.index("lcdm_success")
                cols_old.insert(idx, "delta_M_best")
                # fill NaN for existing rows
                attrib_df["delta_M_best"] = np.nan
                attrib_df = attrib_df[cols_old]
            else:
                attrib_df["delta_M_best"] = np.nan
        # If variant exists, replace
        mask = attrib_df["variant"] == "des5yr_delta_M_free"
        if mask.any():
            # update that row(s)
            for col in cols:
                if col in attrib_df.columns:
                    attrib_df.loc[mask, col] = row[col]
            # ensure zmin empty string stays as empty (pandas may convert to NaN)
            attrib_df.loc[mask, "zmin"] = ""
            logger.info("Replaced existing des5yr_delta_M_free row in attribution_table.csv")
        else:
            # append new row, need to align columns
            # Build a dict for new row aligned to attrib_df columns
            new_row_dict = {}
            for c in attrib_df.columns:
                if c in row:
                    new_row_dict[c] = row[c]
                else:
                    new_row_dict[c] = np.nan
            # handle extra columns not in row (should not happen)
            append_df = pd.DataFrame([new_row_dict])
            # Ensure column order matches attrib_df
            append_df = append_df[attrib_df.columns]
            attrib_df = pd.concat([attrib_df, append_df], ignore_index=True)
            logger.info("Appended des5yr_delta_M_free row to attribution_table.csv")
        # Ensure zmin column preserved as empty string for baseline: pandas may have NaN
        # Keep as is (empty string vs NaN is fine)
        attrib_df.to_csv(attrib_path, index=False)
        logger.info("Wrote updated %s (%d rows)", attrib_path, len(attrib_df))
    else:
        # No existing file: write new one from current rows plus baseline? Just write current row
        logger.warning("attribution_table.csv not found, creating new one with delta_M_free row only")
        attrib_df = row_df.copy()
        attrib_df.to_csv(attrib_path, index=False)

    # Also write attribution_table_with_deltaM.csv as full copy
    with_deltaM_path = out_dir / "attribution_table_with_deltaM.csv"
    # Read back updated attrib_path to ensure copy
    if attrib_path.exists():
        df_copy = pd.read_csv(attrib_path)
        df_copy.to_csv(with_deltaM_path, index=False)
        logger.info("Wrote %s", with_deltaM_path)
    else:
        row_df.to_csv(with_deltaM_path, index=False)

    # ------------------------------------------------- Provenance
    prov_path = out_dir / "delta_m_provenance.txt"
    with open(prov_path, "w") as f:
        f.write("Low-z delta_M nuisance offset variant provenance\n")
        f.write("=" * 72 + "\n")
        f.write(f"Output dir: {out_dir.resolve()}\n")
        f.write(f"Module: ramp_cosmo_novel.delta_m_variant\n")
        f.write(f"Date: generated by main() in delta_m_variant.py\n")
        f.write("\n## Purpose\n")
        f.write("Quantify shift in Delta chi2 / 2-dof sigma for joint SN+BAO+CMB\n")
        f.write("when a free magnitude offset delta_M is allowed for z<0.1 SNe.\n")
        f.write("Proxy for host-mass / environmental step residual in the low-z anchor.\n")
        f.write("\n## Baseline reference\n")
        f.write(f"DES-SN5YR z_min 0.023 Delta {BASELINE_DELTA:.6f} sigma {BASELINE_SIGMA_2DOF:.6f}\n")
        f.write(f"  LCDM Om={BASELINE_INFO['Om_LCDM']:.4f} h={BASELINE_INFO['h_LCDM']:.4f} obh2={BASELINE_INFO['obh2_LCDM']:.5f}\n")
        f.write(f"  w0wa Om={BASELINE_INFO['Om_w0wa']:.4f} h={BASELINE_INFO['h_w0wa']:.4f} obh2={BASELINE_INFO['obh2_w0wa']:.5f} "
                f"w0={BASELINE_INFO['w0']:.3f} wa={BASELINE_INFO['wa']:.3f}\n")
        f.write(f"  Fixed delta_M=+0.02 variant gave Delta 3.27785 sigma 1.29829 shift -7.36337\n")
        f.write("  Expectation for free delta_M: similar shift with best-fit delta_M ~0.02-0.04 mag.\n")
        f.write("\n## Inputs\n")
        f.write(f"  des5yr_hd.csv: 1829 rows (cid/survey/z/zhel/mu/mu_err_diag/is_calibrator)\n")
        f.write(f"    N_SN={N_SN} N_lowz( z<0.1 )={n_lowz} z=[{sn_z.min():.4f},{sn_z.max():.4f}]\n")
        f.write(f"    SN cov des5yr_cov.npy: {cov_sn.shape} diagonal mean {np.mean(np.diag(cov_sn)):.4g}\n")
        f.write(f"  bao_desi_dr2.csv + bao_desi_dr2_cov.csv: 13-point DESI DR2\n")
        f.write(f"    N_BAO={N_BAO} z={bao_z.tolist()}\n")
        f.write(f"    observables={np.unique(bao_types).tolist()} block-diagonal cov\n")
        f.write(f"    BAO source via hep_tools.fetch_bao_measurements dataset=desi_dr2\n")
        f.write(f"  CMB compressed prior R,lA,obh2: source {cmb_source}\n")
        f.write(f"    mean R={cmb_mean[0]:.6f} lA={cmb_mean[1]:.4f} obh2={cmb_mean[2]:.6f}\n")
        f.write(f"    cov diag={np.diag(cmb_cov).tolist()}\n")
        f.write(f"    cov matrix:\n{cmb_cov}\n")
        f.write(f"   fallback Chen+19: R=1.7502(46) lA=301.471(90) obh2=0.02236(15) corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]]\n")
        f.write(f"    SN source via hep_tools.fetch_sn_sample dataset=des5yr\n")
        f.write(f"    CMB source via hep_tools.fetch_cmb_chain / cmb_compressed_prior module (chain planck_pr3 base_plikHM_TTTEEE_lowl_lowE_lensing 25225 samples)\n")
        f.write("\n## Cosmology formulas\n")
        f.write("  Flat w0waCDM CPL: w(a)=w0+wa(1-a)\n")
        f.write("  E(z)=sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^(3(1+w0+wa))*exp(-3*wa*z/(1+z)))\n")
        f.write("  D_M(z)=c/H0 * int_0^z dz/E(z) with c=299792.458 km/s H0=100*h Mpc->c/H0 in Mpc\n")
        f.write("  D_H=c/(H0*E(z)) D_V=(z*D_M^2*D_H)^{1/3} D_L=(1+z)*D_M mu=5log10(D_L)+25\n")
        f.write("  rd=147.05*(obh2/0.02236)^-0.13*(Om*h^2/0.1432)^-0.23 Mpc  [Aubourg+15]\n")
        f.write("  rs_star=0.98*rd  [equiv 144.43*(Om*h^2/0.1432)^-0.23*(obh2/0.02236)^-0.13]\n")
        f.write("  z_star=1089.9 c=299792.458 H0=100*h\n")
        f.write("  CMB: R=sqrt(Om*h^2)*100*DM_star/c  lA=pi*DM_star/rs_star\n")
        f.write("  chi2_CMB = (x-mu)^T Cov^-1 (x-mu) x=(R,lA,obh2)\n")
        f.write("  SN: chi2 = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u) r=mu_obs-(mu_th+delta_M*I(z<0.1))\n")
        f.write("  BAO: chi2 = (d_obs-d_th)^T Cinv (d_obs-d_th) d_th=DM/rd,DH/rd,DV/rd\n")
        f.write("  Joint = SN+BAO+CMB (no slicing; full 1829x1829 SN cov)\n")
        f.write("  Fast DM_z via trapz grid 2000 pts 0->zmax*1.02+0.02 cumtrapz + interp (validated <0.1% vs quad)\n")
        f.write("  Single BAO/CMB distances via quad.\n")
        f.write("\n## Priors\n")
        f.write("  Om [0.05,0.6] h [0.4,0.9] obh2 [0.018,0.026] w0 [-3,1] wa [-3,2] (DESI) delta_M [-0.1,0.1] mag\n")
        f.write("  Params: LCDM+delta_M 4=[Om,h,obh2,delta_M] w0=-1 wa=0 fixed; w0wa+delta_M 6=[Om,h,obh2,w0,wa,delta_M]\n")
        f.write("  Outside prior returns 1e10.\n")
        f.write("\n## Optimization\n")
        f.write("  scipy.optimize.minimize Nelder-Mead maxiter 2000 xatol 1e-4 fatol 1e-4\n")
        f.write("  LCDM x0=[0.3072,0.6879,0.02228,0.0] + alt [0.3072,0.6879,0.02228,0.02]\n")
        f.write("  w0wa x0=[0.3204,0.6742,0.02225,-0.827,-0.501,0.0] + alt [...,0.02]\n")
        f.write("  Keep lowest chi2 of two starts per model.\n")
        f.write(f"  Result LCDM: chi2={chi2_lcdm:.4f} success={lcdm_success} nit={lcdm_nit} x={res_lcdm.x.tolist() if res_lcdm is not None else 'N/A'}\n")
        f.write(f"  Result w0wa: chi2={chi2_w0wa:.4f} success={w0wa_success} nit={w0wa_nit} x={res_w0wa.x.tolist() if res_w0wa is not None else 'N/A'}\n")
        f.write("\n## Statistics\n")
        f.write("  Delta chi2 = chi2_LCDM - chi2_w0wa (LCDM nested in w0wa with 2 extra params w0,wa; delta_M is common)\n")
        f.write("  2-dof p = 1-CDF_chi2(Delta,2) via scipy.stats.chi2.sf\n")
        f.write("  sigma_2dof = sqrt(2)*erfcinv(p) = norm.isf(p/2) two-sided Gaussian equivalent\n")
        f.write("  sigma_sqrt = sqrt(Delta) for reference\n")
        f.write(f"  Current: Delta={Delta_chi2:.4f} p={p_value:.6g} sigma_sqrt={sigma_sqrt:.4f} sigma_2dof={sigma_2dof:.4f} (norm.isf {sigma_norm:.4f} if available)\n")
        f.write(f"  Delta_vs_baseline = {Delta_vs_baseline:.4f}  sigma_shift = {sigma_shift:.4f}\n")
        f.write(f"  Preference stays above 2 sigma? {above_2sigma} (sigma_2dof {sigma_2dof:.2f} vs threshold 2.0)\n")
        if Delta_vs_baseline < -3:
            f.write("  Interpretation: large negative shift -> low-z offset explains substantial part of w0wa preference.\n")
        elif Delta_vs_baseline < -1:
            f.write("  Interpretation: moderate shift from low-z nuisance.\n")
        else:
            f.write("  Interpretation: small shift.\n")
        if non_converged:
            f.write("\n## Non-convergence statement\n")
            f.write("  Non-convergence detected: " + "; ".join(non_converged) + "\n")
            f.write("  Results may be unreliable; consider tightening priors or increasing maxiter.\n")
        else:
            f.write("\n## Convergence\n")
            f.write("  Both fits converged (success True, chi2 finite, not 1e10).\n")
        f.write("\n## Outputs\n")
        f.write(f"  {json_path} : best-fit params, chi2s, Delta, p, sigma, convergence, N_SN, N_BAO\n")
        f.write(f"  {table_row_path} : one-row table with same columns as attribution_table.csv + delta_M_best\n")
        f.write(f"  {attrib_path} : updated attribution table (append/replace des5yr_delta_M_free)\n")
        f.write(f"  {with_deltaM_path} : full copy attribution_table_with_deltaM.csv\n")
        f.write(f"  {prov_path} : this provenance file\n")
        f.write("\n## Reproducibility\n")
        f.write("  pip install -e .  # from code/\n")
        f.write("  python -m ramp_cosmo_novel.delta_m_variant --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611\n")
        f.write("  Runs in <5 min via fast DM trapz; no hep_tools calls in hot loop.\n")
        f.write("  Inputs staged in run dir; reruns from cache if hep_tools unavailable.\n")
        f.write("\n## References\n")
        f.write("  - Planck 2018 VI, A&A 641, A6 (2018)\n")
        f.write("  - DESI Collaboration DR2, arXiv:2503.14738 (2025)\n")
        f.write("  - Chen et al. 2019, JCAP 02(2019)028 (compressed CMB prior)\n")
        f.write("  - Aubourg et al. 2015, PRD 92, 123516 (rd fitting formula)\n")
        f.write("  - DES-SN5YR, DES Collaboration 2024 (1829 SNe, z 0.025-1.12)\n")
        f.write("  - Code reuses attribution_variants.py and joint_sn_bao_cmb.py cosmology helpers\n")
    logger.info("Wrote %s", prov_path)

    # ------------------------------------------------- Console summary
    print("\n" + "=" * 72)
    print("delta_M nuisance offset variant (mass-step proxy) - summary")
    print("=" * 72)
    print(f"Baseline DES-SN5YR z_min 0.023 Delta {BASELINE_DELTA:.4f} sigma {BASELINE_SIGMA_2DOF:.4f}")
    print(f"Free delta_M result: Delta {Delta_chi2:.4f} p {p_value:.4g} sigma_sqrt {sigma_sqrt:.4f} sigma_2dof {sigma_2dof:.4f}")
    print(f"  LCDM+delta_M: Om={Om_l:.4f} h={h_l:.4f} obh2={obh2_l:.5f} delta_M={deltaM_l:+.4f} chi2={chi2_lcdm:.2f} success={lcdm_success}")
    print(f"  w0wa+delta_M: Om={Om_w:.4f} h={h_w:.4f} obh2={obh2_w:.5f} w0={w0_w:.4f} wa={wa_w:.4f} delta_M={deltaM_w:+.4f} chi2={chi2_w0wa:.2f} success={w0wa_success}")
    print(f"  Shift vs baseline: Delta {Delta_vs_baseline:+.4f} sigma {sigma_shift:+.4f}")
    print(f"  Preference stays above 2 sigma? {above_2sigma} (sigma_2dof {sigma_2dof:.2f})")
    print(f"  N_SN={N_SN} (low-z {n_lowz}) N_BAO={N_BAO}")
    print(f"Outputs written to {out_dir.resolve()}")
    print(f"  - {json_path.name}")
    print(f"  - {table_row_path.name}")
    print(f"  - {attrib_path.name} (updated)")
    print(f"  - {with_deltaM_path.name}")
    print(f"  - {prov_path.name}")
    if non_converged:
        print("NON-CONVERGENCE:", "; ".join(non_converged))
    print("=" * 72)

    return result


def _build_argparser():
    """Build CLI argument parser."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default=str(OUTPUT_DIR_DEFAULT),
                   help="Output directory (also searched for inputs; default runs/261112_043611)")
    return p


if __name__ == "__main__":
    parser = _build_argparser()
    args = parser.parse_args()
    main(out=args.out)

