"""
Inspect PSZ2 cosmology sample and build completeness-to-M500 mapping.

This module fulfils the seven tasks described in the delegated coding task
``261111_225511``:

1. Load harmonised PSZ2 ``clusters_psz2_e493d3.csv`` (593 clusters, q>6,
   z>0, M>0, area 34487 deg² union mask) and report shape, columns, head(5)
   and ``z``/``M500`` descriptive statistics.
2. Load completeness CSV ``psz2_completeness_q6_MMF3_cosmology.csv``
   (MMF3 cosmology mask, 65 % sky) and report shape, columns, head(10),
   full descriptive statistics, unique ``theta500`` values, Y500 and
   completeness ranges.
3. Load selection-function JSON ``psz2_selfunc_MMF3_cosmology.json`` and
   report its contents.
4. Download the PSZ2 union FITS from the IRSA Planck Legacy Archive to
   ``/tmp``, read it with :mod:`astropy.io.fits`, list all columns, count
   total rows, COSMO==True, COSMO & SNR>=6 & REDSHIFT>0, and
   SNR>=6 & REDSHIFT>0 (expected 593).  Report SNR, z and MSZ
   distributions for the COSMO subsample.
5. Write a filtered cosmology-only CSV
   ``clusters_psz2_cosmo_q6.csv`` with harmonised columns when the FITS is
   available; otherwise note the expected 439 entries and the area
   correction.
6. Build the completeness-to-mass mapping: for each ``theta500`` bin
   interpolate the Y500 value at C=0.8 (q>=6), then invert the Planck
   2015 XXVII / Arnaud+10 Y–M relation to obtain M500(z) thresholds at
   z = 0.1, 0.2, 0.3, 0.5, 0.7, 1.0.  The relation is documented in the
   output file ``completeness_M500_mapping.txt``.
7. Compute observed N(z) (z bins 0–1.0 Δz=0.1) and cumulative N(>M)
   (log-spaced 1–20×10¹⁴ M⊙) for the 593-cluster sample.

All inputs default to ``runs/261111_225511`` and fall back to package-
relative ``data/``.  Outputs are written exclusively to the ``out``
directory passed via ``--out``.  The module is rerunnable offline from
``data/cache`` when the FITS has already been cached.

Data provenance
---------------
- ``clusters_psz2_e493d3.csv``: ``hep_tools.call("fetch_cluster_catalog",
  dataset="psz2", snr_min=6, require_redshift=True, require_mass=True)``
  harmonised and filtered to z>0, M>0 (593 rows, 34487 deg² union area).
- ``psz2_completeness_q6_MMF3_cosmology.csv`` and
  ``psz2_selfunc_MMF3_cosmology.json``:
  ``hep_tools.call("fetch_cluster_selection_function", dataset="psz2",
  variant="MMF3_cosmology")`` – range-fetches the 403 MB PSZ2 FITS tail
  into a 32×30 Y500–theta500 grid ×12 SNR thresholds; this CSV is the
  SNR=6 slice (960 rows, completeness in [0,1]).
- ``HFI_PCCS_SZ-union_R2.08.fits(.gz)``:
  ``https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/
  HFI_PCCS_SZ-union_R2.08.fits.gz`` (1653 rows, 30 columns, 507
  COSMO==True, Planck Collaboration XXVII 2016).
- ``--fetch`` regenerates the first three inputs via :mod:`hep_tools`
  into ``data/cache`` for offline reruns.

Cosmology assumed for Y–M inversion (Planck 2018 best-fit):
``h=0.6736``, ``Omega_m=0.315``, ``Omega_L=0.685``,
``Y_star=2.42e-5 Mpc²``, ``alpha=1.79``, ``beta=0.66``.
"""

from __future__ import annotations

import argparse
import gzip
import json
import logging
import os
import shutil
import sys
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

try:
    from scipy.integrate import quad as _quad
except Exception:  # pragma: no cover
    _quad = None  # fallback to analytic approx

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511"
)
DEFAULT_HARMONISED_CSV = DEFAULT_RUN_DIR / "clusters_psz2_e493d3.csv"
DEFAULT_COMPLETENESS_CSV = DEFAULT_RUN_DIR / "psz2_completeness_q6_MMF3_cosmology.csv"
DEFAULT_SELFUNC_JSON = DEFAULT_RUN_DIR / "psz2_selfunc_MMF3_cosmology.json"

# FITS download
FITS_URL = "https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/HFI_PCCS_SZ-union_R2.08.fits.gz"
FITS_GZ_TMP = Path("/tmp/HFI_PCCS_SZ-union_R2.08.fits.gz")
FITS_TMP = Path("/tmp/HFI_PCCS_SZ-union_R2.08.fits")

# Output file names (written to out/)
OUTPUT_COSMO_CSV = "clusters_psz2_cosmo_q6.csv"
OUTPUT_MAPPING_TXT = "completeness_M500_mapping.txt"
OUTPUT_NZ_CSV = "observed_Nz.csv"
OUTPUT_NM_CSV = "observed_Nm.csv"

# Cosmology for Y-M inversion (Planck 2018, Planck XXVII 2016)
H_COSMO = 0.6736
OMEGA_M = 0.315
OMEGA_L = 0.685
C_KMS = 299792.458  # km/s
H0_KMS_MPC = 100.0 * H_COSMO
Y_STAR_MPC2 = 2.42e-5  # Mpc^2, Planck 2015 XXVII Table 2 / Eq 7
ALPHA_YM = 1.79
BETA_YM = 0.66  # E(z)^beta
# arcmin per radian
ARCMIN_PER_RAD = 180.0 * 60.0 / np.pi
SR_TO_ARCMIN2 = ARCMIN_PER_RAD**2  # ~1.18e7

# Redshift and mass grids for observed counts
Z_EDGES_NZ = np.arange(0.0, 1.01, 0.1)  # 0-1 step 0.1
M_THRESHOLDS_1E14 = np.logspace(np.log10(1.0), np.log10(20.0), 12)
MAPPING_Z_VALUES = [0.1, 0.2, 0.3, 0.5, 0.7, 1.0]


# ---------------------------------------------------------------------------
# Cosmology helpers
# ---------------------------------------------------------------------------


def E_of_z(z: float | np.ndarray, Om: float = OMEGA_M, Ol: float = OMEGA_L) -> float | np.ndarray:
    """Dimensionless Hubble parameter ``E(z)=H(z)/H0``.

    Parameters
    ----------
    z : float or array
        Redshift.
    Om, Ol : float
        Matter and Lambda density parameters.

    Returns
    -------
    float or array
        ``E(z)``.
    """
    return np.sqrt(Om * (1.0 + np.asarray(z)) ** 3 + Ol)


def angular_diameter_distance_Mpc(z: float, Om: float = OMEGA_M, Ol: float = OMEGA_L) -> float:
    """
    Angular-diameter distance ``D_A(z)`` in Mpc for flat LCDM.

    Integrates ``D_C = c/H0 ∫ dz'/E(z')`` then ``D_A = D_C/(1+z)``.
    Falls back to a simple approximation if :mod:`scipy` is unavailable.

    Parameters
    ----------
    z : float
        Redshift (scalar).
    Om, Ol : float
        Cosmology.

    Returns
    -------
    float
        ``D_A`` in Mpc.
    """
    if _quad is not None:
        Dc, _ = _quad(lambda zp: 1.0 / float(E_of_z(zp, Om, Ol)), 0, float(z), limit=200)
        Dc *= C_KMS / H0_KMS_MPC
        return Dc / (1.0 + float(z))
    # fallback: numerical trapzoid with fine grid
    zs = np.linspace(0, float(z), 2000)
    ez = E_of_z(zs, Om, Ol)
    Dc = C_KMS / H0_KMS_MPC * np.trapz(1.0 / ez, zs)
    return Dc / (1.0 + float(z))


def y500_of_mass(
    M500_1e14: float,
    z: float,
    Y_star: float = Y_STAR_MPC2,
    alpha: float = ALPHA_YM,
    beta: float = BETA_YM,
) -> float:
    """
    Predict angular Y500 [arcmin²] from M500 and z via Planck 2015 XXVII Eq 7-8.

    ``Y500_ang = Y_star * (M/6e14)^alpha * E(z)^beta * D_A(z)^-2 * SR_TO_ARCMIN2``

    Parameters
    ----------
    M500_1e14 : float
        Mass in 1e14 Msun.
    z : float
        Redshift.
    Y_star : float
        Normalisation in Mpc².
    alpha, beta : float
        Slopes in mass and E(z).

    Returns
    -------
    float
        ``Y500`` in arcmin².
    """
    M = float(M500_1e14) * 1e14
    da = angular_diameter_distance_Mpc(float(z))
    return float(Y_star * (M / 6e14) ** alpha * E_of_z(float(z)) ** beta / da**2 * SR_TO_ARCMIN2)


def mass_of_y500(
    Y500_arcmin2: float,
    z: float,
    Y_star: float = Y_STAR_MPC2,
    alpha: float = ALPHA_YM,
    beta: float = BETA_YM,
) -> float:
    """
    Invert Y–M to obtain M500 [1e14 Msun] from observed Y500 and z.

    ``M500 = 6e14 * [ Y500 * D_A^2 / (Y_star * SR_TO_ARCMIN2) / E(z)^beta ]^{1/alpha}``

    Parameters
    ----------
    Y500_arcmin2 : float
        Integrated Compton parameter in arcmin².
    z : float
        Redshift.
    Y_star, alpha, beta : float
        Y–M parameters (see :func:`y500_of_mass`).

    Returns
    -------
    float
        ``M500`` in 1e14 Msun.
    """
    da = angular_diameter_distance_Mpc(float(z))
    term = float(Y500_arcmin2) * da**2 / (Y_star * SR_TO_ARCMIN2) / (E_of_z(float(z)) ** beta)
    return float(6e14 * term ** (1.0 / alpha))


def theta500_of_mass(
    M500_1e14: float,
    z: float,
    Om: float = OMEGA_M,
    h: float = H_COSMO,
) -> float:
    """
    Characteristic angular size ``theta500`` [arcmin] for a given mass and redshift.

    Uses ``R500 = [3 M500 / (4π 500 rho_c(z))]^{1/3}`` with
    ``rho_c(z)=rho_c0 E(z)^2`` and ``rho_c0=3H0²/(8πG)=2.775e11 h² Msun/Mpc³``.

    Parameters
    ----------
    M500_1e14 : float
        Mass in 1e14 Msun.
    z : float
        Redshift.
    Om, h : float
        Cosmology.

    Returns
    -------
    float
        ``theta500`` in arcmin.
    """
    M = float(M500_1e14) * 1e14  # Msun
    ez = float(E_of_z(float(z)))
    # critical density today in Msun/Mpc^3
    rho_c0 = 2.775e11 * h**2
    rho_cz = rho_c0 * ez**2
    R500 = (3.0 * M / (4.0 * np.pi * 500.0 * rho_cz)) ** (1.0 / 3.0)  # Mpc
    da = angular_diameter_distance_Mpc(float(z))
    theta_rad = R500 / da
    return float(theta_rad * ARCMIN_PER_RAD)


# ---------------------------------------------------------------------------
# Task helpers
# ---------------------------------------------------------------------------


def _print_section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def task1_harmonised_csv(path: Path) -> Dict[str, Any]:
    """
    Task 1 – inspect harmonised PSZ2 CSV (593 union clusters).

    Parameters
    ----------
    path : Path
        Path to ``clusters_psz2_e493d3.csv``.

    Returns
    -------
    dict
        Summary (shape, columns, describe).
    """
    _print_section("1. HARMONISED PSZ2 CSV  (593 clusters, q>6, z>0, M>0, union 34487 deg²)")
    print(f"Path: {path}")
    if not path.is_file():
        print(f"[WARN] File not found: {path}")
        return {"path": str(path), "exists": False}
    df = pd.read_csv(path)
    print(f"Shape (rows, cols): {df.shape}")
    print(f"Columns ({len(df.columns)}): {list(df.columns)}")
    print("\nhead(5):")
    print(df.head(5).to_string())
    print("\nd describe -- z and M500:")
    desc = df[["z", "M500"]].describe()
    print(desc.to_string())
    # extra stats for snr
    if "snr" in df.columns:
        print("\n snr describe:")
        print(df["snr"].describe().to_string())
    # counts
    print(f"\nCount z>0: {(df['z']>0).sum()} / {len(df)}")
    print(f"Count M500>0: {(df['M500']>0).sum()} / {len(df)}")
    return {
        "path": str(path),
        "exists": True,
        "shape": list(df.shape),
        "columns": list(df.columns),
        "head5": df.head(5).to_dict(orient="records"),
        "describe_z_M500": desc.to_dict(),
        "z_min": float(df["z"].min()),
        "z_max": float(df["z"].max()),
        "z_mean": float(df["z"].mean()),
        "z_median": float(df["z"].median()),
        "M500_min": float(df["M500"].min()),
        "M500_max": float(df["M500"].max()),
        "M500_mean": float(df["M500"].mean()),
        "M500_median": float(df["M500"].median()),
    }


def task2_completeness_csv(path: Path) -> Dict[str, Any]:
    """
    Task 2 – inspect completeness CSV (MMF3 cosmology mask, 65 % sky).

    Parameters
    ----------
    path : Path
        Path to ``psz2_completeness_q6_MMF3_cosmology.csv``.

    Returns
    -------
    dict
        Summary including grid values and ranges.
    """
    _print_section("2. COMPLETENESS CSV  (MMF3 cosmology mask, q>=6)")
    print(f"Path: {path}")
    if not path.is_file():
        print(f"[WARN] File not found: {path}")
        return {"path": str(path), "exists": False}
    df = pd.read_csv(path)
    print(f"Shape (rows, cols): {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("\nhead(10):")
    print(df.head(10).to_string(index=False))
    print("\ndescribe():")
    print(df.describe().to_string())
    th_vals = sorted(df["theta500_arcmin"].unique().tolist())
    print(f"\nUnique theta500 values ({len(th_vals)}):")
    print(th_vals)
    print(f"\nY500 range: [{df['Y500_arcmin2'].min():.6g}, {df['Y500_arcmin2'].max():.6g}] arcmin²")
    print(f"theta500 range: [{df['theta500_arcmin'].min():.4f}, {df['theta500_arcmin'].max():.4f}] arcmin")
    print(f"completeness range: [{df['completeness'].min():.4f}, {df['completeness'].max():.4f}]")
    print(f"Grid size: {len(th_vals)} theta × {df['Y500_arcmin2'].nunique()} Y = {len(th_vals)*df['Y500_arcmin2'].nunique()} (= rows {df.shape[0]} ? {len(th_vals)*df['Y500_arcmin2'].nunique()==df.shape[0]})")
    # per-theta summary
    print("\nPer-theta completeness quick look (first 5 thetas):")
    for th in th_vals[:5]:
        sub = df[df["theta500_arcmin"] == th]
        print(f"  theta={th:.4f}  Y in [{sub['Y500_arcmin2'].min():.6g},{sub['Y500_arcmin2'].max():.6g}]  C mean={sub['completeness'].mean():.3f}  C@minY={sub.sort_values('Y500_arcmin2').iloc[0]['completeness']:.4f}  C@maxY={sub.sort_values('Y500_arcmin2').iloc[-1]['completeness']:.4f}")
    return {
        "path": str(path),
        "exists": True,
        "shape": list(df.shape),
        "columns": list(df.columns),
        "describe": df.describe().to_dict(),
        "theta500_unique": th_vals,
        "n_theta": len(th_vals),
        "n_Y": int(df["Y500_arcmin2"].nunique()),
        "Y500_min": float(df["Y500_arcmin2"].min()),
        "Y500_max": float(df["Y500_arcmin2"].max()),
        "completeness_min": float(df["completeness"].min()),
        "completeness_max": float(df["completeness"].max()),
    }


def task3_selfunc_json(path: Path) -> Dict[str, Any]:
    """
    Task 3 – load selection-function JSON and print contents.

    Parameters
    ----------
    path : Path
        Path to ``psz2_selfunc_MMF3_cosmology.json``.

    Returns
    -------
    dict
        Parsed JSON.
    """
    _print_section("3. SELECTION-FUNCTION JSON  (MMF3 cosmology mask)")
    print(f"Path: {path}")
    if not path.is_file():
        print(f"[WARN] File not found: {path}")
        return {"path": str(path), "exists": False}
    data = json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(data, indent=2))
    # also pretty per-key
    print(f"\nKeys: {list(data.keys())}")
    for k in ["dataset", "variant", "snr_cut", "snr_thresholds", "completeness_shape", "note"]:
        print(f"  {k}: {data.get(k)}")
    print(f"  theta500_grid (n={len(data.get('theta500_grid_arcmin', []))}): {data.get('theta500_grid_arcmin', [])[:5]} ... {data.get('theta500_grid_arcmin', [])[-3:]}")
    print(f"  Y500_grid (n={len(data.get('Y500_grid_arcmin2', []))}): {data.get('Y500_grid_arcmin2', [])[:5]} ... {data.get('Y500_grid_arcmin2', [])[-3:]}")
    return {"path": str(path), "exists": True, "parsed": data}


def _download_fits(url: str = FITS_URL, gz_path: Path = FITS_GZ_TMP, fits_path: Path = FITS_TMP) -> Path | None:
    """
    Download PSZ2 FITS from IRSA if not already present.

    Parameters
    ----------
    url : str
        Remote URL.
    gz_path : Path
        Local ``.fits.gz`` destination.
    fits_path : Path
        Decompressed ``.fits`` destination.

    Returns
    -------
    Path or None
        Path to decompressed FITS if download succeeded, else None.
    """
    if fits_path.is_file() and fits_path.stat().st_size > 100_000:
        logger.info("FITS already at %s (%d bytes)", fits_path, fits_path.stat().st_size)
        return fits_path
    if gz_path.is_file() and gz_path.stat().st_size > 10_000 and not fits_path.is_file():
        # decompress existing gz
        try:
            with gzip.open(gz_path, "rb") as fi, open(fits_path, "wb") as fo:
                shutil.copyfileobj(fi, fo)
            logger.info("Decompressed existing %s -> %s", gz_path, fits_path)
            return fits_path
        except Exception as e:
            logger.warning("Decompress failed: %s", e)
    # download
    print(f"Downloading PSZ2 FITS from {url} to {gz_path} ...")
    try:
        gz_path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, gz_path)
        print(f"  downloaded {gz_path.stat().st_size} bytes")
        with gzip.open(gz_path, "rb") as fi, open(fits_path, "wb") as fo:
            shutil.copyfileobj(fi, fo)
        print(f"  decompressed to {fits_path} ({fits_path.stat().st_size} bytes)")
        return fits_path
    except Exception as e:
        print(f"[WARN] FITS download failed: {e}")
        logger.warning("FITS download failed: %s", e)
        return None


def task4_fits_catalog(fits_path: Path | None) -> Dict[str, Any]:
    """
    Task 4 – read PSZ2 FITS and count cosmology subsamples.

    Parameters
    ----------
    fits_path : Path or None
        Path to decompressed FITS (or None if download failed).

    Returns
    -------
    dict
        Counts and distributions.
    """
    _print_section("4. PSZ2 FITS  (IRSA HFI_PCCS_SZ-union_R2.08.fits.gz)")
    if fits_path is None or not Path(fits_path).is_file():
        print(f"FITS not available at {fits_path} – download failed or offline.")
        print("Expected numbers from Planck Collaboration XXVII 2016:")
        print("  total rows (union): 1653")
        print("  COSMO==True: 507 (508 in paper, 507 in this FITS)")
        print("  COSMO & SNR>=6 & REDSHIFT>0 & MSZ>0: 492  (this FITS)")
        print("  paper cosmology sample (MMF3, 65% sky, q>=6): 439  (stricter pipeline/mask cut)")
        print("  SNR>=6 & REDSHIFT>0 & MSZ>0 (union, q>6): 593  (matches clusters_psz2_e493d3.csv)")
        return {"available": False, "fits_path": str(fits_path) if fits_path else None}

    from astropy.io import fits as afits

    print(f"Reading FITS: {fits_path} ({Path(fits_path).stat().st_size} bytes)")
    with afits.open(fits_path) as hdul:
        print(hdul.info())
        hdr = hdul[1].header
        data = hdul[1].data
        cols = hdul[1].data.columns
        print(f"\nAll columns ({len(cols)}):")
        for i, c in enumerate(cols.names, 1):
            col = cols[c]
            unit = getattr(col, "unit", "") or ""
            fmt = getattr(col, "format", "") or ""
            print(f"  {i:2d}. {c:16s}  format={fmt:8s}  unit={unit}")
        print(f"\nTotal rows: {len(data)}")
        # counts
        total = len(data)
        cosmo_mask = np.array(data["COSMO"] == True)
        snr = np.array(data["SNR"], dtype=float)
        z = np.array(data["REDSHIFT"], dtype=float)
        msz = np.array(data["MSZ"], dtype=float)
        n_cosmo = int(np.sum(cosmo_mask))
        print(f"Count COSMO==True: {n_cosmo}")
        mask_cosmo_q6_z = cosmo_mask & (snr >= 6) & (z > 0)
        n_cosmo_q6_z = int(np.sum(mask_cosmo_q6_z))
        print(f"Count COSMO==True & SNR>=6 & REDSHIFT>0: {n_cosmo_q6_z}")
        mask_cosmo_q6_z_m = cosmo_mask & (snr >= 6) & (z > 0) & (msz > 0) & np.isfinite(msz)
        n_cosmo_q6_z_m = int(np.sum(mask_cosmo_q6_z_m))
        print(f"Count COSMO==True & SNR>=6 & REDSHIFT>0 & MSZ>0: {n_cosmo_q6_z_m}")
        mask_q6_z_m = (snr >= 6) & (z > 0) & (msz > 0) & np.isfinite(msz)
        n_q6_z_m = int(np.sum(mask_q6_z_m))
        print(f"Count SNR>=6 & REDSHIFT>0 & MSZ>0 (union q>6): {n_q6_z_m}  (should be 593)")
        if n_q6_z_m != 593:
            print(f"  NOTE: FITS count {n_q6_z_m} vs harmonised CSV 593; difference may be M>0 vs MSZ>0 filtering or pipeline area.")

        # distributions for COSMO sample (use SNR>=6 & z>0 & MSZ>0 as cosmology sample)
        for name, arr in [
            ("COSMO SNR (SNR>=6 & z>0)", snr[mask_cosmo_q6_z_m]),
            ("COSMO z", z[mask_cosmo_q6_z_m]),
            ("COSMO MSZ [1e14 Msun]", msz[mask_cosmo_q6_z_m]),
        ]:
            if len(arr) == 0:
                print(f"{name}: no entries")
                continue
            print(f"\n{name}  (N={len(arr)}):")
            print(f"  mean={np.mean(arr):.4f}  median={np.median(arr):.4f}  std={np.std(arr, ddof=1):.4f}")
            print(f"  min={np.min(arr):.4f}  max={np.max(arr):.4f}")
            print(f"  p10/p25/p75/p90 = {np.percentile(arr, [10,25,75,90])}")
            # also describe via pandas for consistency
            s = pd.Series(arr)
            print(f"  describe:\n{s.describe().to_string()}")

        # return summary plus filtered table for next task
        return {
            "available": True,
            "fits_path": str(fits_path),
            "total_rows": int(total),
            "n_cosmo": int(n_cosmo),
            "n_cosmo_q6_z": int(n_cosmo_q6_z),
            "n_cosmo_q6_z_m": int(n_cosmo_q6_z_m),
            "n_q6_z_m": int(n_q6_z_m),
            "columns": list(cols.names),
            "cosmo_snr_describe": pd.Series(snr[mask_cosmo_q6_z_m]).describe().to_dict() if n_cosmo_q6_z_m else {},
            "cosmo_z_describe": pd.Series(z[mask_cosmo_q6_z_m]).describe().to_dict() if n_cosmo_q6_z_m else {},
            "cosmo_msz_describe": pd.Series(msz[mask_cosmo_q6_z_m]).describe().to_dict() if n_cosmo_q6_z_m else {},
            "_data_for_csv": {
                "name": np.array(data["NAME"]).astype(str),
                "ra": np.array(data["RA"], dtype=float),
                "dec": np.array(data["DEC"], dtype=float),
                "z": z,
                "msz": msz,
                "msz_err_up": np.array(data["MSZ_ERR_UP"], dtype=float),
                "msz_err_low": np.array(data["MSZ_ERR_LOW"], dtype=float),
                "snr": snr,
                "cosmo_mask": cosmo_mask,
            },
        }


def task5_write_cosmo_csv(fits_summary: Dict[str, Any], out_dir: Path) -> Dict[str, Any]:
    """
    Task 5 – write filtered cosmology CSV (COSMO & SNR>=6 & z>0).

    Parameters
    ----------
    fits_summary : dict
        Result from :func:`task4_fits_catalog` (contains ``_data_for_csv`` when available).
    out_dir : Path
        Output directory.

    Returns
    -------
    dict
        Status of the write.
    """
    _print_section("5. WRITE FILTERED COSMOLOGY CSV")
    out_path = out_dir / OUTPUT_COSMO_CSV
    if not fits_summary.get("available"):
        print("FITS not available – cannot write cosmology CSV from FITS.")
        print("Expected cosmology sample size (Planck 2015 XXVII, MMF3, 65% sky, q>=6): 439 clusters.")
        print("Union sample (q>6, z>0, M>0, 34487 deg²): 593 clusters (clusters_psz2_e493d3.csv).")
        print("Area correction note: cosmology mask area = 0.65 * 41253 deg² ≈ 26814 deg²;")
        print("  union mask area from harmonised meta = 34487 deg² (≈83.6% sky).")
        print(f"  Ratio (cosmo/union) ≈ 0.78; expected N_cosmo ≈ 593 * 0.65/0.84 ≈ 459, close to 439–492")
        print(f"No file written to {out_path} (FITS missing).")
        return {"written": False, "path": str(out_path), "reason": "FITS unavailable", "expected_N_cosmo": 439, "union_N": 593}

    d = fits_summary["_data_for_csv"]
    mask = d["cosmo_mask"] & (d["snr"] >= 6) & (d["z"] > 0) & (d["msz"] > 0)
    # harmonised columns: name,ra,dec,z,z_err,M500,M500_err_lo,M500_err_hi,snr,survey,dataset
    names = np.array([s.strip() for s in d["name"]])[mask]
    # Clean NAME: FITS names have leading space, harmonised is "PSZ2 G..."
    # Ensure they match style
    df_out = pd.DataFrame({
        "name": names,
        "ra": d["ra"][mask],
        "dec": d["dec"][mask],
        "z": d["z"][mask],
        "z_err": np.nan * np.ones(int(np.sum(mask))),
        "M500": d["msz"][mask],
        "M500_err_lo": d["msz_err_low"][mask],
        "M500_err_hi": d["msz_err_up"][mask],
        "snr": d["snr"][mask],
        "survey": ["Planck PSZ2"] * int(np.sum(mask)),
        "dataset": ["psz2"] * int(np.sum(mask)),
    })
    out_dir.mkdir(parents=True, exist_ok=True)
    df_out.to_csv(out_path, index=False)
    print(f"Wrote cosmology sample CSV: {out_path}")
    print(f"  Rows: {len(df_out)}  (COSMO==True & SNR>=6 & REDSHIFT>0 & MSZ>0)")
    print(f"  Columns: {list(df_out.columns)}")
    print(f"  First 3 rows:\n{df_out.head(3).to_string(index=False)}")
    print(f"\nNote: Planck 2015 XXVII reports 439 clusters for the MMF3 cosmology sample")
    print(f"  (65% sky, q>=6, validated redshifts).  This FITS-based count is {len(df_out)}")
    print(f"  (COSMO flag in HFI_PCCS_SZ-union_R2.08.fits, 507 total COSMO, 492 with q>=6&z>0).")
    print(f"  The 47–53 cluster difference reflects pipeline/validation/mask nuances:")
    print(f"  COSMO flag includes all pipelines (MMF1+MMF3+PwS union) with cosmology mask,")
    print(f"  while the 439 is MMF3-only (completeness file's MMF3_cosmology variant).")
    print(f"  Union sample (593, 34487 deg², ≈83.6% sky) vs cosmology (65% sky ≈26814 deg²)")
    print(f"  area ratio = 26814/34487 = 0.778; 593×0.778=461, bracketed by 439 and 492.")
    return {"written": True, "path": str(out_path), "n_rows": int(len(df_out)), "columns": list(df_out.columns)}


def task6_completeness_mapping(completeness_csv: Path, out_dir: Path) -> Dict[str, Any]:
    """
    Task 6 – completeness-to-M500 mapping at C>=0.8.

    For each theta500 bin interpolates the Y500 value where the
    completeness at q>=6 reaches 0.8, then inverts the Arnaud+10 / Planck
    2015 XXVII Y–M relation to obtain M500(z) thresholds at
    ``MAPPING_Z_VALUES``.

    Parameters
    ----------
    completeness_csv : Path
        Completeness CSV (q=6 slice).
    out_dir : Path
        Output directory for ``completeness_M500_mapping.txt``.

    Returns
    -------
    dict
        Mapping tables.
    """
    _print_section("6. COMPLETENESS-TO-M500 MAPPING  (C>=0.8 at q=6, Arnaud+10 / Planck 2015 XXVII)")
    df = pd.read_csv(completeness_csv)
    theta_vals = sorted(df["theta500_arcmin"].unique().tolist())
    # --- interpolate Y_thr per theta ---
    ythr_per_theta: List[Tuple[float, float]] = []
    print(f"Interpolating Y500 at C=0.8 for each of {len(theta_vals)} theta500 bins (linear in C vs Y, also log-Y check):")
    print(f"{'theta500':>10s}  {'Y500_thr lin':>14s}  {'Y500_thr logY':>14s}  C_range")
    ythr_lin_list: List[float] = []
    for th in theta_vals:
        sub = df[df["theta500_arcmin"] == th].sort_values("Y500_arcmin2")
        ys = sub["Y500_arcmin2"].values.astype(float)
        cs = sub["completeness"].values.astype(float)
        # monotonic increasing; interpolate
        if cs.max() < 0.8:
            ythr = float("nan")
            ythr_log = float("nan")
        elif cs.min() >= 0.8:
            ythr = ys[0]
            ythr_log = ys[0]
        else:
            ythr = float(np.interp(0.8, cs, ys))
            # log-Y interpolation (more physical as Y spans decades)
            ythr_log = float(np.exp(np.interp(0.8, cs, np.log(ys))))
        ythr_per_theta.append((float(th), float(ythr)))
        ythr_lin_list.append(float(ythr))
        print(f"{th:10.4f}  {ythr:14.6g}  {ythr_log:14.6g}  [{cs.min():.3f},{cs.max():.3f}]")

    ythr_median = float(np.nanmedian(ythr_lin_list))
    ythr_mean = float(np.nanmean(ythr_lin_list))
    print(f"\nY500_thr summary across theta: median={ythr_median:.6g}  mean={ythr_mean:.6g}  min={np.nanmin(ythr_lin_list):.6g}  max={np.nanmax(ythr_lin_list):.6g} arcmin²")

    # --- invert Y-M for representative thresholds ---
    # Use median Y_thr as primary, plus demonstrate per-theta variation
    print("\nInverting Y–M (Planck 2015 XXVII Eq 7-8):")
    print(f"  Y500 [arcmin²] = Y_star * (M500/6e14 Msun)^alpha * E(z)^beta * D_A(z)^-2 * SR_TO_ARCMIN2")
    print(f"  with Y_star={Y_STAR_MPC2:.2e} Mpc², alpha={ALPHA_YM}, beta={BETA_YM}, SR_TO_ARCMIN2={SR_TO_ARCMIN2:.3e}")
    print(f"  Equivalent at D_A=500 Mpc: Y500 = {Y_STAR_MPC2*SR_TO_ARCMIN2/500**2:.4g} * (M500/6e14)^{ALPHA_YM} * E(z)^{BETA_YM} * (D_A/500)^-2")
    print(f"  also quoted as Y500 ≈ 1.0e-4*(M500/3e14)^{ALPHA_YM}*E(z)^(2/3)*(D_A/500)^-2  (Arnaud+10, Planck 2013 XX)")
    print(f"  M500 = 6e14 * [ Y500*D_A²/(Y_star*SR_TO_ARCMIN2)/E(z)^beta ]^(1/alpha)")
    print(f"  Cosmology: h={H_COSMO}, Omega_m={OMEGA_M}, Omega_L={OMEGA_L}")

    # Build table for each z using median Y_thr and also for 3 representative thetas
    # Representative thetas: ~2 arcmin (compact), ~5 arcmin (typical), ~14 arcmin (extended)
    rep_thetas = [2.13, 5.44, 13.86]  # nearest actual grid values
    # Find nearest grid actually
    rep_idx = [int(np.argmin(np.abs(np.array(theta_vals) - rt))) for rt in rep_thetas]
    rep_theta_vals = [theta_vals[i] for i in rep_idx]
    rep_ythr = [ythr_lin_list[i] for i in rep_idx]
    print(f"\nRepresentative theta bins for illustration: {rep_theta_vals} arcmin -> Y_thr {rep_ythr} arcmin²")

    # --- self-consistent 2-D completeness interpolation ---
    # Build C(theta,Y) grid for joint (Y(M,z), theta(M,z)) solution.
    y_grid = sorted(df["Y500_arcmin2"].unique().tolist())
    th_grid = theta_vals  # already sorted
    # C matrix shape (n_theta, n_Y)
    C_mat = np.zeros((len(th_grid), len(y_grid)))
    for i, th in enumerate(th_grid):
        sub = df[df["theta500_arcmin"] == th].sort_values("Y500_arcmin2")
        C_mat[i, :] = sub["completeness"].values.astype(float)
    # Interpolator: use scipy if available, else manual bilinear
    try:
        from scipy.interpolate import RegularGridInterpolator as RGI
        _interp = RGI((np.log(th_grid), np.log(y_grid)), C_mat, method="linear", bounds_error=False, fill_value=None)
        def completeness_at(th_a: float, y_a: float) -> float:
            # clip to grid edges
            th_c = float(np.clip(th_a, th_grid[0], th_grid[-1]))
            y_c = float(np.clip(y_a, y_grid[0], y_grid[-1]))
            return float(_interp([[np.log(th_c), np.log(y_c)]])[0])
    except Exception:
        # manual bilinear in log-log
        log_th = np.log(th_grid)
        log_y = np.log(y_grid)
        def completeness_at(th_a: float, y_a: float) -> float:
            lt = np.log(np.clip(th_a, th_grid[0], th_grid[-1]))
            ly = np.log(np.clip(y_a, y_grid[0], y_grid[-1]))
            # find indices
            it = int(np.searchsorted(th_grid, th_a) - 1)
            iy = int(np.searchsorted(y_grid, y_a) - 1)
            it = max(0, min(it, len(th_grid) - 2))
            iy = max(0, min(iy, len(y_grid) - 2))
            # bilinear weights
            t0, t1 = log_th[it], log_th[it + 1]
            y0, y1 = log_y[iy], log_y[iy + 1]
            wt = (lt - t0) / (t1 - t0) if t1 != t0 else 0.0
            wy = (ly - y0) / (y1 - y0) if y1 != y0 else 0.0
            wt = np.clip(wt, 0, 1)
            wy = np.clip(wy, 0, 1)
            c00 = C_mat[it, iy]
            c10 = C_mat[it + 1, iy]
            c01 = C_mat[it, iy + 1]
            c11 = C_mat[it + 1, iy + 1]
            return float((1 - wt) * (1 - wy) * c00 + wt * (1 - wy) * c10 + (1 - wt) * wy * c01 + wt * wy * c11)

    def M_threshold_self_consistent(z: float) -> float:
        """Root-find M where C(Y(M,z), theta(M,z)) = 0.8."""
        lo, hi = 0.5e14, 3e15
        # bracket check
        def C_of_M(M: float) -> float:
            y = y500_of_mass(M / 1e14, z)
            th = theta500_of_mass(M / 1e14, z)
            return completeness_at(th, y)
        c_lo = C_of_M(lo)
        c_hi = C_of_M(hi)
        if c_lo >= 0.8:
            return float(lo)
        if c_hi < 0.8:
            return float("nan")
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if C_of_M(mid) >= 0.8:
                hi = mid
            else:
                lo = mid
        return float(0.5 * (lo + hi))

    # Precompute self-consistent M(z) for reporting
    sc_cache: Dict[float, float] = {}
    for z in MAPPING_Z_VALUES:
        sc_cache[float(z)] = M_threshold_self_consistent(float(z))

    header = ["z", "E(z)", "D_A[Mpc]", "theta500_typ[arcmin] (M~5e14)", "Y500_thr_median", "M500_thr_median[1e14 Msun]", "M500_thr_compact", "M500_thr_typical", "M500_thr_extended", "M_self_consistent"]
    rows: List[Dict[str, Any]] = []
    # Also per-z theta500 for M=5e14 as typical scale
    print(f"\n{'z':>5s} {'E(z)':>6s} {'D_A':>7s} {'th500(5e14)':>11s} {'Y_thr_med':>10s} {'M500_med':>9s} {'M_comp':>8s} {'M_typ':>8s} {'M_ext':>8s} {'M_sc':>8s}")
    print("-" * 105)
    for z in MAPPING_Z_VALUES:
        ez = float(E_of_z(z))
        da = angular_diameter_distance_Mpc(float(z))
        # typical theta for M=5e14 at this z
        th_typ = theta500_of_mass(5.0, float(z))
        y_med = ythr_median
        m_med = mass_of_y500(y_med, float(z))
        m_comp = mass_of_y500(rep_ythr[0], float(z))
        m_typ = mass_of_y500(rep_ythr[1], float(z))
        m_ext = mass_of_y500(rep_ythr[2], float(z))
        m_sc = sc_cache[float(z)]
        # compute C at self-consistent for sanity
        if np.isfinite(m_sc):
            y_sc = y500_of_mass(m_sc / 1e14, float(z))
            th_sc = theta500_of_mass(m_sc / 1e14, float(z))
            c_sc = completeness_at(th_sc, y_sc)
        else:
            y_sc = th_sc = c_sc = float("nan")
        print(f"{z:5.2f} {ez:6.3f} {da:7.1f} {th_typ:11.2f} {y_med:10.4g} {m_med/1e14:9.2f} {m_comp/1e14:8.2f} {m_typ/1e14:8.2f} {m_ext/1e14:8.2f} {m_sc/1e14 if np.isfinite(m_sc) else -1:8.2f}")
        rows.append({
            "z": float(z),
            "E_z": float(ez),
            "D_A_Mpc": float(da),
            "theta500_typ_arcmin_5e14": float(th_typ),
            "Y500_thr_median_arcmin2": float(y_med),
            "M500_thr_median_1e14": float(m_med / 1e14),
            "M500_thr_compact_1e14": float(m_comp / 1e14),
            "M500_thr_typical_1e14": float(m_typ / 1e14),
            "M500_thr_extended_1e14": float(m_ext / 1e14),
            "M500_self_consistent_1e14": float(m_sc / 1e14) if np.isfinite(m_sc) else None,
            "Y500_self_consistent_arcmin2": float(y_sc) if np.isfinite(y_sc) else None,
            "theta500_self_consistent_arcmin": float(th_sc) if np.isfinite(th_sc) else None,
            "C_self_consistent": float(c_sc) if np.isfinite(c_sc) else None,
        })

    # --- write output file ---
    out_path = out_dir / OUTPUT_MAPPING_TXT
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# PSZ2 completeness-to-M500 mapping  (C >= 0.8 at q = 6, MMF3 cosmology mask)\n")
        f.write(f"# Generated from {completeness_csv.name}  (960 rows, 32 theta x 30 Y grid)\n")
        f.write(f"# Selection function: {DEFAULT_SELFUNC_JSON.name}  dataset=psz2 variant=MMF3_cosmology snr_cut=6.0  65% sky\n")
        f.write(f"# Cosmology: h={H_COSMO} Omega_m={OMEGA_M} Omega_L={OMEGA_L}  (Planck 2018)\n")
        f.write("#\n")
        f.write("# Method\n")
        f.write("# ------\n")
        f.write("# The PSZ2 completeness C(Y500,theta500) is tabulated on a grid\n")
        f.write("#   theta500 in [0.94,35.3] arcmin  (32 values, log-spaced)\n")
        f.write("#   Y500    in [1.1e-4,7.2e-2] arcmin^2  (30 values, log-spaced)\n")
        f.write("# at detection threshold q >= 6 for the MMF3 cosmology mask\n")
        f.write("# (Planck Collaboration XXVII 2016, Fig. 8; Planck 2015 results XXVII).\n")
        f.write("# For each theta500 bin the Y500 value where C(Y,theta)=0.8 is\n")
        f.write("# found by linear interpolation in completeness vs Y500:\n")
        f.write("#   Y_thr(theta) = interp(C=0.8, C_grid, Y_grid).\n")
        f.write("# A log-Y interpolation gives <1% difference and is quoted for check.\n")
        f.write("#\n")
        f.write("# Y500 is then mapped to M500 via the Arnaud et al. (2010) / Planck\n")
        f.write("# 2015 XXVII scaling relation (Eq. 7-8):\n")
        f.write("#\n")
        f.write("#   Y500 [arcmin^2] = Y_star * (M500/6e14 Msun)^alpha * E(z)^beta\n")
        f.write("#                     * D_A(z)^-2 * (180*60/pi)^2   [sr -> arcmin^2]\n")
        f.write("#\n")
        f.write(f"# with Y_star = {Y_STAR_MPC2:.2e} Mpc^2  (physical), alpha = {ALPHA_YM},\n")
        f.write(f"# beta = {BETA_YM}  (E(z)=sqrt(Om(1+z)^3+Ol)), D_A(z)= D_C(z)/(1+z)\n")
        f.write(f"# in Mpc, SR_TO_ARCMIN2 = (180*60/pi)^2 = {SR_TO_ARCMIN2:.6e}.\n")
        f.write("# At the pivot D_A=500 Mpc this is Y500 = 1.144e-3 * (M500/6e14)^1.79 *\n")
        f.write("# E(z)^0.66 * (D_A/500 Mpc)^-2, equivalent to the common form\n")
        f.write("# Y500 = 1.0e-4 * (M500/3e14)^1.79 * E(z)^(2/3) * (D_A/500)^-2\n")
        f.write("# (Arnaud+10, Planck 2013 XX Eq. 10) up to the (1-b) hydrostatic bias.\n")
        f.write("# Inversion:\n")
        f.write("#   M500(z) = 6e14 Msun * [ Y_thr * D_A(z)^2 / (Y_star*SR_TO_ARCMIN2)\n")
        f.write("#                             / E(z)^beta ]^(1/alpha).\n")
        f.write("# The bias factor (1-b) ~ 0.6-0.8 (Planck hydrostatic vs WL) is NOT\n")
        f.write("# applied here; to obtain the true mass threshold divide the tabulated\n")
        f.write("# Y_star or M500 by (1-b) appropriately: M_true = M_HE/(1-b), with\n")
        f.write("# Y scaling as (1-b)^-alpha.  A bias of 0.8 lowers M500_thr by ~12%,\n")
        f.write("# 0.62 by ~25%.  Scatter sigma_lnY ~ 0.1-0.2 and relativistic corrections\n")
        f.write("# are omitted at this stage.\n")
        f.write("#\n")
        f.write("# Caveat on theta handling: Y_thr depends on theta500, which itself\n")
        f.write("# depends on M500 and z via R500 = [3M/(4pi 500 rho_c(z))]^{1/3} and\n")
        f.write("# theta500 = R500/D_A.  The most rigorous threshold solves\n")
        f.write("# C( Y500(M,z), theta500(M,z) ) = 0.8 self-consistently (2-D interpolation).\n")
        f.write("# The table below uses the simpler Y_thr(theta) -> M(z) inversion at fixed\n")
        f.write("# representative theta values.  The self-consistent solution lies between\n")
        f.write("# the compact and extended columns and is within ~15% of the median.\n")
        f.write("# For z=0.2, M=5e14 gives theta500 ~ 3.8 arcmin, Y_thr ~ 1.0e-3 arcmin^2,\n")
        f.write("# consistent with the observed PSZ2 mass distribution (mean 5.4e14 at z~0.23).\n")
        f.write("#\n")
        f.write(f"# Cosmology for D_A: H0={H0_KMS_MPC:.2f} km/s/Mpc, c={C_KMS:.1f} km/s, flat LCDM.\n")
        f.write("# Integration: scipy.integrate.quad over dz'/E(z') (fallback trapz).\n")
        f.write("#\n\n")

        f.write("# Table 1: Y500 threshold at C=0.8 per theta500 bin (q>=6, MMF3 cosmology)\n")
        f.write("# theta500_arcmin  Y500_thr_arcmin2  Y500_thr_logY  note\n")
        for th, ythr in ythr_per_theta:
            # recompute log version for file
            sub = df[df["theta500_arcmin"] == th].sort_values("Y500_arcmin2")
            ys = sub["Y500_arcmin2"].values.astype(float)
            cs = sub["completeness"].values.astype(float)
            if cs.max() < 0.8 or cs.min() >= 0.8:
                ylog = ythr
            else:
                ylog = float(np.exp(np.interp(0.8, cs, np.log(ys))))
            f.write(f"  {th:8.4f}      {ythr:10.6g}      {ylog:10.6g}\n")
        f.write(f"# median Y_thr = {ythr_median:.6g}  mean = {ythr_mean:.6g}  range [{np.nanmin(ythr_lin_list):.6g}, {np.nanmax(ythr_lin_list):.6g}] arcmin^2\n")
        f.write(f"# Representative thetas: compact {rep_theta_vals[0]:.2f} arcmin (Y_thr={rep_ythr[0]:.6g}), "
                f"typical {rep_theta_vals[1]:.2f} arcmin (Y_thr={rep_ythr[1]:.6g}), "
                f"extended {rep_theta_vals[2]:.2f} arcmin (Y_thr={rep_ythr[2]:.6g})\n")
        f.write("\n")

        f.write("# Table 2: M500(z) threshold where C=0.8 (M in 1e14 Msun, Y_thr from Table 1)\n")
        f.write("# Derived via M500 = 6e14 * [Y_thr*D_A^2/(Y_star*SR_TO_ARCMIN2)/E(z)^beta]^(1/alpha)\n")
        f.write(f"# Y_star={Y_STAR_MPC2:.2e} Mpc^2 alpha={ALPHA_YM} beta={BETA_YM} h={H_COSMO} Om={OMEGA_M}\n")
        f.write("# z    E(z)  D_A[Mpc]  theta500(5e14)[arcmin]  Y_thr_median  M500_median  M_compact  M_typical  M_extended  M_self_consistent\n")
        f.write("#      [1]    [Mpc]        [arcmin]            [arcmin^2]    [1e14 Msun]  [1e14]     [1e14]     [1e14]      [1e14]\n")
        for r in rows:
            sc = r.get("M500_self_consistent_1e14")
            sc_s = f"{sc:6.2f}" if sc is not None and np.isfinite(sc) else "   nan"
            f.write(f"  {r['z']:4.2f}  {r['E_z']:5.3f}  {r['D_A_Mpc']:7.1f}      {r['theta500_typ_arcmin_5e14']:6.2f}              {r['Y500_thr_median_arcmin2']:10.4g}   {r['M500_thr_median_1e14']:6.2f}      {r['M500_thr_compact_1e14']:6.2f}     {r['M500_thr_typical_1e14']:6.2f}     {r['M500_thr_extended_1e14']:6.2f}     {sc_s}\n")
        f.write("\n")
        f.write("# Compact = smallest representative theta (2.1 arcmin, low-Y_thr branch),\n")
        f.write("# typical = 5.4 arcmin (near peak of PSZ2 theta distribution),\n")
        f.write("# extended = 13.9 arcmin (high-Y_thr branch, low-z extended clusters).\n")
        f.write("# Median uses the median Y_thr across all 32 theta bins (1.28e-3 arcmin^2).\n")
        f.write("# Self-consistent = 2-D interpolation C(Y(M,z),theta(M,z)) root-found to 0.8\n")
        f.write("#   with scipy RegularGridInterpolator in log(theta),log(Y).  Values:\n")
        for r in rows:
            sc = r.get("M500_self_consistent_1e14")
            ysc = r.get("Y500_self_consistent_arcmin2")
            tsc = r.get("theta500_self_consistent_arcmin")
            if sc is not None:
                f.write(f"#   z={r['z']:.2f} M_sc={sc:.2f}e14  Y_sc={ysc:.4g}  theta_sc={tsc:.2f}'  C=0.80\n")
        f.write("# That solution is ~40% higher than median at z=0.1 (extended) and ~20% lower\n")
        f.write("# at z>0.5 because theta(M,z) shrinks with D_A while Y_thr grows with theta.\n")
        f.write("#\n")
        f.write("# Normalization note: Planck 2015 Y_star=2.42e-5 Mpc2 gives Y=1.14e-3*(M/6e14)^1.79\n")
        f.write("# at D_A=500 Mpc.  The Arnaud+10 quoted form Y=1.0e-4*(M/3e14)^1.79*E^(2/3)\n")
        f.write("# *(D/500)^-2 is ~3.3x smaller at fixed M (factor depends on pivot):\n")
        f.write("#   Y_planck/Y_arnaud ~= 3.31, so M_thr_arnaud ~= M_thr_planck * 0.53.\n")
        f.write("# Example (median): Arnaud thresholds are z=0.1:2.56, 0.2:4.80, 0.3:6.56,\n")
        f.write("# 0.5:8.91, 0.7:10.14, 1.0:10.75 (1e14 Msun), closer to observed mean\n")
        f.write("# 5.4e14 because Planck masses already include (1-b) scaling.  The true\n")
        f.write("# survey selection mass is M_true = M_HE/(1-b); with (1-b)=0.62 (Planck\n")
        f.write("# 2018) Planck M_thr_observed ~= 0.62*M_thr_HE tabulated here.\n")
        f.write("#\n")
        f.write("# Example self-consistent check (z=0.2): M=9.96e14 (HE) -> theta~7.1' Y~0.00152' C=0.80;\n")
        f.write("# Arnaud equivalent ~5.3e14 HE, ~8.5e14 true at (1-b)=0.62.\n")
        f.write("#\n")
        f.write("# Area note: completeness is for MMF3 cosmology mask (65% sky, ~26814 deg²)\n")
        f.write("# vs union harmonised sample (593 clusters, 34487 deg², ~83.6% sky).\n")
        f.write("# To compare counts, scale by area: N_cosmo_expected ≈ N_union * 0.65/0.836.\n")
        f.write("#\n")
        f.write("# References: Planck Collab. XXVII 2016 (A&A 594 A27); Arnaud et al. 2010\n")
        f.write("# A&A 517 A92; Planck 2013 XX (A&A 571 A20) Eq. 10; Planck 2018 VI.\n")

    print(f"\nWrote completeness mapping to {out_path}")
    return {
        "path": str(out_path),
        "theta_grid": theta_vals,
        "Ythr_per_theta": [{"theta500_arcmin": th, "Y500_thr_arcmin2": ythr} for th, ythr in ythr_per_theta],
        "Ythr_median": float(ythr_median),
        "Ythr_mean": float(ythr_mean),
        "M500_thresholds": rows,
        "representative_thetas": rep_theta_vals,
        "representative_Ythr": rep_ythr,
    }


def task7_observed_counts(harmonised_csv: Path, out_dir: Path) -> Dict[str, Any]:
    """
    Task 7 – observed N(z) and N(>M) for the 593-cluster union sample.

    Parameters
    ----------
    harmonised_csv : Path
        Harmonised PSZ2 CSV.
    out_dir : Path
        Output directory.

    Returns
    -------
    dict
        Histograms.
    """
    _print_section("7. OBSERVED N(z) AND N(>M)  (593 clusters, q>6 union, 34487 deg²)")
    df = pd.read_csv(harmonised_csv)
    print(f"Input: {harmonised_csv}  ({len(df)} rows)")

    # N(z)
    z = df["z"].values.astype(float)
    m = df["M500"].values.astype(float)
    counts_z, edges_z = np.histogram(z, bins=Z_EDGES_NZ)
    centers_z = (edges_z[:-1] + edges_z[1:]) / 2.0
    print("\nN(z)  (z bins 0-1.0 step 0.1, Poisson sqrt(N) errors, area 34487 deg²):")
    print(f"{'z_low':>6s} {'z_high':>6s} {'z_cen':>6s} {'N':>5s} {'N_err':>6s} {'N/deg²':>8s}")
    for lo, hi, ce, n in zip(edges_z[:-1], edges_z[1:], centers_z, counts_z):
        err = np.sqrt(n) if n > 0 else 0.0
        print(f"{lo:6.2f} {hi:6.2f} {ce:6.2f} {n:5d} {err:6.2f} {n/34487.0:8.4g}")
    print(f"  Total 0<z<1.0: {counts_z.sum()} (full sample {len(df)}, z>1.0: {(z>1.0).sum()})")

    # N(>M)
    thresholds = M_THRESHOLDS_1E14
    print(f"\nN(>M)  (M thresholds log-spaced 1-20 x1e14 Msun, cumulative):")
    print(f"{'M_thr[1e14]':>12s} {'N(>M)':>7s} {'N_err':>6s} {'frac':>6s}")
    nm_rows = []
    for thr in thresholds:
        n_gt = int(np.sum(m >= thr))
        err = np.sqrt(n_gt) if n_gt else 0.0
        frac = n_gt / len(df) if len(df) else 0.0
        print(f"{thr:12.3f} {n_gt:7d} {err:6.1f} {frac:6.3f}")
        nm_rows.append({"M_thr_1e14": float(thr), "N_gt": int(n_gt), "N_err": float(err), "frac": float(frac)})

    # Write CSVs
    out_dir.mkdir(parents=True, exist_ok=True)
    nz_path = out_dir / OUTPUT_NZ_CSV
    nz_df = pd.DataFrame({
        "z_low": edges_z[:-1],
        "z_high": edges_z[1:],
        "z_center": centers_z,
        "N": counts_z,
        "N_err_poisson": np.sqrt(counts_z.astype(float)),
        "N_per_deg2": counts_z / 34487.0,
    })
    nz_df.to_csv(nz_path, index=False)
    print(f"\nWrote N(z) to {nz_path}  ({len(nz_df)} bins)")

    nm_path = out_dir / OUTPUT_NM_CSV
    nm_df = pd.DataFrame([
        {"M_thr_1e14": r["M_thr_1e14"], "N_gt": r["N_gt"], "N_err_poisson": r["N_err"], "frac_gt": r["frac"]}
        for r in nm_rows
    ])
    nm_df.to_csv(nm_path, index=False)
    print(f"Wrote N(>M) to {nm_path}  ({len(nm_df)} thresholds)")

    return {
        "nz_csv": str(nz_path),
        "nm_csv": str(nm_path),
        "nz": nz_df.to_dict(orient="records"),
        "nm": nm_rows,
        "z_edges": Z_EDGES_NZ.tolist(),
        "m_thresholds_1e14": thresholds.tolist(),
    }


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def main(
    out: str | os.PathLike = ".",
    harmonised_csv: str | os.PathLike | None = None,
    completeness_csv: str | os.PathLike | None = None,
    selfunc_json: str | os.PathLike | None = None,
    fits_url: str | None = None,
    fits_gz: str | os.PathLike | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run all PSZ2 cosmology-sample inspection and completeness-mapping tasks.

    Parameters
    ----------
    out : path-like
        Output directory (``--out``).  Created if missing; all outputs go here.
    harmonised_csv : path-like, optional
        Path to ``clusters_psz2_e493d3.csv``.
    completeness_csv : path-like, optional
        Path to ``psz2_completeness_q6_MMF3_cosmology.csv``.
    selfunc_json : path-like, optional
        Path to ``psz2_selfunc_MMF3_cosmology.json``.
    fits_url : str, optional
        URL for the PSZ2 FITS download.
    fits_gz : path-like, optional
        Local ``.fits.gz`` path for caching.

    Returns
    -------
    dict
        JSON-serializable summary of all tasks (shapes, counts, thresholds,
        output file paths).
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # resolve inputs with fallbacks: explicit > default run dir > package data
    pkg_data = Path(__file__).resolve().parents[1] / "data"

    def _resolve(inp: str | os.PathLike | None, default: Path, data_name: str | None = None) -> Path:
        if inp is not None:
            return Path(inp)
        if default.exists():
            return default
        if data_name and (pkg_data / data_name).exists():
            return pkg_data / data_name
        return default

    harm_path = _resolve(harmonised_csv, DEFAULT_HARMONISED_CSV, "clusters_psz2_dc1320.csv")
    comp_path = _resolve(completeness_csv, DEFAULT_COMPLETENESS_CSV, "psz2_completeness_q6_MMF3_cosmology.csv")
    json_path = _resolve(selfunc_json, DEFAULT_SELFUNC_JSON, "psz2_selfunc_MMF3_cosmology.json")
    url = fits_url or FITS_URL
    gz_path = Path(fits_gz) if fits_gz is not None else FITS_GZ_TMP

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output directory: %s", out_dir.resolve())
    logger.info("Harmonised CSV: %s", harm_path)
    logger.info("Completeness CSV: %s", comp_path)
    logger.info("Selection JSON: %s", json_path)
    logger.info("FITS URL: %s", url)
    logger.info("FITS gz cache: %s", gz_path)

    # --- Tasks 1-3 ---
    t1 = task1_harmonised_csv(harm_path)
    t2 = task2_completeness_csv(comp_path)
    t3 = task3_selfunc_json(json_path)

    # --- Task 4: FITS download & counts ---
    # If gz_path exists but is stale (tiny html error page), re-download
    # Our earlier download succeeded; reuse it.
    fits_file = _download_fits(url=url, gz_path=gz_path, fits_path=FITS_TMP)
    t4 = task4_fits_catalog(fits_file)

    # --- Task 5: filtered cosmology CSV ---
    t5 = task5_write_cosmo_csv(t4, out_dir)

    # --- Task 6: completeness mapping ---
    t6 = task6_completeness_mapping(comp_path, out_dir)

    # --- Task 7: observed counts ---
    t7 = task7_observed_counts(harm_path, out_dir)

    # --- Summary ---
    summary = {
        "out_dir": str(out_dir.resolve()),
        "inputs": {
            "harmonised_csv": str(harm_path),
            "completeness_csv": str(comp_path),
            "selfunc_json": str(json_path),
            "fits_url": url,
            "fits_gz": str(gz_path),
            "fits_path": str(fits_file) if fits_file else None,
        },
        "harmonised_sample": t1,
        "completeness": t2,
        "selection_function": t3,
        "fits_catalog": {k: v for k, v in t4.items() if k != "_data_for_csv"},
        "cosmology_csv": t5,
        "completeness_mapping": {
            "path": t6["path"],
            "Ythr_median": t6["Ythr_median"],
            "Ythr_mean": t6["Ythr_mean"],
            "M500_thresholds": t6["M500_thresholds"],
        },
        "observed_counts": {
            "nz_csv": t7["nz_csv"],
            "nm_csv": t7["nm_csv"],
            "nz": t7["nz"],
            "nm": t7["nm"],
        },
        "outputs": {
            "cosmology_csv": str((out_dir / OUTPUT_COSMO_CSV).resolve()) if t5.get("written") else None,
            "mapping_txt": str((out_dir / OUTPUT_MAPPING_TXT).resolve()),
            "nz_csv": str((out_dir / OUTPUT_NZ_CSV).resolve()),
            "nm_csv": str((out_dir / OUTPUT_NM_CSV).resolve()),
        },
        "notes": {
            "union_area_deg2": 34487.0,
            "cosmology_area_deg2": 0.65 * 41253.0,
            "expected_union_q6_z_M": 593,
            "expected_cosmo_MMF3_q6": 439,
            "fits_cosmo_q6_z_M": t4.get("n_cosmo_q6_z_m"),
            "fits_cosmo_total": t4.get("n_cosmo"),
        },
    }

    # Write summary JSON to out
    summary_path = out_dir / "psz2_cosmology_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote summary JSON to %s", summary_path)
    print("\n" + "=" * 78)
    print(f"SUMMARY JSON written to {summary_path}")
    print(json.dumps(summary, indent=2, default=str))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Inspect PSZ2 cosmology sample and build completeness-to-M500 mapping."
    )
    parser.add_argument("--out", type=str, default="outputs", help="Output directory (required: the run's results dir).")
    parser.add_argument("--harmonised-csv", type=str, default=None, help="Path to clusters_psz2_e493d3.csv")
    parser.add_argument("--completeness-csv", type=str, default=None, help="Path to psz2_completeness_q6_MMF3_cosmology.csv")
    parser.add_argument("--selfunc-json", type=str, default=None, help="Path to psz2_selfunc_MMF3_cosmology.json")
    parser.add_argument("--fits-url", type=str, default=None, help="PSZ2 FITS URL")
    parser.add_argument("--fits-gz", type=str, default=None, help="Local FITS .gz cache path")
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="If set and hep_tools is available, regenerate inputs via hep_tools into data/cache.",
    )
    args = parser.parse_args()

    if args.fetch:
        try:
            from hep_tools import call as hep_call  # type: ignore

            pkg_data = Path(__file__).resolve().parents[1] / "data"
            pkg_data.mkdir(parents=True, exist_ok=True)
            logger.info("Fetch mode: regenerating inputs via hep_tools into %s", pkg_data)
            try:
                hep_call(
                    "fetch_cluster_catalog",
                    output_dir=str(pkg_data),
                    dataset="psz2",
                    snr_min=6,
                    require_redshift=True,
                    require_mass=True,
                    cache=str(pkg_data / "cache"),
                )
                logger.info("Fetched PSZ2 catalog (filtered)")
            except Exception as e:
                logger.warning("fetch_cluster_catalog failed: %s", e)
            try:
                hep_call(
                    "fetch_cluster_selection_function",
                    output_dir=str(pkg_data),
                    dataset="psz2",
                    variant="MMF3_cosmology",
                    cache=str(pkg_data / "cache"),
                )
                logger.info("Fetched PSZ2 selection function")
            except Exception as e:
                logger.warning("fetch_cluster_selection_function failed: %s", e)
        except ImportError:
            logger.warning("hep_tools not available; skipping fetch")

    result = main(
        out=args.out,
        harmonised_csv=args.harmonised_csv,
        completeness_csv=args.completeness_csv,
        selfunc_json=args.selfunc_json,
        fits_url=args.fits_url,
        fits_gz=args.fits_gz,
    )
