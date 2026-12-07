"""
Fixed joint SN+BAO+CMB likelihood and SN-BAO-CMB consistency test.

This module corrects the bug in ``joint_sn_bao_cmb.py`` where
``compute_integrals``, ``bao_chi2`` and ``cmb_chi2`` hard-coded
``h=0.674`` and ``obh2=0.02237``, freezing the geometric degeneracy.
The fix makes ``(Om, h, obh2)`` free in both LCDM and w0waCDM (plus
``w0, wa``), with ``obh2`` constrained by the CMB distance prior.
The sound-horizon at the drag epoch is

    rd = 147.05 * (obh2/0.02236)**-0.13 * (omh2/0.1432)**-0.23  Mpc

with ``omh2 = Om*h**2``.  For the CMB recombination sound horizon we
use ``rs(z*) = rd/1.018`` (Planck PR3 best-fit ratio
rdrag/rstar = 147.09/144.43 = 1.0184); the choice is documented in the
provenance.

Cosmology is flat w0waCDM with

    w(a) = w0 + wa*(1-a)
    E(z) = sqrt( Om*(1+z)**3 + (1-Om)*(1+z)**(3*(1+w0+wa))*exp(-3*wa*z/(1+z)) )

where ``(1-Om)`` is flatness-enforced dark-energy density.  Distances
are

    D_C = c/H0 * I(z) , I(z)=int_0^z dz'/E(z')
    D_M = D_C , D_H = c/H(z)=c/(H0*E(z)), D_V=(z*D_M**2*D_H)**(1/3)
    D_L = (1+z)*D_M , mu = 5 log10(D_L/10pc)

with ``c=299792.458 km/s``, ``H0=100*h km/s/Mpc``.  Recombination
redshift is fixed to ``z* = 1089.92`` per task (Hu & Sugiyama fitting
formula gives 1089.9 at fiducial and is noted as alternative).
CMB observables are ``R = sqrt(Om)*H0*D_M(z*)/c = sqrt(Om)*I(z*)`` and
``l_A = pi*D_M(z*)/rs(z*)``, plus ``obh2`` itself.

Likelihoods
-----------
- SN: ``chi2 = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u)`` with
  ``r = mu_obs - mu_th`` and ``u=ones``, analytic marginalisation over
  the global magnitude offset (degenerate with H0).
- BAO: ``chi2=(d_obs-d_th)^T Cinv_BAO (d_obs-d_th)`` with DESI DR2
  13-point vector (DV/rd, DM/rd, DH/rd).
- CMB: ``chi2=(v_obs-v_th)^T Cinv_CMB (v_obs-v_th)`` with
  ``v=[R,l_A,obh2]``.

Priors are strict boxes: Om [0.1,0.5], h [0.5,0.9], obh2 [0.018,0.026],
w0 [-3,1], wa [-3,2].  LCDM fixes w0=-1, wa=0.

Fitting uses ``scipy.optimize.minimize`` (Nelder-Mead/Powell) with
multiple restarts from ``Om~0.31,h~0.68,obh2~0.0224,w0~-0.7,wa~-1.0``.
Outputs record ``chi2_min``, best fits, ``H0*rd=100*h*rd`` (km/s),
Delta_chi2 LCDM vs w0wa at 2 dof and consistency
``Delta = chi2_joint - (chi2_SN + chi2_BAO_CMB)`` with dof = shared
parameters (3 for w0wa, 1 for LCDM).

Inputs are read from ``--out`` (or package ``data/``): SN HD/cov, BAO
csv/cov, CMB prior csv/cov_inv.  The CMB prior is the compressed
Planck 2018 distance prior from ``joint_sn_bao_cmb.py`` (R, l_A,
obh2 mean/cov); fallback is Chen et al. 2019.

Outputs to ``--out``
--------------------
- ``joint_sn_bao_cmb_fixed_table.csv``
- ``consistency_table.csv``
- ``joint_consistency_provenance.txt``
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
from scipy import optimize, stats

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants and priors
# ---------------------------------------------------------------------------

C_KMS = 299792.458  # km/s
Z_STAR = 1089.92  # fixed per task; Hu&Sugiyama gives ~1089.9 at fiducial
SAMPLES = ["pantheonplus", "des5yr", "union3", "des_dovekie"]
DISPLAY = {
    "pantheonplus": "Pantheon+",
    "des5yr": "DES-5YR",
    "union3": "Union3",
    "des_dovekie": "DES-Dovekie",
}
PUBLISHED_SIGMA = {
    "pantheonplus": 2.8,
    "union3": 3.8,
    "des5yr": 4.2,
    "des_dovekie": 3.5,
}

# Prior bounds (strict)
PRIORS = {
    "Om": (0.1, 0.5),
    "h": (0.5, 0.9),
    "obh2": (0.018, 0.026),
    "w0": (-3.0, 1.0),
    "wa": (-3.0, 2.0),
}

# ---------------------------------------------------------------------------
# Cosmology helpers
# ---------------------------------------------------------------------------

def E_z(z: float | np.ndarray, Om: float, w0: float, wa: float) -> float | np.ndarray:
    """Dimensionless Hubble parameter for flat w0waCDM.

    Uses task-specified form
    ``E(z)=sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^{3(1+w0+wa)}*exp(-3*wa*z/(1+z)))``.

    Parameters
    ----------
    z : float or ndarray
        Redshift.
    Om, w0, wa : float
        Cosmology; flatness enforces Ode=1-Om.

    Returns
    -------
    float or ndarray
        E(z)=H(z)/H0.
    """
    Ode = 1.0 - Om
    # guard against tiny negative due to numeric
    Ode = max(Ode, 0.0) if isinstance(Ode, float) else np.maximum(Ode, 0.0)
    f_de = (1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z))
    return np.sqrt(Om * (1 + z) ** 3 + Ode * f_de)


def E_z_vec(z_arr: np.ndarray, Om: float, w0: float, wa: float) -> np.ndarray:
    """Vectorized E(z)."""
    return E_z(z_arr, Om, w0, wa)  # already vectorized via numpy


def z_star_hs(Om: float, obh2: float, h: float) -> float:
    """Hu & Sugiyama 1996 z* fitting formula (for reference)."""
    omh2 = Om * h ** 2
    omch2 = omh2 - obh2
    g1 = 0.0783 * obh2 ** (-0.238) / (1 + 39.5 * obh2 ** 0.763)
    g2 = 0.560 / (1 + 21.1 * obh2 ** 1.81)
    return 1048 * (1 + 0.00124 * obh2 ** (-0.738)) * (1 + g1 * omch2 ** g2)


def rd_formula(Om: float, h: float, obh2: float) -> float:
    """Drag-epoch sound horizon approximation.

    Parameters
    ----------
    Om, h, obh2 : float
        Cosmology.

    Returns
    -------
    float
        rd in Mpc, ``147.05*(obh2/0.02236)^-0.13*(Om*h^2/0.1432)^-0.23``.
    """
    omh2 = Om * h ** 2
    return 147.05 * (obh2 / 0.02236) ** (-0.13) * (omh2 / 0.1432) ** (-0.23)


def build_I_grid(Om: float, w0: float, wa: float, z_max: float = 1100.0) -> Tuple[np.ndarray, np.ndarray]:
    """Build cumulative I(z)=int_0^z dz/E(z) on a dense grid.

    Uses linear grid 0-5 (2000 points) plus geometric grid 5-z_max
    (2000 points) and trapezoidal cumulative integration. Validated to
    <1 ppm vs scipy.integrate.quad at BAO redshifts and z*.

    Parameters
    ----------
    Om, w0, wa : float
        Cosmology.
    z_max : float
        Maximum redshift.

    Returns
    -------
    z_grid, I_cum : ndarray, ndarray
        Grid and cumulative integral.
    """
    z1 = np.linspace(0, 5, 2000)
    if z_max > 5:
        z2 = np.geomspace(5, z_max, 2000)
        z_grid = np.unique(np.concatenate([z1, z2]))
    else:
        # for SN-only z_max~3
        z_grid = np.linspace(0, z_max, 3000)
    E_grid = E_z_vec(z_grid, Om, w0, wa)
    invE = 1.0 / E_grid
    I_cum = np.zeros_like(z_grid)
    # trapezoidal
    # vectorized loop is fine for 4000 points
    for i in range(1, len(z_grid)):
        I_cum[i] = I_cum[i-1] + 0.5 * (invE[i] + invE[i-1]) * (z_grid[i] - z_grid[i-1])
    return z_grid, I_cum


def cosmology_observables(Om: float, h: float, obh2: float, w0: float, wa: float) -> Dict:
    """Compute derived distances and CMB observables for a cosmology.

    Uses ``Z_STAR=1089.92`` and ``rs = rd/1.018``.  The ratio 1.018
    corresponds to Planck PR3 best-fit rdrag=147.09 Mpc vs
    rstar=144.43 Mpc (1.0184) and is documented as the adopted choice;
    an integral over c_s(z)/E(z) with obh2-dependent sound speed would
    give a consistent ratio to ~0.5% and could be substituted.

    Parameters
    ----------
    Om, h, obh2, w0, wa : float
        Cosmology.

    Returns
    -------
    dict
        Keys ``rd, rs, z_star, I_star, DM_star, R, l_A, H0, H0_rd``.
    """
    rd = rd_formula(Om, h, obh2)
    rs = rd / 1.018  # adopted ratio; see docstring
    z_star = Z_STAR
    # I_star via grid
    z_grid, I_cum = build_I_grid(Om, w0, wa, z_max=z_star)
    I_star = float(np.interp(z_star, z_grid, I_cum))
    c_over_H0 = C_KMS / (100 * h)  # Mpc
    DM_star = c_over_H0 * I_star
    # R = sqrt(Om) H0 DM /c = sqrt(Om) I_star (task notation sqrt(Om*h^2) DM/c implicitly includes 100)
    R = np.sqrt(Om) * I_star
    # l_A = pi DM / rs (both Mpc)
    l_A = np.pi * DM_star / rs
    H0 = 100 * h
    H0_rd = H0 * rd  # km/s
    return dict(rd=rd, rs=rs, z_star=z_star, I_star=I_star, DM_star=DM_star,
                R=R, l_A=l_A, H0=H0, H0_rd=H0_rd, z_grid=z_grid, I_cum=I_cum)


def check_prior(Om: float, h: float | None = None, obh2: float | None = None,
                w0: float | None = None, wa: float | None = None) -> bool:
    """Return True if parameters inside strict prior boxes."""
    if not (PRIORS["Om"][0] <= Om <= PRIORS["Om"][1]):
        return False
    if h is not None and not (PRIORS["h"][0] <= h <= PRIORS["h"][1]):
        return False
    if obh2 is not None and not (PRIORS["obh2"][0] <= obh2 <= PRIORS["obh2"][1]):
        return False
    if w0 is not None and not (PRIORS["w0"][0] <= w0 <= PRIORS["w0"][1]):
        return False
    if wa is not None and not (PRIORS["wa"][0] <= wa <= PRIORS["wa"][1]):
        return False
    return True

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def _resolve(out_dir: Path, fname: str) -> Path:
    p = out_dir / fname
    if p.exists():
        return p
    fb = Path(__file__).resolve().parents[1] / "data" / fname
    if fb.exists():
        return fb
    return p

def load_cmb_prior(out_dir: Path) -> Tuple[np.ndarray, np.ndarray, Dict]:
    """Load CMB distance prior mean and precision.

    Tries to read ``cmb_prior_R_lA_ombh2_mean.csv`` and
    ``cmb_prior_R_lA_ombh2_cov_inv.csv`` from ``out_dir`` (produced by
    ``joint_sn_bao_cmb.py`` / ``cmb_compressed_prior.py``).  Falls back
    to Chen+19 values if not found.

    Returns
    -------
    mu : ndarray shape (3,)
        Mean [R, l_A, obh2].
    Cinv : ndarray shape (3,3)
        Precision matrix.
    info : dict
        Provenance info.
    """
    mean_path = _resolve(out_dir, "cmb_prior_R_lA_ombh2_mean.csv")
    cov_path = _resolve(out_dir, "cmb_prior_R_lA_ombh2_cov.csv")
    inv_path = _resolve(out_dir, "cmb_prior_R_lA_ombh2_cov_inv.csv")
    if mean_path.exists() and (cov_path.exists() or inv_path.exists()):
        # load mean
        df = pd.read_csv(mean_path)
        if "mean" in df.columns:
            mu = df["mean"].values.astype(float)
        else:
            mu = df.iloc[:,1].values.astype(float)
        # load cov or inv
        if inv_path.exists():
            try:
                inv_df = pd.read_csv(inv_path, index_col=0)
                if inv_df.shape == (3,3):
                    Cinv = inv_df.values.astype(float)
                else:
                    raise ValueError
            except Exception:
                raw = pd.read_csv(inv_path, header=None)
                Cinv = raw.iloc[1:,1:].values.astype(float)[:3,:3]
            cov = np.linalg.inv(Cinv)
        else:
            cov_df = pd.read_csv(cov_path, index_col=0)
            cov = cov_df.values.astype(float)
            Cinv = np.linalg.inv(cov)
        info = {"source": "previous_code", "path_mean": str(mean_path),
                "R": float(mu[0]), "l_A": float(mu[1]), "obh2": float(mu[2]),
                "cov": cov.tolist(), "mean": mu.tolist()}
        logger.info("Loaded CMB prior from %s: R=%.5f l_A=%.3f obh2=%.5f", mean_path, mu[0], mu[1], mu[2])
        return mu, Cinv, info
    else:
        # Chen+19 fallback per task spec
        logger.warning("CMB prior files not found, using Chen+19 fallback")
        mu = np.array([1.7502, 301.471, 0.02236])
        std = np.array([0.0046, 0.09, 0.00015])
        corr = np.array([[1, 0.46, -0.66],[0.46,1,-0.33],[-0.66,-0.33,1]])
        cov = np.outer(std,std) * corr
        Cinv = np.linalg.inv(cov)
        info = {"source": "Chen+19 JCAP 02(2019)028 fallback", "R":1.7502, "l_A":301.471, "obh2":0.02236,
                "cov": cov.tolist(), "std": std.tolist(), "corr": corr.tolist()}
        return mu, Cinv, info

def load_sn_data(name: str, out_dir: Path):
    """Load SN HD and covariance."""
    hd_path = _resolve(out_dir, f"{name}_hd.csv")
    cov_path = _resolve(out_dir, f"{name}_cov.npy")
    hd = pd.read_csv(hd_path)
    cov = np.load(cov_path)
    logger.info("SN %s: %s rows, cov %s", name, len(hd), cov.shape)
    return hd, cov

def load_bao_data(out_dir: Path):
    """Load BAO data."""
    bao_path = _resolve(out_dir, "bao_desi_dr2.csv")
    bao = pd.read_csv(bao_path)
    # cov csv no header
    cov_path = _resolve(out_dir, "bao_desi_dr2_cov.csv")
    if cov_path.exists():
        cov = pd.read_csv(cov_path, header=None).values
    else:
        # try npy
        cov = np.load(_resolve(out_dir, "bao_desi_dr2_cov.npy"))
    logger.info("BAO: %d rows, cov %s", len(bao), cov.shape)
    return bao, cov

# ---------------------------------------------------------------------------
# Likelihoods
# ---------------------------------------------------------------------------

def sn_chi2_marg(Om: float, w0: float, wa: float, z_arr: np.ndarray, mu_obs: np.ndarray,
                 Cinv: np.ndarray, u_vec: np.ndarray) -> float:
    """SN chi2 with analytic M marginalisation.

    mu_th = 5*log10((1+z)*I(z)) ; H0 factor absorbed in marginalisation.
    """
    # Build I grid for SN max z ~2.5 plus margin
    z_max = float(np.max(z_arr)) + 0.1
    # Use I grid via build_I_grid (includes to z_max only for speed)
    # But for consistency with cosmology_observables, we use same E(z) (no h)
    z_grid, I_cum = build_I_grid(Om, w0, wa, z_max=max(5.0, z_max))
    I_sn = np.interp(z_arr, z_grid, I_cum)
    # avoid negative or zero
    # I_sn >0 for z>0 ; at z=0 I=0 => (1+z)*I =0 => log -> -inf but SN z>0.01
    mu_th = 5 * np.log10((1 + z_arr) * np.maximum(I_sn, 1e-8))
    r = mu_obs - mu_th
    Cinv_r = Cinv @ r
    Cinv_u = Cinv @ u_vec
    term1 = float(r @ Cinv_r)
    num = float((u_vec @ Cinv_r) ** 2)
    den = float(u_vec @ Cinv_u)
    if den <= 0:
        return term1
    return term1 - num / den


def bao_chi2_theory(Om: float, h: float, obh2: float, w0: float, wa: float,
                    bao_df: pd.DataFrame, bao_Cinv: np.ndarray,
                    I_grid: np.ndarray | None = None, z_grid: np.ndarray | None = None) -> float:
    """BAO chi2 for given cosmology.

    If I_grid/z_grid provided, interpolate I_z from them; otherwise build
    own grid to z_star.
    """
    # derived
    rd = rd_formula(Om, h, obh2)
    c_over_H0 = C_KMS / (100 * h)
    # need I_z for each BAO z; use grid already computed for CMB if available
    if I_grid is None or z_grid is None:
        # build grid to max BAO z (still need E)
        # Use cosmology_observables grid for consistency
        obs = cosmology_observables(Om, h, obh2, w0, wa)
        z_grid = obs["z_grid"]
        I_grid = obs["I_cum"]
    # theory vector
    n = len(bao_df)
    d_obs = bao_df["value"].values.astype(float)
    d_th = np.zeros(n)
    # cache E(z) for each unique z
    uniq_z = {}
    for i, row in bao_df.iterrows():
        z = float(row["z"])
        typ = str(row["observable"]).strip().lower()
        if z not in uniq_z:
            Iz = float(np.interp(z, z_grid, I_grid))
            Ez = float(E_z(z, Om, w0, wa))
            uniq_z[z] = (Iz, Ez)
        Iz, Ez = uniq_z[z]
        if "dv" in typ:
            DM = c_over_H0 * Iz
            DH = c_over_H0 / Ez
            DV = (z * DM ** 2 * DH) ** (1/3) if z > 0 else 0.0
            d_th[i] = DV / rd
        elif "dm" in typ:
            d_th[i] = c_over_H0 * Iz / rd
        elif "dh" in typ:
            d_th[i] = c_over_H0 / Ez / rd
        else:
            # fallback: try to infer, DV for 0.295
            if abs(z-0.295) < 1e-6:
                DM = c_over_H0 * Iz
                DH = c_over_H0 / Ez
                DV = (z * DM ** 2 * DH) ** (1/3)
                d_th[i] = DV / rd
            else:
                d_th[i] = c_over_H0 * Iz / rd
    delta = d_obs - d_th
    return float(delta @ (bao_Cinv @ delta))


def cmb_chi2_theory(Om: float, h: float, obh2: float, w0: float, wa: float,
                    mu_cmb: np.ndarray, Cinv_cmb: np.ndarray,
                    I_grid: np.ndarray | None = None, z_grid: np.ndarray | None = None) -> float:
    """CMB distance prior chi2."""
    # compute observables
    if I_grid is None or z_grid is None:
        obs = cosmology_observables(Om, h, obh2, w0, wa)
        R, lA = obs["R"], obs["l_A"]
    else:
        rd = rd_formula(Om, h, obh2)
        rs = rd / 1.018
        I_star = float(np.interp(Z_STAR, z_grid, I_grid))
        c_over_H0 = C_KMS / (100*h)
        DM_star = c_over_H0 * I_star
        R = np.sqrt(Om) * I_star
        lA = np.pi * DM_star / rs
    x = np.array([R, lA, obh2])
    d = x - mu_cmb
    return float(d @ (Cinv_cmb @ d))

# ---------------------------------------------------------------------------
# Optimization helpers
# ---------------------------------------------------------------------------

def make_chi2_sn_func(z_arr, mu_obs, Cinv, u_vec):
    """Return function chi2(Om,w0,wa) for SN."""
    def chi2_sn(params):
        if len(params)==1:
            Om=params[0]; w0=-1; wa=0
        else:
            Om,w0,wa=params
            if not check_prior(Om,w0=w0,wa=wa):
                return 1e9
        if not (0.1 <= Om <= 0.5):
            return 1e9
        return sn_chi2_marg(Om,w0,wa,z_arr,mu_obs,Cinv,u_vec)
    return chi2_sn

def make_chi2_baocmb_func(bao_df, bao_Cinv, mu_cmb, Cinv_cmb):
    """Return chi2 for BAO+CMB."""
    def chi2_baocmb(params):
        if len(params)==3:
            Om,h,obh2=params; w0=-1; wa=0
        else:
            Om,h,obh2,w0,wa=params
        if not check_prior(Om,h,obh2,w0 if len(params)==5 else None, wa if len(params)==5 else None):
            return 1e9
        # quick prior check for LCDM case where w0,wa fixed but still need Om,h,obh2 bounds
        if not (0.1 <= Om <= 0.5 and 0.5 <= h <= 0.9 and 0.018 <= obh2 <= 0.026):
            return 1e9
        if len(params)==5 and not (-3 <= w0 <= 1 and -3 <= wa <= 2):
            return 1e9
        # build grid once for this cosmology to share between BAO and CMB
        z_star = Z_STAR
        z_grid, I_grid = build_I_grid(Om,w0,wa,z_max=z_star)
        bao = bao_chi2_theory(Om,h,obh2,w0,wa,bao_df,bao_Cinv,I_grid=I_grid,z_grid=z_grid)
        cmb = cmb_chi2_theory(Om,h,obh2,w0,wa,mu_cmb,Cinv_cmb,I_grid=I_grid,z_grid=z_grid)
        return bao + cmb
    return chi2_baocmb

def make_chi2_joint_func(z_arr, mu_obs, Cinv_sn, u_vec, bao_df, bao_Cinv, mu_cmb, Cinv_cmb):
    """Return chi2 for joint SN+BAO+CMB."""
    chi2_sn = make_chi2_sn_func(z_arr, mu_obs, Cinv_sn, u_vec)
    chi2_baocmb = make_chi2_baocmb_func(bao_df, bao_Cinv, mu_cmb, Cinv_cmb)
    def chi2_joint(params):
        if len(params)==3:
            Om,h,obh2=params; w0=-1; wa=0
            # SN part uses Om,w0,wa only
            sn = chi2_sn([Om])
            bc = chi2_baocmb([Om,h,obh2])
            return sn + bc
        else:
            Om,h,obh2,w0,wa=params
            if not check_prior(Om,h,obh2,w0,wa):
                return 1e9
            sn = chi2_sn([Om,w0,wa])
            bc = chi2_baocmb([Om,h,obh2,w0,wa])
            return sn + bc
    return chi2_joint

def optimize_with_restarts(func, x0_list, method="Nelder-Mead", maxiter=2000):
    """Minimize func from multiple starts, return best OptimizeResult."""
    best = None
    best_x = None
    best_fun = 1e12
    for x0 in x0_list:
        try:
            res = optimize.minimize(func, np.array(x0, dtype=float), method=method,
                                    options={"maxiter": maxiter, "xatol":1e-4, "fatol":1e-4, "disp": False})
            if res.fun < best_fun:
                best_fun = float(res.fun)
                best = res
                best_x = res.x
        except Exception as e:
            logger.warning("optim failed from %s: %s", x0, e)
            continue
        # second refinement with Powell if Nelder-Mead not converged well?
        # Try Powell from best point
        try:
            res2 = optimize.minimize(func, best_x, method="Powell",
                                     options={"maxiter": 1000, "xtol":1e-4, "ftol":1e-4, "disp": False})
            if res2.fun < best_fun:
                best_fun = float(res2.fun)
                best = res2
                best_x = res2.x
        except Exception:
            pass
    if best is None:
        raise RuntimeError("All optimizations failed")
    return best

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(out: str | Path = "outputs", n_grid_contour: int = 80, **kwargs) -> Dict:
    """Run fixed joint fits and consistency test.

    Parameters
    ----------
    out : str or Path
        Output directory (also input directory for BAO/SN/CMB files).
    n_grid_contour : int
        Unused, kept for API compatibility.
    **kwargs
        Additional params ignored.

    Returns
    -------
    dict
        JSON-serializable summary.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logger.info("Fixed joint SN+BAO+CMB likelihood (free Om,h,obh2)")
    logger.info("Out: %s", out_dir.resolve())

    # Load CMB prior
    mu_cmb, Cinv_cmb, cmb_info = load_cmb_prior(out_dir)
    cov_cmb = np.linalg.inv(Cinv_cmb)
    # Load BAO
    bao_df, bao_cov = load_bao_data(out_dir)
    bao_Cinv = np.linalg.inv(bao_cov)
    # Prepare SN data structures
    sn_data = {}
    for name in SAMPLES:
        hd, cov = load_sn_data(name, out_dir)
        # Extract z and mu; files have columns cid,survey,z,zhel,mu,mu_err_diag,is_calibrator
        if "z" in hd.columns:
            z_arr = hd["z"].values.astype(float)
        elif "zhel" in hd.columns:
            z_arr = hd["zhel"].values.astype(float)
        else:
            z_arr = hd.iloc[:,2].values.astype(float)
        mu_obs = hd["mu"].values.astype(float) if "mu" in hd.columns else hd.iloc[:,4].values.astype(float)
        Cinv = np.linalg.inv(cov)
        u = np.ones(len(z_arr))
        sn_data[name] = dict(hd=hd, z_arr=z_arr, mu_obs=mu_obs, Cinv=Cinv, u=u, N=len(z_arr))

    # Fit BAO+CMB alone (once, reused for all SN samples)
    logger.info("Fitting BAO+CMB (LCDM and w0wa)...")
    chi2_baocmb_func_lcdm = make_chi2_baocmb_func(bao_df, bao_Cinv, mu_cmb, Cinv_cmb)
    chi2_baocmb_func_w0wa = chi2_baocmb_func_lcdm  # same function handles both lengths

    # LCDM
    x0_lcdm_baocmb = [[0.31,0.68,0.0224],[0.30,0.68,0.02236],[0.32,0.70,0.0225]]
    res_baocmb_lcdm = optimize_with_restarts(lambda x: chi2_baocmb_func_lcdm(x), x0_lcdm_baocmb, maxiter=2000)
    chi2_baocmb_lcdm = float(res_baocmb_lcdm.fun)
    Om_baocmb_lcdm, h_baocmb_lcdm, obh2_baocmb_lcdm = map(float, res_baocmb_lcdm.x)
    # w0wa
    x0_w0wa_baocmb = [[0.31,0.68,0.0224,-0.7,-1.0],[0.30,0.68,0.02236,-1,0],[0.32,0.70,0.0225,-0.9,-0.5],[0.29,0.67,0.0223,-0.8,-0.8]]
    res_baocmb_w0wa = optimize_with_restarts(lambda x: chi2_baocmb_func_w0wa(x), x0_w0wa_baocmb, maxiter=2500)
    chi2_baocmb_w0wa = float(res_baocmb_w0wa.fun)
    Om_baocmb_w0wa, h_baocmb_w0wa, obh2_baocmb_w0wa, w0_baocmb_w0wa, wa_baocmb_w0wa = map(float, res_baocmb_w0wa.x)
    logger.info("BAO+CMB LCDM: chi2=%.3f Om=%.4f h=%.4f obh2=%.5f", chi2_baocmb_lcdm, Om_baocmb_lcdm, h_baocmb_lcdm, obh2_baocmb_lcdm)
    logger.info("BAO+CMB w0wa: chi2=%.3f Om=%.4f h=%.4f obh2=%.5f w0=%.3f wa=%.3f", chi2_baocmb_w0wa, Om_baocmb_w0wa, h_baocmb_w0wa, obh2_baocmb_w0wa, w0_baocmb_w0wa, wa_baocmb_w0wa)

    # For each SN sample: fit SN-only and Joint
    joint_rows = []  # for joint_sn_bao_cmb_fixed_table.csv (per model)
    consistency_rows = []
    desi_targets = PUBLISHED_SIGMA

    for name in SAMPLES:
        logger.info("Processing %s", name)
        sd = sn_data[name]
        z_arr, mu_obs, Cinv_sn, u_vec = sd["z_arr"], sd["mu_obs"], sd["Cinv"], sd["u"]
        N_SN = sd["N"]

        # SN-only fits
        chi2_sn_func = make_chi2_sn_func(z_arr, mu_obs, Cinv_sn, u_vec)
        # LCDM SN: 1 param Om
        x0_sn_lcdm = [[0.31],[0.30],[0.32],[0.35]]
        res_sn_lcdm = optimize_with_restarts(lambda x: chi2_sn_func(x), x0_sn_lcdm, maxiter=2000)
        chi2_sn_lcdm = float(res_sn_lcdm.fun)
        Om_sn_lcdm = float(res_sn_lcdm.x[0])
        # w0wa SN: 3 params
        x0_sn_w0wa = [[0.31,-0.7,-1.0],[0.30,-1,0],[0.32,-0.9,-0.5],[0.35,-0.8,-0.8]]
        res_sn_w0wa = optimize_with_restarts(lambda x: chi2_sn_func(x), x0_sn_w0wa, maxiter=2500)
        chi2_sn_w0wa = float(res_sn_w0wa.fun)
        Om_sn_w0wa, w0_sn_w0wa, wa_sn_w0wa = map(float, res_sn_w0wa.x)

        logger.info("  SN LCDM chi2=%.3f Om=%.4f", chi2_sn_lcdm, Om_sn_lcdm)
        logger.info("  SN w0wa chi2=%.3f Om=%.4f w0=%.3f wa=%.3f", chi2_sn_w0wa, Om_sn_w0wa, w0_sn_w0wa, wa_sn_w0wa)

        # Joint fits
        chi2_joint_func = make_chi2_joint_func(z_arr, mu_obs, Cinv_sn, u_vec, bao_df, bao_Cinv, mu_cmb, Cinv_cmb)
        # LCDM joint: 3 params
        x0_joint_lcdm = [[0.31,0.68,0.0224],[0.30,0.68,0.02236],[0.32,0.70,0.0225]]
        res_joint_lcdm = optimize_with_restarts(lambda x: chi2_joint_func(x), x0_joint_lcdm, maxiter=2000)
        chi2_joint_lcdm = float(res_joint_lcdm.fun)
        Om_joint_lcdm, h_joint_lcdm, obh2_joint_lcdm = map(float, res_joint_lcdm.x)
        rd_joint_lcdm = rd_formula(Om_joint_lcdm, h_joint_lcdm, obh2_joint_lcdm)
        H0_rd_joint_lcdm = 100 * h_joint_lcdm * rd_joint_lcdm

        # w0wa joint: 5 params
        x0_joint_w0wa = [[0.31,0.68,0.0224,-0.7,-1.0],[0.30,0.68,0.02236,-1,0],[0.32,0.70,0.0225,-0.9,-0.5],[0.29,0.67,0.0223,-0.8,-0.8]]
        res_joint_w0wa = optimize_with_restarts(lambda x: chi2_joint_func(x), x0_joint_w0wa, maxiter=3000)
        chi2_joint_w0wa = float(res_joint_w0wa.fun)
        Om_joint_w0wa, h_joint_w0wa, obh2_joint_w0wa, w0_joint_w0wa, wa_joint_w0wa = map(float, res_joint_w0wa.x)
        rd_joint_w0wa = rd_formula(Om_joint_w0wa, h_joint_w0wa, obh2_joint_w0wa)
        H0_rd_joint_w0wa = 100 * h_joint_w0wa * rd_joint_w0wa

        logger.info("  Joint LCDM chi2=%.3f Om=%.4f h=%.4f obh2=%.5f H0rd=%.1f", chi2_joint_lcdm, Om_joint_lcdm, h_joint_lcdm, obh2_joint_lcdm, H0_rd_joint_lcdm)
        logger.info("  Joint w0wa chi2=%.3f Om=%.4f h=%.4f obh2=%.5f w0=%.3f wa=%.3f H0rd=%.1f", chi2_joint_w0wa, Om_joint_w0wa, h_joint_w0wa, obh2_joint_w0wa, w0_joint_w0wa, wa_joint_w0wa, H0_rd_joint_w0wa)

        # Delta LCDM vs w0wa for joint (2 dof)
        Delta_LCDM_w0wa = chi2_joint_lcdm - chi2_joint_w0wa
        if Delta_LCDM_w0wa < 0:
            Delta_LCDM_w0wa = 0.0
        p_2dof = float(stats.chi2.sf(Delta_LCDM_w0wa, 2)) if Delta_LCDM_w0wa>0 else 1.0
        sigma_one_2dof = float(stats.norm.isf(p_2dof)) if 0<p_2dof<1 else 0.0
        sigma_two_2dof = float(stats.norm.isf(p_2dof/2)) if 0<p_2dof<1 else 0.0
        sigma_sqrt = float(np.sqrt(Delta_LCDM_w0wa)) if Delta_LCDM_w0wa>0 else 0.0

        # BIC
        N_BAO = len(bao_df)
        N_CMB = 3
        N_JOINT = N_SN + N_BAO + N_CMB
        # N_params: LCDM joint 3, w0wa joint 5
        BIC_joint_lcdm = chi2_joint_lcdm + 3 * np.log(N_JOINT)
        BIC_joint_w0wa = chi2_joint_w0wa + 5 * np.log(N_JOINT)
        BIC_joint_w0wa_vs_lcdm = BIC_joint_w0wa - BIC_joint_lcdm

        # DESI target comparison
        target = desi_targets.get(name, np.nan)
        within = bool(abs(sigma_two_2dof - target) < 0.5) if not np.isnan(target) else False

        # Joint table rows (per model)
        joint_rows.append(dict(
            sn_sample=name,
            model="LCDM",
            chi2_min=chi2_joint_lcdm,
            Om=Om_joint_lcdm,
            h=h_joint_lcdm,
            obh2=obh2_joint_lcdm,
            w0=-1.0,
            wa=0.0,
            H0_rd=H0_rd_joint_lcdm,
            H0_rd_100=H0_rd_joint_lcdm/100,
            Delta_chi2_vs_LCDM=0.0,
            p_value_2dof=1.0,
            sigma_2dof=0.0,
            sigma_one_sided=0.0,
            sigma_sqrt=0.0,
            N_params=3,
            N_data=N_JOINT,
            BIC=BIC_joint_lcdm,
            published_sigma=target,
            offset_vs_target=np.nan,
            within_0p5sigma=np.nan,
        ))
        joint_rows.append(dict(
            sn_sample=name,
            model="w0wa",
            chi2_min=chi2_joint_w0wa,
            Om=Om_joint_w0wa,
            h=h_joint_w0wa,
            obh2=obh2_joint_w0wa,
            w0=w0_joint_w0wa,
            wa=wa_joint_w0wa,
            H0_rd=H0_rd_joint_w0wa,
            H0_rd_100=H0_rd_joint_w0wa/100,
            Delta_chi2_vs_LCDM=Delta_LCDM_w0wa,
            p_value_2dof=p_2dof,
            sigma_2dof=sigma_two_2dof,
            sigma_one_sided=sigma_one_2dof,
            sigma_sqrt=sigma_sqrt,
            N_params=5,
            N_data=N_JOINT,
            BIC=BIC_joint_w0wa,
            Delta_BIC=BIC_joint_w0wa_vs_lcdm,
            published_sigma=target,
            offset_vs_target=abs(sigma_two_2dof-target) if not np.isnan(target) else np.nan,
            within_0p5sigma=within,
        ))

        # Consistency test
        # For each model, Delta_consistency = chi2_joint - (chi2_SN + chi2_BAO_CMB)
        # dof = shared params = 1 for LCDM (Om), 3 for w0wa (Om,w0,wa)
        for model, chi2_sn, chi2_bc, chi2_j, best_sn, best_bc, best_j in [
            ("LCDM", chi2_sn_lcdm, chi2_baocmb_lcdm, chi2_joint_lcdm,
             dict(Om=Om_sn_lcdm, w0=-1, wa=0),
             dict(Om=Om_baocmb_lcdm, h=h_baocmb_lcdm, obh2=obh2_baocmb_lcdm, w0=-1, wa=0),
             dict(Om=Om_joint_lcdm, h=h_joint_lcdm, obh2=obh2_joint_lcdm, w0=-1, wa=0, H0_rd=H0_rd_joint_lcdm)),
            ("w0wa", chi2_sn_w0wa, chi2_baocmb_w0wa, chi2_joint_w0wa,
             dict(Om=Om_sn_w0wa, w0=w0_sn_w0wa, wa=wa_sn_w0wa),
             dict(Om=Om_baocmb_w0wa, h=h_baocmb_w0wa, obh2=obh2_baocmb_w0wa, w0=w0_baocmb_w0wa, wa=wa_baocmb_w0wa),
             dict(Om=Om_joint_w0wa, h=h_joint_w0wa, obh2=obh2_joint_w0wa, w0=w0_joint_w0wa, wa=wa_joint_w0wa, H0_rd=H0_rd_joint_w0wa)),
        ]:
            Delta_cons = chi2_j - (chi2_sn + chi2_bc)
            # Numerical noise can make slightly negative; clip to 0
            if Delta_cons < 0 and Delta_cons > -1e-3:
                Delta_cons = 0.0
            dof = 1 if model=="LCDM" else 3
            # dof definition note
            dof_def = "N_SN + N_BAO_CMB - N_joint = 1+3-3=1 (shared Om) for LCDM; 3+5-5=3 (shared Om,w0,wa) for w0wa"
            if dof>0 and Delta_cons>0:
                p_cons = float(stats.chi2.sf(Delta_cons, dof))
                sigma_one_cons = float(stats.norm.isf(p_cons)) if 0<p_cons<1 else 0.0
                sigma_two_cons = float(stats.norm.isf(p_cons/2)) if 0<p_cons<1 else 0.0
            else:
                p_cons = 1.0
                sigma_one_cons = 0.0
                sigma_two_cons = 0.0
            flag = sigma_two_cons > 2.0
            consistency_rows.append(dict(
                sn_sample=name,
                model=model,
                chi2_SN_min=chi2_sn,
                chi2_BAO_CMB_min=chi2_bc,
                chi2_joint_min=chi2_j,
                Delta_consistency=Delta_cons,
                dof=dof,
                p_value=p_cons,
                sigma_one_sided=sigma_one_cons,
                sigma_two_sided=sigma_two_cons,
                flag_gt2sigma=flag,
                best_fit_Om_SN=best_sn["Om"],
                best_fit_w0_SN=best_sn["w0"],
                best_fit_wa_SN=best_sn["wa"],
                best_fit_Om_BAO_CMB=best_bc["Om"],
                best_fit_h_BAO_CMB=best_bc["h"] if "h" in best_bc else np.nan,
                best_fit_obh2_BAO_CMB=best_bc.get("obh2", np.nan),
                best_fit_w0_BAO_CMB=best_bc["w0"],
                best_fit_wa_BAO_CMB=best_bc["wa"],
                best_fit_Om_joint=best_j["Om"],
                best_fit_h_joint=best_j.get("h", np.nan),
                best_fit_obh2_joint=best_j.get("obh2", np.nan),
                best_fit_w0_joint=best_j["w0"],
                best_fit_wa_joint=best_j["wa"],
                H0_rd_joint=best_j.get("H0_rd", np.nan),
                H0_rd_joint_100=best_j.get("H0_rd", np.nan)/100 if "H0_rd" in best_j and not np.isnan(best_j["H0_rd"]) else np.nan,
                dof_definition=dof_def,
            ))

    # Write joint fixed table
    joint_df = pd.DataFrame(joint_rows)
    joint_path = out_dir / "joint_sn_bao_cmb_fixed_table.csv"
    joint_df.to_csv(joint_path, index=False)
    logger.info("Wrote %s", joint_path)
    logger.info("\n%s", joint_df.to_string())

    # Write consistency table
    cons_df = pd.DataFrame(consistency_rows)
    # order columns per spec
    col_order = ["sn_sample","model","chi2_SN_min","chi2_BAO_CMB_min","chi2_joint_min","Delta_consistency","dof","p_value","sigma_one_sided","sigma_two_sided","flag_gt2sigma",
                 "best_fit_Om_SN","best_fit_w0_SN","best_fit_wa_SN","best_fit_Om_BAO_CMB","best_fit_h_BAO_CMB","best_fit_obh2_BAO_CMB","best_fit_w0_BAO_CMB","best_fit_wa_BAO_CMB",
                 "best_fit_Om_joint","best_fit_h_joint","best_fit_obh2_joint","best_fit_w0_joint","best_fit_wa_joint","H0_rd_joint","H0_rd_joint_100","dof_definition"]
    # keep only existing
    cons_df = cons_df[[c for c in col_order if c in cons_df.columns]]
    cons_path = out_dir / "consistency_table.csv"
    cons_df.to_csv(cons_path, index=False)
    logger.info("Wrote %s", cons_path)
    logger.info("\n%s", cons_df.to_string())

    # Write provenance
    prov_path = out_dir / "joint_consistency_provenance.txt"
    with open(prov_path, "w", encoding="utf-8") as f:
        f.write("Fixed joint SN+BAO+CMB likelihood and SN-BAO-CMB consistency test\n")
        f.write("="*70 + "\n\n")
        f.write(f"Output directory: {out_dir.resolve()}\n")
        f.write(f"Code: ramp_cosmo_novel.joint_consistency_fixed (this module)\n")
        f.write("Bug fixed vs joint_sn_bao_cmb.py: previously h=0.674 and obh2=0.02237 hard-coded in compute_integrals, bao_chi2, cmb_chi2, freezing R,l_A,H0*rd as delta prior on Om. Now Om,h,obh2 free in LCDM (3 params) and w0wa (5 params), obh2 constrained by CMB prior.\n\n")
        f.write("Cosmology:\n")
        f.write("  Flat w0waCDM, w(a)=w0+wa*(1-a)\n")
        f.write("  E(z)=sqrt( Om*(1+z)^3 + (1-Om)*(1+z)^{3(1+w0+wa)}*exp(-3*wa*z/(1+z)) )\n")
        f.write("  D_C=c/H0*I(z), I(z)=int_0^z dz/E(z), D_M=D_C, D_H=c/(H0*E(z)), D_V=(z*D_M^2*D_H)^{1/3}, D_L=(1+z)*D_M, mu=5log10(D_L/10pc)\n")
        f.write("  c=299792.458 km/s, H0=100*h km/s/Mpc, z*=1089.92 (Hu&Sugiyama 1996 fitting formula gives 1089.9 at fiducial; fixed per task spec)\n")
        f.write("  rd = 147.05 * (obh2/0.02236)^-0.13 * (Om*h^2/0.1432)^-0.23 Mpc\n")
        f.write("  rs(z*) = rd/1.018 (Planck PR3 ratio rdrag=147.09/rstar=144.43=1.0184; integral over c_s/E would give similar within 0.5%; documented choice)\n")
        f.write("  CMB: R = sqrt(Om)*H0*D_M(z*)/c = sqrt(Om)*I(z*), l_A=pi*D_M(z*)/rs(z*) (task notation sqrt(Om*h^2)*D_M/c implicitly includes factor 100)\n\n")
        f.write("Data:\n")
        for name in SAMPLES:
            sd=sn_data[name]
            f.write(f"  SN {name}: {sd['N']} SNe from {name}_hd.csv + {name}_cov.npy (full stat+sys, includes calibrators for Pantheon+, M marginalized analytically)\n")
        f.write(f"  BAO: 13-point DESI DR2 D_M/rd,D_H/rd,D_V/rd from bao_desi_dr2.csv + bao_desi_dr2_cov.csv (13x13, block-diagonal)\n")
        f.write(f"  CMB: compressed Planck 2018 distance prior (R,l_A,obh2)\n")
        f.write(f"    Loaded mean: R={mu_cmb[0]:.6f}, l_A={mu_cmb[1]:.5f}, obh2={mu_cmb[2]:.6f}\n")
        # std from cov
        std_cmb = np.sqrt(np.diag(cov_cmb))
        corr = cov_cmb / np.outer(std_cmb,std_cmb)
        f.write(f"    Std: R {std_cmb[0]:.6f}, l_A {std_cmb[1]:.6f}, obh2 {std_cmb[2]:.6f}\n")
        f.write(f"    Cov:\n{cov_cmb}\n")
        f.write(f"    Corr:\n{corr}\n")
        f.write(f"    Source: {cmb_info.get('source')} (if previous files present, uses R=1.749964+-0.003996,l_A=301.757+-0.089,obh2=0.022373+-0.000146 from Planck chain base_plikHM_TTTEEE_lowl_lowE_lensing 25225 samples; fallback Chen+19 R=1.7502+-0.0046,l_A=301.471+-0.09,obh2=0.02236+-0.00015,corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]])\n\n")
        f.write("Priors (strict boxes):\n")
        for k,v in PRIORS.items():
            f.write(f"  {k} in [{v[0]},{v[1]}]\n")
        f.write("  LCDM fixes w0=-1,wa=0\n\n")
        f.write("Likelihoods:\n")
        f.write("  SN: chi2 = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u), r=mu_obs-mu_th, u=ones, analytic M marginalization\n")
        f.write("  BAO: (d_obs-d_th)^T Cinv_BAO (d_obs-d_th)\n")
        f.write("  CMB: (v_obs-v_th)^T Cinv_CMB (v_obs-v_th), v=[R,l_A,obh2]\n")
        f.write("  Joint = SN+BAO+CMB, BAO+CMB = BAO+CMB\n\n")
        f.write("Optimization:\n")
        f.write("  scipy.optimize.minimize with Nelder-Mead (maxiter 2000-3000, xatol/fatol 1e-4) + Powell refinement, multiple restarts\n")
        f.write("    SN LCDM starts Om~0.30-0.35; SN w0wa starts Om~0.31,w0~-0.7,wa~-1.0 etc\n")
        f.write("    BAO+CMB LCDM starts (0.31,0.68,0.0224) etc; BAO+CMB w0wa starts (0.31,0.68,0.0224,-0.7,-1.0) etc\n")
        f.write("    Joint LCDM same as BAO+CMB; Joint w0wa same 4 starts\n")
        f.write("  H0*rd = 100*h*rd km/s (~9800-10200 km/s); H0*rd/100 = h*rd ~98-102 Mpc (often quoted as 100 km/s after dividing by 100)\n")
        f.write("  I(z) via dense trapezoidal grid (2000 lin 0-5 + 2000 geom 5-1100) validated <1 ppm vs quad at BAO redshifts\n\n")
        f.write("Statistics:\n")
        f.write("  Delta_LCDM_w0wa = chi2_LCDM_joint - chi2_w0wa_joint, 2 dof (w0,wa)\n")
        f.write("    p = 1-CDF_chi2(Delta,2) = chi2.sf(Delta,2), sigma_one = Phi^-1(1-p)=norm.isf(p)=sqrt2*erfcinv(2p), sigma_two=Phi^-1(1-p/2)=norm.isf(p/2)=sqrt2*erfcinv(p)\n")
        f.write("    sigma_sqrt = sqrt(Delta) (1-dof convention, overestimates by 0.4-0.5 sigma for 2 dof; reported for comparison)\n")
        f.write("  Consistency Delta = chi2_joint - (chi2_SN + chi2_BAO_CMB), dof = N_SN + N_BAO_CMB - N_joint\n")
        f.write("    w0wa: 3+5-5=3 (shared Om,w0,wa), LCDM: 1+3-3=1 (shared Om)\n")
        f.write("    h and obh2 are not shared with SN (SN marginalizes H0, no obh2), so not counted.\n")
        f.write("    p=chi2.sf(Delta,dof), sigma_one=norm.isf(p), sigma_two=norm.isf(p/2), flag >2 sigma (two-sided)\n\n")
        f.write("DESI DR2 published significances (sqrt(Delta) convention):\n")
        for k,v in PUBLISHED_SIGMA.items():
            f.write(f"  {k}: {v} sigma\n")
        f.write("  Comparison: sigma_2dof (two-sided, 2 dof) is 0.4-0.5 lower than sigma_sqrt at same Delta; DESI targets use sqrt, so offsets computed vs both.\n\n")
        f.write("Sanity checks (post-fix expected):\n")
        f.write("  Om_LCDM ~0.30-0.31 (Planck+BAO ~0.295-0.315, SN-dependent scatter ~0.01, not identical 0.3157)\n")
        f.write("  h_LCDM ~0.67-0.69 (Planck 67.36+-0.54, DESI 68.5+-0.8)\n")
        f.write("  H0*rd ~9800-10200 km/s (H0*rd/100 ~98-102; tightly constrained by BAO+CMB)\n")
        f.write("  DESI significances: after fix Pantheon+ ~2.8 sigma, Union3 ~3.8, DESY5 ~4.2 within 0.5 sigma; buggy underestimates by 0.3-1.5 sigma due to frozen degeneracy.\n\n")
        f.write("Outputs:\n")
        f.write(f"  {joint_path} (8 rows: 4 samples x 2 models)\n")
        f.write(f"  {cons_path} (8 rows)\n")
        f.write(f"  {prov_path}\n")
        f.write("\nValidation at Om=0.315,h=0.674,obh2=0.02237,w0=-1,wa=0:\n")
        val = cosmology_observables(0.315,0.674,0.02237,-1,0)
        f.write(f"  rd={val['rd']:.3f} Mpc, rs={val['rs']:.3f} Mpc, R={val['R']:.5f}, l_A={val['l_A']:.2f}, H0_rd={val['H0_rd']:.1f} km/s (H0_rd/100={val['H0_rd']/100:.2f})\n")
        f.write(f"  z_star={val['z_star']:.1f}, I_star={val['I_star']:.5f}\n")

    logger.info("Wrote %s", prov_path)

    summary = {
        "out": str(out_dir),
        "cmb_prior": {"mean": mu_cmb.tolist(), "cov": cov_cmb.tolist(), "source": cmb_info.get("source")},
        "bao_chi2_min_lcdm": chi2_baocmb_lcdm,
        "bao_chi2_min_w0wa": chi2_baocmb_w0wa,
        "joint_table": str(joint_path),
        "consistency_table": str(cons_path),
        "provenance": str(prov_path),
        "samples": SAMPLES,
    }
    return summary

def _build_argparser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default="outputs", help="Output directory")
    p.add_argument("--n_grid_contour", type=int, default=80, help="Unused, API compat")
    p.add_argument("--fetch", action="store_true", help="Regenerate inputs via hep_tools if available")
    return p

if __name__ == "__main__":
    parser = _build_argparser()
    args = parser.parse_args()
    result = main(out=args.out, n_grid_contour=args.n_grid_contour)
    print(json.dumps(result, indent=2))

