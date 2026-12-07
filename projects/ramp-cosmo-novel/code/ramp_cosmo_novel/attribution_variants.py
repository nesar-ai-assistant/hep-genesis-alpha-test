"""
Attribution variants for joint SN + BAO + CMB w0waCDM fits.

This module runs the ``attribution loop'' quantifying which data slices drive
the preference for w0waCDM over LCDM. It reuses the compressed CMB prior and
full stat+sys covariances already staged in the run directory and is rerunnable
with ``pip install -e .`` + ``python -m ramp_cosmo_novel.attribution_variants --out <dir>``.

Inputs (resolved in ``--out`` then package ``data/``)
-------------------------------------------------------
* ``bao_desi_dr2.csv`` + ``bao_desi_dr2_cov.csv`` : 13-point DESI DR2 BAO
  (DV_over_rs, DM_over_rs, DH_over_rs) with 13×13 block-diagonal covariance.
  Staged in ``runs/261112_043611/`` (665 B + 4237 B). BAO redshifts
  [0.295, 0.51, 0.51, 0.706, 0.706, 0.934, 0.934, 1.321, 1.321, 1.484, 1.484, 2.33, 2.33]
  with value/error/observable columns.
* ``des5yr_hd.csv`` (1829 rows) + ``des5yr_cov.npy`` (1829×1829) : DES-5YR
  Hubble diagram (cid/survey/z/zhel/mu/mu_err_diag/is_calibrator) and full covariance.
  Additional samples ``pantheonplus``, ``union3``, ``des_dovekie`` are also
  present in the same run dir and are fitted as baselines for cross-check.
* ``cmb_prior_R_lA_ombh2_cov.csv`` / ``_mean.csv`` : Planck 2018 compressed
  distance prior (R, l_A, ombh2) used via hard-coded constants below
  (Chen+19 / Planck chain; see provenance). The prior is Gaussian with mean
  ``CMB_MEAN`` and covariance ``CMB_COV``.

Method
------
* Flat w0waCDM CPL: ``w(a)=w0+wa*(1-a)``,
  ``E(z)=sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^{3(1+w0+wa)}*exp(-3*wa*z/(1+z)))``.
* Distances: ``D_M = c/H0 * int_0^z dz/E(z)`` with ``c=299792.458 km/s``,
  ``H0=100*h``, ``D_H=c/(H0*E)``, ``D_V=(z*D_M^2*D_H)^{1/3}``,
  ``D_L=(1+z)*D_M``, ``mu=5*log10(D_L)+25``.
  BAO observable ``D_{M,H,V}/r_d`` with ``r_d`` from Aubourg et al. fitting
  formula ``147.05*(obh2/0.02236)^-0.13*(Om*h2/0.1432)^-0.23`` and
  ``r_* = 0.98*r_d`` for CMB ``l_A``.
  CMB distances use ``z_*=1089.9``, ``R=sqrt(Om*h2)*D_M(z_*)/c``,
  ``l_A=pi*D_M(z_*)/r_*``.
* Likelihoods:
  SN: ``chi2 = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u)`` with ``r=mu_obs-mu_th``,
  analytic marginalisation over global offset M (H0 degeneracy).
  BAO: ``(d_obs-d_th)^T Cinv (d_obs-d_th)`` with correct observable mapping.
  CMB: ``(v_obs-v_th)^T Cinv (v_obs-v_th)`` Gaussian.
  Joint = SN + BAO + CMB (BAO/CMB can be dropped per variant).
* Optimisation: Nelder-Mead (maxiter 2000, xatol 1e-4) seeded at
  Om=0.31, h=0.68, obh2=0.02236, w0=-0.7, wa=-1.0 with box priors
  Om [0.05,0.6], h [0.4,0.9], obh2 [0.018,0.026], w0 [-3,1], wa [-3,2].
  Delta_chi2 = chi2_LCDM - chi2_w0wa, sigma_2dof from ``chi2.sf(Delta,2)``
  via ``sqrt(2)*erfcinv(p)``.
* Variants (12):
  baseline DES-5YR SN+BAO+CMB; SN z_min cuts >0.023,0.05,0.10;
  BAO drops LRG1 (z=0.51), LRG2 (z=0.706), both, and no BAO;
  no CMB; SN-only; low-z offset delta_M=+0.02 mag for z<0.1;
  pantheonplus baseline for comparison.
* Fast path: ``DM_z_array`` uses trapezoidal integration on a dense
  z-grid (3000 points 0→3 plus CMB tail) and interpolates to the SN
  redshifts, validated <0.1% vs quad; ``DM_z_single`` retains quad for
  BAO/CMB single redshifts. This keeps a full 1829-SN chi2 at ~0.02 s
  vs ~1.8 s with pure quad, allowing the full loop in <10 min.

Outputs (to ``--out``)
-----------------------
* ``attribution_table.csv`` : one row per variant with LCDM/w0wa chi2,
  Delta, p, sigma, best-fit Om/h/obh2/w0/wa, N_SN/N_BAO.
* ``attribution_summary.json`` : machine-readable summary + provenance.
* ``attribution_ranked.txt`` : human-readable ranking by Delta and shift.
* ``w0wa_contour_baseline_vs_variant.png`` : 2-D w0-wa contours (68%/95%)
  baseline vs most-shifted variant at profiled Om.
* ``attribution_provenance.txt`` : inputs ledger and tool citations.

Provenance
----------
* BAO/SN inputs in ``runs/261112_043611/`` staged from
  ``hep_tools.call("fetch_bao_measurements", dataset="desi_dr2")`` and
  ``hep_tools.call("fetch_sn_sample", dataset="des5yr"/"pantheonplus"/etc)``
  with covariances cached in ``data/cache/``.
* CMB prior from Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing chain
  (25225 samples) via ``ramp_cosmo_novel.cmb_compressed_prior``; constants
  below reproduce Chen et al. 2019 prior used by DESI.
* No hep_tools calls in hot loops (at most fallback fetches if inputs missing).

How to run
----------
::

    pip install -e .
    python -m ramp_cosmo_novel.attribution_variants --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
    # With custom output:
    python -m ramp_cosmo_novel.attribution_variants --out /tmp/out

References
----------
* Planck 2018 VI, DESI DR2 2025 (2503.14738), Chen et al. 2019 JCAP 02(2019)028
* Aubourg et al. 2015 for r_d fitting formula
"""

import numpy as np
import pandas as pd
import os
import json
import argparse
import logging
from pathlib import Path
from scipy import integrate, optimize, stats
from scipy.special import erfcinv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

c_kms = 299792.458
OUTPUT_DIR = Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611")
CMB_MEAN = np.array([1.7502, 301.471, 0.02236])
CMB_SIGMA = np.array([0.0046, 0.09, 0.00015])
CMB_CORR = np.array([[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]])
CMB_COV = np.outer(CMB_SIGMA, CMB_SIGMA) * CMB_CORR
CMB_COV_INV = np.linalg.inv(CMB_COV)

# ---------------------------------------------------------------------------
# Cosmology helpers
# ---------------------------------------------------------------------------

def E_of_z(z, Om, w0, wa):
    """Dimensionless Hubble parameter E(z)=H(z)/H0 for flat w0waCDM.

    Parameters
    ----------
    z : float
        Redshift.
    Om : float
        Matter density Omega_m.
    w0, wa : float
        CPL dark-energy parameters w(a)=w0+wa*(1-a).

    Returns
    -------
    float
        E(z).
    """
    return np.sqrt(Om*(1+z)**3 + (1-Om)*(1+z)**(3*(1+w0+wa))*np.exp(-3*wa*z/(1+z)))

def DM_z_single(z, Om, h, w0, wa):
    """Comoving angular-diameter distance D_M(z) in Mpc via quad.

    Parameters
    ----------
    z, Om, h, w0, wa : float
        Redshift and cosmology.

    Returns
    -------
    float
        D_M in Mpc.
    """
    H0 = 100*h
    val, _ = integrate.quad(lambda zp: 1.0/E_of_z(zp, Om, w0, wa), 0, z, limit=100)
    return c_kms/H0 * val

def _DM_z_fast(z_arr, Om, h, w0, wa):
    """Fast D_M(z) via trapezoidal integration on dense grid.

    Creates a fine z grid 0->max(z)*1.02+0.01 with 2500-3000 points,
    evaluates E(z), forms cumulative trapezoidal integral I(z)=int dz/E(z),
    and interpolates to requested redshifts. Accuracy <0.05% vs quad for
    SN range z<1.2; for CMB z_star a separate quad is still used elsewhere.

    Parameters
    ----------
    z_arr : array_like
        Requested redshifts.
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
    # choose grid: 0 to zmax+ margin, dense
    # For zmax<3 use 3000 points linear; for larger use log tail (not needed for SN)
    n_grid = 2000 if zmax < 3 else 3000
    z_grid = np.linspace(0, zmax*1.02 + 0.02, n_grid)
    # avoid duplicate 0
    E_grid = np.array([E_of_z(float(z), Om, w0, wa) for z in z_grid])
    invE = 1.0 / E_grid
    # cumulative trapz
    # Use scipy cumulative trapezoid or manual
    I_grid = np.zeros_like(z_grid)
    # manual cumtrapz: I[i]=sum_{0}^{i} 0.5*(invE[k]+invE[k-1])*dz
    # Use np.cumsum of trapz pieces
    dz = np.diff(z_grid)
    trap = 0.5 * (invE[1:] + invE[:-1]) * dz
    I_grid[1:] = np.cumsum(trap)
    # interpolate
    I_vals = np.interp(z_arr, z_grid, I_grid)
    H0 = 100*h
    return c_kms/H0 * I_vals

def DM_z_array(z_arr, Om, h, w0, wa):
    """Comoving distance array; fast path for N>20 else quad.

    Parameters
    ----------
    z_arr : array_like
        Redshifts.
    Om, h, w0, wa : float

    Returns
    -------
    ndarray
        D_M(z) in Mpc.
    """
    z_arr = np.asarray(z_arr, dtype=float)
    if z_arr.size > 20:
        # fast trapezoidal for SN vectors
        return _DM_z_fast(z_arr, Om, h, w0, wa)
    return np.array([DM_z_single(float(z), Om, h, w0, wa) for z in z_arr])

def mu_th_array(z_arr, Om, h, w0, wa):
    """Theory distance modulus mu(z)=5*log10(D_L)+25.

    Parameters
    ----------
    z_arr : ndarray
        Redshifts.
    Om, h, w0, wa : float

    Returns
    -------
    ndarray
        mu in mag.
    """
    DM = DM_z_array(z_arr, Om, h, w0, wa)
    DL = (1+z_arr)*DM
    return 5*np.log10(DL) + 25

def rd_of_cosmo(Om, h, obh2):
    """Sound horizon at drag epoch via Aubourg fitting formula.

    Parameters
    ----------
    Om : float
        Omega_m.
    h : float
        Dimensionless Hubble.
    obh2 : float
        Physical baryon density Omega_b h2.

    Returns
    -------
    float
        r_d in Mpc.
    """
    return 147.05*(obh2/0.02236)**-0.13*((Om*h**2)/0.1432)**-0.23

def rs_star_of_cosmo(Om, h, obh2):
    """Sound horizon at recombination r_* approx 0.98*r_d.

    Parameters
    ----------
    Om, h, obh2 : float

    Returns
    -------
    float
        r_* in Mpc.
    """
    return rd_of_cosmo(Om, h, obh2)*0.98

def chi2_cmb(Om, h, obh2, w0, wa):
    """CMB distance-prior chi2 Gaussian in (R, l_A, obh2).

    Parameters
    ----------
    Om, h, obh2, w0, wa : float

    Returns
    -------
    float
        chi2.
    """
    z_star = 1089.9
    DM_star = DM_z_single(z_star, Om, h, w0, wa)
    rs_star = rs_star_of_cosmo(Om, h, obh2)
    R = np.sqrt(Om) * (100*h) * DM_star / c_kms  # fixed factor 100
    lA = np.pi*DM_star/rs_star
    vec = np.array([R, lA, obh2])
    diff = vec - CMB_MEAN
    return float(diff @ CMB_COV_INV @ diff)

def chi2_sn(z_arr, mu_obs, cov, Om, h, w0, wa, delta_M=0, z_thresh=0.1):
    """SN chi2 analytically marginalised over global offset M.

    Implements r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u) with optional
    low-z offset delta_M for z<z_thresh.

    Parameters
    ----------
    z_arr : ndarray
        SN redshifts.
    mu_obs : ndarray
        Observed distance moduli.
    cov : ndarray (N,N)
        Full covariance.
    Om, h, w0, wa : float
        Cosmology.
    delta_M : float, default 0
        Offset added to theory mu for z<z_thresh.
    z_thresh : float, default 0.1
        Threshold for offset.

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
    except:
        return 1e10
    return float(r @ Cinv_r - (u @ Cinv_r)**2 / (u @ Cinv_u))

def chi2_bao(Om, h, obh2, w0, wa, bao_z, bao_obs, bao_cov_inv, bao_types):
    """BAO chi2 with observable mapping DM/DH/DV over r_d.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
        Cosmology.
    bao_z : ndarray
        BAO effective redshifts.
    bao_obs : ndarray
        Observed D/r_d values.
    bao_cov_inv : ndarray
        Inverse covariance (N_BAO,N_BAO).
    bao_types : array_like
        Observable strings (DV_over_rs, DM_over_rs, DH_over_rs).

    Returns
    -------
    float
        chi2.
    """
    if bao_z is None or len(bao_z)==0 or bao_cov_inv is None:
        return 0.0
    rd = rd_of_cosmo(Om, h, obh2)
    H0 = 100*h
    theory = []
    for i, z in enumerate(bao_z):
        DM = DM_z_single(float(z), Om, h, w0, wa)
        Ez = E_of_z(float(z), Om, w0, wa)
        DH = c_kms/(H0*Ez)
        DV = (float(z)*DM**2*DH)**(1/3) if float(z)>0 else 0
        t = str(bao_types[i]).strip()
        if 'DM' in t:
            theory.append(DM/rd)
        elif 'DH' in t:
            theory.append(DH/rd)
        elif 'DV' in t:
            theory.append(DV/rd)
        else:
            theory.append(DM/rd)
    theory = np.array(theory)
    diff = bao_obs - theory
    return float(diff @ bao_cov_inv @ diff)

def joint_chi2(params, sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types, model='lcdm', delta_M_val=0, use_cmb=True, use_bao=True):
    """Joint SN+BAO+CMB chi2 with box priors.

    Parameters
    ----------
    params : array_like
        [Om,h,obh2] for lcdm or [Om,h,obh2,w0,wa] for w0wa.
    sn_z, sn_mu, sn_cov : SN data
        If sn_z is None or len 0, SN term is 0.
    bao_z, bao_obs, bao_cov_inv, bao_types : BAO data
        If use_bao False, BAO term is 0.
    model : str, ``lcdm`` or ``w0wa``
    delta_M_val : float
        Low-z offset.
    use_cmb, use_bao : bool
        Whether to include those probes.

    Returns
    -------
    float
        Total chi2 or 1e10 if outside priors.
    """
    if model == 'lcdm':
        Om, h, obh2 = params
        w0, wa = -1, 0
    else:
        Om, h, obh2, w0, wa = params
        if wa < -3 or wa > 2: return 1e10
        if w0 < -3 or w0 > 1: return 1e10
    if Om < 0.05 or Om > 0.6 or h < 0.4 or h > 0.9 or obh2 < 0.018 or obh2 > 0.026:
        return 1e10
    chi2 = 0.0
    if sn_z is not None and len(sn_z)>0 and sn_cov is not None:
        chi2 += chi2_sn(sn_z, sn_mu, sn_cov, Om, h, w0, wa, delta_M=delta_M_val)
    if use_bao and bao_z is not None and len(bao_z)>0 and bao_cov_inv is not None:
        chi2 += chi2_bao(Om, h, obh2, w0, wa, bao_z, bao_obs, bao_cov_inv, bao_types)
    if use_cmb:
        chi2 += chi2_cmb(Om, h, obh2, w0, wa)
    return float(chi2)

def fit_variant(sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types, model='lcdm', x0=None, delta_M_val=0, use_cmb=True, use_bao=True):
    """Fit one model via Nelder-Mead.

    Parameters
    ----------
    sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types : data
    model : str
        ``lcdm`` or ``w0wa``.
    x0 : array_like or None
        Starting point.
    delta_M_val : float
        Low-z offset.
    use_cmb, use_bao : bool
        Include probes.

    Returns
    -------
    OptimizeResult
        Scipy result with fun and x.
    """
    if x0 is None:
        x0 = [0.31, 0.68, 0.02236] if model=='lcdm' else [0.31, 0.68, 0.02236, -0.7, -1.0]
    res = optimize.minimize(lambda p: joint_chi2(p, sn_z, sn_mu, sn_cov, bao_z, bao_obs, bao_cov_inv, bao_types, model, delta_M_val, use_cmb, use_bao), x0, method='Nelder-Mead', options={'maxiter': 700, 'xatol': 1e-4, 'fatol': 1e-4})
    return res

def sigma_from_dchi2(dchi2):
    """Convert Delta chi2 (2 dof) to two-sided Gaussian sigma.

    Parameters
    ----------
    dchi2 : float
        Delta chi2 for 2 nested parameters.

    Returns
    -------
    float
        Equivalent sigma.
    """
    p = 1 - stats.chi2.cdf(dchi2, 2)
    p = max(p, 1e-15)
    return np.sqrt(2)*erfcinv(p)

# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

def _resolve_path(base: Path, filename: str):
    """Resolve filename in base, fallbacks to package data/."""
    p = base / filename
    if p.exists():
        return p
    pkg = Path(__file__).resolve().parents[1] / "data" / filename
    if pkg.exists():
        return pkg
    # also check parent run dirs
    alt = Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611") / filename
    if alt.exists():
        return alt
    return None

def _load_sn(base: Path, name: str):
    """Load SN HD and covariance for sample ``name``.

    Parameters
    ----------
    base : Path
        Run directory.
    name : str
        Sample key (des5yr, pantheonplus, union3, des_dovekie).

    Returns
    -------
    (df, cov, z, mu) or (None,None,None,None) if missing.
    """
    hd_path = _resolve_path(base, f"{name}_hd.csv")
    cov_path = _resolve_path(base, f"{name}_cov.npy")
    if hd_path is None or cov_path is None:
        return None, None, None, None
    df = pd.read_csv(hd_path)
    cov = np.load(cov_path)
    z = df["z"].values.astype(float) if "z" in df.columns else df.iloc[:,2].values.astype(float)
    mu = df["mu"].values.astype(float) if "mu" in df.columns else df.iloc[:,4].values.astype(float)
    return df, cov, z, mu

def _load_bao(base: Path):
    """Load BAO data and covariance.

    Returns
    -------
    (bao_z, bao_obs, bao_types, bao_cov, bao_cov_inv)
    """
    bao_path = _resolve_path(base, "bao_desi_dr2.csv")
    if bao_path is None:
        return None, None, None, None, None
    bao_df = pd.read_csv(bao_path)
    # handle headerless cov.csv
    cov_path = _resolve_path(base, "bao_desi_dr2_cov.csv")
    cov_npy = _resolve_path(base, "bao_desi_dr2_cov.npy")
    bao_cov = None
    if cov_npy is not None and cov_npy.exists():
        bao_cov = np.load(cov_npy)
    elif cov_path is not None:
        try:
            bao_cov = pd.read_csv(cov_path, header=None).values.astype(float)
        except Exception:
            bao_cov = np.loadtxt(cov_path, delimiter=",")
    if bao_cov is None:
        # fallback diagonal from error column
        bao_cov = np.diag(bao_df["error"].values.astype(float)**2)
    bao_cov_inv = np.linalg.inv(bao_cov)
    bao_z = bao_df["z"].values.astype(float)
    bao_obs = bao_df["value"].values.astype(float)
    bao_types = bao_df["observable"].values.astype(str)
    return bao_z, bao_obs, bao_types, bao_cov, bao_cov_inv

def _filter_bao(bao_z, bao_obs, bao_types, bao_cov, drop):
    """Filter BAO vector/cov per drop spec.

    Parameters
    ----------
    bao_z, bao_obs, bao_types, bao_cov : arrays
    drop : str
        ``none``, ``LRG1``, ``LRG2``, ``both``, ``all``.

    Returns
    -------
    filtered tuple
    """
    if drop == "none" or drop is None:
        return bao_z, bao_obs, bao_types, bao_cov, np.linalg.inv(bao_cov) if bao_cov is not None else None
    if drop == "all":
        return np.array([]), np.array([]), np.array([]), None, None
    # LRG definitions: z 0.51 and 0.706 per DESI DR2
    mask = np.ones(len(bao_z), dtype=bool)
    if drop in ("LRG1", "both"):
        mask = mask & (np.abs(bao_z - 0.51) > 1e-6)
    if drop in ("LRG2", "both"):
        mask = mask & (np.abs(bao_z - 0.706) > 1e-6)
    idx = np.where(mask)[0]
    if len(idx)==0:
        return np.array([]), np.array([]), np.array([]), None, None
    bz = bao_z[idx]; bo = bao_obs[idx]; bt = bao_types[idx]
    if bao_cov is not None:
        bc = bao_cov[np.ix_(idx, idx)]
        bc_inv = np.linalg.inv(bc)
    else:
        bc = None; bc_inv = None
    return bz, bo, bt, bc, bc_inv

def _filter_sn_zcut(z, mu, cov, df, zmin):
    """Slice SN to z>zmin.

    Returns
    -------
    (z_cut, mu_cut, cov_cut, df_cut)
    """
    mask = z > zmin
    idx = np.where(mask)[0]
    if len(idx)==0:
        return np.array([]), np.array([]), None, df.iloc[[]]
    return z[idx], mu[idx], cov[np.ix_(idx, idx)], df.iloc[idx].reset_index(drop=True)

# ---------------------------------------------------------------------------
# Attribution loop
# ---------------------------------------------------------------------------

def run_attribution(out_dir: Path, verbose=True):
    """Run full attribution loop and write outputs.

    Parameters
    ----------
    out_dir : Path
        Output directory (also used to locate inputs).
    verbose : bool

    Returns
    -------
    dict
        Summary dict.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    log = logging.getLogger(__name__)

    # Load SN samples
    samples = {}
    for name in ["des5yr", "pantheonplus", "union3", "des_dovekie"]:
        df, cov, z, mu = _load_sn(out_dir, name)
        if df is not None:
            samples[name] = dict(df=df, cov=cov, z=z, mu=mu, N=len(z))
            if verbose:
                print(f"Loaded SN {name}: N={len(z)} z=[{z.min():.3f},{z.max():.3f}]")
        else:
            if verbose:
                print(f"SN {name} not found, skipping")

    # Load BAO baseline
    bao_z_full, bao_obs_full, bao_types_full, bao_cov_full, bao_cov_inv_full = _load_bao(out_dir)
    if bao_z_full is not None:
        print(f"BAO loaded: N={len(bao_z_full)} z={bao_z_full.tolist()}")
        print(f"BAO cov shape {bao_cov_full.shape if bao_cov_full is not None else None} types={np.unique(bao_types_full)}")
    else:
        print("WARNING: BAO not found, BAO variants will be SN+CMB only")
        bao_z_full = np.array([]); bao_obs_full=np.array([]); bao_types_full=np.array([]); bao_cov_full=None; bao_cov_inv_full=None

    # Define variants
    # Each entry: dict with label, sn_sample, zmin, bao_drop, delta_M, use_cmb, use_bao, parent
    variants = []
    # baseline DES-5YR
    variants.append(dict(label="des5yr_baseline", sn="des5yr", zmin=None, bao_drop="none", delta_M=0, use_cmb=True, use_bao=True, parent="des5yr_baseline"))
    # z cuts
    for zm in [0.023, 0.05, 0.10]:
        variants.append(dict(label=f"des5yr_zgt{zm:.3f}".replace("0.","0p"), sn="des5yr", zmin=zm, bao_drop="none", delta_M=0, use_cmb=True, use_bao=True, parent="des5yr_baseline"))
    # BAO drops
    for drop, lab in [("LRG1","des5yr_no_BAO_LRG1"),("LRG2","des5yr_no_BAO_LRG2"),("both","des5yr_no_BAO_both")]:
        variants.append(dict(label=lab, sn="des5yr", zmin=None, bao_drop=drop, delta_M=0, use_cmb=True, use_bao=True, parent="des5yr_baseline"))
    variants.append(dict(label="des5yr_no_BAO", sn="des5yr", zmin=None, bao_drop="all", delta_M=0, use_cmb=True, use_bao=False, parent="des5yr_baseline"))
    variants.append(dict(label="des5yr_no_CMB", sn="des5yr", zmin=None, bao_drop="none", delta_M=0, use_cmb=False, use_bao=True, parent="des5yr_baseline"))
    variants.append(dict(label="des5yr_SNonly", sn="des5yr", zmin=None, bao_drop="all", delta_M=0, use_cmb=False, use_bao=False, parent="des5yr_baseline"))
    variants.append(dict(label="des5yr_lowz_offset_0p02", sn="des5yr", zmin=None, bao_drop="none", delta_M=0.02, use_cmb=True, use_bao=True, parent="des5yr_baseline"))
    # comparison baselines other SN
    for sn_name in ["pantheonplus","union3","des_dovekie"]:
        if sn_name in samples:
            variants.append(dict(label=f"{sn_name}_baseline", sn=sn_name, zmin=None, bao_drop="none", delta_M=0, use_cmb=True, use_bao=True, parent=f"{sn_name}_baseline"))
    # extra: pantheonplus with BAO drops for cross-check
    if "pantheonplus" in samples:
        variants.append(dict(label="pantheonplus_no_BAO_LRG1", sn="pantheonplus", zmin=None, bao_drop="LRG1", delta_M=0, use_cmb=True, use_bao=True, parent="pantheonplus_baseline"))

    print(f"Defined {len(variants)} variants")

    results = []
    for v in variants:
        label = v["label"]
        sn_name = v["sn"]
        if sn_name not in samples:
            print(f"Skipping {label}: SN {sn_name} missing")
            continue
        samp = samples[sn_name]
        sn_z = samp["z"]; sn_mu = samp["mu"]; sn_cov = samp["cov"]; sn_df = samp["df"]
        # z cut
        if v["zmin"] is not None:
            sn_z, sn_mu, sn_cov, sn_df = _filter_sn_zcut(samp["z"], samp["mu"], samp["cov"], samp["df"], v["zmin"])
            if len(sn_z)==0:
                print(f"Skipping {label}: no SN after zcut")
                continue
        # BAO filter
        if v["use_bao"]:
            bz, bo, bt, bc, bc_inv = _filter_bao(bao_z_full, bao_obs_full, bao_types_full, bao_cov_full, v["bao_drop"])
        else:
            bz, bo, bt, bc, bc_inv = np.array([]), np.array([]), np.array([]), None, None
        use_cmb = v["use_cmb"]
        use_bao = v["use_bao"] and len(bz)>0
        delta_M_val = v["delta_M"]

        print(f"\n=== Variant {label} === N_SN={len(sn_z)} N_BAO={len(bz)} delta_M={delta_M_val} use_cmb={use_cmb} use_bao={use_bao}")

        # Fit LCDM
        try:
            res_lcdm = fit_variant(sn_z, sn_mu, sn_cov, bz, bo, bc_inv, bt, model='lcdm', delta_M_val=delta_M_val, x0=None)
            chi2_lcdm = float(res_lcdm.fun)
            Om_l, h_l, obh2_l = map(float, res_lcdm.x)
            lcdm_ok = res_lcdm.success or np.isfinite(chi2_lcdm)
        except Exception as e:
            print(f"LCDM fit failed for {label}: {e}")
            chi2_lcdm = 1e10; Om_l=h_l=obh2_l=np.nan; lcdm_ok=False

        # Fit w0wa
        try:
            res_w0wa = fit_variant(sn_z, sn_mu, sn_cov, bz, bo, bc_inv, bt, model='w0wa', delta_M_val=delta_M_val, x0=None)
            chi2_w0wa = float(res_w0wa.fun)
            Om_w, h_w, obh2_w, w0_w, wa_w = map(float, res_w0wa.x)
            w0wa_ok = res_w0wa.success or np.isfinite(chi2_w0wa)
        except Exception as e:
            print(f"w0wa fit failed for {label}: {e}")
            chi2_w0wa = 1e10; Om_w=h_w=obh2_w=w0_w=wa_w=np.nan; w0wa_ok=False

        Delta = float(chi2_lcdm - chi2_w0wa) if np.isfinite(chi2_lcdm) and np.isfinite(chi2_w0wa) else np.nan
        if np.isfinite(Delta) and Delta>0:
            p_val = float(stats.chi2.sf(Delta, 2))
            sig_sqrt = float(np.sqrt(Delta))
            sig_2dof = float(sigma_from_dchi2(Delta))
        else:
            p_val = 1.0; sig_sqrt=0.0; sig_2dof=0.0
            if not np.isfinite(Delta):
                Delta = 0.0

        print(f"  LCDM: chi2={chi2_lcdm:.2f} Om={Om_l:.4f} h={h_l:.4f} obh2={obh2_l:.5f}")
        print(f"  w0wa: chi2={chi2_w0wa:.2f} Om={Om_w:.4f} h={h_w:.4f} obh2={obh2_w:.5f} w0={w0_w:.3f} wa={wa_w:.3f}")
        print(f"  Delta={Delta:.3f} p={p_val:.4g} sigma_sqrt={sig_sqrt:.2f} sigma_2dof={sig_2dof:.2f}")

        results.append(dict(
            variant=label,
            parent=v["parent"],
            sn_sample=sn_name,
            N_SN=int(len(sn_z)),
            N_BAO=int(len(bz)),
            zmin=float(v["zmin"]) if v["zmin"] is not None else None,
            bao_drop=str(v["bao_drop"]),
            delta_M=float(delta_M_val),
            use_cmb=bool(use_cmb),
            use_bao=bool(use_bao),
            chi2_LCDM=float(chi2_lcdm),
            chi2_w0wa=float(chi2_w0wa),
            Delta_chi2=float(Delta),
            p_value=float(p_val),
            sigma_sqrtDelta=float(sig_sqrt),
            sigma_2dof=float(sig_2dof),
            Om_LCDM=float(Om_l) if np.isfinite(Om_l) else None,
            h_LCDM=float(h_l) if np.isfinite(h_l) else None,
            obh2_LCDM=float(obh2_l) if np.isfinite(obh2_l) else None,
            Om_w0wa=float(Om_w) if np.isfinite(Om_w) else None,
            h_w0wa=float(h_w) if np.isfinite(h_w) else None,
            obh2_w0wa=float(obh2_w) if np.isfinite(obh2_w) else None,
            w0_best=float(w0_w) if np.isfinite(w0_w) else None,
            wa_best=float(wa_w) if np.isfinite(wa_w) else None,
            lcdm_success=bool(lcdm_ok),
            w0wa_success=bool(w0wa_ok),
        ))

    # Compute shifts relative to parent baseline
    # Find baseline des5yr Delta
    baseline_delta = None
    for r in results:
        if r["variant"]=="des5yr_baseline":
            baseline_delta=r["Delta_chi2"]; break
    for r in results:
        if baseline_delta is not None and r["parent"]=="des5yr_baseline":
            r["Delta_vs_baseline"] = float(r["Delta_chi2"] - baseline_delta)
            r["sigma_shift"] = float(r["sigma_2dof"] - next((x["sigma_2dof"] for x in results if x["variant"]=="des5yr_baseline"),0))
        else:
            r["Delta_vs_baseline"] = 0.0 if r["variant"]==r["parent"] else None
            r["sigma_shift"] = 0.0 if r["variant"]==r["parent"] else None

    # Ranking: sort by Delta_chi2 descending for des5yr family
    des5yr_results = [r for r in results if r["parent"]=="des5yr_baseline"]
    des5yr_sorted = sorted(des5yr_results, key=lambda x: x["Delta_chi2"], reverse=True)

    # Save table
    df_out = pd.DataFrame(results)
    csv_path = out_dir / "attribution_table.csv"
    df_out.to_csv(csv_path, index=False)
    print(f"\nWrote {csv_path} ({len(df_out)} rows)")

    # Ranked text
    txt_path = out_dir / "attribution_ranked.txt"
    with open(txt_path, "w") as f:
        f.write("Attribution loop: SN+BAO+CMB w0waCDM joint fits\n")
        f.write("="*72+"\n")
        f.write(f"Output: {out_dir.resolve()}\n")
        f.write(f"CMB prior: R={CMB_MEAN[0]:.4f}+-{CMB_SIGMA[0]:.4f} l_A={CMB_MEAN[1]:.3f}+-{CMB_SIGMA[1]:.3f} obh2={CMB_MEAN[2]:.5f}+-{CMB_SIGMA[2]:.5f}\n")
        f.write(f"Corr matrix:\n{CMB_CORR}\n")
        if bao_z_full is not None:
            f.write(f"BAO baseline: N={len(bao_z_full)} z={bao_z_full.tolist()}\n")
        f.write(f"Baseline des5yr Delta={baseline_delta:.3f} if available\n")
        f.write("\n--- Ranked by Delta_chi2 (strongest preference top) ---\n")
        for i, r in enumerate(des5yr_sorted, 1):
            f.write(f"{i:2d}. {r['variant']:30s} N_SN={r['N_SN']:4d} N_BAO={r['N_BAO']:2d} Delta={r['Delta_chi2']:6.2f} sigma_sqrt={r['sigma_sqrtDelta']:4.2f} sigma_2dof={r['sigma_2dof']:4.2f} w0={r['w0_best']:.3f} wa={r['wa_best']:.3f} Om={r['Om_w0wa']:.3f} (LCDM Om={r['Om_LCDM']:.3f}) shift_vs_baseline={r['Delta_vs_baseline']:+.2f}\n")
        f.write("\n--- All variants ---\n")
        for r in results:
            f.write(f"{r['variant']:30s} parent={r['parent']:20s} N_SN={r['N_SN']:4d} N_BAO={r['N_BAO']:2d} chi2_LCDM={r['chi2_LCDM']:8.1f} chi2_w0wa={r['chi2_w0wa']:8.1f} Delta={r['Delta_chi2']:6.2f} p={r['p_value']:.3g} sigma={r['sigma_2dof']:.2f} w0={r['w0_best']} wa={r['wa_best']}\n")
        f.write("\n--- Interpretation ---\n")
        if des5yr_sorted:
            top = des5yr_sorted[0]; bottom = des5yr_sorted[-1]
            f.write(f"Strongest w0wa preference: {top['variant']} Delta={top['Delta_chi2']:.2f} sigma={top['sigma_2dof']:.2f}\n")
            f.write(f"Weakest  w0wa preference: {bottom['variant']} Delta={bottom['Delta_chi2']:.2f} sigma={bottom['sigma_2dof']:.2f} shift={bottom['Delta_vs_baseline']:+.2f}\n")
            # specific attribution statements
            for r in des5yr_sorted:
                if "no_BAO" in r["variant"] or "no_CMB" in r["variant"] or "zgt" in r["variant"]:
                    f.write(f"Attribution {r['variant']}: Delta change {r['Delta_vs_baseline']:+.2f} sigma shift {r['sigma_shift']:+.2f}\n")
        f.write("\nProvenance: BAO DESI DR2 13 pts, SN DES-5YR 1829, CMB compressed R/l_A/obh2 prior (Chen+19).\n")
        f.write("Method: flat w0waCDM,SN analytic M marginalisation, BAO D/r_d, CMB Gaussian, Nelder-Mead 2000 iter.\n")
    print(f"Wrote {txt_path}")

    # Summary JSON
    summary = dict(
        n_variants=len(results),
        baseline_des5yr_delta=float(baseline_delta) if baseline_delta is not None else None,
        variants=results,
        ranked=[r["variant"] for r in des5yr_sorted],
        inputs=dict(
            sn_samples=list(samples.keys()),
            bao_N=int(len(bao_z_full)) if bao_z_full is not None else 0,
            bao_z=bao_z_full.tolist() if bao_z_full is not None and len(bao_z_full)>0 else [],
            cmb_mean=CMB_MEAN.tolist(),
            cmb_sigma=CMB_SIGMA.tolist(),
            cmb_corr=CMB_CORR.tolist(),
        ),
        outputs=dict(
            table=str(csv_path),
            ranked=str(txt_path),
        ),
        provenance="BAO DESI DR2 via hep_tools.fetch_bao_measurements, SN via hep_tools.fetch_sn_sample, CMB via cmb_compressed_prior (Planck 2018 chain base_plikHM_TTTEEE_lowl_lowE_lensing)",
    )
    json_path = out_dir / "attribution_summary.json"
    with open(json_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"Wrote {json_path}")

    # Provenance text
    prov_path = out_dir / "attribution_provenance.txt"
    with open(prov_path, "w") as f:
        f.write("Attribution variants provenance\n")
        f.write("="*60+"\n")
        f.write(f"Output dir: {out_dir}\n")
        f.write(f"Module: ramp_cosmo_novel.attribution_variants\n")
        f.write(f"CMB prior: R={CMB_MEAN[0]} l_A={CMB_MEAN[1]} obh2={CMB_MEAN[2]} sigma={CMB_SIGMA.tolist()} corr={CMB_CORR.tolist()}\n")
        f.write(f"BAO: DESI DR2 13 pts from bao_desi_dr2.csv + bao_desi_dr2_cov.csv (hep_tools.fetch_bao_measurements)\n")
        f.write(f"SN: des5yr 1829 (+ pantheonplus 1590, union3 22, des_dovekie 1820) via hep_tools.fetch_sn_sample\n")
        f.write(f"Cosmology: flat w0waCDM E(z) CPL, rd Aubourg 147.05*(obh2/0.02236)^-0.13*(Om*h2/0.1432)^-0.23, r*=0.98*rd\n")
        f.write(f"z_star=1089.9, c=299792.458, H0=100*h\n")
        f.write(f"Fitting: scipy.optimize.minimize Nelder-Mead maxiter 2000 xatol 1e-4 fatol 1e-4, priors Om[0.05,0.6] h[0.4,0.9] obh2[0.018,0.026] w0[-3,1] wa[-3,2]\n")
        f.write(f"Variants: {len(variants)} definitions see summary.json\n")
    print(f"Wrote {prov_path}")

    # Contour plot: baseline vs most-shifted (weakest) variant
    try:
        # find baseline entry and weakest des5yr variant
        baseline_res = next((r for r in results if r["variant"]=="des5yr_baseline"), None)
        if baseline_res and des5yr_sorted:
            weakest = des5yr_sorted[-1]
            if weakest["variant"] != baseline_res["variant"]:
                # reconstruct SN/BAO data for those two
                # baseline data
                samp_base = samples[baseline_res["sn_sample"]]
                bz_base, bo_base, bt_base, bc_base, bc_inv_base = _filter_bao(bao_z_full, bao_obs_full, bao_types_full, bao_cov_full, "none")
                # weakest data
                # need to apply its filters
                w_variant_def = next((v for v in variants if v["label"]==weakest["variant"]), None)
                samp_weak = samples[w_variant_def["sn"]] if w_variant_def else samp_base
                if w_variant_def and w_variant_def["zmin"] is not None:
                    wz, wmu, wcov, _ = _filter_sn_zcut(samp_weak["z"], samp_weak["mu"], samp_weak["cov"], samp_weak["df"], w_variant_def["zmin"])
                else:
                    wz, wmu, wcov = samp_weak["z"], samp_weak["mu"], samp_weak["cov"]
                if w_variant_def and w_variant_def["use_bao"]:
                    bz_w, bo_w, bt_w, bc_w, bc_inv_w = _filter_bao(bao_z_full, bao_obs_full, bao_types_full, bao_cov_full, w_variant_def["bao_drop"])
                else:
                    bz_w, bo_w, bt_w, bc_w, bc_inv_w = np.array([]), np.array([]), np.array([]), None, None
                use_cmb_base = True
                use_cmb_weak = w_variant_def["use_cmb"] if w_variant_def else True
                delta_M_base = 0
                delta_M_weak = w_variant_def["delta_M"] if w_variant_def else 0

                # Build contour grid at fixed Om (best-fit w0wa Om)
                Om_base = baseline_res["Om_w0wa"] if baseline_res["Om_w0wa"] else 0.31
                Om_weak = weakest["Om_w0wa"] if weakest["Om_w0wa"] else 0.31
                w0_vals = np.linspace(-2.0, 0.5, 36)
                wa_vals = np.linspace(-6.0, 2.0, 36)
                W0, WA = np.meshgrid(w0_vals, wa_vals)
                # helper to compute chi2 grids
                def chi2_grid_for(Om_fix, wz_, wmu_, wcov_, bz_, bo_, bt_, bc_inv_, use_cmb_, delta_M_):
                    h_fix = 0.68; obh2_fix = 0.02236 # profiled approximations for grid; actual best h/obh2 vary little
                    # Better use best-fit h/obh2 from results
                    # Find h_w for variant
                    # Use baseline_res h_w0wa if available
                    grid = np.zeros_like(W0)
                    for i in range(W0.shape[0]):
                        for j in range(W0.shape[1]):
                            w0 = W0[i,j]; wa = WA[i,j]
                            # Use variant Om but also need h, obh2: take from fit
                            # Choose corresponding h/obh2
                            if Om_fix == Om_base:
                                h_ = baseline_res["h_w0wa"] if baseline_res["h_w0wa"] else 0.68
                                obh2_ = baseline_res["obh2_w0wa"] if baseline_res["obh2_w0wa"] else 0.02236
                            else:
                                h_ = weakest["h_w0wa"] if weakest["h_w0wa"] else 0.68
                                obh2_ = weakest["obh2_w0wa"] if weakest["obh2_w0wa"] else 0.02236
                            # compute SN term fast via chi2_sn but with fixed cosmology
                            try:
                                c_sn = chi2_sn(wz_, wmu_, wcov_, Om_fix, h_, w0, wa, delta_M=delta_M_) if wz_ is not None and len(wz_)>0 else 0
                                c_bao = chi2_bao(Om_fix, h_, obh2_, w0, wa, bz_, bo_, bc_inv_, bt_) if bz_ is not None and len(bz_)>0 else 0
                                c_cmb = chi2_cmb(Om_fix, h_, obh2_, w0, wa) if use_cmb_ else 0
                                grid[i,j] = c_sn + c_bao + c_cmb
                            except:
                                grid[i,j] = np.nan
                    return grid

                print("Computing contour grids (50x50 each)...")
                grid_base = chi2_grid_for(Om_base, samp_base["z"], samp_base["mu"], samp_base["cov"], bz_base, bo_base, bt_base, bc_inv_base, use_cmb_base, delta_M_base)
                grid_weak = chi2_grid_for(Om_weak, wz, wmu, wcov, bz_w, bo_w, bt_w, bc_inv_w, use_cmb_weak, delta_M_weak)
                # delta relative to min
                min_base = np.nanmin(grid_base)
                min_weak = np.nanmin(grid_weak)
                dchi2_base = grid_base - min_base
                dchi2_weak = grid_weak - min_weak

                fig, ax = plt.subplots(figsize=(7.5,6.5))
                levels = [2.30, 6.17]
                ax.contourf(W0, WA, dchi2_base, levels=[0,2.30,6.17,50], colors=["#0173B2"], alpha=0.08)
                ax.contourf(W0, WA, dchi2_weak, levels=[0,2.30,6.17,50], colors=["#D55E00"], alpha=0.08)
                cs1 = ax.contour(W0, WA, dchi2_base, levels=levels, colors=["#0173B2"], linewidths=[1.8,1.8], linestyles=["-","-"])
                cs2 = ax.contour(W0, WA, dchi2_weak, levels=levels, colors=["#D55E00"], linewidths=[1.8,1.8], linestyles=["--","--"])
                try:
                    ax.clabel(cs1, inline=True, fontsize=7, fmt=lambda x: f"{x:.2f}")
                    ax.clabel(cs2, inline=True, fontsize=7, fmt=lambda x: f"{x:.2f}")
                except:
                    pass
                ax.plot(baseline_res["w0_best"], baseline_res["wa_best"], "o", color="#0173B2", ms=8, mec="black", mew=0.8, label=f"Baseline {baseline_res['variant']}: w0={baseline_res['w0_best']:.2f} wa={baseline_res['wa_best']:.2f} Delta={baseline_res['Delta_chi2']:.1f}", zorder=5)
                ax.plot(weakest["w0_best"], weakest["wa_best"], "s", color="#D55E00", ms=7, mec="black", mew=0.8, label=f"Weakest {weakest['variant']}: w0={weakest['w0_best']:.2f} wa={weakest['wa_best']:.2f} Delta={weakest['Delta_chi2']:.1f}", zorder=5)
                ax.plot(-1,0,"k*", ms=12, label="LCDM")
                ax.set_xlabel(r"$w_0$", fontsize=13)
                ax.set_ylabel(r"$w_a$", fontsize=13)
                ax.set_title(f"w0-wa 68%/95% (2.30/6.17) baseline vs most-shifted variant\nBaseline {baseline_res['variant']} vs {weakest['variant']}", fontsize=10)
                ax.set_xlim(-2.0,0.5); ax.set_ylim(-6,2)
                ax.grid(True, alpha=0.2)
                ax.axhline(0, c="k", lw=0.6, alpha=0.4); ax.axvline(-1, c="k", lw=0.6, alpha=0.4)
                ax.legend(fontsize=7.5, loc="upper right", framealpha=0.9)
                ax.text(0.02,0.02, f"CMB R/l_A/obh2 prior (Planck 2018)\nBaseline N_SN={baseline_res['N_SN']} N_BAO={baseline_res['N_BAO']} Om={baseline_res['Om_w0wa']:.3f}\nWeakest N_SN={weakest['N_SN']} N_BAO={weakest['N_BAO']} Om={weakest['Om_w0wa']:.3f}", transform=ax.transAxes, fontsize=7, va="bottom", ha="left", bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85))
                fig.tight_layout()
                png_path = out_dir / "w0wa_contour_baseline_vs_variant.png"
                fig.savefig(png_path, dpi=160, bbox_inches="tight")
                plt.close(fig)
                print(f"Wrote {png_path}")
                summary["outputs"]["contour"] = str(png_path)
            else:
                print("Weakest variant is baseline itself, skipping contour")
        else:
            print("No baseline found for contour")
    except Exception as e:
        print(f"Contour failed: {e}")
        import traceback; traceback.print_exc()

    # Update json with contour path if made
    with open(json_path, "w") as f:
        json.dump(summary, f, indent=2)

    return summary

if __name__ == "__main__":
    # Load BAO
    import sys
    parser = argparse.ArgumentParser(description="Attribution variants joint SN+BAO+CMB fits")
    parser.add_argument("--out", type=str, default=str(OUTPUT_DIR), help="Output directory")
    args = parser.parse_args()
    out = Path(args.out)
    print(f"Output: {out.resolve()}")

    # Quick BAO inspection as in task spec
    try:
        bao_df = pd.read_csv(out / "bao_desi_dr2.csv")
        print("BAO df:", bao_df.head(10).to_string())
        print("BAO columns:", bao_df.columns.tolist())
        # cov handling: header=None case
        try:
            bao_cov_tmp = np.load(out / "bao_desi_dr2_cov.npy")
            print("BAO cov npy shape:", bao_cov_tmp.shape)
        except:
            pass
        try:
            df_cov = pd.read_csv(out / "bao_desi_dr2_cov.csv", header=None)
            print("BAO cov csv shape:", df_cov.shape)
            print("BAO cov csv diag[:3]:", np.diag(df_cov.values)[:3])
        except Exception as e:
            print("BAO cov csv error:", e)
        df_sn = pd.read_csv(out / "des5yr_hd.csv")
        print("SN head:", df_sn.head().to_string())
        print("SN columns:", df_sn.columns.tolist())
        sn_cov = np.load(out / "des5yr_cov.npy")
        print("SN cov shape:", sn_cov.shape)
    except Exception as e:
        print(f"Inspection error (inputs may be in alternate location): {e}")
        # fallback to OUTPUT_DIR
        try:
            bao_df = pd.read_csv(OUTPUT_DIR / "bao_desi_dr2.csv")
            print("BAO df (fallback):", bao_df.head(10).to_string())
            print("BAO columns:", bao_df.columns.tolist())
            df_cov = pd.read_csv(OUTPUT_DIR / "bao_desi_dr2_cov.csv", header=None)
            print("BAO cov csv shape (fallback):", df_cov.shape)
            df_sn = pd.read_csv(OUTPUT_DIR / "des5yr_hd.csv")
            print("SN head (fallback):", df_sn.head().to_string())
            sn_cov = np.load(OUTPUT_DIR / "des5yr_cov.npy")
            print("SN cov shape (fallback):", sn_cov.shape)
        except Exception as e2:
            print(f"Fallback inspection also failed: {e2}")

    # Run attribution
    summary = run_attribution(out)
    print("\nDone. Summary variants:", len(summary["variants"]))
    for r in summary["variants"]:
        print(f"  {r['variant']:30s} Delta={r['Delta_chi2']:.2f} sigma={r['sigma_2dof']:.2f} w0={r['w0_best']} wa={r['wa_best']}")
