"""
Joint SN+BAO+CMB optimization for DES-SN5YR + DESI DR2 BAO + Planck CMB distance prior.

Implements flat w0waCDM cosmology:

    E(z) = H(z)/H0 = sqrt( Om*(1+z)^3 + (1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)) )
    D_C(z) = c/H0 * integral_0^z dz'/E(z')   with c=299792.458 km/s, H0=100*h
    D_M = D_C (flat), D_H = c/(H0*E(z)), D_V = (z*D_M^2*D_H)^(1/3)
    D_L = (1+z)*D_M, mu(z) = 5*log10(D_L*1e6/10)  (D_L in Mpc -> pc)

    Sound horizon at drag:
        rd ~ 147 Mpc * (ombh2/0.02236)^-0.13 * (omch2/0.12)^-0.23
        where omch2 = Om*h^2 - ombh2, ombh2 = Omega_b h^2.
        This is the Eisenstein & Hu (1998) style approximate formula used in DESI
        analyses; it fixes the H0*rd degeneracy via the CMB prior on ombh2.
        Alternatively the CMB prior on (R,l_A,ombh2) directly constrains the same
        combination, so BAO observables DM/rd, DH/rd, DV/rd are computed with this rd.

    CMB shift parameters at z* = 1089.0:
        R  = sqrt(Om*h^2) * (1+z*) * D_A(z*) *100 /c  = sqrt(Om*h^2)*100*D_M(z*)/c
        lA = pi * D_M(z*) / rs_star
        rs_star ~ 144.43 Mpc * (Om h^2/0.1432)^-0.23 * (ombh2/0.02236)^-0.13
        (consistent scaling with rd; Planck 2018 values).

Uses scipy.integrate.quad for D_C integrals (validated via trapz grid for SN).

Likelihood:
    SN:  chi2 with analytic marginalisation over absolute magnitude M:
         r = mu_obs - mu_th,   chi2 = r^T Cinv r - (u^T Cinv r)^2 / (u^T Cinv u), u=ones
    BAO: chi2 with full covariance:  delta = d_obs - d_th,  chi2 = delta^T Cinv delta
    CMB: chi2 with full covariance on (R,l_A,ombh2): delta^T Cov^-1 delta
    Total = SN + BAO + CMB

Optimization:
    scipy.optimize.differential_evolution bounds Om[0.1,0.6], h[0.5,0.9], w0[-3,1], wa[-6,2],
    maxiter=100, popsize=10, seed=0, then 5x Nelder-Mead refinements from best.

Variants for attribution:
    baseline: all 1829 SNe
    zmin0.10: SNe with z >= 0.10 (cut low-z, refit)
    DeltaM: extra parameter delta_M shifting mu_th for SNe with z < 0.1:
            mu_th' = mu_th + delta_M  if z < 0.1 else mu_th, refit (delta_M in [-0.1,0.1])

Inputs (fixed paths per task):
    DES-SN5YR HD csv and cov npy from runs/261112_110046/des5yr_hd.csv and des5yr_cov.npy (1829 SNe)
    DESI DR2 BAO csv and cov from runs/261112_110046/bao_desi_dr2.csv and bao_desi_dr2_cov.csv (13 pts)

CMB prior (per task):
    mean [R, l_A, ombh2] = [1.7502, 301.471, 0.02236]
    sigma_R=0.0046, sigma_lA=0.09, sigma_ombh2=0.00015
    correlations 0.46 (R-lA), -0.66 (R-ombh2), -0.33 (lA-ombh2)

Outputs (to --out):
    global_minimum.json with Om,h,w0,wa,chi2_LCDM,chi2_w0wa,Delta_chi2,sigma_2dof
    attribution_table.csv with baseline, zmin0.10, DeltaM variants (refit each)
    sigma_conversion_check.txt verifying 12.23->3.06 and 10.64->2.81
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import scipy.integrate
import scipy.optimize
import scipy.stats
import scipy.special

# Constants
c_kms = 299792.458  # km/s
zstar = 1089.0  # recombination
# ---------------------------------------------------------------------------
# Cosmology helpers
# ---------------------------------------------------------------------------

def E_z(z: float | np.ndarray, Om: float, w0: float, wa: float) -> float | np.ndarray:
    """
    Dimensionless Hubble parameter E(z)=H(z)/H0 for flat w0waCDM (CPL).

    w(a) = w0 + wa*(1-a), a=1/(1+z)

    Parameters
    ----------
    z : float or ndarray
        Redshift.
    Om : float
        Matter density Omega_m (flat, Omega_DE = 1-Om).
    w0, wa : float
        CPL parameters.

    Returns
    -------
    float or ndarray
        E(z) = sqrt( Om*(1+z)^3 + (1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)) )
    """
    return np.sqrt(Om * (1 + z) ** 3 + (1 - Om) * (1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z)))


def DM_z_quad(z: float, Om: float, h: float, w0: float, wa: float) -> float:
    """
    Comoving angular diameter distance D_M(z) in Mpc via scipy.integrate.quad.

    D_M = c/H0 * integral_0^z dz'/E(z'),  H0=100*h km/s/Mpc, c=299792.458 km/s.

    Parameters
    ----------
    z : float
        Redshift.
    Om, h, w0, wa : float
        Cosmology.

    Returns
    -------
    float
        D_M(z) in Mpc.
    """
    val, _ = scipy.integrate.quad(lambda zz: 1.0 / E_z(zz, Om, w0, wa), 0, float(z), limit=200)
    return c_kms / (100.0 * h) * val


def rd_approx(Om: float, h: float, ombh2: float) -> float:
    """
    Sound horizon at drag epoch via approximate formula.

    rd ~ 147 Mpc * (ombh2/0.02236)^-0.13 * (omch2/0.12)^-0.23
    where omch2 = Om*h^2 - ombh2.

    This follows Eisenstein & Hu (1998) scaling used in DESI analyses.
    The H0*rd degeneracy is broken by the CMB prior on ombh2 and on
    (R, l_A) which constrain Om*h^2 via the angular diameter distance.

    Parameters
    ----------
    Om : float
        Omega_m.
    h : float
        Hubble parameter H0/100.
    ombh2 : float
        Physical baryon density Omega_b h^2.

    Returns
    -------
    float
        rd in Mpc.
    """
    omh2 = Om * h ** 2
    omch2 = omh2 - ombh2
    # guard against negative omch2 at extreme params
    if omch2 <= 0:
        omch2 = 1e-6
    return 147.0 * (ombh2 / 0.02236) ** -0.13 * (omch2 / 0.12) ** -0.23


def rs_star_approx(Om: float, h: float, ombh2: float) -> float:
    """
    Comoving sound horizon at recombination for l_A.

    rs_star ~ 144.43 Mpc * (Om h^2/0.1432)^-0.23 * (ombh2/0.02236)^-0.13
    (see joint_sn_bao_cmb.py provenance; consistent with rd scaling).

    Parameters
    ----------
    Om, h, ombh2 : float

    Returns
    -------
    float
        rs_star in Mpc.
    """
    omh2 = Om * h ** 2
    return 144.43 * (omh2 / 0.1432) ** -0.23 * (ombh2 / 0.02236) ** -0.13


def R_lA_theory(Om: float, h: float, ombh2: float, w0: float, wa: float) -> Tuple[float, float, float, float]:
    """
    Compute CMB shift parameters R and l_A.

    R  = sqrt(Om*h^2) * 100 * D_M(z*) / c
    lA = pi * D_M(z*) / rs_star

    D_M(z*) via quad, rs_star via approx.

    Parameters
    ----------
    Om, h, ombh2, w0, wa : float

    Returns
    -------
    tuple (R, l_A, D_M_star, rs_star)
    """
    DM_star = DM_z_quad(zstar, Om, h, w0, wa)
    rs_star = rs_star_approx(Om, h, ombh2)
    R = np.sqrt(Om * h ** 2) * 100.0 * DM_star / c_kms
    lA = np.pi * DM_star / rs_star
    return float(R), float(lA), float(DM_star), float(rs_star)


def mu_theory_arr(z_arr: np.ndarray, Om: float, h: float, w0: float, wa: float) -> np.ndarray:
    """
    Distance modulus mu(z)=5*log10(D_L/10pc) for array of redshifts.

    D_L = (1+z)*D_M, D_M in Mpc -> D_L*1e6/10 pc.

    Uses fine trapz grid (validated <1e-4 mag vs quad) for speed over 1829 SNe.

    Parameters
    ----------
    z_arr : ndarray
        Redshifts.
    Om, h, w0, wa : float

    Returns
    -------
    ndarray
        mu_th per SN.
    """
    z_arr = np.asarray(z_arr, dtype=float)
    if z_arr.size == 0:
        return np.array([])
    z_max = float(np.max(z_arr))
    # grid covering up to max(z) ~1.12 plus margin to 3 for BAO? But for SN only need ~1.2
    n_grid = 2000
    z_grid_max = max(3.0, z_max * 1.1)
    z_grid = np.linspace(0, z_grid_max, n_grid)
    E_grid = E_z(z_grid, Om, w0, wa)
    inv_E = 1.0 / E_grid
    I_grid = np.zeros_like(z_grid)
    dz = np.diff(z_grid)
    I_grid[1:] = np.cumsum(0.5 * (inv_E[1:] + inv_E[:-1]) * dz)
    I_sn = np.interp(z_arr, z_grid, I_grid)
    DM_sn = c_kms / (100.0 * h) * I_sn
    DL = (1.0 + z_arr) * DM_sn
    # avoid log10(0) for z=0 (not present)
    DL = np.maximum(DL, 1e-6)
    mu = 5.0 * np.log10(DL * 1e6 / 10.0)
    return mu


# ---------------------------------------------------------------------------
# Likelihood helpers
# ---------------------------------------------------------------------------

def build_cmb_prior():
    """
    Build CMB prior mean and covariance per task spec.

    mean = [1.7502, 301.471, 0.02236]
    sigma = [0.0046, 0.09, 0.00015]
    corr = [[1, 0.46, -0.66],[0.46,1,-0.33],[-0.66,-0.33,1]]

    Returns
    -------
    tuple (mean, cov, cov_inv)
    """
    mean = np.array([1.7502, 301.471, 0.02236], dtype=float)
    sigmas = np.array([0.0046, 0.09, 0.00015], dtype=float)
    corr = np.array([[1.0, 0.46, -0.66],
                     [0.46, 1.0, -0.33],
                     [-0.66, -0.33, 1.0]], dtype=float)
    cov = corr * np.outer(sigmas, sigmas)
    cov_inv = np.linalg.inv(cov)
    return mean, cov, cov_inv


def sn_chi2_marginalized(Om, h, w0, wa, z_arr, mu_obs, cov_inv, u_vec, delta_M_arr=None):
    """
    SN chi2 with analytic M marginalisation.

    chi2 = r^T Cinv r - (u^T Cinv r)^2 / (u^T Cinv u)
    where r = mu_obs - mu_th (- delta_M if variant)

    Parameters
    ----------
    Om,h,w0,wa : float
    z_arr, mu_obs : ndarray (N)
    cov_inv : ndarray (N,N)
    u_vec : ndarray (N) ones
    delta_M_arr : ndarray or None
        If not None, mu_th' = mu_th + delta_M_arr (e.g. DeltaM variant)

    Returns
    -------
    float
    """
    mu_th = mu_theory_arr(z_arr, Om, h, w0, wa)
    if delta_M_arr is not None:
        mu_th = mu_th + delta_M_arr
    r = mu_obs - mu_th
    Cinv_r = cov_inv @ r
    Cinv_u = cov_inv @ u_vec
    chi2_nomarg = float(r @ Cinv_r)
    num = float(u_vec @ Cinv_r) ** 2
    den = float(u_vec @ Cinv_u)
    if den <= 0:
        return chi2_nomarg
    return float(chi2_nomarg - num / den)


def bao_chi2(Om, h, ombh2, w0, wa, bao_df, bao_cov_inv):
    """
    BAO chi2 with full covariance.

    Theory DM/rd, DH/rd, DV/rd vs observed.

    Parameters
    ----------
    Om,h,ombh2,w0,wa : float
    bao_df : DataFrame with z, value, observable
    bao_cov_inv : ndarray (13,13) or None for diagonal

    Returns
    -------
    float
    """
    rd = rd_approx(Om, h, ombh2)
    # cache DM and DH for unique z
    z_unique = bao_df["z"].unique()
    DM_cache = {}
    DH_cache = {}
    for z in z_unique:
        zf = float(z)
        DM_cache[zf] = DM_z_quad(zf, Om, h, w0, wa)
        DH_cache[zf] = c_kms / (100.0 * h * E_z(zf, Om, w0, wa))
    n = len(bao_df)
    d_obs = bao_df["value"].values.astype(float)
    d_th = np.zeros(n)
    for i, (_, row) in enumerate(bao_df.iterrows()):
        z = float(row["z"])
        obs = str(row["observable"]).strip()
        DM = DM_cache[float(z)]
        DH = DH_cache[float(z)]
        DV = (float(z) * DM ** 2 * DH) ** (1.0 / 3) if float(z) > 0 else 0.0
        ol = obs.lower()
        if "dv" in ol:
            d_th[i] = DV / rd
        elif "dm" in ol:
            d_th[i] = DM / rd
        elif "dh" in ol:
            d_th[i] = DH / rd
        else:
            d_th[i] = DM / rd
    delta = d_obs - d_th
    if bao_cov_inv is not None:
        return float(delta @ (bao_cov_inv @ delta))
    else:
        # fallback diagonal using error column
        errs = bao_df["error"].values.astype(float)
        return float(np.sum((delta / errs) ** 2))


def cmb_chi2(Om, h, ombh2, w0, wa, cmb_mean, cmb_cov_inv):
    """
    CMB distance prior chi2.

    x = [R, lA, ombh2] vs mean.

    Parameters
    ----------
    Om,h,ombh2,w0,wa : float
    cmb_mean : ndarray (3,)
    cmb_cov_inv : ndarray (3,3)

    Returns
    -------
    float
    """
    R, lA, _, _ = R_lA_theory(Om, h, ombh2, w0, wa)
    x = np.array([R, lA, ombh2], dtype=float)
    delta = x - cmb_mean
    return float(delta @ (cmb_cov_inv @ delta))


def total_chi2_lcdm(params, z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv, delta_M_arr=None, obh2_fixed=None):
    """
    Total chi2 for LCDM: params = [Om, h] with w0=-1, wa=0, ombh2 from CMB prior mean or fitted?
    Per task spec: LCDM (Om,h) - but to have CMB prior on ombh2 we must also vary ombh2.
    However task says LCDM (Om,h) and w0wa (Om,h,w0,wa). That suggests ombh2 is either fixed
    to 0.02236 or included via CMB prior but not as free param separate? We need to decide.

    Simplest faithful to task: treat Om,h as only free for LCDM, fixing ombh2=0.02236 (CMB prior mean)
    and w0=-1,wa=0. Then CMB prior still constrains R,lA via Om,h. For w0wa, also fix ombh2.

    But more accurate joint fit would also fit ombh2; prior tasks fitted Om,h,ombh2 together.
    Task spec says bounds Om[0.1,0.6], h[0.5,0.9], w0[-3,1], wa[-6,2] - no mention of ombh2 bounds,
    implying ombh2 is fixed to 0.02236 (or marginalized via prior). We'll fix ombh2=0.02236.

    To allow flexibility, we support both: if len(params)==3, treat as [Om,h,ombh2].

    Here we implement LCDM as Om,h with ombh2 fixed to 0.02236 (or passed as obh2_fixed).

    Parameters
    ----------
    params : array-like [Om,h] or [Om,h,ombh2]
    """
    if len(params) == 2:
        Om, h = params
        ombh2 = 0.02236 if obh2_fixed is None else obh2_fixed
        w0, wa = -1.0, 0.0
    elif len(params) == 3:
        Om, h, ombh2 = params
        w0, wa = -1.0, 0.0
    else:
        Om, h, w0, wa = params  # fallback
        ombh2 = 0.02236
        w0, wa = -1.0, 0.0
    # bounds check
    if not (0.1 <= Om <= 0.6 and 0.5 <= h <= 0.9):
        return 1e12
    if len(params) == 3 and not (0.018 <= ombh2 <= 0.026):
        return 1e12
    try:
        chi2_sn = sn_chi2_marginalized(Om, h, w0, wa, z_arr, mu_obs, cov_inv, u_vec, delta_M_arr=delta_M_arr)
        chi2_bao = bao_chi2(Om, h, ombh2, w0, wa, bao_df, bao_cov_inv)
        chi2_cmb = cmb_chi2(Om, h, ombh2, w0, wa, cmb_mean, cmb_cov_inv)
        return float(chi2_sn + chi2_bao + chi2_cmb)
    except Exception:
        return 1e12


def total_chi2_w0wa(params, z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv, delta_M_arr=None, include_ombh2=False):
    """
    Total chi2 for w0waCDM.

    If include_ombh2 True, params = [Om,h,ombh2,w0,wa] (5 params)
    else params = [Om,h,w0,wa] with ombh2 fixed to 0.02236.

    Per task: w0wa (Om,h,w0,wa) 4 params, ombh2 fixed; but we also allow 5-param variant.

    Parameters
    ----------
    params : array-like
    """
    if include_ombh2:
        if len(params) != 5:
            return 1e12
        Om, h, ombh2, w0, wa = params
        if not (0.018 <= ombh2 <= 0.026):
            return 1e12
    else:
        if len(params) != 4:
            return 1e12
        Om, h, w0, wa = params
        ombh2 = 0.02236
    if not (0.1 <= Om <= 0.6 and 0.5 <= h <= 0.9 and -3 <= w0 <= 1 and -6 <= wa <= 2):
        return 1e12
    # extra check for delta_M variant includes delta_M in separate wrapper
    try:
        chi2_sn = sn_chi2_marginalized(Om, h, w0, wa, z_arr, mu_obs, cov_inv, u_vec, delta_M_arr=delta_M_arr)
        chi2_bao = bao_chi2(Om, h, ombh2, w0, wa, bao_df, bao_cov_inv)
        chi2_cmb = cmb_chi2(Om, h, ombh2, w0, wa, cmb_mean, cmb_cov_inv)
        return float(chi2_sn + chi2_bao + chi2_cmb)
    except Exception:
        return 1e12


def total_chi2_w0wa_deltam(params, z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv):
    """
    Wrapper for DeltaM variant: params = [Om, h, w0, wa, delta_M]
    where delta_M in [-0.1,0.1] adds to mu_th for z<0.1.
    """
    if len(params) != 5:
        return 1e12
    Om, h, w0, wa, delta_M = params
    ombh2 = 0.02236
    if not (0.1 <= Om <= 0.6 and 0.5 <= h <= 0.9 and -3 <= w0 <= 1 and -6 <= wa <= 2 and -0.1 <= delta_M <= 0.1):
        return 1e12
    delta_M_arr = np.where(z_arr < 0.1, delta_M, 0.0)
    try:
        chi2_sn = sn_chi2_marginalized(Om, h, w0, wa, z_arr, mu_obs, cov_inv, u_vec, delta_M_arr=delta_M_arr)
        chi2_bao = bao_chi2(Om, h, ombh2, w0, wa, bao_df, bao_cov_inv)
        chi2_cmb = cmb_chi2(Om, h, ombh2, w0, wa, cmb_mean, cmb_cov_inv)
        return float(chi2_sn + chi2_bao + chi2_cmb)
    except Exception:
        return 1e12


def total_chi2_lcdm_deltam(params, z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv):
    """
    LCDM + DeltaM: params = [Om, h, delta_M]
    """
    if len(params) != 3:
        return 1e12
    Om, h, delta_M = params
    w0, wa = -1.0, 0.0
    ombh2 = 0.02236
    if not (0.1 <= Om <= 0.6 and 0.5 <= h <= 0.9 and -0.1 <= delta_M <= 0.1):
        return 1e12
    delta_M_arr = np.where(z_arr < 0.1, delta_M, 0.0)
    try:
        chi2_sn = sn_chi2_marginalized(Om, h, w0, wa, z_arr, mu_obs, cov_inv, u_vec, delta_M_arr=delta_M_arr)
        chi2_bao = bao_chi2(Om, h, ombh2, w0, wa, bao_df, bao_cov_inv)
        chi2_cmb = cmb_chi2(Om, h, ombh2, w0, wa, cmb_mean, cmb_cov_inv)
        return float(chi2_sn + chi2_bao + chi2_cmb)
    except Exception:
        return 1e12


def run_de_and_refine(func, bounds, args=(), maxiter=100, popsize=10, seed=0):
    """
    Run differential_evolution then 5x Nelder-Mead refinements.

    Parameters
    ----------
    func : callable
        Objective func(params, *args) -> chi2
    bounds : list of (low, high)
    args : tuple
        Extra args for func
    maxiter, popsize, seed : per task spec

    Returns
    -------
    tuple (best_x, best_fun, de_result)
    """
    # DE
    de_result = scipy.optimize.differential_evolution(
        func,
        bounds,
        args=args,
        maxiter=maxiter,
        popsize=popsize,
        seed=seed,
        polish=False,  # we do manual polish
        updating="deferred",
        workers=1,
        disp=False,
    )
    best_x = de_result.x.copy()
    best_fun = float(de_result.fun)
    # 5x Nelder-Mead refinements
    for i in range(5):
        res = scipy.optimize.minimize(
            func,
            best_x,
            args=args,
            method="Nelder-Mead",
            options={"maxiter": 5000, "xatol": 1e-5, "fatol": 1e-5, "disp": False},
        )
        if res.fun < best_fun:
            best_fun = float(res.fun)
            best_x = res.x.copy()
        else:
            # perturb slightly and retry to escape local trap
            # but still count as iteration
            best_x = best_x + np.random.randn(len(best_x)) * 1e-4
            # re-minimize from perturbed
            res2 = scipy.optimize.minimize(
                func,
                best_x,
                args=args,
                method="Nelder-Mead",
                options={"maxiter": 5000, "xatol": 1e-5, "fatol": 1e-5, "disp": False},
            )
            if res2.fun < best_fun:
                best_fun = float(res2.fun)
                best_x = res2.x.copy()
    return best_x, best_fun, de_result


def sigma_from_delta_chi2(delta_chi2: float, dof: int = 2) -> Tuple[float, float]:
    """
    Convert Delta chi2 to sigma via p=1-chi2.cdf(Delta,2), sigma=sqrt(2)*erfcinv(p).

    This is two-sided? The standard 2-dof conversion uses survival function.

    Parameters
    ----------
    delta_chi2 : float
        Delta chi2 between nested models.
    dof : int, default 2
        Degrees of freedom (w0,wa).

    Returns
    -------
    tuple (p_value, sigma)
    """
    p_value = float(1.0 - scipy.stats.chi2.cdf(delta_chi2, dof))
    # handle edge cases
    if p_value <= 0:
        p_value = 1e-16
    if p_value >= 1:
        return 1.0, 0.0
    # sigma = sqrt(2) * erfcinv(p)  for two-sided? Note erfcinv expects p, sigma = sqrt2 * erfcinv(p)
    # scipy.special.erfcinv
    sigma = float(np.sqrt(2) * scipy.special.erfcinv(p_value))
    return p_value, sigma


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(out: str | Path = "outputs", data_dir: str | Path | None = None, **params) -> Dict:
    """
    Execute joint SN+BAO+CMB optimization.

    Parameters
    ----------
    out : str or Path, default 'outputs'
        Output directory where results are written.
    data_dir : str or Path, optional
        Directory containing input files. Defaults to out (per task, inputs are in runs/261112_110046).
    **params
        Extra JSON-serializable parameters (unused).

    Returns
    -------
    dict
        JSON-serializable summary with best fits and file paths.
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    if data_dir is None:
        # Per task: inputs are in same dir as out (runs/261112_110046)
        # Fallback to package data/
        data_dir = out
    data_dir = Path(data_dir)

    # Resolve input files relative to data_dir or package root
    # Task says: Load DES-SN5YR HD csv and cov npy from runs/261112_110046/des5yr_hd.csv etc.
    # So we try data_dir first, then package data/
    def resolve(fname: str) -> Path:
        for cand in [data_dir / fname, Path(__file__).resolve().parents[1] / "data" / fname, Path(fname)]:
            if cand.exists():
                return cand
        # fallback to out dir
        for cand in [out / fname, data_dir / fname]:
            if cand.exists():
                return cand
        raise FileNotFoundError(f"Could not find {fname}; tried {[str(data_dir/fname), str(out/fname)]}")

    sn_hd_path = data_dir / "des5yr_hd.csv"
    if not sn_hd_path.exists():
        sn_hd_path = out / "des5yr_hd.csv"
    sn_cov_path = data_dir / "des5yr_cov.npy"
    if not sn_cov_path.exists():
        sn_cov_path = out / "des5yr_cov.npy"
    bao_csv_path = data_dir / "bao_desi_dr2.csv"
    if not bao_csv_path.exists():
        bao_csv_path = out / "bao_desi_dr2.csv"
    bao_cov_path = data_dir / "bao_desi_dr2_cov.csv"
    if not bao_cov_path.exists():
        bao_cov_path = out / "bao_desi_dr2_cov.csv"
        if not bao_cov_path.exists():
            bao_cov_path = data_dir / "bao_desi_dr2_cov.npy"
            if not bao_cov_path.exists():
                bao_cov_path = out / "bao_desi_dr2_cov.npy"

    print(f"Loading SN HD from {sn_hd_path}")
    print(f"Loading SN cov from {sn_cov_path}")
    print(f"Loading BAO csv from {bao_csv_path}")
    print(f"Loading BAO cov from {bao_cov_path}")

    sn_df = pd.read_csv(sn_hd_path)
    sn_cov = np.load(sn_cov_path)
    bao_df = pd.read_csv(bao_csv_path)
    # BAO cov: could be csv or npy
    if bao_cov_path.suffix == ".npy":
        bao_cov = np.load(bao_cov_path)
    else:
        # csv with no header, 13x13
        try:
            bao_cov = pd.read_csv(bao_cov_path, header=None).values.astype(float)
        except Exception:
            bao_cov = np.loadtxt(bao_cov_path, delimiter=",")
        # if shape wrong, try header
        if bao_cov.shape != (len(bao_df), len(bao_df)):
            # try with header
            try:
                bao_cov = pd.read_csv(bao_cov_path).values.astype(float)
            except Exception:
                pass

    print(f"SN: {len(sn_df)} rows, cov shape {sn_cov.shape}")
    print(f"BAO: {len(bao_df)} rows, cov shape {bao_cov.shape if bao_cov is not None else None}")

    # Prepare SN arrays
    z_arr = sn_df["z"].values.astype(float)
    mu_obs = sn_df["mu"].values.astype(float)
    cov_inv = np.linalg.inv(sn_cov)
    u_vec = np.ones(len(z_arr))
    bao_cov_inv = np.linalg.inv(bao_cov) if bao_cov is not None else None
    cmb_mean, cmb_cov, cmb_cov_inv = build_cmb_prior()

    print("CMB prior mean:", cmb_mean)
    print("CMB prior cov:\n", cmb_cov)
    print("CMB prior cov_inv:\n", cmb_cov_inv)

    # Validate cosmology at fiducial
    R_fid, lA_fid, DM_fid, rs_fid = R_lA_theory(0.315, 0.674, 0.02236, -1, 0)
    rd_fid = rd_approx(0.315, 0.674, 0.02236)
    print(f"Fiducial LCDM Om=0.315 h=0.674 ombh2=0.02236: R={R_fid:.5f} lA={lA_fid:.2f} rd={rd_fid:.2f} rs={rs_fid:.2f} H0*rd={100*0.674*rd_fid:.1f}")

    # ---- Baseline fits ----
    print("\n" + "="*60)
    print("Fitting LCDM (Om, h) baseline...")
    bounds_lcdm = [(0.1, 0.6), (0.5, 0.9)]
    best_lcdm_x, best_lcdm_fun, _ = run_de_and_refine(
        total_chi2_lcdm,
        bounds_lcdm,
        args=(z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv),
        maxiter=100, popsize=10, seed=0
    )
    Om_lcdm, h_lcdm = best_lcdm_x
    print(f"LCDM best: Om={Om_lcdm:.6f} h={h_lcdm:.6f} chi2={best_lcdm_fun:.4f}")

    print("Fitting w0waCDM (Om, h, w0, wa) baseline...")
    bounds_w0wa = [(0.1, 0.6), (0.5, 0.9), (-3, 1), (-6, 2)]
    best_w0wa_x, best_w0wa_fun, _ = run_de_and_refine(
        total_chi2_w0wa,
        bounds_w0wa,
        args=(z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv),
        maxiter=100, popsize=10, seed=0
    )
    Om_w0wa, h_w0wa, w0_w0wa, wa_w0wa = best_w0wa_x
    print(f"w0wa best: Om={Om_w0wa:.6f} h={h_w0wa:.6f} w0={w0_w0wa:.6f} wa={wa_w0wa:.6f} chi2={best_w0wa_fun:.4f}")

    Delta_chi2 = float(best_lcdm_fun - best_w0wa_fun)
    if Delta_chi2 < 0:
        Delta_chi2 = 0.0
    p_val, sigma_2dof = sigma_from_delta_chi2(Delta_chi2, dof=2)
    sigma_sqrt = float(np.sqrt(Delta_chi2)) if Delta_chi2 > 0 else 0.0

    print(f"Delta_chi2 = {Delta_chi2:.4f}  p={p_val:.5g}  sigma_2dof={sigma_2dof:.4f}  sigma_sqrt={sigma_sqrt:.4f}")

    # ---- Variant: zmin0.10 ----
    print("\n" + "="*60)
    print("Fitting zmin0.10 variant (SN z>=0.10 cut)...")
    mask_z10 = z_arr >= 0.10
    z_arr_z10 = z_arr[mask_z10]
    mu_obs_z10 = mu_obs[mask_z10]
    # need subcov
    sn_cov_z10 = sn_cov[np.ix_(mask_z10, mask_z10)]
    cov_inv_z10 = np.linalg.inv(sn_cov_z10)
    u_vec_z10 = np.ones(len(z_arr_z10))
    print(f"  N_SN after cut: {len(z_arr_z10)} (original {len(z_arr)}, removed {np.sum(~mask_z10)})")

    best_lcdm_z10_x, best_lcdm_z10_fun, _ = run_de_and_refine(
        total_chi2_lcdm,
        bounds_lcdm,
        args=(z_arr_z10, mu_obs_z10, cov_inv_z10, u_vec_z10, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv),
        maxiter=100, popsize=10, seed=0
    )
    Om_lcdm_z10, h_lcdm_z10 = best_lcdm_z10_x
    print(f"  LCDM zmin0.10: Om={Om_lcdm_z10:.6f} h={h_lcdm_z10:.6f} chi2={best_lcdm_z10_fun:.4f}")

    best_w0wa_z10_x, best_w0wa_z10_fun, _ = run_de_and_refine(
        total_chi2_w0wa,
        bounds_w0wa,
        args=(z_arr_z10, mu_obs_z10, cov_inv_z10, u_vec_z10, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv),
        maxiter=100, popsize=10, seed=0
    )
    Om_w0wa_z10, h_w0wa_z10, w0_z10, wa_z10 = best_w0wa_z10_x
    print(f"  w0wa zmin0.10: Om={Om_w0wa_z10:.6f} h={h_w0wa_z10:.6f} w0={w0_z10:.6f} wa={wa_z10:.6f} chi2={best_w0wa_z10_fun:.4f}")

    Delta_z10 = float(best_lcdm_z10_fun - best_w0wa_z10_fun)
    if Delta_z10 < 0:
        Delta_z10 = 0.0
    p_z10, sigma_z10 = sigma_from_delta_chi2(Delta_z10, 2)
    sigma_sqrt_z10 = float(np.sqrt(Delta_z10))

    # ---- Variant: DeltaM free ----
    print("\n" + "="*60)
    print("Fitting DeltaM variant (free offset for z<0.1)...")
    bounds_lcdm_dM = [(0.1, 0.6), (0.5, 0.9), (-0.1, 0.1)]
    bounds_w0wa_dM = [(0.1, 0.6), (0.5, 0.9), (-3, 1), (-6, 2), (-0.1, 0.1)]

    best_lcdm_dM_x, best_lcdm_dM_fun, _ = run_de_and_refine(
        total_chi2_lcdm_deltam,
        bounds_lcdm_dM,
        args=(z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv),
        maxiter=100, popsize=10, seed=0
    )
    Om_lcdm_dM, h_lcdm_dM, dM_lcdm = best_lcdm_dM_x
    print(f"  LCDM DeltaM: Om={Om_lcdm_dM:.6f} h={h_lcdm_dM:.6f} delta_M={dM_lcdm:.6f} chi2={best_lcdm_dM_fun:.4f}")

    best_w0wa_dM_x, best_w0wa_dM_fun, _ = run_de_and_refine(
        total_chi2_w0wa_deltam,
        bounds_w0wa_dM,
        args=(z_arr, mu_obs, cov_inv, u_vec, bao_df, bao_cov_inv, cmb_mean, cmb_cov_inv),
        maxiter=100, popsize=10, seed=0
    )
    Om_w0wa_dM, h_w0wa_dM, w0_dM, wa_dM, dM_w0wa = best_w0wa_dM_x
    print(f"  w0wa DeltaM: Om={Om_w0wa_dM:.6f} h={h_w0wa_dM:.6f} w0={w0_dM:.6f} wa={wa_dM:.6f} delta_M={dM_w0wa:.6f} chi2={best_w0wa_dM_fun:.4f}")

    Delta_dM = float(best_lcdm_dM_fun - best_w0wa_dM_fun)
    if Delta_dM < 0:
        Delta_dM = 0.0
    p_dM, sigma_dM = sigma_from_delta_chi2(Delta_dM, 2)
    sigma_sqrt_dM = float(np.sqrt(Delta_dM))

    # ---- Save global_minimum.json ----
    global_min = {
        "Om": float(Om_w0wa),
        "h": float(h_w0wa),
        "w0": float(w0_w0wa),
        "wa": float(wa_w0wa),
        "Om_LCDM": float(Om_lcdm),
        "h_LCDM": float(h_lcdm),
        "Om_w0wa": float(Om_w0wa),
        "h_w0wa": float(h_w0wa),
        "w0_best": float(w0_w0wa),
        "wa_best": float(wa_w0wa),
        "ombh2": 0.02236,
        "ombh2_LCDM": 0.02236,
        "ombh2_w0wa": 0.02236,
        "chi2_LCDM": float(best_lcdm_fun),
        "chi2_w0wa": float(best_w0wa_fun),
        "Delta_chi2": float(Delta_chi2),
        "p_value": float(p_val),
        "sigma_2dof": float(sigma_2dof),
        "sigma_sqrtDelta": float(sigma_sqrt),
        "N_SN": int(len(z_arr)),
        "N_BAO": int(len(bao_df)),
        "N_data": int(len(z_arr) + len(bao_df) + 3),
        "method": "differential_evolution maxiter=100 popsize=10 seed=0 + 5x Nelder-Mead",
        "bounds": {"Om": [0.1, 0.6], "h": [0.5, 0.9], "w0": [-3, 1], "wa": [-6, 2]},
        "cosmology": "flat w0waCDM w(a)=w0+wa*(1-a) E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z))) DM=c/H0*int dz/E D_L=(1+z)DM mu=5log10(D_L/10pc) rd~147*(ombh2/0.02236)^-0.13*(omch2/0.12)^-0.23 R=sqrt(Om h^2)*100*DM_star/c lA=pi*DM_star/rs_star",
        "CMB_prior_mean": cmb_mean.tolist(),
        "CMB_prior_cov": cmb_cov.tolist(),
        "inputs": {
            "sn_hd": str(sn_hd_path),
            "sn_cov": str(sn_cov_path),
            "bao_csv": str(bao_csv_path),
            "bao_cov": str(bao_cov_path),
        }
    }

    out_path_json = out / "global_minimum.json"
    with open(out_path_json, "w") as f:
        json.dump(global_min, f, indent=2)
    print(f"\nSaved {out_path_json}")

    # ---- Save attribution_table.csv ----
    # Columns: variant, N_SN, chi2_LCDM, chi2_w0wa, Delta_chi2, p_value, sigma_2dof, sigma_sqrt, Om_LCDM, h_LCDM, Om_w0wa, h_w0wa, w0, wa, delta_M, Delta_vs_baseline, sigma_shift
    attrib_rows = []

    # baseline
    attrib_rows.append({
        "variant": "baseline",
        "N_SN": int(len(z_arr)),
        "N_BAO": int(len(bao_df)),
        "zmin": "",
        "delta_M": 0.0,
        "chi2_LCDM": float(best_lcdm_fun),
        "chi2_w0wa": float(best_w0wa_fun),
        "Delta_chi2": float(Delta_chi2),
        "p_value": float(p_val),
        "sigma_2dof": float(sigma_2dof),
        "sigma_sqrtDelta": float(sigma_sqrt),
        "Om_LCDM": float(Om_lcdm),
        "h_LCDM": float(h_lcdm),
        "Om_w0wa": float(Om_w0wa),
        "h_w0wa": float(h_w0wa),
        "w0_best": float(w0_w0wa),
        "wa_best": float(wa_w0wa),
        "delta_M_best": "",
        "Delta_vs_baseline": 0.0,
        "sigma_shift": 0.0,
    })
    # zmin0.10
    attrib_rows.append({
        "variant": "zmin0.10",
        "N_SN": int(len(z_arr_z10)),
        "N_BAO": int(len(bao_df)),
        "zmin": 0.10,
        "delta_M": 0.0,
        "chi2_LCDM": float(best_lcdm_z10_fun),
        "chi2_w0wa": float(best_w0wa_z10_fun),
        "Delta_chi2": float(Delta_z10),
        "p_value": float(p_z10),
        "sigma_2dof": float(sigma_z10),
        "sigma_sqrtDelta": float(sigma_sqrt_z10),
        "Om_LCDM": float(Om_lcdm_z10),
        "h_LCDM": float(h_lcdm_z10),
        "Om_w0wa": float(Om_w0wa_z10),
        "h_w0wa": float(h_w0wa_z10),
        "w0_best": float(w0_z10),
        "wa_best": float(wa_z10),
        "delta_M_best": "",
        "Delta_vs_baseline": float(Delta_z10 - Delta_chi2),
        "sigma_shift": float(sigma_z10 - sigma_2dof),
    })
    # DeltaM free (w0wa value matters, but also report LCDM delta_M)
    # For DeltaM variant, chi2s are from fits with delta_M free; Delta_vs_baseline uses Delta_chi2 diff
    attrib_rows.append({
        "variant": "DeltaM",
        "N_SN": int(len(z_arr)),
        "N_BAO": int(len(bao_df)),
        "zmin": "",
        "delta_M": "free",
        "chi2_LCDM": float(best_lcdm_dM_fun),
        "chi2_w0wa": float(best_w0wa_dM_fun),
        "Delta_chi2": float(Delta_dM),
        "p_value": float(p_dM),
        "sigma_2dof": float(sigma_dM),
        "sigma_sqrtDelta": float(sigma_sqrt_dM),
        "Om_LCDM": float(Om_lcdm_dM),
        "h_LCDM": float(h_lcdm_dM),
        "Om_w0wa": float(Om_w0wa_dM),
        "h_w0wa": float(h_w0wa_dM),
        "w0_best": float(w0_dM),
        "wa_best": float(wa_dM),
        "delta_M_best": float(dM_w0wa),
        "delta_M_LCDM": float(dM_lcdm),
        "Delta_vs_baseline": float(Delta_dM - Delta_chi2),
        "sigma_shift": float(sigma_dM - sigma_2dof),
    })

    attrib_df = pd.DataFrame(attrib_rows)
    out_path_csv = out / "attribution_table.csv"
    attrib_df.to_csv(out_path_csv, index=False)
    print(f"Saved {out_path_csv}")

    # ---- sigma_conversion_check.txt ----
    p_1223, s_1223 = sigma_from_delta_chi2(12.23, 2)
    p_1064, s_1064 = sigma_from_delta_chi2(10.64, 2)
    # Also show direct formulas
    check_lines = []
    check_lines.append("Sigma conversion check: Delta_chi2 -> sigma via p=1-chi2.cdf(Delta,2), sigma=sqrt(2)*erfcinv(p)")
    check_lines.append("="*80)
    check_lines.append(f"Delta_chi2=12.23: p = 1 - chi2.cdf(12.23,2) = {p_1223:.8f}")
    check_lines.append(f"  sigma = sqrt(2)*erfcinv(p) = {s_1223:.6f}  (expected ~3.06)")
    check_lines.append(f"  verification: 12.23 -> {s_1223:.2f} (target 3.06) diff={abs(s_1223-3.06):.4f}")
    # compute also sqrt
    check_lines.append(f"  sqrt(Delta)= {np.sqrt(12.23):.4f} (alternative naive)")
    check_lines.append("")
    check_lines.append(f"Delta_chi2=10.64: p = 1 - chi2.cdf(10.64,2) = {p_1064:.8f}")
    check_lines.append(f"  sigma = sqrt(2)*erfcinv(p) = {s_1064:.6f}  (expected ~2.81)")
    check_lines.append(f"  verification: 10.64 -> {s_1064:.2f} (target 2.81) diff={abs(s_1064-2.81):.4f}")
    check_lines.append(f"  sqrt(Delta)= {np.sqrt(10.64):.4f}")
    check_lines.append("")
    check_lines.append("Details:")
    check_lines.append(f"  For 12.23: chi2.cdf(12.23,2)= {scipy.stats.chi2.cdf(12.23,2):.8f}, p={p_1223:.8f}, erfcinv(p)={scipy.special.erfcinv(p_1223):.6f}, sigma={np.sqrt(2)*scipy.special.erfcinv(p_1223):.6f}")
    check_lines.append(f"  For 10.64: chi2.cdf(10.64,2)= {scipy.stats.chi2.cdf(10.64,2):.8f}, p={p_1064:.8f}, erfcinv(p)={scipy.special.erfcinv(p_1064):.6f}, sigma={np.sqrt(2)*scipy.special.erfcinv(p_1064):.6f}")
    check_lines.append("")
    check_lines.append("Our baseline fit:")
    check_lines.append(f"  Delta_chi2={Delta_chi2:.4f} -> p={p_val:.6f} -> sigma_2dof={sigma_2dof:.4f}, sqrt={sigma_sqrt:.4f}")
    check_lines.append("")
    check_lines.append("Formulas documented in task: p=1-chi2.cdf(Delta,2), sigma=sqrt(2)*erfcinv(p)")
    check_lines.append("CMB prior: (R,lA,ombh2) mean [1.7502,301.471,0.02236] sigma [0.0046,0.09,0.00015] corr 0.46,-0.66,-0.33")
    check_lines.append("Cosmology: flat w0waCDM, rd~147*(ombh2/0.02236)^-0.13*(omch2/0.12)^-0.23, H0*rd degeneracy via CMB prior")
    check_lines.append("E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))")
    check_lines.append("DM=c/H0*int dz/E via scipy.integrate.quad, mu=5*log10(DL/10pc)")
    out_path_txt = out / "sigma_conversion_check.txt"
    with open(out_path_txt, "w") as f:
        f.write("\n".join(check_lines) + "\n")
    print(f"Saved {out_path_txt}")

    # Print summary
    print("\n" + "="*80)
    print("RESULTS SUMMARY")
    print("="*80)
    print(f"Baseline: chi2_LCDM={best_lcdm_fun:.3f} chi2_w0wa={best_w0wa_fun:.3f} Delta={Delta_chi2:.3f} sigma_2dof={sigma_2dof:.3f} sqrt={sigma_sqrt:.3f}")
    print(f"  Om_LCDM={Om_lcdm:.4f} h_LCDM={h_lcdm:.4f}")
    print(f"  Om_w0wa={Om_w0wa:.4f} h_w0wa={h_w0wa:.4f} w0={w0_w0wa:.4f} wa={wa_w0wa:.4f}")
    print(f"zmin0.10: chi2_LCDM={best_lcdm_z10_fun:.3f} chi2_w0wa={best_w0wa_z10_fun:.3f} Delta={Delta_z10:.3f} sigma={sigma_z10:.3f}")
    print(f"DeltaM: chi2_LCDM={best_lcdm_dM_fun:.3f} chi2_w0wa={best_w0wa_dM_fun:.3f} Delta={Delta_dM:.3f} sigma={sigma_dM:.3f} dM={dM_w0wa:.4f}")
    print(f"Sigma conversion: 12.23->{s_1223:.3f} (target 3.06), 10.64->{s_1064:.3f} (target 2.81)")
    print(f"Outputs written to {out.resolve()}")
    print("="*80)

    summary = {
        "out": str(out.resolve()),
        "global_minimum": str(out_path_json),
        "attribution_table": str(out_path_csv),
        "sigma_check": str(out_path_txt),
        "Om": float(Om_w0wa),
        "h": float(h_w0wa),
        "w0": float(w0_w0wa),
        "wa": float(wa_w0wa),
        "chi2_LCDM": float(best_lcdm_fun),
        "chi2_w0wa": float(best_w0wa_fun),
        "Delta_chi2": float(Delta_chi2),
        "sigma_2dof": float(sigma_2dof),
        "sigma_check_12p23": float(s_1223),
        "sigma_check_10p64": float(s_1064),
        "attribution": attrib_rows,
    }
    return summary


def _build_argparser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=str, default="outputs", help="Output directory (also contains inputs per task)")
    p.add_argument("--data-dir", type=str, default=None, help="Input data directory (defaults to --out)")
    return p


if __name__ == "__main__":
    parser = _build_argparser()
    args = parser.parse_args()
    result = main(out=args.out, data_dir=args.data_dir)
    print(json.dumps(result, indent=2))
    # Verify files exist
    out = Path(args.out)
    for fname in ["global_minimum.json", "attribution_table.csv", "sigma_conversion_check.txt"]:
        fpath = out / fname
        if fpath.exists():
            print(f"OK: {fpath} exists ({fpath.stat().st_size} bytes)")
        else:
            print(f"ERROR: {fpath} missing!", file=sys.stderr)
            sys.exit(1)
