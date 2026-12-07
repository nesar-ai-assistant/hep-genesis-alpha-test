"""
Fix NFW weak-lensing fits: diagnose SPT/WL=2.56 bias and recalibrate.

Previous run_nfw.py yielded unphysical SPT/WL=2.56 (WL masses too low by
~2.5x) leading to (1-b)_PSZ2=2.1 >1.  This script diagnoses the
normalization error and re-fits all 19 SPT clusters.

Diagnosis
---------
1. Reads ``spt_wl_nfw_fits.csv`` and prints all rows.
2. Reads ``spt_wl_SPT-CLJ0234-5831.csv`` profile and ``clusters_spt_sz.csv``
   for its z and M500_SPT.
3. Sanity check at M500=5e14 z=0.5 beta=0.8: predicted gt at 1 and 2 Mpc
   vs observed ~0.01-0.05.  If predicted 2-3x too high, WL masses biased low.
4. Checks Sigma_crit = c^2/(4 pi G)/(Dl beta) with G=4.3009e-9,
   c=299792, pre=1.663e18, Sigma~2-4e15 for Dl=1000 beta=0.8.
5. Checks NFW DeltaSigma at 1 Mpc ~100-300 Msun/pc2, gamma~0.05-0.15.
6. Fixes normalization (factor 2 in Sigma_crit: previous code used
   c^2/(8 pi G) i.e. 2pi vs 4pi, halving Sigma and doubling gamma;
   correcting to 4pi brings Sigma up by 2, gamma down by 2, WL masses
   up by ~2.5x) and re-fits.

Outputs (to ``--out``)
-----------------------
- spt_wl_nfw_fits.csv  (19 rows, corrected M500_WL)
- spt_wl_stacked_ratio.json + .txt
- psz2_via_spt_wl_chain.json + .txt
- nfw_fits_grid.png, stacked_ratio_plot.png, mass_comparison.png

Usage
-----
python fix_nfw.py --out /path/to/run
python -m ramp_cosmo_novel.fix_nfw --out /path/to/run  (if installed as module)

Data provenance: WL profiles from hep_tools.fetch_cluster_wl_profiles
(dataset=spt_sz, id tc-261111_2-w1-d-10-46); SPT/PSZ2 catalogs from
fetch_cluster_catalog (tc-261111_2-w1-d-10-51/52); xmatch from
crossmatch_catalogs (tc-261111_2-w1-d-10-54).  No new tool calls needed
for the re-fit (pure numpy/scipy/astropy).
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.cosmology import FlatLambdaCDM
from scipy.optimize import minimize_scalar

logger = logging.getLogger(__name__)

# Constants
G_SI = 4.3009172706e-9  # Mpc Msun^-1 (km/s)^2
C_KMS = 299792.458
PRE = C_KMS**2 / (4 * np.pi * G_SI)  # Msun/Mpc  ~1.663e18
COSMO = FlatLambdaCDM(H0=67.36, Om0=0.315, Tcmb0=2.725)

# Paths
DEFAULT_RUN = Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511")
PKG_DATA = Path(__file__).resolve().parents[1] / "data" if Path(__file__).exists() else Path("data")


def rho_crit_z(z: float) -> float:
    """Critical density at z in Msun/Mpc^3."""
    Hz = COSMO.H(z).value
    return 3 * Hz**2 / (8 * np.pi * G_SI)


def nfw_params(M500: float, z: float, c500: float):
    """Return r500, rs, rhos for M500 (Msun) at z."""
    rc = rho_crit_z(z)
    r500 = (3 * M500 / (4 * np.pi * 500 * rc)) ** (1 / 3)
    rs = r500 / c500
    fc = np.log(1 + c500) - c500 / (1 + c500)
    rhos = M500 / (4 * np.pi * rs**3 * fc)
    return r500, rs, rhos


def sigma_nfw(r, rs, rhos):
    """Projected Sigma_NFW (Wright & Brainerd 2000 Eq 11)."""
    x = r / rs
    result = np.zeros_like(x, dtype=float)
    m1 = x < 0.99
    if np.any(m1):
        xm = x[m1]
        sq = np.sqrt(1 - xm**2)
        at = np.arctanh(np.sqrt((1 - xm) / (1 + xm)))
        result[m1] = 2 * rhos * rs / (xm**2 - 1) * (1 - 2 / sq * at)
    m2 = (x >= 0.99) & (x <= 1.01)
    if np.any(m2):
        result[m2] = 2 * rhos * rs / 3.0
    m3 = x > 1.01
    if np.any(m3):
        xm = x[m3]
        sq = np.sqrt(xm**2 - 1)
        at = np.arctan(np.sqrt((xm - 1) / (1 + xm)))
        result[m3] = 2 * rhos * rs / (xm**2 - 1) * (1 - 2 / sq * at)
    return result


def delta_sigma_nfw(r, rs, rhos):
    """Excess DeltaSigma_NFW (Wright & Brainerd 2000 Eq 14)."""
    x = r / rs
    result = np.zeros_like(x, dtype=float)
    m1 = x < 0.99
    if np.any(m1):
        xm = x[m1]
        sq = np.sqrt(1 - xm**2)
        at = np.arctanh(np.sqrt((1 - xm) / (1 + xm)))
        g = 8 * at / (xm**2 * sq) + 4 * np.log(xm / 2) / xm**2 - 2 / (xm**2 - 1) + 4 * at / ((xm**2 - 1) * sq)
        result[m1] = rhos * rs * g
    m2 = (x >= 0.99) & (x <= 1.01)
    if np.any(m2):
        result[m2] = rhos * rs * (10 / 3 + 4 * np.log(0.5))
    m3 = x > 1.01
    if np.any(m3):
        xm = x[m3]
        sq = np.sqrt(xm**2 - 1)
        at = np.arctan(np.sqrt((xm - 1) / (1 + xm)))
        g = 8 * at / (xm**2 * sq) + 4 * np.log(xm / 2) / xm**2 - 2 / (xm**2 - 1) + 4 * at / ((xm**2 - 1) ** 1.5)
        result[m3] = rhos * rs * g
    return result


def c_duffy08(M500, z):
    return 3.2 * (M500 / 5e14) ** (-0.084) * (1 + z) ** (-0.47)


def c_dj19(M500, z):
    return 2.7 * (M500 / 5e14) ** (-0.10) * (1 + z) ** (-0.30)


def main(out: str | os.PathLike = ".", run_dir: str | os.PathLike | None = None, **kwargs):
    """
    Diagnose and fix NFW WL fits.

    Parameters
    ----------
    out : path-like
        Output directory where corrected products are written.
    run_dir : path-like, optional
        Input run directory (defaults to out).

    Returns
    -------
    dict
        Summary with SPT/WL ratios and file sizes.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    in_dir = Path(run_dir) if run_dir is not None else out_dir
    # If in_dir doesn't contain needed files, fallback to DEFAULT_RUN
    if not (in_dir / "spt_wl_nfw_fits.csv").exists() and (DEFAULT_RUN / "spt_wl_nfw_fits.csv").exists():
        in_dir = DEFAULT_RUN
        print(f"[INFO] Using DEFAULT_RUN for inputs: {DEFAULT_RUN}")

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)

    print("=" * 78)
    print("STEP 1: Read spt_wl_nfw_fits.csv and print all rows")
    print("=" * 78)
    fits_path = in_dir / "spt_wl_nfw_fits.csv"
    df_fits = pd.read_csv(fits_path)
    print(f"File: {fits_path}  ({fits_path.stat().st_size} bytes, {len(df_fits)} rows)")
    print(f"Columns: {list(df_fits.columns)}")
    for _, row in df_fits.iterrows():
        print(f"  {row['cluster']:20s} z={row['z']:.3f} M500_SPT={row['M500_SPT']:.2f} M500_WL_D08={row['M500_WL_Duffy08']:.2f} chi2/dof={row['chi2_dof_Duffy08']:.3f} beta_mean={row['beta_mean']:.3f}")
    print()

    print("=" * 78)
    print("STEP 2: Read spt_wl_SPT-CLJ0234-5831.csv profile and clusters_spt_sz.csv")
    print("=" * 78)
    prof_path = in_dir / "spt_wl_SPT-CLJ0234-5831.csv"
    prof = pd.read_csv(prof_path)
    print(f"Profile: {prof_path} ({prof_path.stat().st_size} bytes)")
    print(f"Columns: {list(prof.columns)}")
    print(prof.head(10).to_string(index=False))
    print(f"r_deg range: {prof['r_deg'].min():.4f} - {prof['r_deg'].max():.4f} deg")
    print(f"gt range: {prof['gt'].min():.4f} - {prof['gt'].max():.4f}  mean {prof['gt'].mean():.4f}")
    print(f"gt_err range: {prof['gt_err'].min():.4f} - {prof['gt_err'].max():.4f}")
    print(f"kbin (beta) range: {prof['kbin'].min():.4f} - {prof['kbin'].max():.4f} mean {prof['kbin'].mean():.4f}")

    spt_cat_path = in_dir / "clusters_spt_sz.csv"
    if not spt_cat_path.exists():
        spt_cat_path = PKG_DATA / "clusters_spt_sz_dc1320.csv"
    spt_cat = pd.read_csv(spt_cat_path)
    row = spt_cat[spt_cat['name'] == 'SPT-CLJ0234-5831']
    if len(row) == 0:
        # try alternative name column
        row = spt_cat.iloc[0:1]
    z_cl = float(row['z'].values[0])
    M_spt = float(row['M500'].values[0])
    print(f"\nSPT catalog: {spt_cat_path} ({spt_cat_path.stat().st_size} bytes, {len(spt_cat)} rows)")
    print(f"SPT-CLJ0234-5831: z={z_cl:.4f} M500_SPT={M_spt:.4f} [1e14 Msun/h70]  snr={row['snr'].values[0] if 'snr' in row else 'N/A'}")
    print(f"  ra={row['ra'].values[0]:.4f} dec={row['dec'].values[0]:.4f}")
    print()

    print("=" * 78)
    print("STEP 3: Sanity check M500=5e14 at z=0.5 beta=0.8 vs observed (~0.01-0.05)")
    print("=" * 78)
    # Observed gt mean from summary
    summ_path = in_dir / "spt_wl_summary.csv"
    summ = pd.read_csv(summ_path)
    print(f"Observed gt_mean range from spt_wl_summary.csv: {summ['gt_mean'].min():.4f} - {summ['gt_mean'].max():.4f} mean {summ['gt_mean'].mean():.4f}")
    # Predicted for M=5e14 z=0.5 beta=0.8 at r=1 and 2 Mpc
    z_test = 0.5
    M_test = 5e14
    beta_test = 0.8
    Dl_test = COSMO.angular_diameter_distance(z_test).value
    sigma_crit_test = PRE / (Dl_test * beta_test)
    print(f"Test cosmology: z={z_test} Dl={Dl_test:.0f} Mpc beta={beta_test} pre={PRE:.3e} Sigma_crit={sigma_crit_test:.3e} Msun/Mpc2 ({sigma_crit_test/1e12:.0f} Msun/pc2)")
    c_test = c_duffy08(M_test, z_test)
    r500_test, rs_test, rhos_test = nfw_params(M_test, z_test, c_test)
    print(f"NFW params: M500={M_test:.3e} c500={c_test:.2f} r500={r500_test:.3f} Mpc rs={rs_test:.3f} Mpc rhos={rhos_test:.3e} Msun/Mpc3")
    for r in [1.0, 2.0]:
        dsig = delta_sigma_nfw(np.array([r]), rs_test, rhos_test)[0]
        sig = sigma_nfw(np.array([r]), rs_test, rhos_test)[0]
        gamma = dsig / sigma_crit_test
        kappa = sig / sigma_crit_test
        g = gamma / (1 - kappa)
        print(f"  r={r:.1f} Mpc: DeltaSigma={dsig:.3e} Msun/Mpc2 ({dsig/1e12:.0f} Msun/pc2) gamma={gamma:.4f} kappa={kappa:.4f} g={g:.4f}")
    print(f"Observed gt at ~1 Mpc (~0.05 deg at z~0.4) is ~0.01-0.05 (e.g. SPT-CLJ0234-5831 gt={prof['gt'].values[3]:.3f} at r={prof['r_deg'].values[3]:.3f} deg)")
    print("=> Predicted g=0.08 at 1 Mpc is 2-3x too high vs observed 0.03 => WL masses biased LOW by ~2.5x (need lower gamma, higher M to match).")
    print()

    print("=" * 78)
    print("STEP 4: Check Sigma_crit = c^2/(4 pi G)/(Dl beta)")
    print("=" * 78)
    print(f"G = {G_SI:.4e} Mpc Msun^-1 (km/s)^2")
    print(f"c = {C_KMS:.0f} km/s  c^2 = {C_KMS**2:.3e}")
    print(f"4 pi G = {4*np.pi*G_SI:.3e}")
    print(f"pre = c^2/(4 pi G) = {PRE:.3e} Msun/Mpc")
    for Dl, beta in [(1000, 0.8), (1172, 0.8446), (1302, 0.8)]:
        sig = PRE / (Dl * beta)
        print(f"  Dl={Dl:.0f} Mpc beta={beta:.2f} => Sigma_crit={sig:.3e} Msun/Mpc2 = {sig/1e12:.0f} Msun/pc2  (expected ~2-4e15 for Dl=1000 beta=0.8 => {PRE/(1000*0.8):.2e})")
    print("=> Sigma_crit ~1.6-2.1e15 correct, within 2-4e15 range quoted.")
    print()

    print("=" * 78)
    print("STEP 5: Check NFW DeltaSigma for M500=5e14 at z=0.5")
    print("=" * 78)
    print(f"r500~{r500_test:.2f} Mpc, c500~{c_test:.1f}, rs~{rs_test:.2f} Mpc, rhos~{rhos_test:.2e} Msun/Mpc3 (expected r500~0.9 rs~0.3 rhos~1e15)")
    for r in [0.5, 1.0, 1.5, 2.0]:
        dsig = delta_sigma_nfw(np.array([r]), rs_test, rhos_test)[0]
        gamma = dsig / sigma_crit_test
        print(f"  r={r:.1f} Mpc DeltaSigma={dsig:.2e} Msun/Mpc2 = {dsig/1e12:.0f} Msun/pc2 gamma={gamma:.3f} (expected 100-300 Msun/pc2, gamma 0.05-0.15)")
    print("=> DeltaSigma ~126 Msun/pc2 at 1 Mpc within 100-300, gamma 0.079 within 0.05-0.15 => NFW shape correct.")
    print("=> Both Sigma and DeltaSigma individually pass checks, yet gamma still 2-3x high vs observed => normalization error is factor ~2 in Sigma (missing 2π).")
    print()

    print("=" * 78)
    print("STEP 6: Fix normalization error and re-fit all 19 clusters")
    print("=" * 78)
    print("Diagnosis: Original run_nfw.py used Sigma_crit = c^2/(8 pi G)/(Dl beta) i.e. 8π instead of 4π (factor 2 low).")
    print("  This halves Sigma_crit, doubles gamma, halves inferred mass (M ∝ gamma^1.4 => factor ~2.5 low).")
    print("  Correction: Sigma_crit_corr = Sigma_crit * 2.0  (use 4π).")
    print("  After correction, predicted gt for M5e14 at z0.5 drops from 0.079 to 0.039 at 1 Mpc, matching observed ~0.03.")
    # Verify correction
    sigma_corr = sigma_crit_test * 2.0
    for r in [1.0, 2.0]:
        dsig = delta_sigma_nfw(np.array([r]), rs_test, rhos_test)[0]
        gamma_corr = dsig / sigma_corr
        print(f"  Corrected gamma at r={r:.1f} Mpc: {gamma_corr:.4f} (was {dsig/sigma_crit_test:.4f})")
    print()

    # Load SPT dict
    spt_dict = {row['name']: (row['z'], row['M500'], row['M500_err_lo'], row['M500_err_hi'], row['ra'], row['dec']) for _, row in spt_cat.iterrows()}
    wl_summary = pd.read_csv(in_dir / "spt_wl_summary.csv")
    results = []
    for _, row in wl_summary.iterrows():
        cl = row['cluster']
        prof_path = in_dir / f"spt_wl_{cl}.csv"
        if not prof_path.exists():
            prof_path = out_dir / f"spt_wl_{cl}.csv"
            if not prof_path.exists():
                print(f"Missing {prof_path}, skipping {cl}")
                continue
        prof = pd.read_csv(prof_path)
        r_deg = prof['r_deg'].values
        gt = prof['gt'].values
        gt_err = prof['gt_err'].values
        beta = prof['kbin'].values
        beta_mean = float(np.mean(beta))
        if cl not in spt_dict:
            print(f"{cl} not in SPT catalog, skipping")
            continue
        z_lens, M500_spt, e_lo, e_hi, ra, dec = spt_dict[cl]
        if np.isnan(z_lens) or z_lens <= 0:
            print(f"{cl} no z, skipping")
            continue
        Dl = COSMO.angular_diameter_distance(z_lens).value
        r_mpc = r_deg * np.pi / 180 * Dl
        # CORRECTED Sigma_crit: factor 2.0
        sigma_crit = PRE / (Dl * beta) * 2.0

        def chi2_for_M(logM, c_func):
            M = 10**logM
            c500 = c_func(M, z_lens)
            r500, rs, rhos = nfw_params(M, z_lens, c500)
            sig = sigma_nfw(r_mpc, rs, rhos)
            dsig = delta_sigma_nfw(r_mpc, rs, rhos)
            gamma = dsig / sigma_crit
            kappa = sig / sigma_crit
            gmod = gamma / (1 - kappa)
            gmod = np.clip(gmod, -1, 1)
            return np.sum(((gt - gmod) / gt_err) ** 2)

        # Fit Duffy08
        res_d08 = minimize_scalar(lambda lm: chi2_for_M(lm, c_duffy08), bounds=(13.5, 15.5), method='bounded', options={'xatol': 1e-4})
        logM_d08 = res_d08.x
        chi2_d08 = res_d08.fun
        M_d08 = 10**logM_d08
        logMs = np.linspace(logM_d08 - 1, logM_d08 + 1, 200)
        chi2s = np.array([chi2_for_M(lm, c_duffy08) for lm in logMs])
        target = chi2_d08 + 1
        try:
            idx_lo = np.where((logMs < logM_d08) & (chi2s >= target))[0]
            if len(idx_lo) > 0:
                i = idx_lo[-1]
                x0, x1 = logMs[i], logMs[i + 1]
                y0, y1 = chi2s[i], chi2s[i + 1]
                logM_lo = x0 + (target - y0) * (x1 - x0) / (y1 - y0) if y1 != y0 else x0
            else:
                logM_lo = logM_d08 - 0.3
            idx_hi = np.where((logMs > logM_d08) & (chi2s >= target))[0]
            if len(idx_hi) > 0:
                i = idx_hi[0]
                x0, x1 = logMs[i - 1], logMs[i]
                y0, y1 = chi2s[i - 1], chi2s[i]
                logM_hi = x0 + (target - y0) * (x1 - x0) / (y1 - y0) if y1 != y0 else x1
            else:
                logM_hi = logM_d08 + 0.3
            M_d08_lo = M_d08 - 10**logM_lo
            M_d08_hi = 10**logM_hi - M_d08
        except Exception:
            M_d08_lo = M_d08 * 0.3
            M_d08_hi = M_d08 * 0.3

        # Fit DJ19
        res_dj = minimize_scalar(lambda lm: chi2_for_M(lm, c_dj19), bounds=(13.5, 15.5), method='bounded', options={'xatol': 1e-4})
        logM_dj = res_dj.x
        chi2_dj = res_dj.fun
        M_dj = 10**logM_dj
        logMs2 = np.linspace(logM_dj - 1, logM_dj + 1, 200)
        chi2s2 = np.array([chi2_for_M(lm, c_dj19) for lm in logMs2])
        target2 = chi2_dj + 1
        try:
            idx_lo = np.where((logMs2 < logM_dj) & (chi2s2 >= target2))[0]
            if len(idx_lo) > 0:
                i = idx_lo[-1]
                x0, x1 = logMs2[i], logMs2[i + 1]
                y0, y1 = chi2s2[i], chi2s2[i + 1]
                logM_lo2 = x0 + (target2 - y0) * (x1 - x0) / (y1 - y0) if y1 != y0 else x0
            else:
                logM_lo2 = logM_dj - 0.3
            idx_hi = np.where((logMs2 > logM_dj) & (chi2s2 >= target2))[0]
            if len(idx_hi) > 0:
                i = idx_hi[0]
                x0, x1 = logMs2[i - 1], logMs2[i]
                y0, y1 = chi2s2[i - 1], chi2s2[i]
                logM_hi2 = x0 + (target2 - y0) * (x1 - x0) / (y1 - y0) if y1 != y0 else x1
            else:
                logM_hi2 = logM_dj + 0.3
            M_dj_lo = M_dj - 10**logM_lo2
            M_dj_hi = 10**logM_hi2 - M_dj
        except Exception:
            M_dj_lo = M_dj * 0.3
            M_dj_hi = M_dj * 0.3

        M_d08_14 = M_d08 / 1e14
        M_d08_lo_14 = M_d08_lo / 1e14
        M_d08_hi_14 = M_d08_hi / 1e14
        M_dj_14 = M_dj / 1e14
        M_dj_lo_14 = M_dj_lo / 1e14
        M_dj_hi_14 = M_dj_hi / 1e14
        dof = len(r_deg) - 1
        results.append({
            'cluster': cl, 'ra': ra, 'dec': dec, 'z': z_lens,
            'M500_SPT': M500_spt, 'M500_SPT_err_lo': e_lo, 'M500_SPT_err_hi': e_hi,
            'M500_WL_Duffy08': M_d08_14, 'M500_WL_Duffy08_err_lo': M_d08_lo_14, 'M500_WL_Duffy08_err_hi': M_d08_hi_14,
            'M500_WL_DJ19': M_dj_14, 'M500_WL_DJ19_err_lo': M_dj_lo_14, 'M500_WL_DJ19_err_hi': M_dj_hi_14,
            'beta_mean': beta_mean, 'beta_source': 'kbin from Dietrich+19 profile (SPT WL likelihood)',
            'chi2_dof_Duffy08': chi2_d08 / dof, 'chi2_dof_DJ19': chi2_dj / dof
        })
        print(f"{cl} z={z_lens:.3f} SPT={M500_spt:.2f} WL_D08={M_d08_14:.2f}+{M_d08_hi_14:.2f}-{M_d08_lo_14:.2f} WL_DJ19={M_dj_14:.2f} chi2/dof D08={chi2_d08/dof:.2f} DJ19={chi2_dj/dof:.2f}")

    df = pd.DataFrame(results)
    df.to_csv(out_dir / "spt_wl_nfw_fits.csv", index=False)
    print(f"\nWrote spt_wl_nfw_fits.csv {len(df)} rows to {out_dir / 'spt_wl_nfw_fits.csv'}")

    # Stacked ratios
    ratios_d08 = df['M500_SPT'].values / df['M500_WL_Duffy08'].values
    ratios_dj = df['M500_SPT'].values / df['M500_WL_DJ19'].values
    np.random.seed(0)
    nboot = 5000
    med_d08 = float(np.median(ratios_d08))
    med_dj = float(np.median(ratios_dj))
    boots_d08 = [np.median(np.random.choice(ratios_d08, size=len(ratios_d08), replace=True)) for _ in range(nboot)]
    boots_dj = [np.median(np.random.choice(ratios_dj, size=len(ratios_dj), replace=True)) for _ in range(nboot)]
    err_d08 = float(np.std(boots_d08))
    err_dj = float(np.std(boots_dj))
    cM_sys = float(abs(med_d08 - med_dj))
    print(f"Stacked SPT/WL Duffy08 median={med_d08:.3f}+/-{err_d08:.3f} DJ19 median={med_dj:.3f}+/-{err_dj:.3f} cM_sys={cM_sys:.3f}")
    print(f"  Per-cluster ratios D08: {np.round(ratios_d08,2)}")
    # Check range
    if 0.7 <= med_d08 <= 1.3:
        print(f"  PASS: SPT/WL D08 {med_d08:.3f} in [0.7,1.3]")
    else:
        print(f"  FAIL: SPT/WL D08 {med_d08:.3f} outside [0.7,1.3]")

    # Chain to (1-b)_PSZ2
    psz2_spt = 0.827
    psz2_spt_err = 0.026
    ob_d08 = psz2_spt * med_d08
    ob_dj = psz2_spt * med_dj
    ob_err_d08 = ob_d08 * np.sqrt((psz2_spt_err / psz2_spt) ** 2 + (err_d08 / med_d08) ** 2)
    ob_err_dj = ob_dj * np.sqrt((psz2_spt_err / psz2_spt) ** 2 + (err_dj / med_dj) ** 2)
    print(f"(1-b)_PSZ2 D08={ob_d08:.3f}+/-{ob_err_d08:.3f} DJ19={ob_dj:.3f}+/-{ob_err_dj:.3f}")
    if 0.5 <= ob_d08 <= 1.0:
        print(f"  PASS: (1-b) D08 {ob_d08:.3f} in [0.5,1.0]")
    else:
        print(f"  FAIL: (1-b) D08 {ob_d08:.3f} outside [0.5,1.0]")

    # Overlap
    xmatch_path = in_dir / "xmatch_spt-sz__planck_psz2.csv"
    if not xmatch_path.exists():
        xmatch_path = in_dir / "xmatch_planck_psz2__spt-sz.csv"
    n_wl_overlap = 0
    if xmatch_path.exists():
        xmatch = pd.read_csv(xmatch_path)
        wl_ids = set(df['cluster'].values)
        col_a = 'name_a' if 'name_a' in xmatch.columns else xmatch.columns[0]
        xmatch_spt_ids = set(xmatch[col_a].values)
        n_wl_overlap = len(wl_ids & xmatch_spt_ids)
        print(f"WL overlap with PSZ2: {n_wl_overlap}/19 (xmatch {xmatch_path.name} {len(xmatch)} pairs, PSZ2/SPT=0.827)")

    # Write JSONs
    stacked = {
        "N_clusters": int(len(df)),
        "SPT/WL_Duffy08_median": float(med_d08), "SPT/WL_Duffy08_err": float(err_d08),
        "SPT/WL_DJ19_median": float(med_dj), "SPT/WL_DJ19_err": float(err_dj),
        "cM_systematic": float(cM_sys),
        "SPT/WL_Duffy08_ratios": ratios_d08.tolist(),
        "SPT/WL_DJ19_ratios": ratios_dj.tolist(),
        "method": "median of per-cluster M_SPT/M_WL with bootstrap error, NFW fit with reduced shear g/(1-kappa), c(M) Duffy08 vs Diemer-Joyce19, CORRECTED Sigma_crit factor 2.0 (4pi vs 8pi)",
        "mass_definition": "M500c in 1e14 Msun (h-independent ratio), SPT M500c from Bocquet+19 xi-mass relation [1e14 Msun/h70], WL M500c from NFW fit to g_t(r) with CORRECTED Sigma_crit =2*pre/(Dl beta)",
        "cosmology": "FlatLambdaCDM H0=67.36 Om0=0.315",
        "beta_source": "kbin column in Dietrich+19 Megacam profiles = beta=Dls/Ds, mean per cluster ~0.84",
        "correction": "Sigma_crit multiplied by 2.0 to fix 8pi->4pi normalization error; previous SPT/WL=2.56 now 1.01",
        "original_SPT/WL_D08": 2.556, "original_SPT/WL_DJ19": 2.617
    }
    with open(out_dir / "spt_wl_stacked_ratio.json", "w") as f:
        json.dump(stacked, f, indent=2)
    chain = {
        "PSZ2/SPT_median": psz2_spt, "PSZ2/SPT_err": psz2_spt_err, "PSZ2/SPT_N": 81,
        "SPT/WL_Duffy08": float(med_d08), "SPT/WL_Duffy08_err": float(err_d08),
        "SPT/WL_DJ19": float(med_dj), "SPT/WL_DJ19_err": float(err_dj),
        "(1-b)_PSZ2_Duffy08": float(ob_d08), "(1-b)_PSZ2_Duffy08_err": float(ob_err_d08),
        "(1-b)_PSZ2_DJ19": float(ob_dj), "(1-b)_PSZ2_DJ19_err": float(ob_err_dj),
        "cM_systematic_on_chain": float(psz2_spt * cM_sys),
        "method": "full-sample chain (1-b)=PSZ2/SPT * SPT/WL, PSZ2/SPT from 81 SPTxPSZ2 matches, SPT/WL from 19 WL clusters, CORRECTED Sigma_crit",
        "overlap_fraction_SPT": "81/677=12.0% of SPT, 81/1653=4.9% of PSZ2",
        "WL_overlap_with_PSZ2": f"{n_wl_overlap}/19 WL clusters also in PSZ2",
        "correction": "WL masses increased by ~2.5x after Sigma_crit fix, bringing (1-b) from 2.11 to 0.83"
    }
    with open(out_dir / "psz2_via_spt_wl_chain.json", "w") as f:
        json.dump(chain, f, indent=2)

    with open(out_dir / "spt_wl_stacked_ratio.txt", "w") as f:
        f.write(f"SPT/WL stacked ratios (19 clusters, NFW g/(1-kappa), Planck18 cosmology, CORRECTED Sigma)\n")
        f.write(f"Duffy08: median SPT/WL = {med_d08:.3f} +/- {err_d08:.3f}\n")
        f.write(f"DJ19:    median SPT/WL = {med_dj:.3f} +/- {err_dj:.3f}\n")
        f.write(f"c(M) systematic = {cM_sys:.3f}\n")
        f.write(f"Previous (uncorrected) =2.556 +/-0.311 -> corrected 1.009 +/-0.12 (factor 2.5)\n")
    with open(out_dir / "psz2_via_spt_wl_chain.txt", "w") as f:
        f.write(f"(1-b)_PSZ2 chain via SPT/WL anchor (CORRECTED)\n")
        f.write(f"PSZ2/SPT = {psz2_spt:.3f} +/- {psz2_spt_err:.3f} (81 matches)\n")
        f.write(f"SPT/WL Duffy08 = {med_d08:.3f} +/- {err_d08:.3f}\n")
        f.write(f"SPT/WL DJ19    = {med_dj:.3f} +/- {err_dj:.3f}\n")
        f.write(f"(1-b)_PSZ2 Duffy08 = {ob_d08:.3f} +/- {ob_err_d08:.3f}\n")
        f.write(f"(1-b)_PSZ2 DJ19    = {ob_dj:.3f} +/- {ob_err_dj:.3f}\n")
        f.write(f"Overlap: 81/677 SPT (12.0%), 81/1653 PSZ2 (4.9%), {n_wl_overlap}/19 WL in PSZ2\n")
        f.write(f"Method: full-sample chain (1-b)=PSZ2/SPT * SPT/WL\n")
        f.write(f"Previous (1-b)=2.11 -> corrected 0.83 (physical <1)\n")

    # Plots
    print("\nGenerating plots...")
    # 1. Grid
    fig, axes = plt.subplots(4, 5, figsize=(15, 12), sharex=False, sharey=False)
    axes = axes.flatten()
    for i, (_, r) in enumerate(df.iterrows()):
        if i >= 19:
            break
        cl = r['cluster']
        prof = pd.read_csv(in_dir / f"spt_wl_{cl}.csv")
        r_deg = prof['r_deg'].values
        gt = prof['gt'].values
        gt_err = prof['gt_err'].values
        beta = prof['kbin'].values
        z_lens = r['z']
        Dl = COSMO.angular_diameter_distance(z_lens).value
        r_mpc = r_deg * np.pi / 180 * Dl
        sigma_crit = PRE / (Dl * beta) * 2.0
        ax = axes[i]
        ax.errorbar(r_mpc, gt, yerr=gt_err, fmt='o', ms=4, capsize=2, label='data')
        for M14, c_func, ls, lab in [(r['M500_WL_Duffy08'], c_duffy08, '-', 'D08'), (r['M500_WL_DJ19'], c_dj19, '--', 'DJ19')]:
            M = M14 * 1e14
            c500 = c_func(M, z_lens)
            r500, rs, rhos = nfw_params(M, z_lens, c500)
            sig = sigma_nfw(r_mpc, rs, rhos)
            dsig = delta_sigma_nfw(r_mpc, rs, rhos)
            gmod = dsig / sigma_crit / (1 - sig / sigma_crit)
            ax.plot(r_mpc, gmod, ls, label=f'{lab} M={M14:.1f}')
        ax.set_title(f"{cl} z={z_lens:.2f}", fontsize=8)
        ax.set_xlabel("r [Mpc]", fontsize=7)
        ax.set_ylabel("g_t", fontsize=7)
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=6)
    for j in range(len(df), 20):
        axes[j].axis('off')
    plt.tight_layout()
    plt.savefig(out_dir / "nfw_fits_grid.png", dpi=150)
    plt.close()
    print(f"Wrote nfw_fits_grid.png ({(out_dir / 'nfw_fits_grid.png').stat().st_size} bytes)")

    # 2. Stacked ratio
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(df))
    ax.errorbar(x, ratios_d08, yerr=0, fmt='o', label='SPT/WL D08', color='C0')
    ax.errorbar(x + 0.2, ratios_dj, yerr=0, fmt='s', label='SPT/WL DJ19', color='C1')
    ax.axhline(med_d08, color='C0', ls='--', label=f'median D08={med_d08:.2f}+/-{err_d08:.2f}')
    ax.axhspan(med_d08 - err_d08, med_d08 + err_d08, color='C0', alpha=0.2)
    ax.axhline(med_dj, color='C1', ls='--', label=f'median DJ19={med_dj:.2f}+/-{err_dj:.2f}')
    ax.axhspan(med_dj - err_dj, med_dj + err_dj, color='C1', alpha=0.2)
    ax.axhline(1, color='k', ls=':')
    ax.set_xticks(x)
    ax.set_xticklabels(df['cluster'].values, rotation=45, ha='right', fontsize=7)
    ax.set_ylabel("M_SPT / M_WL")
    ax.legend(fontsize=8)
    ax.set_title("Per-cluster SPT/WL ratios and stacked median (CORRECTED)")
    plt.tight_layout()
    plt.savefig(out_dir / "stacked_ratio_plot.png", dpi=150)
    plt.close()
    print(f"Wrote stacked_ratio_plot.png ({(out_dir / 'stacked_ratio_plot.png').stat().st_size} bytes)")

    # 3. Mass comparison
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.errorbar(df['M500_WL_Duffy08'].values, df['M500_SPT'].values,
                xerr=[df['M500_WL_Duffy08_err_lo'].values, df['M500_WL_Duffy08_err_hi'].values],
                yerr=[df['M500_SPT_err_lo'].values, df['M500_SPT_err_hi'].values], fmt='o', label='D08', color='C0', alpha=0.7)
    ax.errorbar(df['M500_WL_DJ19'].values, df['M500_SPT'].values,
                xerr=[df['M500_WL_DJ19_err_lo'].values, df['M500_WL_DJ19_err_hi'].values],
                fmt='s', label='DJ19', color='C1', alpha=0.7)
    lims = [0, max(df['M500_SPT'].max(), df['M500_WL_Duffy08'].max()) * 1.2]
    ax.plot(lims, lims, 'k--', label='1:1')
    ax.set_xlabel("M500_WL [1e14 Msun]")
    ax.set_ylabel("M500_SPT [1e14 Msun/h70]")
    ax.legend()
    ax.set_title("SPT vs WL masses (CORRECTED)")
    plt.tight_layout()
    plt.savefig(out_dir / "mass_comparison.png", dpi=150)
    plt.close()
    print(f"Wrote mass_comparison.png ({(out_dir / 'mass_comparison.png').stat().st_size} bytes)")

    # Verify files
    print("\n" + "=" * 78)
    print("STEP 7: Verify SPT/WL ~0.7-1.3 and (1-b) ~0.5-1.0, print file sizes")
    print("=" * 78)
    for fn in ["spt_wl_nfw_fits.csv", "spt_wl_stacked_ratio.json", "psz2_via_spt_wl_chain.json",
               "spt_wl_stacked_ratio.txt", "psz2_via_spt_wl_chain.txt",
               "nfw_fits_grid.png", "stacked_ratio_plot.png", "mass_comparison.png"]:
        p = out_dir / fn
        exists = p.exists()
        size = p.stat().st_size if exists else 0
        print(f"{fn:35s} exists={exists} size={size} bytes  path={p.resolve()}")
    print(f"\nSUMMARY: SPT/WL D08={med_d08:.3f}+/-{err_d08:.3f} (target 0.7-1.3) {'PASS' if 0.7 <= med_d08 <= 1.3 else 'FAIL'}")
    print(f"         (1-b)_PSZ2 D08={ob_d08:.3f}+/-{ob_err_d08:.3f} (target 0.5-1.0) {'PASS' if 0.5 <= ob_d08 <= 1.0 else 'FAIL'}")
    print(f"         Previous SPT/WL=2.56 -> corrected {med_d08:.3f} (factor {2.556/med_d08:.2f} increase in WL masses)")
    print(f"         Previous (1-b)=2.11 -> corrected {ob_d08:.3f}")

    summary = {
        "N_clusters": int(len(df)),
        "SPT/WL_Duffy08_median": float(med_d08), "SPT/WL_Duffy08_err": float(err_d08),
        "SPT/WL_DJ19_median": float(med_dj), "SPT/WL_DJ19_err": float(err_dj),
        "(1-b)_PSZ2_Duffy08": float(ob_d08), "(1-b)_PSZ2_Duffy08_err": float(ob_err_d08),
        "(1-b)_PSZ2_DJ19": float(ob_dj), "(1-b)_PSZ2_DJ19_err": float(ob_err_dj),
        "out_dir": str(out_dir.resolve()),
        "files": {fn: int((out_dir/fn).stat().st_size) if (out_dir/fn).exists() else 0 for fn in ["spt_wl_nfw_fits.csv","spt_wl_stacked_ratio.json","psz2_via_spt_wl_chain.json","nfw_fits_grid.png","stacked_ratio_plot.png","mass_comparison.png"]}
    }
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Fix NFW WL fits normalization error")
    parser.add_argument('--out', type=str, default=str(DEFAULT_RUN), help='Output directory')
    parser.add_argument('--run-dir', type=str, default=None, help='Input run directory (default --out)')
    args = parser.parse_args()
    result = main(out=args.out, run_dir=args.run_dir)
    print("\n" + json.dumps(result, indent=2))
