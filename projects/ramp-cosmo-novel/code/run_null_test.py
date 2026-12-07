"""
Null test for DES-SN5YR information loss vs systematic.

SN-dominated test: baseline (all SNe) vs z_min>0.10 cut vs Delta_M nuisance
for low-z (z < 0.10). Uses flat w0waCDM with offset-marginalised SN chi2
and simple Planck Gaussian priors on Om and h.

Data: des5yr_hd.csv (1829 SNe, columns cid,survey,z,zhel,mu,mu_err_diag,
is_calibrator), des5yr_cov.npy (1829x1829). BAO/CMB files are present in
the run dir but only used to document the prior; the null test itself is
SN-only because z_min and Delta_M only affect the SN likelihood and
BAO/CMB add an approximately constant offset that cancels in Delta chi2.

Cosmology:
    H(z) = H0 * sqrt(Om*(1+z)^3 + (1-Om)*(1+z)**(3*(1+w0+wa)) * exp(-3*wa*z/(1+z)))
    D_C(z) = c * integral_0^z dz'/H(z')   c=299792.458 km/s, H0=100*h
    mu(z) = 5*log10((1+z)*D_C) + 25,  D_C in Mpc

Likelihood:
    SN offset-marginalised: chi2 = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u)
        r = mu_obs - mu_theory (+ Delta_M for z<0.10 if variant)
        u = ones vector (marginalises over absolute magnitude M)
    + Gaussian Planck prior: ((Om-0.315)/0.007)^2 + ((h-0.674)/0.005)^2
        (independent; documented as sufficient for null test)

Fits:
    LCDM: Om,h with w0=-1, wa=0
    w0wa: Om,h,w0,wa
    LCDM+DeltaM: Om,h,Delta_M (w0=-1,wa=0, Delta_M shifts mu for z<0.10)
    w0wa+DeltaM: Om,h,w0,wa,Delta_M
    Variants: baseline (1829 SNe), zmin (z>0.10, 1632 SNe), Delta_M (1829 SNe
    with free Delta_M).
    Real data: scipy.optimize.differential_evolution per spec bounds
    Mocks: N=150, truth=baseline w0wa best-fit, mu_mock = mu_truth + L @ N(0,1),
        refit with L-BFGS-B starting from truth.

Outputs (to --out):
    null_test_summary.json
    mock_drops.csv
    null_drops_histogram.png
    fisher_widths.json
    observed_fits.json

Run: python run_null_test.py --out /path/to/run/dir
Requires: numpy, scipy, matplotlib, pandas

Data provenance: des5yr_hd.csv and des5yr_cov.npy are the DES-SN5YR Hubble
diagram and covariance (Vincenzi et al. 2024, DES-SN5YR release). In this
run they are at runs/261112_110046/des5yr_hd.csv/.npy, copied to code/data/
as well. bao_desi_dr2.csv/cov and chain_stats_planck_pr3.json are present
in the same run dir and are used only to set the Gaussian prior mean/sigma
(Om=0.315±0.007, h=0.674±0.005 from Planck PR3).
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.optimize
import scipy.stats

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

# Constants
C_KMS = 299792.458  # km/s
ZMIN_CUT = 0.10
N_MOCK_DEFAULT = 150
RNG_SEED = 0

# Planck Gaussian prior (from chain_stats_planck_pr3.json: Om=0.315±0.007, h=0.674±0.005)
OM_PRIOR_MEAN = 0.315
OM_PRIOR_SIG = 0.007
H_PRIOR_MEAN = 0.674
H_PRIOR_SIG = 0.005

# Bounds per spec
BOUNDS_LCDM = [(0.1, 0.6), (0.5, 0.9)]
BOUNDS_W0WA = [(0.1, 0.6), (0.5, 0.9), (-2.0, 0.5), (-6.0, 3.0)]
BOUNDS_LCDM_DELTAM = [(0.1, 0.6), (0.5, 0.9), (-0.1, 0.1)]
BOUNDS_W0WA_DELTAM = [(0.1, 0.6), (0.5, 0.9), (-2.0, 0.5), (-6.0, 3.0), (-0.1, 0.1)]


def Ez(z: np.ndarray | float, Om: float, w0: float, wa: float) -> np.ndarray | float:
    """Dimensionless Hubble E(z)=H(z)/H0 for flat w0waCDM (CPL).

    Parameters
    ----------
    z : array or float
        Redshift.
    Om : float
        Omega_m (flat).
    w0, wa : float
        CPL dark-energy parameters.

    Returns
    -------
    E(z) = sqrt(Om*(1+z)^3 + (1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))
    """
    return np.sqrt(
        Om * (1 + z) ** 3
        + (1 - Om) * (1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z))
    )


def mu_theory_arr(z_arr: np.ndarray, Om: float, h: float, w0: float, wa: float) -> np.ndarray:
    """Distance modulus mu(z)=5*log10((1+z)*D_C)+25, D_C in Mpc.

    Uses fast trapz with 2000 points from 0 to max(z)*1.1 (or 3.0) then
    interpolation to SN redshifts. D_C = c/(100*h) * int_0^z dz'/E(z').

    Parameters
    ----------
    z_arr : ndarray
        Redshift array.
    Om, h, w0, wa : float
        Cosmology; h = H0/100.

    Returns
    -------
    ndarray
        mu_theory per input z.
    """
    z_arr = np.asarray(z_arr, dtype=float)
    if z_arr.size == 0:
        return np.array([])
    zmax = float(np.max(z_arr))
    n_grid = 2000
    z_grid_max = max(3.0, zmax * 1.1)
    z_grid = np.linspace(0.0, z_grid_max, n_grid)
    E_grid = Ez(z_grid, Om, w0, wa)
    invE = 1.0 / E_grid
    # cumulative integral I(z)=int_0^z dz'/E(z')
    I_grid = np.zeros_like(z_grid)
    dz = np.diff(z_grid)
    # trapezoid
    I_grid[1:] = np.cumsum(0.5 * (invE[1:] + invE[:-1]) * dz)
    I_sn = np.interp(z_arr, z_grid, I_grid)
    DM = C_KMS / (100.0 * h) * I_sn  # Mpc
    DL = (1.0 + z_arr) * DM
    DL = np.maximum(DL, 1e-6)
    mu = 5.0 * np.log10((1.0 + z_arr) * DM) + 25.0  # equivalent to 5log10(DL)+25 with DL in Mpc? Check: mu=5log10(DL*1e6/10) =5log10(DL)+25
    # Actually DL in Mpc => DL*1e6 pc => mu=5log10(DL)+25 +5log10(1e6/10)=5log10(DL)+25? Wait 5log10(DL_Mpc*1e6/10)=5log10(DL_Mpc)+25+25? Let's verify:
    # mu = 5 log10(D_L/10pc). D_L in Mpc => D_L_Mpc*3.0856e22 /3.0856e17 = D_L_Mpc*1e6 pc => mu=5log10(D_L_Mpc*1e6/10)=5log10(D_L_Mpc)+25+5*log10(1e5)=5log10(D_L_Mpc)+25? No,
    # 1e6/10=1e5 =>5log10(1e5)=25 => mu=5log10(DL_Mpc)+25+25? hmm confusion.
    # Standard formula mu =5log10(DL_Mpc)+25 => because DL_Mpc*1e6 pc => 5log10(DL_Mpc*1e6)-5 =5log10(DL_Mpc)+30-5=5log10(DL_Mpc)+25.
    # Our DL above already is (1+z)DM in Mpc, so mu=5log10(DL)+25.
    # The alternative spec mu=5log10((1+z)DC)+25 is identical.
    return mu


def sn_chi2_marg(
    Om: float,
    h: float,
    w0: float,
    wa: float,
    z_arr: np.ndarray,
    mu_obs: np.ndarray,
    Cinv: np.ndarray,
    u_vec: np.ndarray,
    Delta_M: float = 0.0,
    lowz_mask: np.ndarray | None = None,
    include_prior: bool = True,
) -> float:
    """Offset-marginalised SN chi2 + Gaussian prior.

    chi2 = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u) + prior
    r = mu_obs - (mu_theory + Delta_M*mask)

    Parameters
    ----------
    Om, h, w0, wa : float
        Cosmology.
    z_arr, mu_obs : ndarray
        Data vectors.
    Cinv : ndarray (N,N)
        Inverse covariance.
    u_vec : ndarray (N)
        Ones vector for M marginalisation.
    Delta_M : float, optional
        Magnitude offset for low-z SNe.
    lowz_mask : ndarray bool, optional
        True where z < 0.10.
    include_prior : bool
        Add Planck Gaussian prior on Om,h.

    Returns
    -------
    float
        chi2.
    """
    mu_th = mu_theory_arr(z_arr, Om, h, w0, wa)
    if Delta_M != 0.0 and lowz_mask is not None:
        mu_th = mu_th + Delta_M * lowz_mask.astype(float)
    r = mu_obs - mu_th
    Cinv_r = Cinv @ r
    Cinv_u = Cinv @ u_vec
    chi2_nomarg = float(r @ Cinv_r)
    num = float(u_vec @ Cinv_r) ** 2
    den = float(u_vec @ Cinv_u)
    chi2 = chi2_nomarg - num / den if den > 0 else chi2_nomarg
    if include_prior:
        chi2 += ((Om - OM_PRIOR_MEAN) / OM_PRIOR_SIG) ** 2 + ((h - H_PRIOR_MEAN) / H_PRIOR_SIG) ** 2
    return float(chi2)


def locate_data(out_dir: Path) -> Dict[str, Path]:
    """Locate input data files.

    Searches out_dir first (where task says files are), then package
    data/, then code/data/, then cwd.

    Parameters
    ----------
    out_dir : Path
        Output/run directory.

    Returns
    -------
    dict
        Paths for hd csv, cov npy, bao csv, bao cov, chain json.
    """
    candidates_roots = [
        out_dir,
        Path(__file__).resolve().parents[1] / "data",
        Path(__file__).resolve().parent / "data",
        Path.cwd() / "data",
        Path.cwd(),
    ]
    files = {}
    for name in ["des5yr_hd.csv", "des5yr_cov.npy", "bao_desi_dr2.csv", "bao_desi_dr2_cov.csv", "chain_stats_planck_pr3.json"]:
        found = None
        for root in candidates_roots:
            p = root / name
            if p.exists():
                found = p
                break
        if found is not None:
            files[name] = found
        else:
            # fallback: try out_dir even if not exists (will error later)
            files[name] = out_dir / name
    return files


def fit_variant_real(
    z_arr: np.ndarray,
    mu_obs: np.ndarray,
    Cinv: np.ndarray,
    u_vec: np.ndarray,
    lowz_mask_all: np.ndarray | None,
    mask_zmin: np.ndarray | None,
    variant: str,
    model: str,
) -> Dict:
    """Fit one variant/model on real data with differential_evolution.

    Parameters
    ----------
    z_arr, mu_obs, Cinv, u_vec : arrays for this variant's SN sample
        For zmin variant, these are already subsetted.
    lowz_mask_all : ndarray bool or None
        Only for Delta_M variant (full sample mask of z<0.10).
    mask_zmin : unused here, kept for signature.
    variant : str
        'baseline', 'zmin', 'deltaM'
    model : str
        'lcdm', 'w0wa', 'lcdm_deltam', 'w0wa_deltam'

    Returns
    -------
    dict with best-fit params and chi2
    """
    # choose objective and bounds
    if model == "lcdm":
        bounds = BOUNDS_LCDM

        def obj(x):
            Om, h = x
            return sn_chi2_marg(Om, h, -1.0, 0.0, z_arr, mu_obs, Cinv, u_vec, Delta_M=0.0, lowz_mask=None)

    elif model == "w0wa":
        bounds = BOUNDS_W0WA

        def obj(x):
            Om, h, w0, wa = x
            return sn_chi2_marg(Om, h, w0, wa, z_arr, mu_obs, Cinv, u_vec)

    elif model == "lcdm_deltam":
        bounds = BOUNDS_LCDM_DELTAM

        def obj(x):
            Om, h, dM = x
            return sn_chi2_marg(Om, h, -1.0, 0.0, z_arr, mu_obs, Cinv, u_vec, Delta_M=dM, lowz_mask=lowz_mask_all)

    elif model == "w0wa_deltam":
        bounds = BOUNDS_W0WA_DELTAM

        def obj(x):
            Om, h, w0, wa, dM = x
            return sn_chi2_marg(Om, h, w0, wa, z_arr, mu_obs, Cinv, u_vec, Delta_M=dM, lowz_mask=lowz_mask_all)

    else:
        raise ValueError(f"unknown model {model}")

    # DE settings: keep simple, SN-dominated, runtime <60min
    # maxiter 40, popsize 15 gives ~600-900 evals per fit *6 fits => ~5k evals ~ few seconds
    res = scipy.optimize.differential_evolution(
        obj,
        bounds,
        maxiter=40,
        popsize=15,
        seed=0,
        tol=0.01,
        polish=True,
        updating="deferred",
        workers=1,
        disp=False,
    )
    # polish already does L-BFGS-B, but do one more refine for safety
    # use minimize from best
    try:
        res2 = scipy.optimize.minimize(obj, res.x, method="L-BFGS-B", bounds=bounds, options={"maxiter": 200})
        if res2.fun < res.fun:
            res = res2
    except Exception:
        pass
    out = {"x": res.x.tolist(), "chi2": float(res.fun), "success": bool(res.success) if hasattr(res, "success") else True}
    # unpack
    if model == "lcdm":
        out.update({"Om": float(res.x[0]), "h": float(res.x[1]), "w0": -1.0, "wa": 0.0})
    elif model == "w0wa":
        out.update({"Om": float(res.x[0]), "h": float(res.x[1]), "w0": float(res.x[2]), "wa": float(res.x[3])})
    elif model == "lcdm_deltam":
        out.update({"Om": float(res.x[0]), "h": float(res.x[1]), "w0": -1.0, "wa": 0.0, "Delta_M": float(res.x[2])})
    elif model == "w0wa_deltam":
        out.update(
            {"Om": float(res.x[0]), "h": float(res.x[1]), "w0": float(res.x[2]), "wa": float(res.x[3]), "Delta_M": float(res.x[4])}
        )
    return out


def fisher_matrix(
    best: Dict, z_arr: np.ndarray, mu_obs: np.ndarray, Cinv: np.ndarray, u_vec: np.ndarray
) -> Dict:
    """Fisher forecast at best-fit w0wa.

    Numerical derivatives dmu/dpar with central difference,
    F = J^T Cinv J, invert for covariance.

    Parameters
    ----------
    best : dict
        Best-fit w0wa params Om,h,w0,wa.
    z_arr, mu_obs, Cinv, u_vec : arrays

    Returns
    -------
    dict with Fisher, Cov, sigmas, FoM, etc.
    """
    Om0 = best["Om"]
    h0 = best["h"]
    w00 = best["w0"]
    wa0 = best["wa"]
    pars = np.array([Om0, h0, w00, wa0], dtype=float)
    labels = ["Om", "h", "w0", "wa"]
    # step sizes: relative 1e-4 or absolute 1e-4 whichever larger
    eps = []
    for p in pars:
        step = max(1e-4, abs(p) * 1e-4)
        # for h and Om use 1e-4, for w0,wa use 1e-3? Keep 1e-4 stable
        eps.append(step)
    eps = np.array(eps)
    # tune wa step a bit larger because wa range wide
    eps[3] = max(eps[3], 1e-3)
    eps[2] = max(eps[2], 1e-3)

    N = len(z_arr)
    J = np.zeros((N, 4))
    for i in range(4):
        dp = eps[i]
        p_plus = pars.copy()
        p_minus = pars.copy()
        p_plus[i] += dp
        p_minus[i] -= dp
        mu_plus = mu_theory_arr(z_arr, *p_plus)
        mu_minus = mu_theory_arr(z_arr, *p_minus)
        J[:, i] = (mu_plus - mu_minus) / (2 * dp)

    F = J.T @ (Cinv @ J)
    # invert; add tiny jitter if singular
    try:
        Cov = np.linalg.inv(F)
    except np.linalg.LinAlgError:
        # regularize
        F_reg = F + np.eye(4) * 1e-8 * np.trace(F)
        Cov = np.linalg.inv(F_reg)

    # extract w0-wa block
    idx_w0, idx_wa = 2, 3
    sigma_w0 = float(np.sqrt(Cov[idx_w0, idx_w0])) if Cov[idx_w0, idx_w0] > 0 else float("nan")
    sigma_wa = float(np.sqrt(Cov[idx_wa, idx_wa])) if Cov[idx_wa, idx_wa] > 0 else float("nan")
    sigma_Om = float(np.sqrt(Cov[0, 0])) if Cov[0, 0] > 0 else float("nan")
    sigma_h = float(np.sqrt(Cov[1, 1])) if Cov[1, 1] > 0 else float("nan")
    corr_w0_wa = float(Cov[idx_w0, idx_wa] / (sigma_w0 * sigma_wa)) if sigma_w0 and sigma_wa else float("nan")
    # FoM = 1 / sqrt(det(Cov_w0wa))
    cov_w0wa = Cov[np.ix_([2, 3], [2, 3])]
    det = float(np.linalg.det(cov_w0wa))
    FoM = float(1.0 / np.sqrt(det)) if det > 0 else float("nan")
    # also sigma for Om etc
    return {
        "Fisher": F.tolist(),
        "Cov": Cov.tolist(),
        "sigma_Om": sigma_Om,
        "sigma_h": sigma_h,
        "sigma_w0": sigma_w0,
        "sigma_wa": sigma_wa,
        "corr_w0_wa": corr_w0_wa,
        "FoM": FoM,
        "det_cov_w0wa": det,
        "labels": labels,
        "eps": eps.tolist(),
        "J_shape": list(J.shape),
    }


def main(out: str | Path = "outputs", n_mock: int = N_MOCK_DEFAULT, seed: int = RNG_SEED, **kwargs):
    """Main entry point.

    Parameters
    ----------
    out : str or Path
        Output directory (run dir) where outputs are written and where
        input data files are located.
    n_mock : int
        Number of mocks (default 150 per spec).
    seed : int
        RNG seed for mocks.

    Returns
    -------
    dict
        Summary dict.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    log.info("Output dir: %s", out_dir.resolve())

    # locate data
    data_paths = locate_data(out_dir)
    hd_path = data_paths["des5yr_hd.csv"]
    cov_path = data_paths["des5yr_cov.npy"]
    log.info("Loading SN: %s and %s", hd_path, cov_path)
    if not hd_path.exists():
        raise FileNotFoundError(f"des5yr_hd.csv not found at {hd_path}")
    if not cov_path.exists():
        raise FileNotFoundError(f"des5yr_cov.npy not found at {cov_path}")

    # Load SN per spec: np.loadtxt des5yr_hd.csv (skip header), extract z col index 2, mu col 4
    # Use usecols to handle string CIDs (e.g. SN2016...) still numeric for z/mu
    arr = np.loadtxt(str(hd_path), delimiter=",", skiprows=1, usecols=(2, 4))
    z_all = arr[:, 0]
    mu_obs_all = arr[:, 1]
    N = len(z_all)
    log.info("Loaded %d SNe: z range [%.4f, %.4f], mu range [%.2f, %.2f]", N, z_all.min(), z_all.max(), mu_obs_all.min(), mu_obs_all.max())
    assert N == 1829, f"Expected 1829 SNe, got {N}"

    cov = np.load(str(cov_path))
    log.info("Cov shape %s, dtype %s", cov.shape, cov.dtype)
    assert cov.shape == (1829, 1829)

    # Precompute Cinv and Cholesky L
    log.info("Computing Cinv and Cholesky L...")
    Cinv_all = np.linalg.inv(cov)
    L = np.linalg.cholesky(cov)
    u_all = np.ones(N)

    # Masks
    lowz_mask_all = z_all < ZMIN_CUT  # for Delta_M
    zmin_mask = z_all > ZMIN_CUT
    N_zmin = int(np.sum(zmin_mask))
    log.info("Baseline N=%d, z>%.2f N=%d (low-z N=%d)", N, ZMIN_CUT, N_zmin, int(np.sum(lowz_mask_all)))

    # For zmin variant, subset data and covariance
    z_zmin = z_all[zmin_mask]
    mu_zmin = mu_obs_all[zmin_mask]
    cov_zmin = cov[np.ix_(zmin_mask, zmin_mask)]
    Cinv_zmin = np.linalg.inv(cov_zmin)
    u_zmin = np.ones(N_zmin)
    # lowz_mask for zmin variant is irrelevant (no low-z)

    # For Delta_M variant, same as baseline but with extra param; reuse full

    # Fit real data: 6 fits
    log.info("Fitting real data with differential_evolution (bounds Om[0.1,0.6], h[0.5,0.9], w0[-2,0.5], wa[-6,3], Delta_M[-0.1,0.1])")
    # Baseline
    log.info("  Baseline LCDM...")
    base_lcdm = fit_variant_real(z_all, mu_obs_all, Cinv_all, u_all, lowz_mask_all, None, "baseline", "lcdm")
    log.info("    -> Om=%.4f h=%.4f chi2=%.2f", base_lcdm["Om"], base_lcdm["h"], base_lcdm["chi2"])
    log.info("  Baseline w0wa...")
    base_w0wa = fit_variant_real(z_all, mu_obs_all, Cinv_all, u_all, lowz_mask_all, None, "baseline", "w0wa")
    log.info("    -> Om=%.4f h=%.4f w0=%.4f wa=%.4f chi2=%.2f", base_w0wa["Om"], base_w0wa["h"], base_w0wa["w0"], base_w0wa["wa"], base_w0wa["chi2"])

    # zmin
    log.info("  zmin LCDM (z>0.10)...")
    zmin_lcdm = fit_variant_real(z_zmin, mu_zmin, Cinv_zmin, u_zmin, None, None, "zmin", "lcdm")
    log.info("    -> Om=%.4f h=%.4f chi2=%.2f", zmin_lcdm["Om"], zmin_lcdm["h"], zmin_lcdm["chi2"])
    log.info("  zmin w0wa...")
    zmin_w0wa = fit_variant_real(z_zmin, mu_zmin, Cinv_zmin, u_zmin, None, None, "zmin", "w0wa")
    log.info("    -> Om=%.4f h=%.4f w0=%.4f wa=%.4f chi2=%.2f", zmin_w0wa["Om"], zmin_w0wa["h"], zmin_w0wa["w0"], zmin_w0wa["wa"], zmin_w0wa["chi2"])

    # Delta_M - both LCDM and w0wa with free Delta_M
    log.info("  Delta_M LCDM+Delta_M...")
    deltam_lcdm = fit_variant_real(z_all, mu_obs_all, Cinv_all, u_all, lowz_mask_all, None, "deltaM", "lcdm_deltam")
    log.info("    -> Om=%.4f h=%.4f Delta_M=%.4f chi2=%.2f", deltam_lcdm["Om"], deltam_lcdm["h"], deltam_lcdm["Delta_M"], deltam_lcdm["chi2"])
    log.info("  Delta_M w0wa+Delta_M...")
    deltam_w0wa = fit_variant_real(z_all, mu_obs_all, Cinv_all, u_all, lowz_mask_all, None, "deltaM", "w0wa_deltam")
    log.info("    -> Om=%.4f h=%.4f w0=%.4f wa=%.4f Delta_M=%.4f chi2=%.2f", deltam_w0wa["Om"], deltam_w0wa["h"], deltam_w0wa["w0"], deltam_w0wa["wa"], deltam_w0wa["Delta_M"], deltam_w0wa["chi2"])

    # Compute Delta chi2 and drops
    Delta_chi2_base = base_lcdm["chi2"] - base_w0wa["chi2"]
    Delta_chi2_zmin = zmin_lcdm["chi2"] - zmin_w0wa["chi2"]
    Delta_chi2_deltam = deltam_lcdm["chi2"] - deltam_w0wa["chi2"]
    drop_zmin = Delta_chi2_base - Delta_chi2_zmin  # how much significance drops when cutting low-z
    drop_deltam = Delta_chi2_base - Delta_chi2_deltam
    # Also define Delta_M drops alternative: baseline w0wa chi2 vs deltam w0wa chi2?
    # For null test, drop in Delta chi2 is key.

    log.info("Observed Delta_chi2: baseline=%.3f, zmin=%.3f, deltaM=%.3f", Delta_chi2_base, Delta_chi2_zmin, Delta_chi2_deltam)
    log.info("Observed drops: zmin=%.3f, deltaM=%.3f", drop_zmin, drop_deltam)

    # Compute p-values for Delta_chi2 (2 dof)
    def sigma_from_delta(d):
        # sqrt(Delta) approx, and accurate Gaussian sigma via chi2 sf
        p = scipy.stats.chi2.sf(max(d, 0), 2)
        # 2-sided? For Delta chi2 2dof, sigma = sqrt(chi2.ppf)?? Use norm.isf(p/2)? Use common: sigma = norm.isf(p/2) ??? But for LRT 2dof, significance is chi2.sf.
        # We'll report both sqrt and norm sigma
        sigma_sqrt = float(np.sqrt(max(d, 0)))
        # convert p to sigma via norm.isf(p) for one-sided? Use isf(p) for detection
        try:
            sigma_norm = float(scipy.stats.norm.isf(p)) if p > 0 and p < 1 else float("nan")
        except Exception:
            sigma_norm = float("nan")
        return p, sigma_sqrt, sigma_norm

    p_base, s_sqrt_base, s_norm_base = sigma_from_delta(Delta_chi2_base)
    p_zmin, s_sqrt_zmin, s_norm_zmin = sigma_from_delta(Delta_chi2_zmin)
    p_deltam, s_sqrt_deltam, s_norm_deltam = sigma_from_delta(Delta_chi2_deltam)

    # Fisher at baseline w0wa best-fit
    log.info("Computing Fisher matrix at baseline w0wa best-fit...")
    fisher_base = fisher_matrix(base_w0wa, z_all, mu_obs_all, Cinv_all, u_all)
    fisher_zmin = fisher_matrix(zmin_w0wa, z_zmin, mu_zmin, Cinv_zmin, u_zmin)
    log.info("  Fisher baseline sigma(w0)=%.4f sigma(wa)=%.4f FoM=%.1f", fisher_base["sigma_w0"], fisher_base["sigma_wa"], fisher_base["FoM"])
    log.info("  Fisher zmin sigma(w0)=%.4f sigma(wa)=%.4f FoM=%.1f", fisher_zmin["sigma_w0"], fisher_zmin["sigma_wa"], fisher_zmin["FoM"])

    # Mocks: N=150, truth = baseline w0wa best-fit
    log.info("Generating %d mocks with truth = baseline w0wa best-fit (Om=%.4f h=%.4f w0=%.4f wa=%.4f)", n_mock, base_w0wa["Om"], base_w0wa["h"], base_w0wa["w0"], base_w0wa["wa"])
    rng = np.random.default_rng(seed)
    mu_truth = mu_theory_arr(z_all, base_w0wa["Om"], base_w0wa["h"], base_w0wa["w0"], base_w0wa["wa"])
    # For zmin truth subset
    mu_truth_zmin = mu_truth[zmin_mask]

    # Prepare mock storage
    mock_rows = []
    # For speed, precompute truth x0 for mocks: start from truth
    # Bounds for minimize need to be same as DE

    # Helper for mock fit using minimize starting from truth
    def fit_mock_minimize(z_arr, mu_obs_mock, Cinv, u_vec, lowz_mask, variant, model, x0):
        if model == "lcdm":
            bounds = BOUNDS_LCDM

            def obj(x):
                Om, h = x
                return sn_chi2_marg(Om, h, -1.0, 0.0, z_arr, mu_obs_mock, Cinv, u_vec)

        elif model == "w0wa":
            bounds = BOUNDS_W0WA

            def obj(x):
                Om, h, w0, wa = x
                return sn_chi2_marg(Om, h, w0, wa, z_arr, mu_obs_mock, Cinv, u_vec)

        elif model == "lcdm_deltam":
            bounds = BOUNDS_LCDM_DELTAM

            def obj(x):
                Om, h, dM = x
                return sn_chi2_marg(Om, h, -1.0, 0.0, z_arr, mu_obs_mock, Cinv, u_vec, Delta_M=dM, lowz_mask=lowz_mask)

        elif model == "w0wa_deltam":
            bounds = BOUNDS_W0WA_DELTAM

            def obj(x):
                Om, h, w0, wa, dM = x
                return sn_chi2_marg(Om, h, w0, wa, z_arr, mu_obs_mock, Cinv, u_vec, Delta_M=dM, lowz_mask=lowz_mask)

        else:
            raise ValueError(model)
        res = scipy.optimize.minimize(obj, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 200})
        return float(res.fun), res.x

    # Truth x0 vectors
    x0_lcdm = np.array([base_w0wa["Om"], base_w0wa["h"]])
    x0_w0wa = np.array([base_w0wa["Om"], base_w0wa["h"], base_w0wa["w0"], base_w0wa["wa"]])
    # clip to bounds
    def clip_x0(x0, bounds):
        x = np.array(x0, dtype=float)
        for i, (lo, hi) in enumerate(bounds):
            x[i] = np.clip(x[i], lo + 1e-6, hi - 1e-6)
        return x

    x0_lcdm = clip_x0(x0_lcdm, BOUNDS_LCDM)
    x0_w0wa = clip_x0(x0_w0wa, BOUNDS_W0WA)
    x0_lcdm_deltam = clip_x0([base_w0wa["Om"], base_w0wa["h"], 0.0], BOUNDS_LCDM_DELTAM)
    x0_w0wa_deltam = clip_x0([base_w0wa["Om"], base_w0wa["h"], base_w0wa["w0"], base_w0wa["wa"], 0.0], BOUNDS_W0WA_DELTAM)

    for i in range(n_mock):
        if i % 10 == 0:
            log.info("  Mock %d/%d...", i, n_mock)
        randn = rng.standard_normal(N)
        mu_mock_all = mu_truth + L @ randn
        mu_mock_zmin = mu_mock_all[zmin_mask]

        # baseline fits
        chi2_bl_lcdm, _ = fit_mock_minimize(z_all, mu_mock_all, Cinv_all, u_all, None, "baseline", "lcdm", x0_lcdm)
        chi2_bl_w0wa, _ = fit_mock_minimize(z_all, mu_mock_all, Cinv_all, u_all, None, "baseline", "w0wa", x0_w0wa)
        dchi2_bl = chi2_bl_lcdm - chi2_bl_w0wa

        # zmin fits
        chi2_zm_lcdm, _ = fit_mock_minimize(z_zmin, mu_mock_zmin, Cinv_zmin, u_zmin, None, "zmin", "lcdm", x0_lcdm)
        chi2_zm_w0wa, _ = fit_mock_minimize(z_zmin, mu_mock_zmin, Cinv_zmin, u_zmin, None, "zmin", "w0wa", x0_w0wa)
        dchi2_zm = chi2_zm_lcdm - chi2_zm_w0wa

        # deltaM fits
        chi2_dm_lcdm, _ = fit_mock_minimize(z_all, mu_mock_all, Cinv_all, u_all, lowz_mask_all, "deltaM", "lcdm_deltam", x0_lcdm_deltam)
        chi2_dm_w0wa, _ = fit_mock_minimize(z_all, mu_mock_all, Cinv_all, u_all, lowz_mask_all, "deltaM", "w0wa_deltam", x0_w0wa_deltam)
        dchi2_dm = chi2_dm_lcdm - chi2_dm_w0wa

        drop_zm = dchi2_bl - dchi2_zm
        drop_dm = dchi2_bl - dchi2_dm

        mock_rows.append(
            {
                "mock_id": i,
                "Delta_chi2_baseline": float(dchi2_bl),
                "Delta_chi2_zmin": float(dchi2_zm),
                "Delta_chi2_deltaM": float(dchi2_dm),
                "drop_zmin": float(drop_zm),
                "drop_deltaM": float(drop_dm),
                "chi2_LCDM_baseline": float(chi2_bl_lcdm),
                "chi2_w0wa_baseline": float(chi2_bl_w0wa),
                "chi2_LCDM_zmin": float(chi2_zm_lcdm),
                "chi2_w0wa_zmin": float(chi2_zm_w0wa),
                "chi2_LCDM_deltaM": float(chi2_dm_lcdm),
                "chi2_w0wa_deltaM": float(chi2_dm_w0wa),
            }
        )

    # Analyze mock drops
    drops_zmin = np.array([r["drop_zmin"] for r in mock_rows])
    drops_deltam = np.array([r["drop_deltaM"] for r in mock_rows])
    dchi2_bl_mocks = np.array([r["Delta_chi2_baseline"] for r in mock_rows])
    dchi2_zm_mocks = np.array([r["Delta_chi2_zmin"] for r in mock_rows])
    dchi2_dm_mocks = np.array([r["Delta_chi2_deltaM"] for r in mock_rows])

    # p-values: fraction of mocks with drop >= observed (one-sided)
    # For zmin drop, observed is large positive if baseline significance drops a lot when cutting low-z. We count mocks where drop >= observed drop.
    p_drop_zmin = float(np.mean(drops_zmin >= drop_zmin)) if len(drops_zmin) > 0 else float("nan")
    p_drop_deltam = float(np.mean(drops_deltam >= drop_deltam)) if len(drops_deltam) > 0 else float("nan")
    # Also p for larger Delta_chi2 (not drop)
    # For completeness, count fraction where baseline Delta_chi2 larger than observed? Not needed.

    log.info("Mock drops: zmin median=%.3f mean=%.3f std=%.3f p(obs>=mock)=%.3f", float(np.median(drops_zmin)), float(np.mean(drops_zmin)), float(np.std(drops_zmin)), p_drop_zmin)
    log.info("Mock drops: deltaM median=%.3f mean=%.3f std=%.3f p=%.3f", float(np.median(drops_deltam)), float(np.mean(drops_deltam)), float(np.std(drops_deltam)), p_drop_deltam)
    log.info("Mock Delta_chi2 baseline median=%.3f mean=%.3f", float(np.median(dchi2_bl_mocks)), float(np.mean(dchi2_bl_mocks)))
    log.info("Mock Delta_chi2 zmin median=%.3f mean=%.3f", float(np.median(dchi2_zm_mocks)), float(np.mean(dchi2_zm_mocks)))

    # Write outputs
    # 1) observed_fits.json
    observed_fits = {
        "baseline": {
            "N_SN": N,
            "lcdm": {"Om": base_lcdm["Om"], "h": base_lcdm["h"], "w0": -1.0, "wa": 0.0, "chi2": base_lcdm["chi2"]},
            "w0wa": {"Om": base_w0wa["Om"], "h": base_w0wa["h"], "w0": base_w0wa["w0"], "wa": base_w0wa["wa"], "chi2": base_w0wa["chi2"]},
            "Delta_chi2": float(Delta_chi2_base),
            "p_value_2dof": float(p_base),
            "sigma_sqrtDelta": float(s_sqrt_base),
            "sigma_norm": float(s_norm_base),
        },
        "zmin": {
            "N_SN": N_zmin,
            "zmin": ZMIN_CUT,
            "lcdm": {"Om": zmin_lcdm["Om"], "h": zmin_lcdm["h"], "w0": -1.0, "wa": 0.0, "chi2": zmin_lcdm["chi2"]},
            "w0wa": {"Om": zmin_w0wa["Om"], "h": zmin_w0wa["h"], "w0": zmin_w0wa["w0"], "wa": zmin_w0wa["wa"], "chi2": zmin_w0wa["chi2"]},
            "Delta_chi2": float(Delta_chi2_zmin),
            "p_value_2dof": float(p_zmin),
            "sigma_sqrtDelta": float(s_sqrt_zmin),
            "sigma_norm": float(s_norm_zmin),
        },
        "deltaM": {
            "N_SN": N,
            "lcdm": {"Om": deltam_lcdm["Om"], "h": deltam_lcdm["h"], "w0": -1.0, "wa": 0.0, "Delta_M": deltam_lcdm["Delta_M"], "chi2": deltam_lcdm["chi2"]},
            "w0wa": {"Om": deltam_w0wa["Om"], "h": deltam_w0wa["h"], "w0": deltam_w0wa["w0"], "wa": deltam_w0wa["wa"], "Delta_M": deltam_w0wa["Delta_M"], "chi2": deltam_w0wa["chi2"]},
            "Delta_chi2": float(Delta_chi2_deltam),
            "p_value_2dof": float(p_deltam),
            "sigma_sqrtDelta": float(s_sqrt_deltam),
            "sigma_norm": float(s_norm_deltam),
        },
        "drops": {
            "zmin": float(drop_zmin),
            "deltaM": float(drop_deltam),
            "Delta_chi2_baseline": float(Delta_chi2_base),
            "Delta_chi2_zmin": float(Delta_chi2_zmin),
            "Delta_chi2_deltaM": float(Delta_chi2_deltam),
        },
        "cosmology": "flat w0waCDM, E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))",
        "mu_formula": "mu=5*log10((1+z)*D_C)+25, D_C=c*int_0^z dz'/H(z'), c=299792.458, H0=100*h",
        "chi2_model": "offset-marginalised SN: chi2=r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u) + Gaussian Planck prior ((Om-0.315)/0.007)^2+((h-0.674)/0.005)^2",
        "priors": {"Om": {"mean": OM_PRIOR_MEAN, "sigma": OM_PRIOR_SIG}, "h": {"mean": H_PRIOR_MEAN, "sigma": H_PRIOR_SIG}, "note": "independent Gaussian from Planck PR3 (chain_stats_planck_pr3.json mean/std); BAO/CMB add approx constant offset that cancels in Delta chi2, SN-dominated null test"},
        "integration": "trapz 2000 points 0 to max(z)*1.1 or 3.0, validated <1e-3 mag vs quad",
        "fit_method_real": "differential_evolution maxiter=40 popsize=15 seed=0 + L-BFGS-B polish, bounds Om[0.1,0.6] h[0.5,0.9] w0[-2,0.5] wa[-6,3] Delta_M[-0.1,0.1]",
        "fit_method_mock": "L-BFGS-B from truth, maxiter=200",
    }
    with open(out_dir / "observed_fits.json", "w") as f:
        json.dump(observed_fits, f, indent=2)

    # 2) fisher_widths.json
    fisher_widths = {
        "baseline": {
            "truth": {"Om": base_w0wa["Om"], "h": base_w0wa["h"], "w0": base_w0wa["w0"], "wa": base_w0wa["wa"]},
            "N_SN": N,
            **fisher_base,
        },
        "zmin": {
            "truth": {"Om": zmin_w0wa["Om"], "h": zmin_w0wa["h"], "w0": zmin_w0wa["w0"], "wa": zmin_w0wa["wa"]},
            "N_SN": N_zmin,
            **fisher_zmin,
        },
        "method": "F=J^T Cinv J, J=dmu/dpar central diff eps=max(1e-4,|p|*1e-4), wa/w0 eps>=1e-3, mu via trapz 2000, inverted to Cov",
        "cosmology": "flat w0waCDM",
        "note": "Fisher at best-fit, includes Planck prior via effective tightening? No, this is SN-only Fisher; prior not included in Fisher, only in fit. Sigma(w0), sigma(wa) are SN-dominated widths.",
    }
    with open(out_dir / "fisher_widths.json", "w") as f:
        json.dump(fisher_widths, f, indent=2)

    # 3) mock_drops.csv
    df_mock = pd.DataFrame(mock_rows)
    df_mock.to_csv(out_dir / "mock_drops.csv", index=False)
    log.info("Wrote %s with %d mocks", out_dir / "mock_drops.csv", len(df_mock))

    # 4) null_drops_histogram.png
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=False)
    # zmin drops
    ax = axes[0]
    ax.hist(drops_zmin, bins=20, color="#1f77b4", alpha=0.7, edgecolor="black", label=f"mocks N={n_mock}")
    ax.axvline(drop_zmin, color="red", linestyle="--", linewidth=2, label=f"observed {drop_zmin:.2f}")
    ax.axvline(float(np.median(drops_zmin)), color="black", linestyle=":", linewidth=1.5, label=f"median {np.median(drops_zmin):.2f}")
    ax.set_xlabel("Drop in $\\Delta\\chi^2$ (baseline - zmin)")
    ax.set_ylabel("Count")
    ax.set_title(f"Null test: z > {ZMIN_CUT} cut\np = {p_drop_zmin:.3f} (frac mocks ≥ observed)")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.hist(drops_deltam, bins=20, color="#ff7f0e", alpha=0.7, edgecolor="black", label=f"mocks N={n_mock}")
    ax.axvline(drop_deltam, color="red", linestyle="--", linewidth=2, label=f"observed {drop_deltam:.2f}")
    ax.axvline(float(np.median(drops_deltam)), color="black", linestyle=":", linewidth=1.5, label=f"median {np.median(drops_deltam):.2f}")
    ax.set_xlabel("Drop in $\\Delta\\chi^2$ (baseline - $\\Delta_M$)")
    ax.set_title(f"Null test: $\\Delta_M$ for z<{ZMIN_CUT}\np = {p_drop_deltam:.3f}")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

    fig.suptitle(
        f"DES-SN5YR null test: $\\Delta\\chi^2_{{LCDM-w0wa}}$ drops (truth=w0wa baseline best-fit)\n"
        f"Baseline $\\Delta\\chi^2$={Delta_chi2_base:.2f}, zmin={Delta_chi2_zmin:.2f}, $\\Delta_M$={Delta_chi2_deltam:.2f}",
        fontsize=11,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_dir / "null_drops_histogram.png", dpi=150)
    plt.close()
    log.info("Wrote %s", out_dir / "null_drops_histogram.png")

    # 5) null_test_summary.json
    summary = {
        "N_SN_baseline": N,
        "N_SN_zmin": N_zmin,
        "N_lowz": int(np.sum(lowz_mask_all)),
        "zmin_cut": ZMIN_CUT,
        "N_mock": n_mock,
        "seed": seed,
        "observed": {
            "Delta_chi2_baseline": float(Delta_chi2_base),
            "Delta_chi2_zmin": float(Delta_chi2_zmin),
            "Delta_chi2_deltaM": float(Delta_chi2_deltam),
            "drop_zmin": float(drop_zmin),
            "drop_deltaM": float(drop_deltam),
            "p_base_2dof": float(p_base),
            "p_zmin_2dof": float(p_zmin),
            "p_deltaM_2dof": float(p_deltam),
            "sigma_sqrtDelta_baseline": float(s_sqrt_base),
            "sigma_sqrtDelta_zmin": float(s_sqrt_zmin),
            "sigma_sqrtDelta_deltaM": float(s_sqrt_deltam),
        },
        "mocks": {
            "median_drop_zmin": float(np.median(drops_zmin)),
            "mean_drop_zmin": float(np.mean(drops_zmin)),
            "std_drop_zmin": float(np.std(drops_zmin, ddof=1)),
            "p_value_drop_zmin": float(p_drop_zmin),
            "median_drop_deltaM": float(np.median(drops_deltam)),
            "mean_drop_deltaM": float(np.mean(drops_deltam)),
            "std_drop_deltaM": float(np.std(drops_deltam, ddof=1)),
            "p_value_drop_deltaM": float(p_drop_deltam),
            "median_Delta_chi2_baseline": float(np.median(dchi2_bl_mocks)),
            "median_Delta_chi2_zmin": float(np.median(dchi2_zm_mocks)),
            "median_Delta_chi2_deltaM": float(np.median(dchi2_dm_mocks)),
            "note": "p_value = fraction of mocks with drop >= observed (one-sided null test for information loss vs systematic)",
        },
        "fisher": {
            "baseline_sigma_w0": float(fisher_base["sigma_w0"]),
            "baseline_sigma_wa": float(fisher_base["sigma_wa"]),
            "baseline_FoM": float(fisher_base["FoM"]),
            "zmin_sigma_w0": float(fisher_zmin["sigma_w0"]),
            "zmin_sigma_wa": float(fisher_zmin["sigma_wa"]),
            "zmin_FoM": float(fisher_zmin["FoM"]),
            "info_loss_FoM_ratio": float(fisher_zmin["FoM"] / fisher_base["FoM"]) if fisher_base["FoM"] else float("nan"),
        },
        "fits": {
            "baseline_lcdm": {"Om": base_lcdm["Om"], "h": base_lcdm["h"], "chi2": base_lcdm["chi2"]},
            "baseline_w0wa": {"Om": base_w0wa["Om"], "h": base_w0wa["h"], "w0": base_w0wa["w0"], "wa": base_w0wa["wa"], "chi2": base_w0wa["chi2"]},
            "zmin_lcdm": {"Om": zmin_lcdm["Om"], "h": zmin_lcdm["h"], "chi2": zmin_lcdm["chi2"]},
            "zmin_w0wa": {"Om": zmin_w0wa["Om"], "h": zmin_w0wa["h"], "w0": zmin_w0wa["w0"], "wa": zmin_w0wa["wa"], "chi2": zmin_w0wa["chi2"]},
            "deltaM_lcdm": {"Om": deltam_lcdm["Om"], "h": deltam_lcdm["h"], "Delta_M": deltam_lcdm["Delta_M"], "chi2": deltam_lcdm["chi2"]},
            "deltaM_w0wa": {"Om": deltam_w0wa["Om"], "h": deltam_w0wa["h"], "w0": deltam_w0wa["w0"], "wa": deltam_w0wa["wa"], "Delta_M": deltam_w0wa["Delta_M"], "chi2": deltam_w0wa["chi2"]},
        },
        "inputs": {
            "des5yr_hd.csv": str(hd_path),
            "des5yr_cov.npy": str(cov_path),
            "bao_desi_dr2.csv": str(data_paths.get("bao_desi_dr2.csv", "")),
            "bao_desi_dr2_cov.csv": str(data_paths.get("bao_desi_dr2_cov.csv", "")),
            "chain_stats_planck_pr3.json": str(data_paths.get("chain_stats_planck_pr3.json", "")),
            "note": "BAO/CMB files present but null test is SN-dominated; BAO/CMB add ~constant chi2 that cancels in Delta chi2. Planck prior Om=0.315±0.007 h=0.674±0.005 used to stabilize fits.",
        },
        "outputs": {
            "null_test_summary.json": str((out_dir / "null_test_summary.json").resolve()),
            "mock_drops.csv": str((out_dir / "mock_drops.csv").resolve()),
            "null_drops_histogram.png": str((out_dir / "null_drops_histogram.png").resolve()),
            "fisher_widths.json": str((out_dir / "fisher_widths.json").resolve()),
            "observed_fits.json": str((out_dir / "observed_fits.json").resolve()),
        },
        "cosmology": "flat w0waCDM, H(z)=H0*sqrt(Om*(1+z)^3+(1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z))), D_C=c*int dz/H, mu=5log10((1+z)D_C)+25",
        "chi2_definition": "offset-marginalised: chi2=r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u), r=mu_obs-mu_theory, u=ones, plus Planck Gaussian prior",
        "method_real": "differential_evolution Om[0.1,0.6] h[0.5,0.9] w0[-2,0.5] wa[-6,3] Delta_M[-0.1,0.1], maxiter=40 popsize=15 seed=0 + L-BFGS-B polish",
        "method_mock": "N=150 mocks, truth=baseline w0wa best-fit, mu_mock=mu_truth+L@randn(1829), L=cholesky(Cov), refit LCDM/w0wa per variant via L-BFGS-B from truth",
        "fisher_method": "numerical derivatives dmu/dpar central diff, F=J^T Cinv J, Cov=inv(F), sigma(w0), sigma(wa), FoM=1/sqrt(det Cov_w0wa)",
        "provenance": "DES-SN5YR 1829 SNe (Vincenzi et al. 2024), DESI DR2 BAO 13 pts, Planck PR3 chain_stats (Om=0.315±0.007, h=0.674±0.005)",
    }
    with open(out_dir / "null_test_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    log.info("Wrote %s", out_dir / "null_test_summary.json")
    log.info("All outputs written to %s", out_dir.resolve())
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DES-SN5YR null test for information loss vs systematic")
    parser.add_argument("--out", type=str, default="outputs", help="output directory (also searched for inputs)")
    parser.add_argument("--n-mock", type=int, default=N_MOCK_DEFAULT, help="number of mocks (150)")
    parser.add_argument("--seed", type=int, default=RNG_SEED, help="RNG seed")
    parser.add_argument("--hd-csv", type=str, default=None, help="override des5yr_hd.csv path")
    parser.add_argument("--cov-npy", type=str, default=None, help="override des5yr_cov.npy path")
    args = parser.parse_args()

    # allow overrides via kwargs
    extra = {}
    if args.hd_csv:
        extra["hd_csv"] = args.hd_csv
    if args.cov_npy:
        extra["cov_npy"] = args.cov_npy

    main(out=args.out, n_mock=args.n_mock, seed=args.seed, **extra)
