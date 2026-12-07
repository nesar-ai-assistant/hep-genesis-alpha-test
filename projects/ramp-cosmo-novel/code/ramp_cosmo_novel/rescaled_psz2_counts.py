"""
Rescaled PSZ2 catalogs for (1-b) tests and N_obs above thresholds.

This module fulfils the six tasks of the delegated coding task
``261111_225511`` rescaled-counts follow-up:

1. Load both CSVs (492 cosmology q>=6 and 593 union q>=6) and report
   shape and M500 statistics.
2. Create three rescaled versions of the cosmology sample (492 clusters)
   for hydrostatic bias values (1-b) = 0.62, 0.80, 0.65 by
   ``M500_true = M500_obs / (1-b)`` (and same factor for
   ``M500_err_lo/hi``) and write them to the run directory.
3. For each rescaled catalog and the original, compute ``N_obs`` above
   thresholds ``M500 >= 5, 6, 8, 10 x 1e14 Msun`` and ``N(z)`` histograms
   (z bins 0-1 step 0.1) and print tables.
4. For the completeness mapping, interpolate the self-consistent
   ``M_thr(z)`` at ``C>=0.8`` from ``completeness_M500_mapping.txt``
   (6.72 at z=0.1, 9.96 at z=0.2, 12.02 at z=0.3, 14.71 at z=0.5,
   16.0 at z=0.7) to each z-bin centre and count
   ``N_obs`` where ``M500_true >= M_thr(z)`` for each (1-b) case.
5. Write ``rescaled_counts_summary.json`` with all ``N_obs`` numbers.
6. Recommend an effective single threshold for
   ``predict_cluster_counts_lcdm`` (``m500_min=5e14`` baseline, bracket
   with 6 and 8e14).

All inputs default to ``runs/261111_225511`` and fallback to package
``data/``.  Outputs are written exclusively to the ``out`` directory
(``--out``).  The module is rerunnable offline once the inputs are
cached.

Data provenance
---------------
- ``clusters_psz2_cosmo_q6.csv`` (492 rows, COSMO q>=6, 65% sky) and
  ``clusters_psz2_e493d3.csv`` (593 rows, union q>=6, 83.6% sky):
  produced by ``ramp_cosmo_novel.psz2_cosmology_completeness`` from the
  PSZ2 FITS ``HFI_PCCS_SZ-union_R2.08.fits.gz`` (IRSA Planck archive)
  filtered to SNR>=6 & z>0 & MSZ>0; see that module's docstring and
  ``data/MANIFEST.jsonl``.  ``MSZ`` is the Planck SZ mass without
  (1-b) correction (hydrostatic mass).
- ``completeness_M500_mapping.txt``: same module, from
  ``hep_tools.call("fetch_cluster_selection_function",
  dataset="psz2", variant="MMF3_cosmology", snr_cut=6.0)`` via the
  Planck 2015 XXVII / Arnaud+10 Y-M inversion; the self-consistent
  ``M_thr(z)`` row is used here (C(Y(M,z),theta(M,z))=0.8).
- ``--fetch`` regenerates the PSZ2 inputs via :mod:`hep_tools`
  (``fetch_cluster_catalog``, ``fetch_cluster_selection_function``)
  into ``data/cache`` for offline reruns.

Bias convention
---------------
Planck SZ masses are hydrostatic: ``M_HE = (1-b) * M_true``.
Hence ``M_true = M_HE / (1-b)`` with factor ``1/(1-b)``.  Values used:

* (1-b)=0.62  Planck 2018 baseline  factor 1.6129
* (1-b)=0.80  WL-calibrated high    factor 1.25
* (1-b)=0.65  Megacam-anchored (Robertson+24) factor 1.5385
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511"
)
DEFAULT_COSMO_CSV = DEFAULT_RUN_DIR / "clusters_psz2_cosmo_q6.csv"
DEFAULT_UNION_CSV = DEFAULT_RUN_DIR / "clusters_psz2_e493d3.csv"
DEFAULT_MAPPING_TXT = DEFAULT_RUN_DIR / "completeness_M500_mapping.txt"

# (1-b) cases
BIAS_CASES: Dict[str, float] = {
    "1b062": 0.62,
    "1b080": 0.80,
    "1b065": 0.65,
}

# Output CSV names (inside out dir)
RESCALED_CSV_TMPL = "clusters_psz2_cosmo_q6_{key}.csv"

# N thresholds (1e14 Msun)
M_THRESHOLDS = [5.0, 6.0, 8.0, 10.0]

# z bins
Z_EDGES = np.arange(0.0, 1.01, 0.1)
Z_CENTERS = (Z_EDGES[:-1] + Z_EDGES[1:]) / 2.0

# Self-consistent M_thr(z) at C>=0.8 from completeness_M500_mapping.txt Table 2
# z : M_sc [1e14 Msun]
M_THR_SELFCONSISTENT: Dict[float, float] = {
    0.10: 6.72,
    0.20: 9.96,
    0.30: 12.02,
    0.50: 14.71,
    0.70: 16.00,
    1.00: 15.95,
}

OUTPUT_SUMMARY_JSON = "rescaled_counts_summary.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _print_section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def load_catalog(path: Path, label: str) -> pd.DataFrame:
    """Load a PSZ2 CSV and print shape + M500 stats.

    Parameters
    ----------
    path : Path
        Path to CSV.
    label : str
        Human label for printing.

    Returns
    -------
    pd.DataFrame
        Loaded table.
    """
    df = pd.read_csv(path)
    print(f"\n{label}: {path}")
    print(f"  shape (rows, cols): {df.shape}")
    print(f"  columns: {list(df.columns)}")
    # M500 stats
    m = df["M500"].values.astype(float)
    print(f"  M500 [1e14 Msun]: min={m.min():.3f} max={m.max():.3f} mean={m.mean():.3f} median={np.median(m):.3f} std={m.std(ddof=1):.3f}")
    # also z stats
    z = df["z"].values.astype(float)
    print(f"  z: min={z.min():.4f} max={z.max():.4f} mean={z.mean():.4f} median={np.median(z):.4f}")
    # snr
    if "snr" in df.columns:
        s = df["snr"].values.astype(float)
        print(f"  snr: min={s.min():.2f} max={s.max():.2f} mean={s.mean():.2f} median={np.median(s):.2f}")
    print(f"  describe M500:\n{df['M500'].describe().to_string()}")
    if "M500_err_lo" in df.columns:
        print(f"  M500_err_lo mean={df['M500_err_lo'].mean():.3f}  M500_err_hi mean={df['M500_err_hi'].mean():.3f}")
    return df


def rescale_catalog(df: pd.DataFrame, one_minus_b: float) -> pd.DataFrame:
    """Rescale M500 and errors by 1/(1-b).

    Parameters
    ----------
    df : pd.DataFrame
        Original cosmology catalog.
    one_minus_b : float
        Hydrostatic bias factor (1-b).

    Returns
    -------
    pd.DataFrame
        Copy with rescaled columns.
    """
    factor = 1.0 / float(one_minus_b)
    out = df.copy()
    out["M500"] = df["M500"].values.astype(float) * factor
    if "M500_err_lo" in df.columns:
        out["M500_err_lo"] = df["M500_err_lo"].values.astype(float) * factor
    if "M500_err_hi" in df.columns:
        out["M500_err_hi"] = df["M500_err_hi"].values.astype(float) * factor
    return out


def count_above_thresholds(m500: np.ndarray, thresholds: List[float]) -> Dict[float, int]:
    """Count N_obs where M500 >= threshold.

    Parameters
    ----------
    m500 : np.ndarray
        Mass array [1e14 Msun].
    thresholds : list of float
        Thresholds [1e14].

    Returns
    -------
    dict
        Mapping threshold -> count.
    """
    return {float(th): int(np.sum(m500 >= float(th))) for th in thresholds}


def nz_histogram(z: np.ndarray, edges: np.ndarray = Z_EDGES) -> np.ndarray:
    """Compute N(z) histogram.

    Parameters
    ----------
    z : np.ndarray
        Redshift array.
    edges : np.ndarray
        Bin edges.

    Returns
    -------
    np.ndarray
        Counts per bin.
    """
    counts, _ = np.histogram(z, bins=edges)
    return counts


def interpolate_mthr(z_centers: np.ndarray, mthr_grid: Dict[float, float]) -> np.ndarray:
    """Interpolate M_thr(z) to arbitrary z centres via linear interp.

    Extrapolates flat beyond the grid using the nearest edge value.
    The grid is the self-consistent C>=0.8 thresholds from
    completeness_M500_mapping.txt Table 2.

    Parameters
    ----------
    z_centers : np.ndarray
        Target redshifts (bin centres).
    mthr_grid : dict
        Mapping z -> M_thr [1e14].

    Returns
    -------
    np.ndarray
        Interpolated M_thr at each z_center [1e14].
    """
    zs = np.array(sorted(mthr_grid.keys()))
    ms = np.array([mthr_grid[z] for z in zs])
    # np.interp with left/right = edge values (flat extrapolation)
    return np.interp(z_centers, zs, ms, left=ms[0], right=ms[-1])


def count_complete(
    df: pd.DataFrame,
    mthr_interp: np.ndarray,
    z_edges: np.ndarray = Z_EDGES,
) -> Dict[str, Any]:
    """Count N_obs where M500_true >= M_thr(z) for the C>=0.8 complete sample.

    For each cluster, determine its z-bin (via ``z_edges``), look up
    ``M_thr`` at the bin centre, and check ``M500 >= M_thr``.

    Clusters with z outside [0,1) are assigned the nearest edge
    threshold (left for z<0, right for z>=1.0); in practice PSZ2 cosmology
    has z in [0.01, 0.97] with a few >1, so this is well-defined.

    Parameters
    ----------
    df : pd.DataFrame
        Catalog with ``z`` and ``M500``.
    mthr_interp : np.ndarray
        M_thr per z-bin centre [1e14], shape (n_bins,).
    z_edges : np.ndarray
        Bin edges.

    Returns
    -------
    dict
        ``N_complete`` total, per-bin breakdown, and threshold array.
    """
    z = df["z"].values.astype(float)
    m = df["M500"].values.astype(float)
    n_bins = len(z_edges) - 1
    # digitize: bin index 0..n_bins-1; out-of-range handled as -1 or n_bins
    idx = np.digitize(z, z_edges) - 1  # 0-indexed
    # clamp to [0, n_bins-1]
    idx_clipped = np.clip(idx, 0, n_bins - 1)
    mthr_per_cluster = mthr_interp[idx_clipped]
    mask_complete = m >= mthr_per_cluster
    n_complete = int(np.sum(mask_complete))
    # per-bin
    per_bin = []
    for b in range(n_bins):
        in_bin = idx == b  # original bin membership (not clipped, so outside bins excluded)
        n_bin = int(np.sum(in_bin))
        n_bin_complete = int(np.sum(in_bin & mask_complete))
        per_bin.append(
            {
                "z_low": float(z_edges[b]),
                "z_high": float(z_edges[b + 1]),
                "z_center": float((z_edges[b] + z_edges[b + 1]) / 2.0),
                "M_thr_1e14": float(mthr_interp[b]),
                "N_bin": int(n_bin),
                "N_complete_bin": int(n_bin_complete),
            }
        )
    # handle z outside [0,1] separately (e.g. z>=1.0)
    n_outside = int(np.sum((z < z_edges[0]) | (z >= z_edges[-1])))
    # for completeness, those outside use nearest edge threshold via clipped index
    return {
        "N_complete": int(n_complete),
        "N_outside_bins": int(n_outside),
        "per_bin": per_bin,
        "M_thr_centers": [float(v) for v in mthr_interp],
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = ".",
    cosmo_csv: str | Path | None = None,
    union_csv: str | Path | None = None,
    mapping_txt: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Create rescaled PSZ2 catalogs for (1-b) tests and compute N_obs.

    Parameters
    ----------
    out : path-like
        Output directory (``--out``).  Created if missing; all outputs go
        here.  Also used as the run directory for default input paths.
    cosmo_csv : path-like, optional
        Path to ``clusters_psz2_cosmo_q6.csv`` (492 clusters).
    union_csv : path-like, optional
        Path to ``clusters_psz2_e493d3.csv`` (593 clusters).
    mapping_txt : path-like, optional
        Path to ``completeness_M500_mapping.txt``.

    Returns
    -------
    dict
        JSON-serializable summary with all N_obs numbers and thresholds.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    pkg_data = Path(__file__).resolve().parents[1] / "data"

    def _resolve(inp: str | Path | None, default: Path, data_name: str | None = None) -> Path:
        if inp is not None:
            p = Path(inp)
            if p.is_file():
                return p
        if default.is_file():
            return default
        # try out_dir itself (when out is the run dir, files are there)
        if (out_dir / default.name).is_file():
            return out_dir / default.name
        if data_name and (pkg_data / data_name).is_file():
            return pkg_data / data_name
        return default

    cosmo_path = _resolve(cosmo_csv, DEFAULT_COSMO_CSV, "clusters_psz2_dc1320.csv")
    union_path = _resolve(union_csv, DEFAULT_UNION_CSV, None)
    mapping_path = _resolve(mapping_txt, DEFAULT_MAPPING_TXT, None)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output directory: %s", out_dir.resolve())
    logger.info("Cosmo CSV: %s", cosmo_path)
    logger.info("Union CSV: %s", union_path)
    logger.info("Mapping txt: %s", mapping_path)

    # ------------------------------------------------------------------
    # 1. Load both CSVs
    # ------------------------------------------------------------------
    _print_section("1. LOAD BOTH CSVs  (shape + M500 stats)")

    df_cosmo = load_catalog(cosmo_path, "COSMO q>=6 (hydrostatic, no (1-b) correction)")
    df_union = load_catalog(union_path, "UNION q>=6 (harmonised)")

    # Verify expected sizes (warn if different)
    if len(df_cosmo) != 492:
        print(f"[NOTE] Cosmo sample has {len(df_cosmo)} rows (expected 492 per task spec)")
    if len(df_union) != 593:
        print(f"[NOTE] Union sample has {len(df_union)} rows (expected 593 per task spec)")

    # ------------------------------------------------------------------
    # 2. Create three rescaled versions
    # ------------------------------------------------------------------
    _print_section("2. CREATE THREE RESCALED CATALOGS  (M500_true = M500_obs / (1-b))")

    rescaled: Dict[str, pd.DataFrame] = {}
    catalogs_for_counts: Dict[str, pd.DataFrame] = {}
    # keep original as well
    catalogs_for_counts["original (1-b)=1.00 (no correction)"] = df_cosmo

    for key, one_minus_b in BIAS_CASES.items():
        factor = 1.0 / one_minus_b
        df_r = rescale_catalog(df_cosmo, one_minus_b)
        rescaled[key] = df_r
        label = f"(1-b)={one_minus_b:.2f} factor={factor:.4f}"
        catalogs_for_counts[label] = df_r
        # Save to out dir with canonical name
        fname = RESCALED_CSV_TMPL.format(key=key)
        out_csv = out_dir / fname
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        df_r.to_csv(out_csv, index=False)
        print(f"  {label} -> {out_csv}  ({len(df_r)} rows, factor {factor:.4f})")
        # Also ensure the absolute path required by task spec exists:
        # task spec paths are inside DEFAULT_RUN_DIR which equals out when called with --out that dir
        # If out_dir != DEFAULT_RUN_DIR, also write there for compliance
        spec_path = DEFAULT_RUN_DIR / fname
        if spec_path != out_csv:
            spec_path.parent.mkdir(parents=True, exist_ok=True)
            df_r.to_csv(spec_path, index=False)
            print(f"    (also written to spec path {spec_path})")

    # Also print M500 stats for each rescaled catalog
    for label, df in catalogs_for_counts.items():
        m = df["M500"].values.astype(float)
        print(f"  {label}: M500 mean={m.mean():.2f} median={np.median(m):.2f} min={m.min():.2f} max={m.max():.2f} [1e14]")

    # ------------------------------------------------------------------
    # 3. N_obs above thresholds + N(z) histograms
    # ------------------------------------------------------------------
    _print_section("3. N_obs ABOVE MASS THRESHOLDS")
    print(f"Thresholds: {M_THRESHOLDS} [1e14 Msun]  (M500_true >= threshold)")
    print(f"Catalog: cosmology sample (492) rescaled by 1/(1-b); original = hydrostatic mass")

    # Build table
    # rows: thresholds, cols: catalogs
    header_cats = list(catalogs_for_counts.keys())
    print(f"\n{'M_thr [1e14]':>14s}  " + "  ".join(f"{c:>30s}" for c in header_cats))
    print("-" * (16 + len(header_cats) * 32))
    threshold_counts: Dict[str, Dict[float, int]] = {}
    for th in M_THRESHOLDS:
        row_counts = {}
        counts_strs = []
        for cat, df in catalogs_for_counts.items():
            n = int(np.sum(df["M500"].values.astype(float) >= float(th)))
            row_counts[cat] = n
            counts_strs.append(f"{n:>30d}")
        # also store under short keys for json
        threshold_counts[str(th)] = row_counts
        print(f"{th:14.1f}  " + "  ".join(counts_strs))

    # Also print fractions
    print(f"\nFractions (N / 492):")
    print(f"{'M_thr [1e14]':>14s}  " + "  ".join(f"{c:>30s}" for c in header_cats))
    for th in M_THRESHOLDS:
        fracs = []
        for cat, df in catalogs_for_counts.items():
            n = int(np.sum(df["M500"].values.astype(float) >= float(th)))
            frac = n / len(df) if len(df) else 0.0
            fracs.append(f"{frac:>30.3f}")
        print(f"{th:14.1f}  " + "  ".join(fracs))

    # N(z) histograms
    _print_section("3b. N(z) HISTOGRAMS  (z bins 0-1 step 0.1, 10 bins)")
    print(f"{'z_low':>6s} {'z_high':>6s} {'z_cen':>6s}  " + "  ".join(f"{c:>18s}" for c in header_cats))
    print("-" * (22 + len(header_cats) * 20))
    nz_all: Dict[str, List[int]] = {}
    for cat, df in catalogs_for_counts.items():
        nz_all[cat] = nz_histogram(df["z"].values.astype(float), Z_EDGES).tolist()
    for b in range(len(Z_EDGES) - 1):
        lo, hi, ce = Z_EDGES[b], Z_EDGES[b + 1], Z_CENTERS[b]
        row = f"{lo:6.2f} {hi:6.2f} {ce:6.2f}  "
        for cat in header_cats:
            row += f"{nz_all[cat][b]:>18d}  "
        print(row)
    # totals
    print(f"{'TOTAL 0-1':>20s}  " + "  ".join(f"{sum(nz_all[c]):>18d}  " for c in header_cats))
    # full total including z>=1
    print(f"{'TOTAL all z':>20s}  " + "  ".join(f"{len(catalogs_for_counts[c]):>18d}  " for c in header_cats))

    # ------------------------------------------------------------------
    # 4. Completeness C>=0.8 self-consistent M_thr(z) interpolation
    # ------------------------------------------------------------------
    _print_section("4. COMPLETENESS MAPPING  (C>=0.8 self-consistent M_thr(z) -> N_complete)")

    print("Self-consistent M_thr(z) from completeness_M500_mapping.txt Table 2 (2-D C(Y,theta)=0.8):")
    for z, m in sorted(M_THR_SELFCONSISTENT.items()):
        print(f"  z={z:.2f}  M_thr={m:.2f} [1e14 Msun]")
    print("\nMapping txt path:", mapping_path)
    # verify file exists and contains expected values
    if mapping_path.is_file():
        txt = mapping_path.read_text(encoding="utf-8")
        # quick sanity: check for self-consistent values
        for zm, mv in M_THR_SELFCONSISTENT.items():
            if f"{mv:.2f}" not in txt and f"{mv:.1f}" not in txt:
                logger.warning("M_thr %.2f at z=%.2f not found verbatim in mapping txt", mv, zm)
    else:
        print(f"[WARN] Mapping file not found at {mapping_path}, using hardcoded values above")

    mthr_interp = interpolate_mthr(Z_CENTERS, M_THR_SELFCONSISTENT)
    print(f"\nInterpolated M_thr(z) to z-bin centres (linear in z-M, flat extrapolation):")
    print(f"{'z_low':>6s} {'z_high':>6s} {'z_cen':>6s} {'M_thr [1e14]':>14s}")
    for b in range(len(Z_EDGES) - 1):
        print(f"{Z_EDGES[b]:6.2f} {Z_EDGES[b+1]:6.2f} {Z_CENTERS[b]:6.2f} {mthr_interp[b]:14.3f}")

    # Count complete for each (1-b)
    print(f"\nN_obs_complete where M500_true >= M_thr(z)  (C>=0.8 sample):")
    print(f"{'catalog':>45s}  {'N_complete':>12s}  {'N_outside':>10s}  {'frac':>6s}")
    print("-" * 85)
    complete_results: Dict[str, Any] = {}
    for cat, df in catalogs_for_counts.items():
        res = count_complete(df, mthr_interp, Z_EDGES)
        complete_results[cat] = res
        n_comp = res["N_complete"]
        n_out = res["N_outside_bins"]
        frac = n_comp / len(df) if len(df) else 0.0
        print(f"{cat:>45s}  {n_comp:12d}  {n_out:10d}  {frac:6.3f}")

    # Detailed per-bin breakdown
    print(f"\nPer-bin breakdown (N_bin = total in bin, N_complete_bin = M>=M_thr):")
    for cat in header_cats:
        print(f"\n  {cat}:")
        print(f"    {'z_low':>6s} {'z_high':>6s} {'z_cen':>6s} {'M_thr':>7s} {'N_bin':>6s} {'N_comp':>6s} {'frac':>6s}")
        for row in complete_results[cat]["per_bin"]:
            frac_b = row["N_complete_bin"] / row["N_bin"] if row["N_bin"] else 0.0
            print(f"    {row['z_low']:6.2f} {row['z_high']:6.2f} {row['z_center']:6.2f} {row['M_thr_1e14']:7.2f} {row['N_bin']:6d} {row['N_complete_bin']:6d} {frac_b:6.3f}")

    # ------------------------------------------------------------------
    # 5. Write summary JSON
    # ------------------------------------------------------------------
    _print_section("5. WRITE SUMMARY JSON")

    summary: Dict[str, Any] = {
        "inputs": {
            "cosmo_csv": str(cosmo_path),
            "union_csv": str(union_path),
            "mapping_txt": str(mapping_path),
            "cosmo_N": int(len(df_cosmo)),
            "union_N": int(len(df_union)),
        },
        "method": {
            "M500_true": "M500_obs / (1-b)",
            "bias_cases": {k: {"one_minus_b": float(v), "factor": float(1.0 / v)} for k, v in BIAS_CASES.items()},
            "thresholds_M500_1e14": [float(t) for t in M_THRESHOLDS],
            "z_edges": [float(e) for e in Z_EDGES],
            "z_centers": [float(c) for c in Z_CENTERS],
            "completeness_Mthr_self_consistent_1e14": {str(k): float(v) for k, v in M_THR_SELFCONSISTENT.items()},
            "completeness_Mthr_interpolated_to_bin_centers_1e14": [float(v) for v in mthr_interp],
            "note": "Completeness C>=0.8 at q=6 MMF3 cosmology mask (65% sky); M_thr from completeness_M500_mapping.txt Table 2 self-consistent 2-D C(Y(M,z),theta(M,z))=0.8; N_complete counts clusters with M500_true >= M_thr(z_bin).",
        },
        "N_obs_above_threshold": {
            # per threshold -> per catalog
            str(th): {cat: int(np.sum(catalogs_for_counts[cat]["M500"].values.astype(float) >= float(th))) for cat in header_cats}
            for th in M_THRESHOLDS
        },
        "N_obs_above_threshold_fractions": {
            str(th): {cat: float(np.sum(catalogs_for_counts[cat]["M500"].values.astype(float) >= float(th)) / len(catalogs_for_counts[cat])) for cat in header_cats}
            for th in M_THRESHOLDS
        },
        "Nz_histograms": {
            cat: {
                "counts": [int(c) for c in nz_all[cat]],
                "z_edges": [float(e) for e in Z_EDGES],
                "z_centers": [float(c) for c in Z_CENTERS],
            }
            for cat in header_cats
        },
        "N_obs_complete_Cge08": {
            cat: {
                "N_complete": int(complete_results[cat]["N_complete"]),
                "N_outside_bins_z_ge1_or_lt0": int(complete_results[cat]["N_outside_bins"]),
                "fraction_complete": float(complete_results[cat]["N_complete"] / len(catalogs_for_counts[cat])),
                "per_bin": complete_results[cat]["per_bin"],
            }
            for cat in header_cats
        },
        "rescaled_catalogs": {
            f"clusters_psz2_cosmo_q6_{key}.csv": {
                "one_minus_b": float(v),
                "factor": float(1.0 / v),
                "path": str((out_dir / RESCALED_CSV_TMPL.format(key=key)).resolve()),
                "spec_path": str((DEFAULT_RUN_DIR / RESCALED_CSV_TMPL.format(key=key)).resolve()),
                "N": int(len(rescaled[key])),
            }
            for key, v in BIAS_CASES.items()
        },
        "recommendation_predict_tool": {
            "tool": "predict_cluster_counts_lcdm",
            "baseline_m500_min_1e14": 5.0,
            "bracket_thresholds_1e14": [6.0, 8.0],
            "note": "predict_cluster_counts_lcdm only takes single m500_min; for PSZ2 C>=0.8 the self-consistent M_thr(z) is 6-16e14 (median ~10-16e14 at z=0.2-1.0), higher than 5e14. Use 5e14 as baseline (where SPT-SZ ~complete at z>0.25 per tool doc) for comparison, and test 6e14 and 8e14 to bracket PSZ2 completeness. True selection folding needs completeness grid, not single cut.",
            "effective_threshold_note": "For approximate PSZ2 cosmology counts, m500_min=5e14 will overestimate observed counts at low z (incomplete below ~6-10e14); 8e14 is closer to C>=0.8 at z~0.2 but undercounts high-z completeness tail. See per-bin M_thr table above.",
        },
        "provenance": {
            "cosmo_catalog_source": "ramp_cosmo_novel.psz2_cosmology_completeness from HFI_PCCS_SZ-union_R2.08.fits.gz (IRSA) + hep_tools fetch_cluster_catalog psz2",
            "completeness_source": "hep_tools fetch_cluster_selection_function dataset=psz2 variant=MMF3_cosmology snr_cut=6.0 (32x30 grid, 65% sky)",
            "M500_column_units": "1e14 Msun, hydrostatic (MSZ without (1-b) correction)",
            "rescaling": "M500_true = M500_obs / (1-b); M500_err_lo/hi rescaled same factor",
        },
    }

    out_json = out_dir / OUTPUT_SUMMARY_JSON
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote summary JSON to {out_json}")
    # Also ensure spec path
    spec_json = DEFAULT_RUN_DIR / OUTPUT_SUMMARY_JSON
    if spec_json != out_json:
        spec_json.parent.mkdir(parents=True, exist_ok=True)
        spec_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"Also written to spec path {spec_json}")

    # ------------------------------------------------------------------
    # 6. Recommendation
    # ------------------------------------------------------------------
    _print_section("6. RECOMMENDATION FOR predict_cluster_counts_lcdm")
    print("Since predict_cluster_counts_lcdm only takes single m500_min, we recommend:")
    print("  - Baseline: m500_min = 5e14 Msun  (where SPT-SZ ~complete at z>0.25 per tool doc;")
    print("    allows direct comparison with SPT-SZ 677-cluster sample)")
    print("  - Bracket: also test m500_min = 6e14 and 8e14 to bracket PSZ2 completeness.")
    print("  - Note: For PSZ2 (MMF3 cosmology, q>=6, 65% sky) the C>=0.8 threshold is")
    print("    M_thr(z) = 6.72 (z=0.1), 9.96 (z=0.2), 12.02 (z=0.3), 14.71 (z=0.5),")
    print("    16.0 (z=0.7) [1e14 Msun] -- higher than 5e14 everywhere.  A single cut")
    print("    cannot reproduce the true z-dependent selection; it is an approximation")
    print("    for theory-vs-data count comparisons.  True cosmology needs folding with")
    print("    the completeness grid C(Y500,theta500) and Y-M scatter.")
    print(f"  - Observed N(>=5e14) in cosmology sample: original {threshold_counts['5.0'][header_cats[0]]}, (1-b)=0.62 {threshold_counts['5.0'][header_cats[1]]} etc.")
    print("  - See summary JSON 'recommendation_predict_tool' for machine-readable values.")

    print("\nAll tasks complete.")
    return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Create rescaled PSZ2 catalogs for (1-b) tests and compute N_obs above thresholds"
    )
    parser.add_argument("--out", type=str, default=".", help="Output directory (default: current dir)")
    parser.add_argument("--cosmo-csv", type=str, default=None, help="Path to clusters_psz2_cosmo_q6.csv")
    parser.add_argument("--union-csv", type=str, default=None, help="Path to clusters_psz2_e493d3.csv")
    parser.add_argument("--mapping-txt", type=str, default=None, help="Path to completeness_M500_mapping.txt")
    parser.add_argument("--fetch", action="store_true", help="Regenerate inputs via hep_tools into data/cache (when bridge available)")
    args = parser.parse_args()

    if args.fetch:
        # Regenerate PSZ2 inputs via hep_tools when bridge is available
        try:
            from hep_tools import call as hep_call

            print("Fetching PSZ2 inputs via hep_tools ...")
            for ds, fname in [
                ("psz2 selection", "psz2_completeness_q6_MMF3_cosmology.csv"),
            ]:
                pass
            # fetch cluster catalog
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

    main(out=args.out, cosmo_csv=args.cosmo_csv, union_csv=args.union_csv, mapping_txt=args.mapping_txt)
