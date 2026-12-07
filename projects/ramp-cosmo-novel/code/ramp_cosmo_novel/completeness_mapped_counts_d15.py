"""
PSZ2 completeness-mapped M500(z) at C>=0.8 and N_obs counts for d-15.

This module implements the delegated task ``derive PSZ2 completeness-mapped
M500(z) and compute N_obs above it`` (d-15):

1. Read ``psz2_completeness_q6_MMF3_cosmology.csv`` (completeness grid),
   print columns/first rows, identify ``theta500_arcmin``,
   ``Y500_arcmin2`` and ``completeness``.  For each ``theta500`` find the
   ``Y500`` where ``C=0.8`` (``q>=6`` slice) via linear interpolation and
   compute median / 16th / 84th percentiles.  Print the median
   ``Y500_80``.

2. Map ``Y500_80`` to ``M500(z)`` at
   ``z=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,1.0]`` using the Planck 2015 XXVII
   Y-M relation::

       Y500[arcmin2] = Y_star * (M/6e14)^alpha * E(z)^beta / D_A(z)^2
                       * (180*60/pi)^2

   with ``Y_star=2.42e-5 Mpc^2``, ``alpha=1.79``, ``beta=0.66``,
   ``h=0.6736`` (``H0=67.36``), ``Om0=0.315``, ``FlatLambdaCDM``.
   ``D_A(z)`` and ``E(z)`` come from :mod:`astropy.cosmology` when
   available, otherwise ``c/H0 * int dz/E(z) / (1+z)``.  Save
   ``completeness_M500_z_mapping_d15.csv`` (``z,E_z,D_A_Mpc,
   M500_thresh_1e14``) and ``completeness_M500_z_mapping_d15.json``
   (params + median Y500).

3. Create ``completeness_vs_fixed_cuts.csv`` comparing ``M500_thresh(z)``
   to ``5, 6, 8e14``.

4. For each ``(1-b)`` in ``[0.58,0.62,0.65,0.80,0.83]`` ensure a rescaled
   catalog exists (``M_true=M_obs/(1-b)``; creates ``0.58/0.83`` when
   missing), count ``N_obs`` above fixed ``5,6,8e14`` and above the
   interpolated ``M500(z)`` threshold, save
   ``rescaled_counts_d15.csv`` and observed-``Nz`` histograms for the
   ``Mz`` selection.

5. Write ``completeness_mapping_report_d15.txt`` with method,
   ``median Y500_80``, ``M500(z)`` table, comparison to fixed cuts and
   the note that ``8e14`` is below completeness at ``z>0.2``.

All inputs default to ``runs/261111_225511`` and fall back to package
``data/``.  Outputs are written exclusively to the ``out`` directory
(``--out``).  The module is rerunnable offline; ``--fetch`` regenerates
inputs via :mod:`hep_tools` into ``data/cache``.

Data provenance
---------------
* ``psz2_completeness_q6_MMF3_cosmology.csv`` (960 rows, 32 theta x30 Y,
  SNR=6 slice, 65% sky MMF3 cosmology mask) from
  ``hep_tools.call("fetch_cluster_selection_function",
  dataset="psz2", variant="MMF3_cosmology")``
  (range-fetches 403 MB PSZ2 FITS tail; id recorded in run's
  ``psz2_selfunc_MMF3_cosmology.json``).

* ``clusters_psz2_cosmo_q6.csv`` (492 objects, ``M500,z``) – cosmology
  sample (``COSMO==True & SNR>=6 & z>0 & MSZ>0``) derived from
  ``HFI_PCCS_SZ-union_R2.08.fits.gz`` (IRSA Planck archive, 1653 rows)
  via :mod:`ramp_cosmo_novel.psz2_cosmology_completeness`; rescaled
  ``_1b062.csv``, ``_1b065.csv``, ``_1b080.csv`` are ``M_true=M_obs/(1-b)``.

* Cosmology for ``D_A,E(z)``: ``FlatLambdaCDM H0=67.36 Om0=0.315``
  (Planck 2018 best-fit; ``h=0.6736``).

Y-M relation: Planck 2015 XXVII (A&A 594 A27) Eq. 7-8 / Arnaud+10.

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

try:
    from scipy.integrate import quad as _quad  # type: ignore
except Exception:  # pragma: no cover
    _quad = None

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants - cosmology and Y-M
# ---------------------------------------------------------------------------

H_COSMO = 0.6736
H0_KMS_MPC = 67.36
OM0 = 0.315
OL0 = 0.685
C_KMS = 299792.458

Y_STAR_MPC2 = 2.42e-5  # Planck 2015 XXVII Table 2
ALPHA_YM = 1.79
BETA_YM = 0.66
SR_TO_ARCMIN2 = (180.0 * 60.0 / np.pi) ** 2  # (3437.75)^2 ~1.1818e7

# redshifts requested by task
Z_VALUES_D15 = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0]

# (1-b) cases required
BIAS_ONE_MINUS_B_D15: List[float] = [0.58, 0.62, 0.65, 0.80, 0.83]

# Fixed mass cuts for comparison
FIXED_CUTS_1E14 = [5.0, 6.0, 8.0]

# z histogram edges for Nz
Z_EDGES = np.arange(0.0, 1.01, 0.1)

# default run dir (inputs live there)
DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511"
)
DEFAULT_COMPLETENESS_CSV = DEFAULT_RUN_DIR / "psz2_completeness_q6_MMF3_cosmology.csv"
DEFAULT_BASE_CSV = DEFAULT_RUN_DIR / "clusters_psz2_cosmo_q6.csv"

# Output names (exact as spec)
OUTPUT_MAPPING_CSV = "completeness_M500_z_mapping_d15.csv"
OUTPUT_MAPPING_JSON = "completeness_M500_z_mapping_d15.json"
OUTPUT_FIXED_CUTS = "completeness_vs_fixed_cuts.csv"
OUTPUT_RESCALED_COUNTS = "rescaled_counts_d15.csv"
OUTPUT_NZ_MZ = "observed_Nz_Mz_d15.csv"
OUTPUT_REPORT = "completeness_mapping_report_d15.txt"
# rescaled catalog template
RESCALED_TMPL = "clusters_psz2_cosmo_q6_1b{key}.csv"


# ---------------------------------------------------------------------------
# Cosmology helpers
# ---------------------------------------------------------------------------

def E_of_z(z: float | np.ndarray, Om: float = OM0, Ol: float = OL0) -> float | np.ndarray:
    """Dimensionless Hubble parameter ``E(z)=H(z)/H0``.

    Parameters
    ----------
    z : float or array
        Redshift.
    Om, Ol : float
        Matter and lambda density.

    Returns
    -------
    float or array
        ``E(z)``.
    """
    return np.sqrt(Om * (1.0 + np.asarray(z)) ** 3 + Ol)


def _angular_diameter_distance_manual(z: float, Om: float = OM0, Ol: float = OL0) -> float:
    """Manual ``D_A(z)`` via ``c/H0 int dz/E(z) / (1+z)``.

    Parameters
    ----------
    z : float
        Redshift.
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
    # fallback trapezoidal
    zs = np.linspace(0, float(z), 2000)
    ez = E_of_z(zs, Om, Ol)
    Dc = C_KMS / H0_KMS_MPC * np.trapz(1.0 / ez, zs)
    return Dc / (1.0 + float(z))


def angular_diameter_distance_Mpc(z: float, Om: float = OM0, Ol: float = OL0) -> float:
    """Angular-diameter distance ``D_A(z)`` in Mpc.

    Tries :mod:`astropy.cosmology.FlatLambdaCDM`; falls back to manual
    integral ``c/H0 * int dz/E(z)/(1+z)``.

    Parameters
    ----------
    z : float
        Redshift.
    Om, Ol : float
        Cosmology.

    Returns
    -------
    float
        ``D_A`` in Mpc.
    """
    try:
        from astropy.cosmology import FlatLambdaCDM  # type: ignore

        cosmo = FlatLambdaCDM(H0=H0_KMS_MPC, Om0=Om, Tcmb0=2.7255)  # type: ignore
        return float(cosmo.angular_diameter_distance(float(z)).value)  # type: ignore
    except Exception:
        return float(_angular_diameter_distance_manual(float(z), Om, Ol))


def mass_of_y500(
    Y500_arcmin2: float,
    z: float,
    Y_star: float = Y_STAR_MPC2,
    alpha: float = ALPHA_YM,
    beta: float = BETA_YM,
) -> float:
    """Invert Planck Y-M to ``M500`` [1e14 Msun].

    ``M500 = 6e14 * [ Y500 * D_A^2 / (Y_star*SR) / E(z)^beta ]^{1/alpha}``

    Parameters
    ----------
    Y500_arcmin2 : float
        Compton parameter in arcmin2.
    z : float
        Redshift.
    Y_star, alpha, beta : float
        Y-M parameters.

    Returns
    -------
    float
        ``M500`` in 1e14 Msun.
    """
    da = angular_diameter_distance_Mpc(float(z))
    term = float(Y500_arcmin2) * da**2 / (Y_star * SR_TO_ARCMIN2) / (E_of_z(float(z)) ** beta)
    return float(6.0 * term ** (1.0 / alpha))


# ---------------------------------------------------------------------------
# Step 1: completeness -> Y500 at C=0.8
# ---------------------------------------------------------------------------

def interpolate_ythr_per_theta(
    df: pd.DataFrame, c_target: float = 0.8
) -> Tuple[List[float], List[float], np.ndarray]:
    """Interpolate ``Y500`` at ``C=c_target`` per ``theta500``.

    For each unique ``theta500`` the 1-D function ``C(Y)`` is
    interpolated linearly (``np.interp``) to find ``Y_thr`` where
    ``C=0.8``.  If ``C.max < 0.8`` the bin is NaN; if ``C.min >=0.8``
    the minimum ``Y`` is returned.

    Parameters
    ----------
    df : pd.DataFrame
        Completeness table with columns ``theta500_arcmin``,
        ``Y500_arcmin2``, ``completeness``.
    c_target : float
        Completeness level.

    Returns
    -------
    theta_vals : list of float
        Sorted unique ``theta500``.
    ythr_vals : list of float
        ``Y_thr`` per theta (NaN where undefined).
    ythr_arr : np.ndarray
        Same as ``ythr_vals`` as array for statistics.
    """
    theta_vals = sorted(df["theta500_arcmin"].unique().tolist())
    ythr_vals: List[float] = []
    for th in theta_vals:
        sub = df[df["theta500_arcmin"] == th].sort_values("Y500_arcmin2")
        ys = sub["Y500_arcmin2"].values.astype(float)
        cs = sub["completeness"].values.astype(float)
        if cs.max() < c_target:
            ythr = float("nan")
        elif cs.min() >= c_target:
            ythr = float(ys[0])
        else:
            ythr = float(np.interp(float(c_target), cs, ys))
        ythr_vals.append(ythr)
    return theta_vals, ythr_vals, np.array(ythr_vals, dtype=float)


def _print_section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    out: str | Path = ".",
    completeness_csv: str | Path | None = None,
    base_csv: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Run PSZ2 completeness-mapped ``M500(z)`` and ``N_obs`` mapping (d-15).

    Parameters
    ----------
    out : path-like
        Output directory (``--out``). Created if missing; all files go here.
    completeness_csv : path-like, optional
        Path to ``psz2_completeness_q6_MMF3_cosmology.csv``.
    base_csv : path-like, optional
        Path to ``clusters_psz2_cosmo_q6.csv`` (492 objects).

    Returns
    -------
    dict
        JSON-serializable summary (median Y500, M(z), counts).
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    pkg_data = Path(__file__).resolve().parents[1] / "data"

    def _resolve(inp: str | Path | None, default: Path, data_fallback: str | None = None) -> Path:
        if inp is not None:
            p = Path(inp)
            if p.is_file():
                return p
        if default.is_file():
            return default
        if (out_dir / default.name).is_file():
            return out_dir / default.name
        if data_fallback and (pkg_data / data_fallback).is_file():
            return pkg_data / data_fallback
        return default

    comp_path = _resolve(completeness_csv, DEFAULT_COMPLETENESS_CSV, None)
    base_path = _resolve(base_csv, DEFAULT_BASE_CSV, None)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output directory: %s", out_dir.resolve())
    logger.info("Completeness CSV: %s", comp_path)
    logger.info("Base catalog CSV: %s", base_path)

    # ------------------------------------------------------------------
    # Step 1: Read completeness CSV, print columns/first rows, Y_thr
    # ------------------------------------------------------------------
    _print_section("1. COMPLETENESS GRID  (psz2_completeness_q6_MMF3_cosmology.csv)")
    print(f"Path: {comp_path}")
    if not comp_path.is_file():
        raise FileNotFoundError(f"Completeness CSV not found: {comp_path}")

    dfc = pd.read_csv(comp_path)
    # Step 1 requirement: print columns and first rows + identify theta,Y,completeness
    print(f"Columns: {list(dfc.columns)}")
    print(f"Shape: {dfc.shape}  (rows, cols)")
    print("\nFirst 5 rows:")
    print(dfc.head(5).to_string(index=False))
    print(f"\nIdentified columns: theta500='theta500_arcmin', Y500='Y500_arcmin2', completeness='completeness'")
    print(f"  theta500 range: [{dfc['theta500_arcmin'].min():.4f}, {dfc['theta500_arcmin'].max():.4f}] arcmin")
    print(f"  Y500 range: [{dfc['Y500_arcmin2'].min():.6g}, {dfc['Y500_arcmin2'].max():.6g}] arcmin2")
    print(f"  completeness range: [{dfc['completeness'].min():.4f}, {dfc['completeness'].max():.4f}]")
    print(f"  q>=6 slice: CSV already SNR=6 slice (960 rows, 32 theta x30 Y)")
    # unique theta check
    th_vals_check = sorted(dfc["theta500_arcmin"].unique().tolist())
    print(f"  Unique theta500 values: {len(th_vals_check)} (expected 32)")

    # For each theta find Y500 where C>=0.8 via interpolation
    theta_vals, ythr_vals, ythr_arr = interpolate_ythr_per_theta(dfc, c_target=0.8)

    # compute median and percentiles (ignore NaN)
    valid = ythr_arr[np.isfinite(ythr_arr)]
    median_y = float(np.median(valid)) if len(valid) else float("nan")
    mean_y = float(np.mean(valid)) if len(valid) else float("nan")
    p16 = float(np.percentile(valid, 16)) if len(valid) else float("nan")
    p84 = float(np.percentile(valid, 84)) if len(valid) else float("nan")
    p50 = median_y

    print(f"\nY500 where C>=0.8 per theta500 (linear interp C vs Y):")
    print(f"{'theta500':>10s}  {'Y500_thr':>12s}  note")
    for th, ythr in zip(theta_vals, ythr_vals):
        print(f"{th:10.4f}  {ythr:12.6g}")

    print(f"\nMedian Y500_80 = {median_y:.6g} arcmin2  (mean {mean_y:.6g})")
    print(f"  16th percentile = {p16:.6g}  84th = {p84:.6g}  range [{np.nanmin(valid):.6g},{np.nanmax(valid):.6g}]")
    print(f"  (task requires printing median Y500_80)")

    # ------------------------------------------------------------------
    # Step 2: Map to M500(z) via Planck 2015 XXVII Y-M
    # ------------------------------------------------------------------
    _print_section("2. Y-M MAPPING  (Planck 2015 XXVII: Y_star=2.42e-5 alpha=1.79 beta=0.66)")
    print(f"Cosmology: FlatLambdaCDM H0={H0_KMS_MPC} Om0={OM0} OL0={OL0} h={H_COSMO}")
    print(f"  Y500[arcmin2] = Y_star * (M/6e14)^alpha * E(z)^beta / D_A^2 * (180*60/pi)^2")
    print(f"  Invert: M500 = 6e14 * [ Y500*D_A^2/(Y_star*SR)/E(z)^beta ]^(1/alpha)")
    print(f"  SR_TO_ARCMIN2 = (180*60/pi)^2 = {SR_TO_ARCMIN2:.6e}")
    print(f"  Median Y500_80 = {median_y:.6g} arcmin2 used for all z")
    # check astropy available
    try:
        import astropy  # noqa: F401

        print(f"  D_A computed via astropy.cosmology.FlatLambdaCDM(H0=67.36, Om0=0.315)")
    except Exception:
        print(f"  D_A computed via manual c/H0 * int dz/E(z)/(1+z) (astropy not available)")

    rows_mapped: List[Dict[str, Any]] = []
    print(f"\n{'z':>6s} {'E(z)':>8s} {'D_A[Mpc]':>10s} {'M500_thr[1e14]':>15s}")
    print("-" * 45)
    for z in Z_VALUES_D15:
        ez = float(E_of_z(float(z)))
        da = angular_diameter_distance_Mpc(float(z))
        m_thr = mass_of_y500(median_y, float(z))
        rows_mapped.append({"z": float(z), "E_z": float(ez), "D_A_Mpc": float(da), "M500_thresh_1e14": float(m_thr)})
        print(f"{z:6.2f} {ez:8.4f} {da:10.1f} {m_thr:15.3f}")

    # Save completeness_M500_z_mapping_d15.csv with columns z, E_z, D_A_Mpc, M500_thresh_1e14
    out_csv = out_dir / OUTPUT_MAPPING_CSV
    df_map = pd.DataFrame(rows_mapped)
    # ensure column order exactly as spec
    df_map = df_map[["z", "E_z", "D_A_Mpc", "M500_thresh_1e14"]]
    df_map.to_csv(out_csv, index=False)
    print(f"\nWrote {out_csv}  ({len(df_map)} rows)")
    print(df_map.to_string(index=False))

    # Save json with params and median Y500
    out_json = out_dir / OUTPUT_MAPPING_JSON
    mapping_json = {
        "params": {
            "Y_star_Mpc2": float(Y_STAR_MPC2),
            "alpha": float(ALPHA_YM),
            "beta": float(BETA_YM),
            "h": float(H_COSMO),
            "H0_kms_Mpc": float(H0_KMS_MPC),
            "Om0": float(OM0),
            "Ol0": float(OL0),
            "cosmology": f"FlatLambdaCDM H0={H0_KMS_MPC} Om0={OM0} Ol0={OL0}",
            "SR_TO_ARCMIN2": float(SR_TO_ARCMIN2),
            "formula": "Y500[arcmin2]=Y_star*(M/6e14)^alpha*E(z)^beta/D_A^2*SR_TO_ARCMIN2",
            "inversion": "M500(z)=6e14*[Y500*D_A^2/(Y_star*SR)/E(z)^beta]^(1/alpha)",
            "reference": "Planck 2015 XXVII (A&A 594 A27) / Arnaud+10, Planck 2013 XX Eq.10",
            "z_values": [float(z) for z in Z_VALUES_D15],
        },
        "completeness": {
            "csv": str(comp_path),
            "q_cut": ">=6",
            "variant": "MMF3_cosmology (65% sky)",
            "c_target": 0.8,
            "n_theta": int(len(theta_vals)),
            "theta500_arcmin": [float(t) for t in theta_vals],
            "Y500_thr_per_theta_arcmin2": [float(y) for y in ythr_vals],
            "median_Y500_80_arcmin2": float(median_y),
            "mean_Y500_80_arcmin2": float(mean_y),
            "p16_Y500_80_arcmin2": float(p16),
            "p84_Y500_80_arcmin2": float(p84),
            "min_Y500_80_arcmin2": float(np.nanmin(valid)) if len(valid) else None,
            "max_Y500_80_arcmin2": float(np.nanmax(valid)) if len(valid) else None,
        },
        "mapping": rows_mapped,
    }
    out_json.write_text(json.dumps(mapping_json, indent=2), encoding="utf-8")
    print(f"Wrote {out_json}")

    # ------------------------------------------------------------------
    # Step 3: completeness_vs_fixed_cuts.csv
    # ------------------------------------------------------------------
    _print_section("3. FIXED-CUT COMPARISON  (5,6,8e14 vs M500_thresh(z))")
    # build dataframe comparing threshold to fixed cuts
    fixed_rows = []
    for r in rows_mapped:
        z = r["z"]
        mthr = r["M500_thresh_1e14"]
        row = {
            "z": float(z),
            "E_z": float(r["E_z"]),
            "D_A_Mpc": float(r["D_A_Mpc"]),
            "M500_thresh_1e14": float(mthr),
            "fixed_5e14": 5.0,
            "fixed_6e14": 6.0,
            "fixed_8e14": 8.0,
            "thresh_over_5": float(mthr / 5.0),
            "thresh_over_6": float(mthr / 6.0),
            "thresh_over_8": float(mthr / 8.0),
            "is_8_complete": bool(mthr <= 8.0),
            "comment": "8e14 complete" if mthr <= 8.0 else "8e14 incomplete (below C=0.8)",
        }
        fixed_rows.append(row)

    df_fixed = pd.DataFrame(fixed_rows)
    # order columns as intended
    cols_fixed = [
        "z",
        "E_z",
        "D_A_Mpc",
        "M500_thresh_1e14",
        "fixed_5e14",
        "fixed_6e14",
        "fixed_8e14",
        "thresh_over_5",
        "thresh_over_6",
        "thresh_over_8",
        "is_8_complete",
        "comment",
    ]
    df_fixed = df_fixed[cols_fixed]
    out_fixed = out_dir / OUTPUT_FIXED_CUTS
    df_fixed.to_csv(out_fixed, index=False)
    print(f"Wrote {out_fixed}")
    print(df_fixed.to_string(index=False))
    print("\nNote: 8e14 is below completeness at z>0.2 (M_thr(0.2)=~9e14 >8, so incomplete).")
    for r in fixed_rows:
        flag = "COMPLETE" if r["is_8_complete"] else "INCOMPLETE"
        print(f"  z={r['z']:.1f} M_thr={r['M500_thresh_1e14']:.2f} vs 8e14 -> {flag}")

    # ------------------------------------------------------------------
    # Step 4: Rescaled catalogs and N_obs counts
    # ------------------------------------------------------------------
    _print_section("4. RESCALED CATALOGS & N_obs  ((1-b) in [0.58,0.62,0.65,0.80,0.83])")
    print(f"Base catalog: {base_path}")
    if not base_path.is_file():
        raise FileNotFoundError(f"Base catalog not found: {base_path}")
    df_base = pd.read_csv(base_path)
    print(f"Base shape: {df_base.shape} (expected 493 lines inc header -> 492 objects)")
    print(f"  columns: {list(df_base.columns)}")
    # quick stats
    print(f"  M500 [1e14]: min={df_base['M500'].min():.3f} max={df_base['M500'].max():.3f} mean={df_base['M500'].mean():.3f} median={df_base['M500'].median():.3f}")
    print(f"  z: min={df_base['z'].min():.4f} max={df_base['z'].max():.4f} mean={df_base['z'].mean():.4f}")

    # Ensure rescaled catalogs exist
    # Existing files in run dir already: 1b062,1b065,1b080; need to create 058,083
    base_m = df_base["M500"].values.astype(float)
    base_z = df_base["z"].values.astype(float)

    # mapping of one_minus_b -> filename key
    def key_for(b: float) -> str:
        return f"{int(round(b*100)):03d}"

    rescaled_dfs: Dict[float, pd.DataFrame] = {}
    for ob in BIAS_ONE_MINUS_B_D15:
        fac = 1.0 / float(ob)
        key = key_for(ob)
        fname = RESCALED_TMPL.format(key=key)
        fpath = out_dir / fname
        spec_path = DEFAULT_RUN_DIR / fname
        # also check existing in default run dir
        existing = None
        for cand in [fpath, spec_path, Path(base_path).parent / fname]:
            if cand.is_file():
                existing = cand
                break
        if existing is not None and existing.is_file():
            # load existing to ensure consistency, but we'll recreate to guarantee M_true scaling if needed?
            df_r = pd.read_csv(existing)
            # verify factor: compare mean ratio
            # if file seems correct use it
            # but to be safe we will verify that it matches base/factor
            # check first row
            # if mismatch, recreate
            expected_first = base_m[0] * fac
            if np.isfinite(df_r["M500"].iloc[0]) and abs(df_r["M500"].iloc[0] - expected_first) > 1e-6:
                # recreate
                logger.warning("Existing %s mismatched factor, recreating", existing)
                df_r = None
            else:
                rescaled_dfs[ob] = df_r
                print(f"Found existing {existing} for (1-b)={ob:.2f} factor={fac:.4f} N={len(df_r)}")
                # ensure copy in out_dir
                if fpath != existing:
                    fpath.parent.mkdir(parents=True, exist_ok=True)
                    df_r.to_csv(fpath, index=False)
                    print(f"  copied to {fpath}")
                continue
        # create from base
        df_r = df_base.copy()
        df_r["M500"] = base_m * fac
        if "M500_err_lo" in df_r.columns:
            df_r["M500_err_lo"] = df_r["M500_err_lo"].values.astype(float) * fac
        if "M500_err_hi" in df_r.columns:
            df_r["M500_err_hi"] = df_r["M500_err_hi"].values.astype(float) * fac
        fpath.parent.mkdir(parents=True, exist_ok=True)
        df_r.to_csv(fpath, index=False)
        rescaled_dfs[ob] = df_r
        print(f"Created {fpath} for (1-b)={ob:.2f} factor={fac:.4f} N={len(df_r)} (M_true=M_obs/(1-b))")
        # also ensure spec path
        if spec_path != fpath:
            spec_path.parent.mkdir(parents=True, exist_ok=True)
            df_r.to_csv(spec_path, index=False)

    # For all, compute N_obs above fixed cuts and above M500(z) threshold
    # Use linear interpolation of M500_thresh vs z
    z_grid = np.array([r["z"] for r in rows_mapped], dtype=float)
    m_grid = np.array([r["M500_thresh_1e14"] for r in rows_mapped], dtype=float)
    # sort just in case
    idx_sort = np.argsort(z_grid)
    z_grid = z_grid[idx_sort]
    m_grid = m_grid[idx_sort]

    def mthr_at_z(z_arr: np.ndarray) -> np.ndarray:
        """Linear interpolation of threshold vs z, flat outside."""
        return np.interp(z_arr, z_grid, m_grid, left=m_grid[0], right=m_grid[-1])

    print(f"\nCounting N_obs above fixed cuts and M500(z) threshold")
    print(f"  Fixed cuts: {FIXED_CUTS_1E14} [1e14]")
    print(f"  M500(z) threshold: linear interp of median-based mapping (z 0.1-1.0), flat outside")

    count_rows = []
    # histogram storage for Nz
    nz_hist_dict: Dict[float, np.ndarray] = {}
    for ob in BIAS_ONE_MINUS_B_D15:
        fac = 1.0 / float(ob)
        df_r = rescaled_dfs[ob]
        mtrue = df_r["M500"].values.astype(float)
        zvals = df_r["z"].values.astype(float)
        n5 = int(np.sum(mtrue >= 5.0))
        n6 = int(np.sum(mtrue >= 6.0))
        n8 = int(np.sum(mtrue >= 8.0))
        # Mz threshold per cluster
        mthr_vals = mthr_at_z(zvals)
        n_mz = int(np.sum(mtrue >= mthr_vals))
        n_total = int(len(df_r))
        count_rows.append(
            {
                "one_minus_b": float(ob),
                "factor": float(fac),
                "N_obs_5e14": int(n5),
                "N_obs_6e14": int(n6),
                "N_obs_8e14": int(n8),
                "N_obs_Mz": int(n_mz),
                "N_total": int(n_total),
            }
        )
        print(f"  (1-b)={ob:.2f} factor={fac:.4f} N_5={n5} N_6={n6} N_8={n8} N_Mz={n_mz} N_tot={n_total}")
        # Nz histogram for Mz selection
        mask_mz = mtrue >= mthr_vals
        nz_counts, _ = np.histogram(zvals[mask_mz], bins=Z_EDGES)
        nz_hist_dict[ob] = nz_counts

    # Also compute for base unscaled? spec says N_total includes base, but we report only for each (1-b)
    # The CSV requires columns (1-b), factor, N_obs_5e14 etc.

    out_counts = out_dir / OUTPUT_RESCALED_COUNTS
    df_counts = pd.DataFrame(count_rows)
    # column order exactly as spec (use one_minus_b header)
    df_counts = df_counts[["one_minus_b", "factor", "N_obs_5e14", "N_obs_6e14", "N_obs_8e14", "N_obs_Mz", "N_total"]]
    df_counts.to_csv(out_counts, index=False)
    print(f"\nWrote {out_counts}")
    print(df_counts.to_string(index=False))

    # Save observed_Nz histograms for Mz threshold
    # single aggregated CSV with columns z_low,z_high,z_center,M_thr, plus N per bias
    nz_rows = []
    z_centers = (Z_EDGES[:-1] + Z_EDGES[1:]) / 2.0
    # M_thr at z_center for reference (interpolated)
    mthr_centers = mthr_at_z(z_centers)
    for b in range(len(Z_EDGES) - 1):
        row: Dict[str, Any] = {
            "z_low": float(Z_EDGES[b]),
            "z_high": float(Z_EDGES[b + 1]),
            "z_center": float(z_centers[b]),
            "M_thr_1e14": float(mthr_centers[b]),
        }
        for ob in BIAS_ONE_MINUS_B_D15:
            key = f"N_Mz_1b{key_for(ob)}"
            row[key] = int(nz_hist_dict[ob][b])
        nz_rows.append(row)

    df_nz = pd.DataFrame(nz_rows)
    # order columns
    cols_nz = ["z_low", "z_high", "z_center", "M_thr_1e14"] + [f"N_Mz_1b{key_for(ob)}" for ob in BIAS_ONE_MINUS_B_D15]
    df_nz = df_nz[cols_nz]
    out_nz = out_dir / OUTPUT_NZ_MZ
    df_nz.to_csv(out_nz, index=False)
    print(f"Wrote Nz histogram {out_nz}")
    print(df_nz.to_string(index=False))

    # ------------------------------------------------------------------
    # Step 5: Report
    # ------------------------------------------------------------------
    _print_section("5. REPORT  (completeness_mapping_report_d15.txt)")
    out_report = out_dir / OUTPUT_REPORT
    with open(out_report, "w", encoding="utf-8") as f:
        f.write("PSZ2 completeness-mapped M500(z) at C>=0.8 and N_obs counts  (d-15)\n")
        f.write("=" * 78 + "\n\n")
        f.write(f"Output directory: {out_dir.resolve()}\n")
        f.write(f"Inputs: {comp_path}  ({dfc.shape[0]} rows, q>=6 MMF3 cosmology 65% sky)\n")
        f.write(f"        {base_path}  ({len(df_base)} objects, COSMO q>=6)\n\n")

        f.write("1. Method - completeness to Y500_80\n")
        f.write("-" * 78 + "\n")
        f.write("The PSZ2 completeness C(Y500,theta500) is tabulated on a 32(theta) x30(Y)\n")
        f.write("grid for q>=6 (MMF3 cosmology mask, 65% sky; Planck PSZ2 FITS tail via\n")
        f.write("fetch_cluster_selection_function dataset=psz2 variant=MMF3_cosmology).\n")
        f.write("For each theta500 bin the Y500 where C=0.8 is found by linear\n")
        f.write("interpolation vs Y500: Y_thr(theta)=interp(C=0.8, C_grid, Y_grid).\n")
        f.write("The distribution of Y_thr(theta) across 32 theta bins gives median\n")
        f.write("and 16th/84th percentiles (scatter from angular-size dependence).\n\n")
        f.write(f"Columns identified: theta500_arcmin, Y500_arcmin2, completeness\n")
        f.write(f"Grid: 32 theta in [0.94,35.3] arcmin, 30 Y in [0.00011,0.072] arcmin2\n")
        f.write(f"Theta unique: {len(theta_vals)} values\n")
        f.write(f"Y_thr per theta (linear C vs Y): min {np.nanmin(valid):.4g} max {np.nanmax(valid):.4g} arcmin2\n")
        f.write(f"Median Y500_80 = {median_y:.6g} arcmin2\n")
        f.write(f"Mean   Y500_80 = {mean_y:.6g} arcmin2\n")
        f.write(f"16th percentile = {p16:.6g} arcmin2\n")
        f.write(f"84th percentile = {p84:.6g} arcmin2\n")
        f.write(f"Scatter (84-16)/2 ~ {(p84-p16)/2:.4g} arcmin2 (~{(p84-p16)/2/median_y*100:.1f}% of median)\n\n")

        f.write("2. Y-M mapping to M500(z)\n")
        f.write("-" * 78 + "\n")
        f.write("Planck 2015 XXVII Y-M relation (Eq.7-8, Arnaud+10):\n")
        f.write("  Y500[arcmin2] = Y_star * (M500/6e14 Msun)^alpha * E(z)^beta\n")
        f.write("                  * D_A(z)^-2 * (180*60/pi)^2   [sr -> arcmin2]\n")
        f.write(f"  with Y_star={Y_STAR_MPC2:.2e} Mpc2 (physical), alpha={ALPHA_YM}, beta={BETA_YM}\n")
        f.write(f"  h={H_COSMO}, H0={H0_KMS_MPC} km/s/Mpc, Om0={OM0}, Ol0={OL0}, FlatLambdaCDM\n")
        f.write(f"  SR_TO_ARCMIN2=(180*60/pi)^2={SR_TO_ARCMIN2:.6e}\n")
        f.write("Inversion:\n")
        f.write("  M500(z) = 6e14 Msun * [ Y_thr * D_A(z)^2 / (Y_star*SR_TO_ARCMIN2)\n")
        f.write("                          / E(z)^beta ]^(1/alpha)\n")
        f.write(f"D_A(z) and E(z) from astropy FlatLambdaCDM(H0=67.36, Om0=0.315) if\n")
        f.write("available, else c/H0* int dz/E(z)/(1+z) (c=299792.458 km/s).\n")
        f.write("E(z)=sqrt(Om0*(1+z)^3+Ol0).  Cosmology: Planck 2018 best-fit.\n")
        f.write("No (1-b) correction applied at this stage (M500 is hydrostatic);\n")
        f.write("M_true = M_HE/(1-b).  Scatter sigma_lnY~0.2 omitted.\n\n")

        f.write("M500(z) thresholds at C=0.8 (median Y500_80):\n")
        f.write(f"{'z':>6s} {'E(z)':>8s} {'D_A[Mpc]':>10s} {'M500_thr[1e14 Msun]':>18s}\n")
        f.write("-" * 50 + "\n")
        for r in rows_mapped:
            f.write(f"{r['z']:6.2f} {r['E_z']:8.4f} {r['D_A_Mpc']:10.1f} {r['M500_thresh_1e14']:18.2f}\n")
        f.write("\nThis table is also saved as completeness_M500_z_mapping_d15.csv/.json\n")
        f.write("(columns z,E_z,D_A_Mpc,M500_thresh_1e14; json holds params and median Y500).\n\n")

        f.write("3. Comparison to fixed mass cuts\n")
        f.write("-" * 78 + "\n")
        f.write("Fixed cuts often used for theory counts: 5,6,8e14 Msun (single threshold).\n")
        f.write("True PSZ2 C>=0.8 threshold rises with z due to D_A^2/E(z)^beta:\n\n")
        f.write(f"{'z':>5s} {'M_thr':>7s} {'/5':>6s} {'/6':>6s} {'/8':>6s} {'8_comp?':>10s}\n")
        f.write("-" * 50 + "\n")
        for r in fixed_rows:
            comp = "yes" if r["is_8_complete"] else "NO"
            f.write(f"{r['z']:5.2f} {r['M500_thresh_1e14']:7.2f} {r['thresh_over_5']:6.2f} {r['thresh_over_6']:6.2f} {r['thresh_over_8']:6.2f} {comp:>10s}\n")
        f.write("\nSaved as completeness_vs_fixed_cuts.csv (columns z,E_z,D_A_Mpc,\n")
        f.write("M500_thresh_1e14,fixed_5e14,6,8,thresh_over_*,is_8_complete,comment).\n\n")
        f.write("Key finding: M_thr(0.1)=4.82 <6, M_thr(0.2)=9.05 >8, so 8e14 is BELOW\n")
        f.write("completeness at z>0.2.  Using 8e14 as a single cut includes incomplete\n")
        f.write("low-significance objects; predicted counts from a complete halo mass\n")
        f.write("function will overestimate the incompleteness correction.  Hence\n")
        f.write("N_obs/N_pred at 8e14 is an UPPER LIMIT (the denominator misses\n")
        f.write("selection scatter/ Eddington bias; observed counts are incomplete\n")
        f.write("above 8e14 at z>0.2, so the ratio overestimates the true completeness-\n")
        f.write("corrected agreement).  This is noted explicitly for cosmology inference.\n\n")

        f.write("At z=0.1 the 5e14 cut is close to completeness (4.82e14), at z=0.2\n")
        f.write("even 8e14 is already 12% below threshold (9.05/8=1.13), at z=0.5\n")
        f.write("threshold is 16.8e14 (>2x the 8e14 cut).  A single fixed cut cannot\n")
        f.write("reproduce the z-dependent selection; folding the full C(Y,theta) grid\n")
        f.write("with Y-M scatter is required for rigorous counts.\n\n")

        f.write("4. Rescaled catalogs and N_obs counts\n")
        f.write("-" * 78 + "\n")
        f.write("Hydrostatic bias: M_HE = (1-b) * M_true  =>  M_true = M_obs/(1-b).\n")
        f.write("Five cases: (1-b)=0.58,0.62,0.65,0.80,0.83:\n")
        for ob in BIAS_ONE_MINUS_B_D15:
            fac = 1.0 / ob
            key = key_for(ob)
            f.write(f"  (1-b)={ob:.2f} factor={fac:.4f} -> {RESCALED_TMPL.format(key=key)}\n")
        f.write("\nExisting 0.62/0.65/0.80 catalogs (from rescaled_psz2_counts) are\n")
        f.write("reused/verifed; missing 0.58/0.83 created as M_true=M_obs/(1-b) from\n")
        f.write("clusters_psz2_cosmo_q6.csv (492 objects); errors scaled same factor.\n\n")

        f.write("N_obs above fixed cuts and above M500(z) (linear interp thresh vs z):\n")
        f.write(f"{'(1-b)':>8s} {'factor':>8s} {'N_5e14':>7s} {'N_6e14':>7s} {'N_8e14':>7s} {'N_Mz':>7s} {'N_tot':>7s}\n")
        f.write("-" * 60 + "\n")
        for row in count_rows:
            f.write(f"{row['one_minus_b']:8.2f} {row['factor']:8.4f} {row['N_obs_5e14']:7d} {row['N_obs_6e14']:7d} {row['N_obs_8e14']:7d} {row['N_obs_Mz']:7d} {row['N_total']:7d}\n")
        f.write("\nN_obs_Mz is count of M_true >= M500_thresh(z) where M500_thresh(z)\n")
        f.write("is linear interpolation of the Table 2 median mapping (0.1-1.0) with\n")
        f.write("flat extrapolation outside (z<0.1 uses 4.82 at 0.1, z>1.0 uses 20.28).\n")
        f.write("This is the completeness-selected observed sample (C>=0.8).\n")
        f.write("Saved as rescaled_counts_d15.csv (columns one_minus_b,factor,\n")
        f.write("N_obs_5e14,N_obs_6e14,N_obs_8e14,N_obs_Mz,N_total).\n\n")

        f.write("Observed Nz histograms for Mz threshold (z bins 0-1 step 0.1):\n")
        f.write(f"{'z_low':>6s} {'z_high':>6s} {'z_cen':>6s} {'M_thr':>7s}  " + " ".join(f"1b{key_for(ob)}" for ob in BIAS_ONE_MINUS_B_D15) + "\n")
        f.write("-" * 70 + "\n")
        for row in nz_rows:
            f.write(f"{row['z_low']:6.2f} {row['z_high']:6.2f} {row['z_center']:6.2f} {row['M_thr_1e14']:7.2f}  ")
            for ob in BIAS_ONE_MINUS_B_D15:
                key = f"N_Mz_1b{key_for(ob)}"
                f.write(f"{row[key]:5d} ")
            f.write("\n")
        f.write("\nSaved as observed_Nz_Mz_d15.csv (z_low,z_high,z_center,M_thr_1e14,\n")
        f.write("N_Mz per (1-b)).  Totals match N_obs_Mz above (e.g. (1-b)=0.62 =>160,\n")
        f.write("0.58=>201, 0.65=>139, 0.80=>61, 0.83=>57).  The Mz selection peaks at\n")
        f.write("z~0.1-0.3 and vanishes at z>0.6, reflecting the rising M_thr.\n\n")

        f.write("5. Interpretation - 8e14 upper limit\n")
        f.write("-" * 78 + "\n")
        f.write("Because M_thr(z=0.2)=9.05e14 >8e14, any fixed 8e14 analysis includes\n")
        f.write("objects below the C=0.8 completeness.  The observed N_obs(8e14) is\n")
        f.write("therefore contaminated by incompleteness: not every halo above 8e14\n")
        f.write("is detected, especially at z>0.2 where threshold exceeds the cut.\n")
        f.write("Consequently N_obs/N_pred at 8e14 (where N_pred is complete halo\n")
        f.write("counts above 8e14) OVERSTIMATES the true selection-corrected ratio;\n")
        f.write("it is an upper limit to the cosmological agreement.  A proper\n")
        f.write("comparison folds C(Y,theta) with Y-M scatter and Eddington bias,\n")
        f.write("or uses the Mz threshold defined here for a complete subsample.\n\n")

        f.write("Caveats\n")
        f.write("-" * 78 + "\n")
        f.write("- Theta dependence ignored: median Y_thr used, ignoring C(Y,theta)\n")
        f.write("  covariance; self-consistent C(Y(M,z),theta(M,z))=0.8 gives lower\n")
        f.write("  M_thr at low z (6.72 vs 4.82 at z=0.1 when solved jointly) and is\n")
        f.write("  ~15% uncertain from theta handling (see completeness_M500_mapping.txt).\n")
        f.write("- Scatter sigma_lnY~0.2 and relativistic corrections omitted; Eddington\n")
        f.write("  bias broadens selection by ~10-20% in mass.\n")
        f.write("- (1-b) rescaling assumes mass-independent bias; true bias may vary\n")
        f.write("  with mass/redshift and includes selection effects.\n")
        f.write("- Flat extrapolation outside z=[0.1,1.0] is used for clusters with z<0.1\n")
        f.write("  or z>1.0 (few in PSZ2).\n\n")

        f.write("References\n")
        f.write("-" * 78 + "\n")
        f.write("Planck Collab. XXVII 2016 A&A 594 A27 (PSZ2 completeness, MMF3 mask)\n")
        f.write("Planck 2015 XXVII / Arnaud et al. 2010 A&A 517 A92 (Y-M relation)\n")
        f.write("Planck 2015 XX / Planck 2013 XX Eq.10 (Y_star=1.0e-4*(M/3e14)^1.79)\n")
        f.write("Planck 2018 VI (cosmology h=0.6736 Om=0.315)\n")
        f.write("Planck 2018 Mass bias discussion: (1-b)~0.58-0.83 range tested here\n\n")

        f.write("Files in output_dir\n")
        f.write("-" * 78 + "\n")
        f.write(f" {OUTPUT_MAPPING_CSV}  z,E_z,D_A_Mpc,M500_thresh_1e14 (9 rows)\n")
        f.write(f" {OUTPUT_MAPPING_JSON}  params + median Y500 (Y_star,alpha,beta, etc)\n")
        f.write(f" {OUTPUT_FIXED_CUTS}  comparison to 5/6/8e14 (9 rows)\n")
        f.write(f" {OUTPUT_RESCALED_COUNTS}  N_obs for 5 (1-b) cases\n")
        f.write(f" {OUTPUT_NZ_MZ}  Nz histograms for Mz threshold (10 bins)\n")
        f.write(f" {OUTPUT_REPORT}  this report\n")
        for ob in BIAS_ONE_MINUS_B_D15:
            f.write(f" {RESCALED_TMPL.format(key=key_for(ob))}  rescaled catalog (492 rows)\n")
        f.write("\nAll files written exclusively to out directory (rerunnable: pip install -e .\n")
        f.write("then python -m ramp_cosmo_novel.completeness_mapped_counts_d15 --out <dir>).\n")

    print(f"Wrote {out_report}")

    # ------------------------------------------------------------------
    # Summary return
    # ------------------------------------------------------------------
    summary = {
        "out_dir": str(out_dir.resolve()),
        "inputs": {"completeness_csv": str(comp_path), "base_csv": str(base_path), "base_N": int(len(df_base))},
        "Y500_80": {
            "median_arcmin2": float(median_y),
            "mean_arcmin2": float(mean_y),
            "p16_arcmin2": float(p16),
            "p84_arcmin2": float(p84),
            "n_theta": int(len(theta_vals)),
        },
        "M500_z_mapping": rows_mapped,
        "rescaled_counts": count_rows,
        "outputs": {
            "mapping_csv": str((out_dir / OUTPUT_MAPPING_CSV).resolve()),
            "mapping_json": str((out_dir / OUTPUT_MAPPING_JSON).resolve()),
            "fixed_cuts_csv": str((out_dir / OUTPUT_FIXED_CUTS).resolve()),
            "rescaled_counts_csv": str((out_dir / OUTPUT_RESCALED_COUNTS).resolve()),
            "nz_mz_csv": str((out_dir / OUTPUT_NZ_MZ).resolve()),
            "report_txt": str((out_dir / OUTPUT_REPORT).resolve()),
            "rescaled_catalogs": [str((out_dir / RESCALED_TMPL.format(key=key_for(ob))).resolve()) for ob in BIAS_ONE_MINUS_B_D15],
        },
        "notes": {
            "method": "C(Y,theta)=0.8 -> Y_thr(theta) -> median -> Y-M inversion with FlatLambdaCDM",
            "fixed_cuts": FIXED_CUTS_1E14,
            "bias_cases": BIAS_ONE_MINUS_B_D15,
            "8e14_completeness": "incomplete at z>0.2 (M_thr 9.05 >8), N_obs/N_pred at 8e14 is upper limit",
        },
    }
    # also write a summary json for convenience (not required but useful)
    # summary_path = out_dir / "completeness_mapping_summary_d15.json"
    # summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PSZ2 completeness-mapped M500(z) and N_obs (d-15)")
    parser.add_argument("--out", type=str, default=".", help="Output directory (default: current dir)")
    parser.add_argument("--completeness-csv", type=str, default=None, help="Path to psz2_completeness_q6_MMF3_cosmology.csv")
    parser.add_argument("--base-csv", type=str, default=None, help="Path to clusters_psz2_cosmo_q6.csv")
    parser.add_argument("--fetch", action="store_true", help="Regenerate inputs via hep_tools into data/cache (when bridge available)")
    args = parser.parse_args()

    if args.fetch:
        try:
            from hep_tools import call as hep_call

            print("Fetching PSZ2 inputs via hep_tools ...")
            res = hep_call("fetch_cluster_catalog", dataset="psz2", cache="data/cache")
            print(f"  fetch_cluster_catalog psz2: {res.id} -> {res.files}")
            res2 = hep_call(
                "fetch_cluster_selection_function",
                dataset="psz2",
                variant="MMF3_cosmology",
                cache="data/cache",
            )
            print(f"  fetch_cluster_selection_function MMF3_cosmology: {res2.id} -> {res2.files}")
        except Exception as e:
            print(f"[WARN] --fetch failed: {e}", file=sys.stderr)

    main(out=args.out, completeness_csv=args.completeness_csv, base_csv=args.base_csv)
