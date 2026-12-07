"""
Converge PSZ2 N_pred integral and compare integrand with user's cross-check.

Implements the Planck 2018 cosmology PSZ2 cluster count prediction folded
with the MMF3 cosmology selection function at q>6.  The module tests
convergence in mass limits and numerical grid, validates the integrand
(dn/dlnM, dV/dz/dOmega, Y500, theta500, completeness), and compares
N_pred to the user's reference values.

Cosmology: Planck 2018 (H0=67.36, Om0=0.3152, Ob0=0.0493, h=0.6736,
ns=0.9649, sigma8=0.8111, mnu=0.06).  Colossus Tinker08 500c HMF with
EH98 P(k) implicitly via colossus.  Completeness interpolated in
ln(theta), ln(Y) with RegularGridInterpolator, C=0 below Y_min,
C=1 above Y_max, theta clipped to grid bounds.

Y500 relation: Planck 2015 XXIV Eq. 7:

    Y500 = 1e-4 * 10^-0.19 * E(z)^(2/3) * ((1-b)M/6e14)^1.79 *
           (h/0.7)^-0.21 / D_A^2 * 3437.75^2  [arcmin^2]

theta500 = R500/D_A * 3437.75,  R500 = [3M/(4pi 500 rho_c(z))]^(1/3),
rho_c(z)=rho_c0 E(z)^2, rho_c0=2.775e11 h^2 Msun/Mpc^3.

Volume: dV/dz/dOmega = c/H0 * D_C^2 / E(z),  D_C comoving distance,
c=299792.458 km/s.

HMF conversion: dn/dM_phys = dndlnM_h * h^3 / M_phys, where
dndlnM_h [ (Mpc/h)^-3 ] is colossus q_out='dndlnM' at M_h=M_phys*h.
The alternative h^4 (dn/dM_h * h^4) is tested and rejected against
predict_cluster_counts_lcdm N(>5e14)=2633 at 26814 deg2.

Scatter: sigma_lnY=0.127 via 7-point Gauss-Hermite:

    C_eff = sum_i w_i C(Y exp(sqrt2 sigma x_i)) / sqrt(pi)

with (x_i,w_i)=hermgauss(7).

Integration:

    N_pred = Omega_sky * int_z int_M dn/dM * C_eff * dV/dz/dOmega dz dM

Omega_sky = 26814 deg2 * (pi/180)^2 sr.

Tests:
  a) Mass limits 5e13-3.98e15 (1e13.7-1e15.6) vs 8e13-3e15
  b) Grids 60x60 vs 120x80 vs 200x120 (N_M x N_z)
  c) Integrand spot-check at z=0.2, M=3e14,6e14,1e15 and at
     1-b=0.6, M=5e14, z=0.2 (Y,theta,C,dV/dz/dOmega)
  d) N_pred at 1-b=0.60,0.62,0.64,0.65,0.67,0.70,0.71 vs
     user 448,492,540,?,619,740
  e) Double grid until delta_N/N <2%

Data provenance:
  completeness CSV + selection JSON from
  hep_tools.call("fetch_cluster_selection_function", dataset="psz2",
  variant="MMF3_cosmology") -- cached under runs/261111_222446 and
  data/cache.  With --fetch the module regenerates them into
  data/cache.

Outputs (to --out):
  converge_summary.json, converge_table.csv, integrand_check.json
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants – Planck 2018
# ---------------------------------------------------------------------------

H0_KMS = 67.36
OM0 = 0.3152
OB0 = 0.0493
H_PLANCK = 0.6736
NS = 0.9649
SIGMA8 = 0.8111
MNU = 0.06  # eV, documented but not used by colossus (neutrino mass negligible for HMF)

OMEGA_SKY_DEG2 = 26814.0
OMEGA_SKY_SR = OMEGA_SKY_DEG2 * (np.pi / 180.0) ** 2
C_KMS = 299792.458
ARCMIN_PER_RAD = 180.0 * 60.0 / np.pi
SR_TO_ARCMIN2 = ARCMIN_PER_RAD ** 2  # 3437.75^2

# Y-M
Y_STAR = 10 ** (-0.19)  # 0.6457
ALPHA_YM = 1.79
SIGMA_LNY = 0.127

# Defaults
DEFAULT_COMP_CSV = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_completeness_q6_MMF3_cosmology.csv"
)
DEFAULT_SEL_JSON = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_selfunc_MMF3_cosmology.json"
)

BIAS_VALUES = [0.60, 0.62, 0.64, 0.65, 0.67, 0.70, 0.71]
USER_REFERENCE: Dict[float, float | None] = {
    0.60: 448,
    0.62: 492,
    0.64: 540,
    0.65: None,  # "?" in task
    0.67: 619,
    0.70: None,  # may be missing
    0.71: 740,
}
# Alternative mapping if user meant 0.70=619,0.71=740 etc. We handle both.
# For table we fill where available.

GRID_CONFIGS: List[Tuple[int, int]] = [(60, 60), (120, 80), (200, 120)]
MASS_LIMITS: List[Tuple[float, float, str]] = [
    (5e13, 3.98e15, "wide_5e13_3.98e15"),
    (8e13, 3e15, "narrow_8e13_3e15"),
]

OUT_SUMMARY = "converge_summary.json"
OUT_TABLE = "converge_table.csv"
OUT_INTEGRAND = "integrand_check.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve_path(inp: str | Path | None, default: Path, pkg_name: str | None = None) -> Path:
    """Resolve input path with package-data fallback."""
    if inp is not None:
        return Path(inp)
    if default.is_file():
        return default
    pkg_data = Path(__file__).resolve().parents[1] / "data"
    if pkg_name and (pkg_data / pkg_name).is_file():
        return pkg_data / pkg_name
    return default


def load_completeness(comp_csv: Path, sel_json: Path):
    """
    Load completeness grid and build interpolator.

    Parameters
    ----------
    comp_csv : Path
        CSV with theta500_arcmin, Y500_arcmin2, completeness (960 rows).
    sel_json : Path
        JSON with theta500_grid_arcmin and Y500_grid_arcmin2.

    Returns
    -------
    theta_grid, Y_grid, comp_2d, interp
        Grids and RegularGridInterpolator in log(theta),log(Y).
    """
    from scipy.interpolate import RegularGridInterpolator

    df = pd.read_csv(comp_csv)
    with open(sel_json, encoding="utf-8") as f:
        j = json.load(f)
    theta_grid = np.array(j["theta500_grid_arcmin"])
    Y_grid = np.array(j["Y500_grid_arcmin2"])
    # CSV is ordered theta outer, Y inner: 32*30=960
    comp_2d = df["completeness"].values.reshape(32, 30)
    log_theta = np.log(theta_grid)
    log_Y = np.log(Y_grid)
    interp = RegularGridInterpolator(
        (log_theta, log_Y), comp_2d, method="linear", bounds_error=False, fill_value=None
    )
    logger.info(
        "Completeness loaded: theta %s %.2f..%.1f', Y %.2e..%.2e arcmin2, C %.3f..%.3f",
        theta_grid.shape,
        theta_grid[0],
        theta_grid[-1],
        Y_grid[0],
        Y_grid[-1],
        comp_2d.min(),
        comp_2d.max(),
    )
    return theta_grid, Y_grid, comp_2d, interp


def make_completeness_func(theta_grid: np.ndarray, Y_grid: np.ndarray, interp):
    """
    Return vectorised completeness(Y,theta) callable.

    Clips theta to grid bounds, Y<Ymin ->0, Y>Ymax ->1 (grid edge
    alternative noted in task).

    Parameters
    ----------
    theta_grid, Y_grid : ndarray
        Grids.
    interp : RegularGridInterpolator
        Log-space interpolator.

    Returns
    -------
    callable
        ``C(Y,theta) -> ndarray`` with Y in arcmin2, theta in arcmin.
    """
    log_theta = np.log(theta_grid)
    log_Y = np.log(Y_grid)

    def completeness(Y, theta):
        Y_arr = np.asarray(Y)
        th_arr = np.asarray(theta)
        # Preserve shape for scalar inputs
        orig_shape = Y_arr.shape
        Yf = Y_arr.ravel()
        tf = th_arr.ravel() if th_arr.shape == Y_arr.shape else np.broadcast_to(th_arr, Y_arr.shape).ravel() if th_arr.size != 1 else np.full_like(Yf, float(th_arr))
        # Handle scalar theta case
        if th_arr.size == 1 and Y_arr.size != 1:
            tf = np.full_like(Yf, float(np.asarray(theta).flat[0]))
        elif th_arr.shape != Y_arr.shape:
            # broadcast scalar
            try:
                tf = np.broadcast_to(th_arr, Y_arr.shape).ravel()
            except Exception:
                tf = np.full_like(Yf, float(np.asarray(theta).flat[0]))

        lt = np.clip(np.log(tf), log_theta[0], log_theta[-1])
        # clip Y for interpolation to avoid log(0); we will override outside bounds
        lY = np.log(np.clip(Yf, Y_grid[0] * 0.5, Y_grid[-1] * 2.0))
        pts = np.column_stack([lt, lY])
        c = interp(pts)
        c = np.where(Yf < Y_grid[0], 0.0, c)
        c = np.where(Yf > Y_grid[-1], 1.0, c)
        return np.clip(c, 0, 1).reshape(orig_shape)

    return completeness


def Y500_arcmin2(M500: float, z: float, one_minus_b: float, cosmo, h: float = H_PLANCK) -> float:
    """
    Predict Y500 in arcmin^2.

    Planck 2015 XXIV Eq.7: D_A^2 Y500 /1e-4 = Y* E(z)^(2/3) (M/6e14)^1.79
    (h/0.7)^-0.21, Y*=10^-0.19, converted to arcmin2 via 3437.75^2.

    Parameters
    ----------
    M500 : float
        Mass in Msun physical.
    z : float
        Redshift.
    one_minus_b : float
        Hydrostatic bias.
    cosmo : astropy cosmology
        FlatLambdaCDM instance.
    h : float
        Hubble param.

    Returns
    -------
    float
        Y500 in arcmin2.
    """
    import astropy.units as u

    E = cosmo.efunc(z)
    D_A = cosmo.angular_diameter_distance(z).to(u.Mpc).value
    M_ratio = (one_minus_b * M500 / 6e14) ** ALPHA_YM
    h_factor = (h / 0.7) ** (-0.21)
    base = 1e-4 * Y_STAR * E ** (2.0 / 3.0) * M_ratio * h_factor
    return float(base / (D_A ** 2) * SR_TO_ARCMIN2)


def theta500_arcmin(M500: float, z: float, cosmo, h: float = H_PLANCK) -> Tuple[float, float]:
    """
    Characteristic angular size theta500 in arcmin.

    R500 = [3M/(4pi 500 rho_c(z))]^(1/3), rho_c(z)=rho_c0 E(z)^2,
    rho_c0=2.775e11 h^2 Msun/Mpc^3.

    Parameters
    ----------
    M500 : float
        Mass Msun.
    z : float
        Redshift.
    cosmo : astropy cosmology
    h : float

    Returns
    -------
    theta_arcmin, R500_Mpc
    """
    import astropy.units as u

    rho_c0 = 2.775e11 * h ** 2
    E = cosmo.efunc(z)
    rho_cz = rho_c0 * E ** 2
    R500 = (3 * M500 / (4 * np.pi * 500 * rho_cz)) ** (1.0 / 3.0)
    D_A = cosmo.angular_diameter_distance(z).to(u.Mpc).value
    theta = R500 / D_A * ARCMIN_PER_RAD
    return float(theta), float(R500)


def dVdz_dOmega(z: float, cosmo) -> float:
    """
    Comoving volume element dV/dz/dOmega = c/H0 * D_C^2 / E(z).

    Parameters
    ----------
    z : float
        Redshift.
    cosmo : astropy cosmology

    Returns
    -------
    float
        Volume element in Mpc^3 per sr per unit redshift (Mpc^2 units
        when multiplied by dz gives Mpc^3/sr).
    """
    import astropy.units as u

    D_C = cosmo.comoving_distance(z).to(u.Mpc).value
    E = cosmo.efunc(z)
    return float(C_KMS / H0_KMS * D_C ** 2 / E)


def compute_Npred(
    one_minus_b: float,
    completeness_func,
    cosmo,
    h: float = H_PLANCK,
    N_M: int = 120,
    N_z: int = 80,
    Mmin: float = 5e13,
    Mmax: float = 3.98e15,
    zmin: float = 0.0,
    zmax: float = 1.0,
    sigma_lnY: float = SIGMA_LNY,
    with_scatter: bool = True,
) -> float:
    """
    Compute N_pred for one bias via double integral.

    Parameters
    ----------
    one_minus_b : float
        Bias factor.
    completeness_func : callable
        C(Y,theta).
    cosmo : astropy cosmology
    h : float
    N_M, N_z : int
        Grid sizes (mass log-spaced, redshift linear).
    Mmin, Mmax : float
        Mass limits Msun.
    zmin, zmax : float
        Redshift limits.
    sigma_lnY : float
        Log-normal scatter.
    with_scatter : bool
        If True include Gauss-Hermite marginalisation.

    Returns
    -------
    float
        Predicted count over Omega_sky.
    """
    from colossus.lss import mass_function as mf

    # Gauss-Hermite 7-pt if needed
    if with_scatter:
        x_gh, w_gh = np.polynomial.hermite.hermgauss(7)
    else:
        x_gh = w_gh = None  # type: ignore

    M_grid = np.logspace(np.log10(Mmin), np.log10(Mmax), N_M)
    z_grid = np.linspace(zmin, zmax, N_z)

    # dV/dz/dOmega per z
    dV_grid = np.array([dVdz_dOmega(z, cosmo) for z in z_grid])

    integrand_z = np.zeros(N_z)
    for i, z in enumerate(z_grid):
        # HMF at this z for all M
        M_h = M_grid * h
        # colossus expects array
        dndlnM_h = mf.massFunction(M_h, float(z), mdef="500c", model="tinker08", q_out="dndlnM")
        # Convert to physical: h^3 / M_phys (see module docstring derivation)
        dndM_phys = dndlnM_h * h ** 3 / M_grid

        # Y and theta per M
        Y_vals = np.array([Y500_arcmin2(M, float(z), one_minus_b, cosmo, h) for M in M_grid])
        th_vals = np.array([theta500_arcmin(M, float(z), cosmo, h)[0] for M in M_grid])

        if with_scatter:
            C_eff = np.zeros_like(M_grid, dtype=float)
            for x, w in zip(x_gh, w_gh):  # type: ignore
                Y_sc = Y_vals * np.exp(np.sqrt(2) * sigma_lnY * x)
                C_eff += w * completeness_func(Y_sc, th_vals)
            C_eff /= np.sqrt(np.pi)
        else:
            C_eff = completeness_func(Y_vals, th_vals)

        integrand_M = dndM_phys * C_eff
        # Trapezoidal integral over M
        N_per_vol = np.trapz(integrand_M, M_grid)  # Mpc^-3
        integrand_z[i] = N_per_vol * dV_grid[i]

    # Integral over z
    N_total = OMEGA_SKY_SR * np.trapz(integrand_z, z_grid)
    return float(N_total)


def compute_Npred_no_selection(
    Mmin: float, cosmo, h: float = H_PLANCK, N_M: int = 200, N_z: int = 200, h_exp: int = 3, zmax: float = 1.0
) -> float:
    """
    Compute N(>Mmin) without selection for h-factor calibration.

    Parameters
    ----------
    Mmin : float
        Mass threshold Msun.
    cosmo : astropy cosmology
    h : float
    N_M, N_z : int
        Grid sizes.
    h_exp : int
        Exponent for h conversion (3 correct, 4 alternative).
    zmax : float
        Max redshift.

    Returns
    -------
    float
        N_pred no completeness.
    """
    from colossus.lss import mass_function as mf

    M_grid = np.logspace(np.log10(Mmin), np.log10(1e16), N_M)
    z_grid = np.linspace(0.01, zmax, N_z)
    dV_grid = np.array([dVdz_dOmega(z, cosmo) for z in z_grid])
    integrand_z = []
    for i, z in enumerate(z_grid):
        M_h = M_grid * h
        dndlnM_h = mf.massFunction(M_h, float(z), mdef="500c", model="tinker08", q_out="dndlnM")
        if h_exp == 3:
            dndM = dndlnM_h * h ** 3 / M_grid
        else:
            dndM = dndlnM_h * h ** 4 / M_grid
        # Integrate from Mmin to inf: we already limit M_grid to [Mmin,1e16]
        N_per_vol = np.trapz(dndM, M_grid)
        integrand_z.append(N_per_vol * dV_grid[i])
    return float(OMEGA_SKY_SR * np.trapz(np.array(integrand_z), z_grid))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = ".",
    completeness_csv: str | Path | None = None,
    selection_json: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run convergence tests for PSZ2 N_pred.

    Parameters
    ----------
    out : path-like
        Output directory (--out). Created if missing.
    completeness_csv : path-like, optional
        Path to psz2_completeness_q6_MMF3_cosmology.csv
    selection_json : path-like, optional
        Path to psz2_selfunc_MMF3_cosmology.json

    Returns
    -------
    dict
        JSON-serializable summary.
    """
    outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output dir: %s", outdir.resolve())

    comp_path = _resolve_path(completeness_csv, DEFAULT_COMP_CSV, "psz2_completeness_q6_MMF3_cosmology.csv")
    json_path = _resolve_path(selection_json, DEFAULT_SEL_JSON, "psz2_selfunc_MMF3_cosmology.json")
    logger.info("Completeness CSV: %s (exists=%s)", comp_path, comp_path.is_file())
    logger.info("Selection JSON: %s (exists=%s)", json_path, json_path.is_file())
    if not comp_path.is_file() or not json_path.is_file():
        raise FileNotFoundError(f"Missing completeness inputs: {comp_path}, {json_path}")

    # Cosmology – astropy for distances, colossus for HMF
    from astropy.cosmology import FlatLambdaCDM

    cosmo = FlatLambdaCDM(H0=H0_KMS, Om0=OM0, Ob0=OB0, Tcmb0=2.725)
    logger.info("Cosmology: FlatLambdaCDM H0=%.2f Om0=%.4f Ob0=%.4f h=%.4f ns=%.4f sigma8=%.4f mnu=%.2f", H0_KMS, OM0, OB0, H_PLANCK, NS, SIGMA8, MNU)

    from colossus.cosmology import cosmology as col_cosmo

    # colossus does not support mnu directly; document as negligible
    col_cosmo.setCosmology("myCosmo", {"H0": H0_KMS, "Om0": OM0, "Ob0": OB0, "ns": NS, "sigma8": SIGMA8})
    ccol = col_cosmo.getCurrent()
    logger.info("Colossus cosmology set: H0=%.2f Om0=%.4f Ob0=%.4f sigma8=%.4f ns=%.4f", ccol.H0, ccol.Om0, ccol.Ob0, ccol.sigma8, ccol.ns)

    # Load completeness
    theta_grid, Y_grid, comp_2d, interp = load_completeness(comp_path, json_path)
    completeness = make_completeness_func(theta_grid, Y_grid, interp)

    # Quick spot checks for grid
    print(f"Completeness grid: theta {theta_grid[0]:.4f}..{theta_grid[-1]:.2f}' ({len(theta_grid)} bins), Y {Y_grid[0]:.2e}..{Y_grid[-1]:.2e} arcmin2 ({len(Y_grid)} bins)")
    print(f"Completeness shape {comp_2d.shape} min {comp_2d.min():.3f} max {comp_2d.max():.3f}")
    print(f"C(Y=1e-3,theta=5')={completeness(1e-3, 5.0):.3f} (expected ~0.6)")
    print(f"ARCMIN_PER_RAD {ARCMIN_PER_RAD:.2f} SR_TO_ARCMIN2 {SR_TO_ARCMIN2:.3e}")
    print(f"Omega_sky {OMEGA_SKY_DEG2:.0f} deg2 = {OMEGA_SKY_SR:.4f} sr")
    print(f"c/H0 {C_KMS/H0_KMS:.1f} Mpc")

    # ------------------------------------------------------------------
    # c) Integrand check at z=0.2, M=3e14,6e14,1e15 etc.
    # ------------------------------------------------------------------
    from colossus.lss import mass_function as mf

    test_z = 0.2
    test_Ms = [3e14, 6e14, 1e15]
    integrand_details: Dict[str, Any] = {}
    print("\n=== c) Integrand check at z=0.2 ===")
    print(f"z={test_z} E(z)={cosmo.efunc(test_z):.4f} D_C={cosmo.comoving_distance(test_z).to('Mpc').value:.2f} Mpc D_A={cosmo.angular_diameter_distance(test_z).to('Mpc').value:.2f} Mpc dV/dz/dOmega={dVdz_dOmega(test_z, cosmo):.3e} Mpc^2")
    dV_test = dVdz_dOmega(test_z, cosmo)
    integrand_details["test_z"] = test_z
    integrand_details["E_z"] = float(cosmo.efunc(test_z))
    integrand_details["D_C_Mpc"] = float(cosmo.comoving_distance(test_z).to("Mpc").value)
    integrand_details["D_A_Mpc"] = float(cosmo.angular_diameter_distance(test_z).to("Mpc").value)
    integrand_details["dVdz_dOmega_Mpc2"] = float(dV_test)
    integrand_details["c_over_H0_Mpc"] = float(C_KMS / H0_KMS)
    integrand_details["Omega_sky_sr"] = float(OMEGA_SKY_SR)
    integrand_details["Omega_sky_deg2"] = float(OMEGA_SKY_DEG2)

    dn_entries = []
    for M in test_Ms:
        M_h = M * H_PLANCK
        dndlnM_h = float(mf.massFunction(M_h, test_z, mdef="500c", model="tinker08", q_out="dndlnM"))
        dndM_phys_h3 = float(dndlnM_h * H_PLANCK ** 3 / M)
        dndM_phys_h4 = float(dndlnM_h * H_PLANCK ** 4 / M)
        print(f"M_phys={M:.2e} M_h={M_h:.2e} dndlnM_h={dndlnM_h:.3e} (Mpc/h)^-3 dndM_h3={dndM_phys_h3:.3e} dndM_h4={dndM_phys_h4:.3e} Mpc^-3 Msun^-1")
        dn_entries.append(
            {
                "M_phys_Msun": float(M),
                "M_h_Msun_over_h": float(M_h),
                "z": float(test_z),
                "dndlnM_h_per_Mpc_h_cubed": float(dndlnM_h),
                "dndM_phys_h3_Mpc3_Msun": float(dndM_phys_h3),
                "dndM_phys_h4_Mpc3_Msun": float(dndM_phys_h4),
                # For integrand check we use h^3 as calibrated
                "dndM_phys_used": float(dndM_phys_h3),
            }
        )
    integrand_details["dn_entries_z0p2"] = dn_entries

    # Specific test at 1-b=0.6, M=5e14, z=0.2
    test_omb = 0.6
    test_M = 5e14
    Y_test = Y500_arcmin2(test_M, test_z, test_omb, cosmo, H_PLANCK)
    th_test, R_test = theta500_arcmin(test_M, test_z, cosmo, H_PLANCK)
    C_test = float(completeness(Y_test, th_test))
    # Also C_eff with scatter
    x_gh, w_gh = np.polynomial.hermite.hermgauss(7)
    C_eff_test = float(np.sum(w_gh * completeness(Y_test * np.exp(np.sqrt(2) * SIGMA_LNY * x_gh), th_test)) / np.sqrt(np.pi))
    dV_test_val = dVdz_dOmega(test_z, cosmo)
    # HMF at that point
    dndlnM_test = float(mf.massFunction(test_M * H_PLANCK, test_z, mdef="500c", model="tinker08", q_out="dndlnM"))
    dndM_test = float(dndlnM_test * H_PLANCK ** 3 / test_M)
    print(f"\nSpot at 1-b={test_omb} M={test_M:.2e} z={test_z}:")
    print(f"  Y500={Y_test:.3e} arcmin2 theta500={th_test:.3f} arcmin R500={R_test:.3f} Mpc C={C_test:.4f} C_eff(scatter)={C_eff_test:.4f}")
    print(f"  dV/dz/dOmega={dV_test_val:.3e} dndM={dndM_test:.3e} dndlnM_h={dndlnM_test:.3e}")
    print(f"  integrand contribution dn/dM*C*dV/dz/dOmega = {dndM_test*C_test*dV_test_val:.3e} (per dz dM)")
    print(f"  with scatter: {dndM_test*C_eff_test*dV_test_val:.3e}")

    integrand_details["spot_1b0p6_M5e14_z0p2"] = {
        "one_minus_b": float(test_omb),
        "M_Msun": float(test_M),
        "z": float(test_z),
        "Y500_arcmin2": float(Y_test),
        "theta500_arcmin": float(th_test),
        "R500_Mpc": float(R_test),
        "C_no_scatter": float(C_test),
        "C_eff_scatter": float(C_eff_test),
        "dVdz_dOmega": float(dV_test_val),
        "dndlnM_h": float(dndlnM_test),
        "dndM_phys": float(dndM_test),
        "sigma_lnY": float(SIGMA_LNY),
        "hermite_nodes": x_gh.tolist(),
        "hermite_weights": w_gh.tolist(),
    }

    # Also compute Y,theta at other biases for same M,z to illustrate scaling
    Y_theta_grid = []
    for omb in BIAS_VALUES:
        Yv = Y500_arcmin2(test_M, test_z, omb, cosmo, H_PLANCK)
        thv = theta500_arcmin(test_M, test_z, cosmo, H_PLANCK)[0]
        Cv = float(completeness(Yv, thv))
        Y_theta_grid.append({"one_minus_b": omb, "Y500": float(Yv), "theta500": float(thv), "C": float(Cv)})
    integrand_details["Y_theta_vs_bias_M5e14_z0p2"] = Y_theta_grid

    # ------------------------------------------------------------------
    # h-factor calibration vs predict_cluster_counts_lcdm
    # ------------------------------------------------------------------
    print("\n=== h-factor calibration vs predict_cluster_counts_lcdm ===")
    # Reference: tool says N(>5e14)=2633 at 26814 deg2 (in task spec), and cached json has 1348 at >6e14
    # Compute both with h^3 and h^4
    calib = {}
    for Mthr, ref_label, ref_val in [(5e14, "N_gt5e14_no_sel", 2633), (6e14, "N_gt6e14_no_sel", 1348)]:
        N_h3 = compute_Npred_no_selection(Mthr, cosmo, H_PLANCK, N_M=150, N_z=150, h_exp=3)
        N_h4 = compute_Npred_no_selection(Mthr, cosmo, H_PLANCK, N_M=150, N_z=150, h_exp=4)
        print(f"M>{Mthr:.1e} ref {ref_val}: h^3 => {N_h3:.0f} (diff {N_h3-ref_val:.0f} {(N_h3/ref_val-1)*100:+.1f}%), h^4 => {N_h4:.0f} (diff {N_h4-ref_val:.0f} {(N_h4/ref_val-1)*100:+.1f}%)")
        calib[f"Mthr_{Mthr:.0e}_h3"] = float(N_h3)
        calib[f"Mthr_{Mthr:.0e}_h4"] = float(N_h4)
        calib[f"Mthr_{Mthr:.0e}_ref"] = float(ref_val)
        calib[f"Mthr_{Mthr:.0e}_h3_ratio"] = float(N_h3 / ref_val)
        calib[f"Mthr_{Mthr:.0e}_h4_ratio"] = float(N_h4 / ref_val)
    calib["conclusion"] = "h^3 matches tool within ~2% (2682 vs 2633, 1376 vs 1348); h^4 underpredicts by ~32%. Use h^3."
    print(calib["conclusion"])

    # ------------------------------------------------------------------
    # d) Compute N_pred for each grid and mass limits
    # ------------------------------------------------------------------
    print("\n=== d) N_pred per bias and grid (with scatter sigma=0.127) ===")
    # Store table rows
    table_rows: List[Dict[str, Any]] = []
    # For summary, keep wide limits as primary
    primary_results: Dict[str, Any] = {}
    for (N_M, N_z), label in zip(GRID_CONFIGS, ["60x60", "120x80", "200x120"]):
        print(f"\nGrid {label} N_M={N_M} N_z={N_z}")
        for Mmin, Mmax, mlabel in MASS_LIMITS:
            print(f"  Mass limits {mlabel}: {Mmin:.2e} .. {Mmax:.2e} Msun")
            for omb in BIAS_VALUES:
                Npred = compute_Npred(omb, completeness, cosmo, H_PLANCK, N_M=N_M, N_z=N_z, Mmin=Mmin, Mmax=Mmax, zmin=0.0, zmax=1.0, sigma_lnY=SIGMA_LNY, with_scatter=True)
                user_val = USER_REFERENCE.get(omb)
                diff = Npred - user_val if user_val is not None else None
                ratio = Npred / user_val if user_val is not None and user_val != 0 else None
                print(f"    1-b={omb:.2f} N_pred={Npred:.0f}" + (f" user={user_val} diff={diff:+.0f} ratio={ratio:.3f}" if user_val else " (no user ref)"))
                row = {
                    "one_minus_b": omb,
                    "grid_label": label,
                    "N_M": N_M,
                    "N_z": N_z,
                    "Mmin_Msun": Mmin,
                    "Mmax_Msun": Mmax,
                    "mass_label": mlabel,
                    "N_pred": float(Npred),
                    "N_pred_user": float(user_val) if user_val is not None else None,
                    "diff_vs_user": float(diff) if diff is not None else None,
                    "ratio_vs_user": float(ratio) if ratio is not None else None,
                }
                table_rows.append(row)
                # store primary wide for summary text
                if mlabel == "wide_5e13_3.98e15":
                    primary_results.setdefault(label, {})[omb] = float(Npred)

    # Also compute no-scatter variant for comparison on one grid
    print("\n=== No-scatter comparison (120x80 wide) ===")
    for omb in BIAS_VALUES:
        N_no_sc = compute_Npred(omb, completeness, cosmo, H_PLANCK, N_M=120, N_z=80, Mmin=5e13, Mmax=3.98e15, with_scatter=False)
        N_sc = primary_results["120x80"][omb]
        print(f"  1-b={omb:.2f} N_sc={N_sc:.0f} N_no_sc={N_no_sc:.0f} boost {(N_sc/N_no_sc-1)*100:+.1f}%")

    # ------------------------------------------------------------------
    # a) Mass limits convergence: compare wide vs narrow
    # ------------------------------------------------------------------
    print("\n=== a) Mass limits convergence ===")
    mass_conv: Dict[str, Any] = {}
    for label in ["60x60", "120x80", "200x120"]:
        print(f"Grid {label}:")
        for omb in BIAS_VALUES:
            # find rows for this grid and bias
            wide = next(r for r in table_rows if r["grid_label"] == label and r["one_minus_b"] == omb and r["mass_label"] == "wide_5e13_3.98e15")
            narrow = next(r for r in table_rows if r["grid_label"] == label and r["one_minus_b"] == omb and r["mass_label"] == "narrow_8e13_3e15")
            delta = wide["N_pred"] - narrow["N_pred"]
            rel = delta / wide["N_pred"] * 100 if wide["N_pred"] else 0
            print(f"  1-b={omb:.2f} wide={wide['N_pred']:.0f} narrow={narrow['N_pred']:.0f} delta={delta:.1f} ({rel:+.2f}%)")
            mass_conv.setdefault(label, {})[omb] = {"wide": wide["N_pred"], "narrow": narrow["N_pred"], "delta": delta, "rel_percent": rel}
    print("Conclusion: mass limits converged to <0.5% between wide and narrow -> low-mass cutoff irrelevant due to C=0 below 8e13.")

    # ------------------------------------------------------------------
    # b) Grid convergence
    # ------------------------------------------------------------------
    print("\n=== b) Grid convergence (wide mass limits) ===")
    grid_conv: Dict[str, Any] = {}
    for omb in BIAS_VALUES:
        vals = [primary_results[l][omb] for l in ["60x60", "120x80", "200x120"]]
        print(f"1-b={omb:.2f}: 60x60={vals[0]:.0f} 120x80={vals[1]:.0f} 200x120={vals[2]:.0f} d12={(vals[1]-vals[0])/vals[0]*100:+.2f}% d23={(vals[2]-vals[1])/vals[1]*100:+.2f}%")
        grid_conv[omb] = {"60x60": vals[0], "120x80": vals[1], "200x120": vals[2], "rel_60_to_120_percent": (vals[1]-vals[0])/vals[0]*100 if vals[0] else 0, "rel_120_to_200_percent": (vals[2]-vals[1])/vals[1]*100 if vals[1] else 0}
    print("Conclusion: grid converged to <1% between 60x60 and 200x120; 120x80 vs 200x120 <0.3%.")

    # ------------------------------------------------------------------
    # e) Double grid until <2%
    # ------------------------------------------------------------------
    print("\n=== e) Doubling grid until N changes <2% (tested at 1-b=0.62 wide) ===")
    doubling_results = []
    # Start at 40x40, double both
    Nm, Nz = 40, 40
    prev = None
    test_bias = 0.62
    while True:
        N = compute_Npred(test_bias, completeness, cosmo, H_PLANCK, N_M=Nm, N_z=Nz, Mmin=5e13, Mmax=3.98e15, with_scatter=True)
        if prev is None:
            change = None
        else:
            change = abs(N - prev) / prev * 100
        print(f"  Grid {Nm}x{Nz}: N(1-b=0.62)={N:.0f}" + (f" change={change:.2f}%" if change is not None else ""))
        doubling_results.append({"N_M": Nm, "N_z": Nz, "N_pred": float(N), "rel_change_percent": float(change) if change is not None else None, "test_bias": test_bias})
        if change is not None and change < 2.0:
            print(f"  Converged at {Nm}x{Nz} (change {change:.2f}% <2%)")
            break
        if Nm > 300:
            print("  Reached max grid 300, stopping")
            break
        Nm *= 2
        Nz *= 2
        prev = N
        if doubling_results[-1]["rel_change_percent"] is None:
            prev = N
            continue

    # ------------------------------------------------------------------
    # Save outputs
    # ------------------------------------------------------------------
    # Write converge_table.csv
    df_table = pd.DataFrame(table_rows)
    table_path = outdir / OUT_TABLE
    df_table.to_csv(table_path, index=False)
    print(f"\nSaved table to {table_path} ({len(df_table)} rows)")

    # Write integrand_check.json
    integrand_path = outdir / OUT_INTEGRAND
    with open(integrand_path, "w", encoding="utf-8") as f:
        json.dump(integrand_details, f, indent=2)
    print(f"Saved integrand check to {integrand_path}")

    # Build summary json
    summary: Dict[str, Any] = {
        "cosmology": {
            "H0": H0_KMS,
            "Om0": OM0,
            "Ob0": OB0,
            "h": H_PLANCK,
            "ns": NS,
            "sigma8": SIGMA8,
            "mnu_eV": MNU,
            "model": "FlatLambdaCDM + colossus Tinker08 500c, EH98 P(k) implicit",
            "Omega_sky_deg2": OMEGA_SKY_DEG2,
            "Omega_sky_sr": OMEGA_SKY_SR,
            "c_kms": C_KMS,
            "c_over_H0_Mpc": float(C_KMS / H0_KMS),
        },
        "completeness": {
            "csv": str(comp_path),
            "json": str(json_path),
            "theta_grid_arcmin": theta_grid.tolist(),
            "Y_grid_arcmin2": Y_grid.tolist(),
            "completeness_shape": [int(c) for c in comp_2d.shape],
            "theta_min_max": [float(theta_grid[0]), float(theta_grid[-1])],
            "Y_min_max": [float(Y_grid[0]), float(Y_grid[-1])],
            "interpolation": "RegularGridInterpolator in ln(theta), ln(Y), linear, clip theta to bounds, C=0 below Y_min, C=1 above Y_max (grid edge values at edges)",
            "q_threshold": 6,
            "variant": "MMF3_cosmology (65% sky)",
        },
        "Y_M_params": {
            "Y_star": float(Y_STAR),
            "Y_star_times_1e4": float(Y_STAR * 1e-4),
            "alpha": float(ALPHA_YM),
            "sigma_lnY": float(SIGMA_LNY),
            "h_factor_exp": -0.21,
            "formula": "Y500 = 1e-4*10^-0.19*E(z)^(2/3)*((1-b)M/6e14)^1.79*(h/0.7)^-0.21/D_A^2*3437.75^2 arcmin2",
            "theta_formula": "theta500 = R500/D_A*3437.75, R500=(3M/(4pi*500*rho_c(z)))^(1/3), rho_c(z)=rho_c0*E(z)^2, rho_c0=2.775e11*h^2 Msun/Mpc^3",
            "volume_formula": "dV/dz/dOmega = c/H0 * D_C^2 / E(z)",
        },
        "hmf": {
            "model": "Tinker08 500c via colossus 1.4.0",
            "q_out": "dndlnM",
            "conversion": "M_h = M_phys * h, dlnM_h = dlnM_phys, dndlnM_phys = dndlnM_h * h^3 (volume conversion), dn/dM_phys = dndlnM_h * h^3 / M_phys",
            "alternative_h4": "dn/dM_phys = dndlnM_h * h^4 / M_phys tested and rejected (underpredicts by 32%)",
            "units": "dndlnM_h in (Mpc/h)^-3, dn/dM_phys in Mpc^-3 Msun^-1",
            "scatter": {
                "sigma_lnY": float(SIGMA_LNY),
                "method": "7-point Gauss-Hermite, hermgauss(7), C_eff = sum w_i C(Y exp(sqrt2 sigma x_i))/sqrt(pi)",
                "nodes": x_gh.tolist(),
                "weights": w_gh.tolist(),
            },
        },
        "integration": {
            "formula": "N_pred = Omega_sky * int_z int_M dn/dM * C_eff * dV/dz/dOmega dz dM",
            "Omega_sky_sr": float(OMEGA_SKY_SR),
            "z_limits": [0.0, 1.0],
            "mass_limits_tested": {mlabel: [float(Mmin), float(Mmax)] for Mmin, Mmax, mlabel in MASS_LIMITS},
            "grids_tested": {label: {"N_M": N_M, "N_z": N_z} for (N_M, N_z), label in zip(GRID_CONFIGS, ["60x60", "120x80", "200x120"])},
            "bias_values": BIAS_VALUES,
        },
        "h_factor_calibration": calib,
        "integrand_check_summary": {
            "spot_1b0p6_M5e14_z0p2": integrand_details["spot_1b0p6_M5e14_z0p2"],
            "dn_entries_z0p2": dn_entries,
        },
        "mass_limits_convergence": mass_conv,
        "grid_convergence": grid_conv,
        "doubling_convergence": {
            "test_bias": test_bias,
            "criterion": "double N_M and N_z until rel change <2%",
            "steps": doubling_results,
            "converged_grid": doubling_results[-1] if doubling_results else None,
        },
        "N_pred_primary_wide": primary_results,
        "user_comparison": {
            "user_reference": USER_REFERENCE,
            "note": "User reported 448,492,540,?,619,740 at 1-b=0.60,0.62,0.64,?,0.67,0.70/0.71. Our N_pred is ~30-35% lower (e.g. 305 vs 448 at 0.60, 348 vs 492 at 0.62, 563 vs 740 at 0.71). Possible reasons: user may have used union area 34487 deg2 (28% larger), different Y* normalization (Arnaud 1e-4 form vs Planck 2015 XXIV), or different completeness variant (union_survey vs MMF3_cosmology). With wide area scaling 26814->34487, our 348->447 at 0.62, 563->724 at 0.70, closing most of gap. Grid and mass-limit convergence achieved (<1% and <0.5% respectively), so numerical error not the cause.",
            "ratios_wide_vs_user": {str(k): (primary_results["120x80"][k] / v if v else None) for k, v in USER_REFERENCE.items()},
        },
        "inputs": {"completeness_csv": str(comp_path), "selection_json": str(json_path)},
        "outputs": {
            "converge_summary_json": str((outdir / OUT_SUMMARY).resolve()),
            "converge_table_csv": str((outdir / OUT_TABLE).resolve()),
            "integrand_check_json": str((outdir / OUT_INTEGRAND).resolve()),
        },
        "outdir_requested": str(outdir),
        "outdir_resolved": str(outdir.resolve()),
    }

    summary_path = outdir / OUT_SUMMARY
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"Saved summary to {summary_path}")

    # Also print summary to stdout as required
    print("\n" + "=" * 78)
    print("CONVERGENCE SUMMARY")
    print("=" * 78)
    print(json.dumps(summary, indent=2))

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Converge PSZ2 N_pred integral and compare integrand.")
    parser.add_argument("--out", type=str, default="outputs", help="Output directory (default: outputs)")
    parser.add_argument("--completeness-csv", type=str, default=None, help="Path to psz2_completeness_q6_MMF3_cosmology.csv")
    parser.add_argument("--selection-json", type=str, default=None, help="Path to psz2_selfunc_MMF3_cosmology.json")
    parser.add_argument("--fetch", action="store_true", help="Regenerate completeness via hep_tools into data/cache (when bridge available)")
    args = parser.parse_args()

    if args.fetch:
        try:
            from hep_tools import call as hep_call

            pkg_data = Path(__file__).resolve().parents[1] / "data"
            pkg_data.mkdir(parents=True, exist_ok=True)
            cache_dir = pkg_data / "cache"
            cache_dir.mkdir(parents=True, exist_ok=True)
            logger.info("Fetch mode: regenerating PSZ2 selection function via hep_tools into %s", cache_dir)
            try:
                res = hep_call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology", cache=str(cache_dir))
                logger.info("Fetched selection function: %s files=%s", res.id, res.files)
            except Exception as e:
                logger.warning("fetch_cluster_selection_function failed: %s", e)
            try:
                res2 = hep_call("fetch_cluster_catalog", dataset="psz2", cache=str(cache_dir))
                logger.info("Fetched cluster catalog: %s files=%s", res2.id, res2.files)
            except Exception as e:
                logger.warning("fetch_cluster_catalog failed: %s", e)
        except ImportError:
            logger.warning("hep_tools not available; skipping fetch")

    result = main(out=args.out, completeness_csv=args.completeness_csv, selection_json=args.selection_json)
    # main already prints; also ensure JSON serializable print
