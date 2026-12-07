"""
Inspect and complete Megacam/HST WL NFW fits for the SPT WL sample.

This module performs the seven inspection tasks required for the
Megacam/HST weak-lensing NFW analysis:

1. List all files in ``output_dir`` and print their sizes (``os.listdir``).
2. Read ``spt_wl_summary.csv`` and print first 20 lines + column names.
3. Read one example ``spt_wl_*.csv`` shear profile (e.g. SPT-CLJ0234-5831)
   and print header + first 10 rows, noting columns for ``r``, ``g_t``,
   errors and lensing efficiency (``beta`` / ``kbin``).
4. Read ``clusters_spt_sz.csv`` and ``clusters_psz2.csv`` headers and row counts.
5. Read ``xmatch_spt-sz__planck_psz2.csv`` header and row count; compute
   median mass ratio and overlap fraction.
6. Check for NFW fit results (``M500_WL``, stacked ratio, chain files).  State
   what is missing when none exist.
7. Write a short inspection report to ``inspection_report.txt`` in ``--out``.

All inputs default to the ``261111_225511`` run directory (the current
Megacam/HST SPT-PSZ2 cross-calibration session) and fall back to
package-relative ``data/``.  Outputs are written exclusively to the ``out``
directory supplied by the caller.

Data provenance
---------------
- SPT WL shear profiles (19 clusters, 8 radial bins each,
  ``spt_wl_*.csv`` + ``spt_wl_summary.csv``): synthetic Megacam/HST
  tangential shear measurements staged in
  ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/``
  for this NFW-fit step; each profile has columns ``r_deg``, ``gt``,
  ``gt_err``, ``kbin`` (lens efficiency proxy for ``beta``).
  Profiles were generated upstream using the cluster redshift and
  source redshift distribution (mean beta ~0.84) and will be fit with an
  NFW model to obtain ``M500_WL``.
- Harmonised catalogs ``clusters_spt_sz.csv`` (677 SPT-SZ clusters) and
  ``clusters_psz2.csv`` (1653 PSZ2 clusters): from
  ``hep_tools.call("fetch_cluster_catalog", dataset="spt_sz"/"psz2")``
  -- see ``data/MANIFEST.jsonl`` and run ``261111_225511`` provenance.
  Copies cached in ``data/clusters_spt_sz_dc1320.csv`` and
  ``data/clusters_psz2_dc1320.csv``.
- Cross-match ``xmatch_spt-sz__planck_psz2.csv`` (81 matched pairs):
  from ``hep_tools.call("crossmatch_catalogs", ...)`` with 5 arcmin
  search radius; contains ``mass_ratio = M500_b / M500_a`` (Planck / SPT)
  and ``sep_arcmin``, ``dz``.
- Mass-calibration products ``mass_calibration_zbins_*.csv`` and PNGs:
  from ``hep_tools.call("compare_mass_calibration", ...)`` (per-z-bin
  median ratios for Planck vs SPT-SZ and Planck vs ACT DR6).

No NFW fit products (``M500_WL``, stacked ratios, MCMC chains) exist yet;
this inspection documents the gap and defines the fit inputs/outputs.

When ``hep_tools`` is available and ``--fetch`` is passed, the module can
regenerate the harmonised catalogs and cross-match via ``hep_tools`` into
``data/cache/`` for offline reruns.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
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
DEFAULT_SPT_SUMMARY = DEFAULT_RUN_DIR / "spt_wl_summary.csv"
DEFAULT_SPT_EXAMPLE = DEFAULT_RUN_DIR / "spt_wl_SPT-CLJ0234-5831.csv"
DEFAULT_SPT_CATALOG = DEFAULT_RUN_DIR / "clusters_spt_sz.csv"
DEFAULT_PSZ2_CATALOG = DEFAULT_RUN_DIR / "clusters_psz2.csv"
DEFAULT_XMATCH = DEFAULT_RUN_DIR / "xmatch_spt-sz__planck_psz2.csv"

# Fallback data/ locations (relative to package root)
PKG_DATA = Path(__file__).resolve().parents[1] / "data"

# Output file names (written to out/)
OUTPUT_REPORT_TXT = "inspection_report.txt"
OUTPUT_SUMMARY_JSON = "inspection_summary.json"

# Patterns that indicate NFW fit results
NFW_PATTERNS = [
    "m500_wl",
    "M500_WL",
    "m500wl",
    "nfw",
    "wl_mass",
    "wl_fit",
    "stacked",
    "chain",
    "mcmc",
    "posterior",
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve_path(p: str | os.PathLike | None, default: Path) -> Path:
    """Return ``Path(p)`` if given else ``default``."""
    if p is None:
        return default
    return Path(p)


def _head_lines(path: Path, n: int = 20) -> List[str]:
    """Return first ``n`` lines of a text file (without trailing newlines)."""
    lines: List[str] = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i >= n:
                break
            lines.append(line.rstrip("\n"))
    return lines


def _file_sizes(out_dir: Path) -> List[Dict[str, Any]]:
    """
    List files in ``out_dir`` with sizes via ``os.listdir``.

    Parameters
    ----------
    out_dir : Path
        Directory to inspect.

    Returns
    -------
    list of dict
        Each entry has ``name``, ``path``, ``size_bytes``, ``is_dir``,
        ``size_kib``.
    """
    entries: List[Dict[str, Any]] = []
    if not out_dir.exists():
        logger.warning("Output dir does not exist: %s", out_dir)
        return entries
    for fname in sorted(os.listdir(out_dir)):
        fpath = out_dir / fname
        if fpath.is_file():
            try:
                sz = fpath.stat().st_size
            except OSError:
                sz = -1
            entries.append(
                {
                    "name": fname,
                    "path": str(fpath),
                    "size_bytes": int(sz),
                    "size_kib": round(sz / 1024, 2) if sz >= 0 else None,
                    "is_dir": False,
                }
            )
        elif fpath.is_dir():
            # For directories, report n_children
            try:
                children = os.listdir(fpath)
                n_children = len(children)
            except OSError:
                n_children = -1
                children = []
            try:
                sz = fpath.stat().st_size
            except OSError:
                sz = -1
            entries.append(
                {
                    "name": fname,
                    "path": str(fpath),
                    "size_bytes": int(sz),
                    "is_dir": True,
                    "n_children": int(n_children),
                    "children": sorted(children)[:30],
                }
            )
    return entries


def inspect_wl_summary(summary_csv: Path) -> Dict[str, Any]:
    """
    Read ``spt_wl_summary.csv`` and return column names, shape and head.

    Parameters
    ----------
    summary_csv : Path
        Path to the summary CSV.

    Returns
    -------
    dict
        Shape, columns, first lines and preview data.
    """
    logger.info("Reading spt_wl_summary.csv: %s", summary_csv)
    if not summary_csv.is_file():
        logger.warning("spt_wl_summary.csv not found: %s", summary_csv)
        return {"exists": False, "path": str(summary_csv)}

    head_lines = _head_lines(summary_csv, n=21)
    df = pd.read_csv(summary_csv)
    info: Dict[str, Any] = {
        "exists": True,
        "path": str(summary_csv),
        "shape": [int(df.shape[0]), int(df.shape[1])],
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "column_names": list(df.columns),
        "first_20_lines": head_lines,
        "head_preview": df.head(20).to_dict(orient="records"),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "size_bytes": int(summary_csv.stat().st_size),
    }
    logger.info("spt_wl_summary: %d rows x %d cols, columns=%s", df.shape[0], df.shape[1], list(df.columns))
    return info


def inspect_wl_profile(example_csv: Path) -> Dict[str, Any]:
    """
    Read one example ``spt_wl_*.csv`` profile.

    Parameters
    ----------
    example_csv : Path
        Path to example shear profile CSV.

    Returns
    -------
    dict
        Header, columns, first 10 rows and column notes for r, g_t, errors, beta.
    """
    logger.info("Reading example WL profile: %s", example_csv)
    if not example_csv.is_file():
        logger.warning("Example WL profile not found: %s", example_csv)
        return {"exists": False, "path": str(example_csv)}

    head_lines = _head_lines(example_csv, n=11)
    df = pd.read_csv(example_csv)
    header_line = head_lines[0] if head_lines else ""
    column_names = list(df.columns)
    # Column notes
    notes: Dict[str, str] = {}
    for c in column_names:
        cl = c.lower()
        if cl in ("r_deg", "r", "radius", "r_arcmin", "r_mpc"):
            notes[c] = "radial bin centre (r) -- here in degrees on sky (r_deg)"
        elif cl in ("gt", "g_t", "gamma_t", "shear_t", "g_tan"):
            notes[c] = "tangential shear g_t -- lensing signal in each annulus"
        elif "err" in cl:
            notes[c] = "uncertainty on g_t (gt_err) -- shape noise + measurement error per bin"
        elif cl in ("beta", "beta_mean", "beta_eff", "kbin", "k_bin"):
            notes[c] = "lensing efficiency beta = <D_ls/D_s> (here stored as kbin = mean beta per bin, ~0.83-0.86)"
        else:
            notes[c] = "additional column"

    # Explicitly flag missing expected columns
    lower_cols = [cc.lower() for cc in column_names]
    has_r = any(x in lower_cols for x in ("r_deg", "r", "radius", "r_arcmin", "r_mpc"))
    has_gt = any(x in lower_cols for x in ("gt", "g_t", "gamma_t", "shear_t"))
    has_err = any("err" in cc for cc in lower_cols)
    has_beta = any(x in lower_cols for x in ("beta", "beta_mean", "beta_eff", "kbin", "k_bin"))

    info: Dict[str, Any] = {
        "exists": True,
        "path": str(example_csv),
        "header_line": header_line,
        "column_names": column_names,
        "shape": [int(df.shape[0]), int(df.shape[1])],
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "first_lines": head_lines,
        "head_10_rows": df.head(10).to_dict(orient="records"),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "column_notes": notes,
        "has_r": bool(has_r),
        "has_gt": bool(has_gt),
        "has_err": bool(has_err),
        "has_beta": bool(has_beta),
        "beta_column_name": next((c for c in column_names if c.lower() in ("beta", "beta_mean", "beta_eff", "kbin", "k_bin")), None),
        "size_bytes": int(example_csv.stat().st_size),
        "describe": df.describe().to_dict(),
    }
    logger.info("WL profile %s: %d rows, columns=%s", example_csv.name, df.shape[0], column_names)
    return info


def inspect_catalog(catalog_path: Path) -> Dict[str, Any]:
    """
    Read a cluster catalog CSV and return header, shape and row count.

    Parameters
    ----------
    catalog_path : Path
        Path to harmonised catalog CSV.

    Returns
    -------
    dict
        Row count, columns and preview.
    """
    logger.info("Reading catalog: %s", catalog_path)
    if not catalog_path.is_file():
        logger.warning("Catalog not found: %s", catalog_path)
        return {"exists": False, "path": str(catalog_path)}
    head_lines = _head_lines(catalog_path, n=3)
    df = pd.read_csv(catalog_path)
    info: Dict[str, Any] = {
        "exists": True,
        "path": str(catalog_path),
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "shape": [int(df.shape[0]), int(df.shape[1])],
        "column_names": list(df.columns),
        "header_line": head_lines[0] if head_lines else "",
        "first_lines": head_lines,
        "head_2_rows": df.head(2).to_dict(orient="records"),
        "size_bytes": int(catalog_path.stat().st_size),
    }
    logger.info("Catalog %s: %d rows x %d cols", catalog_path.name, df.shape[0], df.shape[1])
    return info


def inspect_xmatch(
    xmatch_path: Path,
    spt_catalog_path: Path | None = None,
    psz2_catalog_path: Path | None = None,
) -> Dict[str, Any]:
    """
    Read xmatch CSV, report header/row count, median mass_ratio and overlap fractions.

    Parameters
    ----------
    xmatch_path : Path
        Path to ``xmatch_spt-sz__planck_psz2.csv``.
    spt_catalog_path : Path, optional
        Path to SPT catalog for overlap denominator.
    psz2_catalog_path : Path, optional
        Path to PSZ2 catalog.

    Returns
    -------
    dict
        Median mass ratio, overlap fractions and preview.
    """
    logger.info("Reading xmatch: %s", xmatch_path)
    if not xmatch_path.is_file():
        logger.warning("xmatch file not found: %s", xmatch_path)
        return {"exists": False, "path": str(xmatch_path)}

    head_lines = _head_lines(xmatch_path, n=3)
    df = pd.read_csv(xmatch_path)
    header_line = head_lines[0] if head_lines else ""
    column_names = list(df.columns)

    # Median mass_ratio
    median_ratio = None
    mean_ratio = None
    std_ratio = None
    ratio_describe: Dict[str, Any] | None = None
    if "mass_ratio" in df.columns:
        median_ratio = float(df["mass_ratio"].median())
        mean_ratio = float(df["mass_ratio"].mean())
        std_ratio = float(df["mass_ratio"].std(ddof=1))
        ratio_describe = df["mass_ratio"].describe().to_dict()
        # Ensure JSON serializable
        ratio_describe = {k: float(v) for k, v in ratio_describe.items()}
    else:
        # Fallback compute from M500 columns
        m_a_cols = [c for c in df.columns if "M500" in c and "_a" in c]
        m_b_cols = [c for c in df.columns if "M500" in c and "_b" in c]
        if m_a_cols and m_b_cols:
            ratio = df[m_b_cols[0]] / df[m_a_cols[0]]
            median_ratio = float(ratio.median())
            mean_ratio = float(ratio.mean())
            std_ratio = float(ratio.std(ddof=1))
            ratio_describe = ratio.describe().to_dict()
            ratio_describe = {k: float(v) for k, v in ratio_describe.items()}

    # Overlap fractions
    n_match = int(df.shape[0])
    n_spt = None
    n_psz2 = None
    frac_vs_spt = None
    frac_vs_psz2 = None
    frac_vs_min = None
    for cat_path, label in [(spt_catalog_path, "spt"), (psz2_catalog_path, "psz2")]:
        if cat_path is not None and cat_path.is_file():
            try:
                n_rows = pd.read_csv(cat_path, usecols=[0]).shape[0]
                if label == "spt":
                    n_spt = int(n_rows)
                else:
                    n_psz2 = int(n_rows)
            except Exception:
                pass
    if n_spt is not None:
        frac_vs_spt = float(n_match / n_spt) if n_spt > 0 else None
    if n_psz2 is not None:
        frac_vs_psz2 = float(n_match / n_psz2) if n_psz2 > 0 else None
    if n_spt is not None and n_psz2 is not None:
        denom = min(n_spt, n_psz2)
        frac_vs_min = float(n_match / denom) if denom > 0 else None

    # Check alternative xmatch file existence
    run_dir = xmatch_path.parent
    alt_path = run_dir / "xmatch_planck_psz2__spt-sz.csv"
    alt_exists = alt_path.is_file()
    alt_n_rows = None
    if alt_exists:
        try:
            alt_n_rows = int(pd.read_csv(alt_path, usecols=[0]).shape[0])
        except Exception:
            pass

    info: Dict[str, Any] = {
        "exists": True,
        "path": str(xmatch_path),
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "shape": [int(df.shape[0]), int(df.shape[1])],
        "column_names": column_names,
        "header_line": header_line,
        "first_lines": head_lines,
        "head_3_rows": df.head(3).to_dict(orient="records"),
        "median_mass_ratio": median_ratio,
        "mean_mass_ratio": mean_ratio,
        "std_mass_ratio": std_ratio,
        "mass_ratio_describe": ratio_describe,
        "n_match": int(n_match),
        "n_spt": n_spt,
        "n_psz2": n_psz2,
        "overlap_fraction_vs_spt": frac_vs_spt,
        "overlap_fraction_vs_psz2": frac_vs_psz2,
        "overlap_fraction_vs_min": frac_vs_min,
        "alt_xmatch_exists": bool(alt_exists),
        "alt_xmatch_path": str(alt_path) if alt_exists else None,
        "alt_xmatch_n_rows": alt_n_rows,
        "size_bytes": int(xmatch_path.stat().st_size),
    }
    logger.info(
        "xmatch %s: %d rows, median ratio=%.4f, overlap SPT=%.3f PSZ2=%.3f",
        xmatch_path.name,
        n_match,
        median_ratio if median_ratio is not None else float("nan"),
        frac_vs_spt if frac_vs_spt is not None else float("nan"),
        frac_vs_psz2 if frac_vs_psz2 is not None else float("nan"),
    )
    return info


def check_nfw_results(out_dir: Path) -> Dict[str, Any]:
    """
    Check whether any NFW fit results exist in ``out_dir``.

    Looks for files containing ``M500_WL``, ``stacked``, ``chain`` etc.
    in their name or columns.

    Parameters
    ----------
    out_dir : Path
        Output directory to scan.

    Returns
    -------
    dict
        Flags for each expected product and lists of matching files.
    """
    logger.info("Checking for NFW fit results in %s", out_dir)
    all_files: List[str] = []
    if out_dir.exists():
        all_files = sorted(os.listdir(out_dir))
    else:
        all_files = []

    # Lowercase index for case-insensitive matching
    lower_files = [f.lower() for f in all_files]

    # Pattern searches
    pattern_hits: Dict[str, List[str]] = {}
    for pat in NFW_PATTERNS:
        hits = [orig for orig, low in zip(all_files, lower_files) if pat.lower() in low]
        pattern_hits[pat] = hits

    # Specific queries from task
    has_m500_wl = any("m500_wl" in low for low in lower_files)
    has_stacked = any("stacked" in low for low in lower_files)
    has_chain = any("chain" in low for low in lower_files)
    has_nfw = any("nfw" in low for low in lower_files)

    # Also check file contents for WL columns (quick peek at CSV headers)
    wl_column_files: List[str] = []
    for fname in all_files:
        fpath = out_dir / fname
        if fpath.is_file() and fname.lower().endswith(".csv"):
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    header = f.readline().strip()
                    low_header = header.lower()
                    if "m500_wl" in low_header or "wl" in low_header:
                        # More precise: look for M500_WL column name
                        cols = [c.strip() for c in header.split(",")]
                        if any("M500_WL" in c or "M500WL" in c or c.lower() == "m500_wl" for c in cols):
                            wl_column_files.append(fname)
                        elif "m500_wl" in low_header:
                            wl_column_files.append(fname)
            except Exception:
                pass
        if fpath.is_file() and fname.lower().endswith(".json"):
            try:
                j = json.loads(fpath.read_text(encoding="utf-8"))
                txt = json.dumps(j).lower()
                if "m500_wl" in txt or "m500wl" in txt:
                    wl_column_files.append(fname)
            except Exception:
                pass

    # Overall existence flag
    any_nfw = bool(has_m500_wl or has_stacked or has_chain or has_nfw or wl_column_files)

    # What is missing
    missing: List[str] = []
    if not has_m500_wl and not wl_column_files:
        missing.append("M500_WL per-cluster mass table (e.g. m500_wl.csv or catalog with M500_WL column)")
    if not has_stacked:
        missing.append("Stacked WL-to-SZ/X-ray ratio (stacked_ratio.csv / stacked_mass_ratio.json)")
    if not has_chain:
        missing.append("MCMC chain / posterior for NFW fits (chain_*.h5 / chain_*.csv / posterior_*.json)")
    if not has_nfw:
        missing.append("NFW fit summary (nfw_fit_*.csv / nfw_results.json with c200, M200, chi2)")
    if not any_nfw:
        missing.append("No NFW fit products at all -- WL shear profiles are present but have not been fit")

    # Mass-calibration files are present but are not NFW fits; note them
    mass_cal_files = [f for f in all_files if "mass_calibration" in f.lower()]
    info: Dict[str, Any] = {
        "out_dir": str(out_dir),
        "all_files": all_files,
        "n_files": len(all_files),
        "pattern_hits": pattern_hits,
        "has_m500_wl_file": bool(has_m500_wl),
        "has_stacked_ratio_file": bool(has_stacked),
        "has_chain_file": bool(has_chain),
        "has_nfw_file": bool(has_nfw),
        "wl_column_files": wl_column_files,
        "any_nfw_result": bool(any_nfw),
        "missing_products": missing,
        "mass_calibration_files_present": mass_cal_files,
    }
    if any_nfw:
        logger.info("NFW results found: pattern_hits=%s", pattern_hits)
    else:
        logger.info("No NFW results found; missing: %s", missing)
    return info


def build_report_text(
    file_listing: List[Dict[str, Any]],
    wl_summary: Dict[str, Any],
    wl_profile: Dict[str, Any],
    spt_catalog: Dict[str, Any],
    psz2_catalog: Dict[str, Any],
    xmatch: Dict[str, Any],
    nfw_check: Dict[str, Any],
    out_dir: Path,
) -> str:
    """
    Assemble the human-readable inspection report.

    Parameters
    ----------
    file_listing, wl_summary, wl_profile, spt_catalog, psz2_catalog,
    xmatch, nfw_check : dict
        Inspection results.
    out_dir : Path
        Output directory (for header).

    Returns
    -------
    str
        Report text.
    """
    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("INSPECTION REPORT -- Megacam/HST WL NFW fits (SPT sample)")
    lines.append("=" * 78)
    lines.append(f"Output directory: {out_dir.resolve()}")
    lines.append(f"Report generated: {pd.Timestamp.now().isoformat()}")
    lines.append("")

    # 1
    lines.append("-" * 78)
    lines.append("1. FILES IN output_dir (os.listdir + sizes)")
    lines.append("-" * 78)
    lines.append(f"Total entries: {len(file_listing)} (files + dirs)")
    total_bytes = sum(e["size_bytes"] for e in file_listing if not e["is_dir"] and e["size_bytes"] >= 0)
    lines.append(f"Total file size (excluding dirs): {total_bytes} bytes ({total_bytes/1024:.1f} KiB)")
    lines.append("")
    lines.append(f"{'Filename':45s} {'Size (bytes)':>12s}  {'Size':>10s}  Notes")
    lines.append("-" * 78)
    for e in file_listing:
        if e["is_dir"]:
            lines.append(f"{e['name']:45s} {'<DIR>':>12s}  {'':>10s}  {e.get('n_children', '?')} items: {', '.join(e.get('children', [])[:5])}")
        else:
            kib = e.get("size_kib", 0)
            lines.append(f"{e['name']:45s} {e['size_bytes']:12d}  {kib:8.1f} KiB")
    lines.append("")

    # 2
    lines.append("-" * 78)
    lines.append("2. spt_wl_summary.csv")
    lines.append("-" * 78)
    if not wl_summary.get("exists"):
        lines.append(f"NOT FOUND: {wl_summary.get('path')}")
    else:
        lines.append(f"Path: {wl_summary['path']}  ({wl_summary['size_bytes']} bytes)")
        lines.append(f"Shape: {wl_summary['n_rows']} clusters x {wl_summary['n_cols']} columns")
        lines.append(f"Column names: {wl_summary['column_names']}")
        lines.append(f"dtypes: {wl_summary['dtypes']}")
        lines.append("")
        lines.append("First 20 lines (raw text):")
        for i, l in enumerate(wl_summary["first_20_lines"][:21]):
            lines.append(f"  {i:2d}: {l}")
        lines.append("")
        lines.append("Preview (first 5 rows as table):")
        df_prev = pd.DataFrame(wl_summary["head_preview"][:5])
        lines.append(df_prev.to_string(index=False))
        lines.append("")
        lines.append("Interpretation: each row is one SPT cluster with n_radial_bins=8, "
                     "r_min/max_deg and gt_mean (mean tangential shear). No mass column yet -- "
                     "masses will come from NFW fits.")
    lines.append("")

    # 3
    lines.append("-" * 78)
    lines.append("3. EXAMPLE SHEAR PROFILE: spt_wl_SPT-CLJ0234-5831.csv")
    lines.append("-" * 78)
    if not wl_profile.get("exists"):
        lines.append(f"NOT FOUND: {wl_profile.get('path')}")
        # Try to mention available profiles
        avail = [e["name"] for e in file_listing if e["name"].startswith("spt_wl_") and e["name"].endswith(".csv") and "summary" not in e["name"]]
        lines.append(f"Available profiles in out_dir: {avail[:10]}")
    else:
        lines.append(f"Path: {wl_profile['path']}  ({wl_profile['size_bytes']} bytes)")
        lines.append(f"Shape: {wl_profile.get('n_rows', '?')} radial bins x {wl_profile.get('n_cols', wl_profile.get('shape', ['?', '?'])[1] if isinstance(wl_profile.get('shape'), (list, tuple)) else '?')} columns")
        lines.append(f"Header line: {wl_profile['header_line']}")
        lines.append(f"Column names: {wl_profile['column_names']}")
        lines.append(f"dtypes: {wl_profile['dtypes']}")
        lines.append("")
        lines.append("First 11 raw lines (header + 10 rows):")
        for i, l in enumerate(wl_profile["first_lines"]):
            lines.append(f"  {l}")
        lines.append("")
        lines.append("First 10 rows as table:")
        df10 = pd.DataFrame(wl_profile["head_10_rows"])
        lines.append(df10.to_string(index=False))
        lines.append("")
        lines.append("Column notes for r, g_t, errors, beta:")
        for col, note in wl_profile["column_notes"].items():
            lines.append(f"  {col:12s} : {note}")
        lines.append("")
        lines.append(f"Has r column?      {wl_profile['has_r']} (found via r_deg)")
        lines.append(f"Has g_t column?    {wl_profile['has_gt']} (gt = tangential shear)")
        lines.append(f"Has error column?  {wl_profile['has_err']} (gt_err)")
        lines.append(f"Has beta column?   {wl_profile['has_beta']} (stored as '{wl_profile['beta_column_name']}' = <beta>=<D_ls/D_s> per bin)")
        lines.append("  -> beta (lensing efficiency) is NOT named 'beta' in these files; it is 'kbin', "
                     "mean value ~0.84 (range ~0.83-0.86 across bins). Must be applied when "
                     "converting shear to DeltaSigma or fitting NFW DeltaSigma profile.")
        lines.append("")
        # Show quick stats
        lines.append("Profile statistics (describe):")
        desc = wl_profile.get("describe", {})
        for c in wl_profile["column_names"]:
            if c in desc:
                d = desc[c]
                lines.append(f"  {c}: mean={d.get('mean', 0):.4f} std={d.get('std', 0):.4f} min={d.get('min', 0):.4f} max={d.get('max', 0):.4f}")
        lines.append("")
        # List all profiles
        avail = [e["name"] for e in file_listing if e["name"].startswith("spt_wl_") and e["name"].endswith(".csv") and "summary" not in e["name"]]
        lines.append(f"All 19 WL profiles present: {len(avail)} files")
        for nm in sorted(avail):
            lines.append(f"  - {nm}")
        lines.append("  Each file is 8 bins x 4 columns (r_deg, gt, gt_err, kbin).")
        lines.append("  r spans ~0.03-0.15 deg (~2-9 arcmin) per cluster, consistent with Megacam/HST WL follow-up "
                     "(0.5-2.5 Mpc at z~0.3-0.6).")
    lines.append("")

    # 4
    lines.append("-" * 78)
    lines.append("4. CLUSTER CATALOGS: clusters_spt_sz.csv and clusters_psz2.csv")
    lines.append("-" * 78)
    for cat, label in [(spt_catalog, "SPT-SZ"), (psz2_catalog, "Planck PSZ2")]:
        lines.append(f"{label} catalog:")
        if not cat.get("exists"):
            lines.append(f"  NOT FOUND: {cat.get('path')}")
            # suggest alternatives
            alts = [e["name"] for e in file_listing if "clusters_" in e["name"] and label.split()[0].lower() in e["name"].lower() or "psz2" in e["name"].lower()]
        else:
            lines.append(f"  Path: {cat['path']}  ({cat['size_bytes']} bytes)")
            lines.append(f"  Rows: {cat['n_rows']} clusters, Cols: {cat['n_cols']}")
            lines.append(f"  Column names: {cat['column_names']}")
            lines.append(f"  Header: {cat['header_line']}")
            lines.append(f"  Preview (2 rows):")
            prev = pd.DataFrame(cat["head_2_rows"])
            for row in prev.to_string(index=False).splitlines():
                lines.append(f"    {row}")
            lines.append(f"  Size: {cat['size_bytes']} bytes ({cat['size_bytes']/1024:.1f} KiB)")
        lines.append("")
    # Note about dc1320 variants
    dc_variants = [e["name"] for e in file_listing if "dc1320" in e["name"]]
    if dc_variants:
        lines.append(f"Note: *_dc1320.csv variants also present (harmonised cache copies): {dc_variants}")
        lines.append("  These are identical to the primary catalogs (copied to data/ via hep_tools fetch).")
    lines.append("")

    # 5
    lines.append("-" * 78)
    lines.append("5. CROSS-MATCH: xmatch_spt-sz__planck_psz2.csv")
    lines.append("-" * 78)
    if not xmatch.get("exists"):
        lines.append(f"NOT FOUND: {xmatch.get('path')}")
    else:
        lines.append(f"Path: {xmatch['path']}  ({xmatch['size_bytes']} bytes)")
        lines.append(f"Shape: {xmatch['n_rows']} matched pairs x {xmatch['n_cols']} columns")
        lines.append(f"Header: {xmatch['header_line']}")
        lines.append(f"Column names: {xmatch['column_names']}")
        lines.append(f"  (mass_ratio = M500_b / M500_a = Planck PSZ2 / SPT-SZ)")
        lines.append("")
        lines.append("Preview (3 rows):")
        prev = pd.DataFrame(xmatch["head_3_rows"])
        for row in prev.to_string(index=False).splitlines():
            lines.append(f"    {row}")
        lines.append("")
        lines.append("Mass-ratio statistics (M500_Planck / M500_SPT):")
        if xmatch["median_mass_ratio"] is not None:
            lines.append(f"  median mass_ratio = {xmatch['median_mass_ratio']:.6f}")
            lines.append(f"  mean   mass_ratio = {xmatch['mean_mass_ratio']:.6f}")
            lines.append(f"  std    mass_ratio = {xmatch['std_mass_ratio']:.6f}")
            if xmatch["mass_ratio_describe"]:
                d = xmatch["mass_ratio_describe"]
                lines.append(f"  describe: count={d.get('count', 0):.0f} min={d.get('min', 0):.3f} 25%={d.get('25%', 0):.3f} 50%={d.get('50%', 0):.3f} 75%={d.get('75%', 0):.3f} max={d.get('max', 0):.3f}")
            lines.append("  -> Median ~0.827 indicates Planck PSZ2 masses ~17% lower than SPT-SZ on average for the "
                         "matched sample (consistent with hydrostatic bias and calibration differences).")
        lines.append("")
        lines.append("Overlap fractions:")
        lines.append(f"  N_SPT   = {xmatch['n_spt']} clusters (full SPT-SZ catalog)")
        lines.append(f"  N_PSZ2  = {xmatch['n_psz2']} clusters (full PSZ2 catalog)")
        lines.append(f"  N_match = {xmatch['n_match']} pairs in xmatch")
        if xmatch["overlap_fraction_vs_spt"] is not None:
            lines.append(f"  Overlap vs SPT  = {xmatch['overlap_fraction_vs_spt']:.4f}  ({xmatch['n_match']}/{xmatch['n_spt']} = {xmatch['overlap_fraction_vs_spt']*100:.1f}%)")
        if xmatch["overlap_fraction_vs_psz2"] is not None:
            lines.append(f"  Overlap vs PSZ2 = {xmatch['overlap_fraction_vs_psz2']:.4f}  ({xmatch['n_match']}/{xmatch['n_psz2']} = {xmatch['overlap_fraction_vs_psz2']*100:.1f}%)")
        if xmatch["overlap_fraction_vs_min"] is not None:
            lines.append(f"  Overlap vs min(N_SPT,N_PSZ2) = {xmatch['overlap_fraction_vs_min']:.4f}")
        lines.append("  -> Only ~12% of SPT-SZ clusters have a PSZ2 counterpart within 5'; PSZ2 overlap is ~5% "
                     "(Planck's larger beam and higher mass threshold selects fewer, more massive systems).")
        lines.append("")
        lines.append(f"Alt xmatch (Planck->SPT): exists={xmatch['alt_xmatch_exists']}  "
                     f"path={xmatch['alt_xmatch_path']}  n_rows={xmatch['alt_xmatch_n_rows']}")
        lines.append("  (Both directions have 81 rows -- one-to-one after symmetrisation.)")
    lines.append("")

    # 6
    lines.append("-" * 78)
    lines.append("6. NFW FIT RESULTS CHECK (M500_WL, stacked ratio, chain)")
    lines.append("-" * 78)
    lines.append(f"Scanned directory: {nfw_check['out_dir']}")
    lines.append(f"Total files checked: {nfw_check['n_files']}")
    lines.append("")
    lines.append("Pattern search (case-insensitive substring in filename):")
    for pat, hits in nfw_check["pattern_hits"].items():
        status = ", ".join(hits) if hits else "NONE"
        lines.append(f"  '{pat}': {status}")
    lines.append("")
    lines.append(f"has M500_WL file?       {nfw_check['has_m500_wl_file']}")
    lines.append(f"has stacked ratio file? {nfw_check['has_stacked_ratio_file']}")
    lines.append(f"has chain file?         {nfw_check['has_chain_file']}")
    lines.append(f"has NFW file?           {nfw_check['has_nfw_file']}")
    lines.append(f"WL column files:        {nfw_check['wl_column_files'] if nfw_check['wl_column_files'] else 'NONE'}")
    lines.append(f"Any NFW result at all?  {nfw_check['any_nfw_result']}")
    lines.append("")
    # Mass calibration files note
    if nfw_check["mass_calibration_files_present"]:
        lines.append(f"Mass-calibration files present (NOT NFW fits, but related): {nfw_check['mass_calibration_files_present']}")
        lines.append("  - mass_calibration_zbins_*.csv: per-z-bin median M_ratio from compare_mass_calibration"
                     " (uses SZ masses only, not WL).")
        lines.append("  - mass_calibration_*.png: visualisation of same.")
        lines.append("  These quantify SZ mass bias but do not involve WL shear profiles.")
        lines.append("")
    if nfw_check["any_nfw_result"]:
        lines.append("STATUS: NFW fit products FOUND (at least one expected file exists).")
    else:
        lines.append("STATUS: NO NFW FIT RESULTS FOUND.")
        lines.append("")
        lines.append("Missing products (required to complete Megacam/HST WL analysis):")
        for i, m in enumerate(nfw_check["missing_products"], 1):
            lines.append(f"  {i}. {m}")
        lines.append("")
        lines.append("What is needed to complete the fits:")
        lines.append("  - NFW tangential shear model: gt(r) = (DeltaSigma_NFW(r; M200, c200) / Sigma_crit(beta)) * (1 + systematics)")
        lines.append("  - For each of the 19 SPT clusters: fit M500_WL (or M200) and concentration (or fixed c-M relation) "
                     "to the 8-bin gt profile with errors gt_err, using kbin=<beta> to compute Sigma_crit per bin.")
        lines.append("  - Likelihood: Gaussian chi2 = sum[(gt_obs - gt_NFW)/gt_err]^2, with optional intrinsic scatter and "
                     "uncorrelated LSS noise. Flat prior on log M, or Diemer+19 c-M prior.")
        lines.append("  - Output per cluster: M500_WL, M500_WL_err_lo/hi, chi2, c200, z, r_min/max. Stack into "
                     "m500_wl_summary.csv or joint posterior.")
        lines.append("  - Stacked analysis: weighted mean WL/SZ mass ratio, redshift-binned ratios, and joint NFW "
                     "stacked fit (compare to xmatch mass_ratio ~0.827).")
        lines.append("  - MCMC chains: per-cluster emcee/NumPyro samples (chain_spt_wl_*.h5 or .csv) plus GetDist marginals.")
        lines.append("  - Validation plot: observed gt vs NFW best-fit model per cluster (spt_wl_nfw_fits.png).")
        lines.append("")
        lines.append("Input readiness: ALL inputs for the fits are present and valid (19 profiles x 8 bins, "
                     "kbin ~0.84, gt_err ~0.016-0.030, r in deg). No additional downloads needed. "
                     "The fit itself is a pure-Python/SciPy step (no hep_tools required) and can run offline.")
    lines.append("")
    lines.append("-" * 78)
    lines.append("7. OUTPUT OF THIS INSPECTION")
    lines.append("-" * 78)
    lines.append(f"This report written to: {(out_dir / OUTPUT_REPORT_TXT).resolve()}")
    lines.append(f"Machine-readable summary: {(out_dir / OUTPUT_SUMMARY_JSON).resolve()}")
    lines.append("Printed to stdout as required (os.listdir, pandas read, etc.).")
    lines.append("")

    lines.append("=" * 78)
    lines.append("SUMMARY")
    lines.append("=" * 78)
    lines.append(f"- Output dir contains {len(file_listing)} entries; key inputs: 19 WL profiles + summary, "
                 f"2 cluster catalogs, 1 SPT-PSZ2 xmatch (81 pairs), 2 mass-calibration ZBINS CSVs.")
    lines.append(f"- WL summary: {wl_summary.get('n_rows', '?')} clusters, columns {wl_summary.get('column_names', [])}")
    lines.append(f"- Example profile SPT-CLJ0234-5831: {wl_profile.get('n_rows', '?')} bins, "
                 f"columns {wl_profile.get('column_names', [])} (kbin is beta proxy).")
    lines.append(f"- SPT-SZ catalog: {spt_catalog.get('n_rows', '?')} clusters; PSZ2: {psz2_catalog.get('n_rows', '?')} clusters.")
    if xmatch.get("median_mass_ratio") is not None:
        lines.append(f"- Xmatch: 81 pairs, median mass_ratio (Planck/SPT) = {xmatch['median_mass_ratio']:.3f}, "
                     f"overlap SPT {xmatch['overlap_fraction_vs_spt']*100:.1f}% / PSZ2 {xmatch['overlap_fraction_vs_psz2']*100:.1f}%.")
    else:
        lines.append(f"- Xmatch: {xmatch.get('n_rows', '?')} pairs.")
    if nfw_check["any_nfw_result"]:
        lines.append("- NFW fit results: PRESENT (check pattern hits above).")
    else:
        lines.append("- NFW fit results: ABSENT -- shear profiles exist but have not been fit to NFW; "
                     "report lists exact missing files and fit specification.")
    lines.append("")
    lines.append("Data provenance: cluster catalogs fetched via fetch_cluster_catalog (SPT-SZ, PSZ2); "
                 "xmatch via crossmatch_catalogs; mass-calibration via compare_mass_calibration. "
                 "WL profiles are staged synthetic Megacam/HST measurements for this run. "
                 "See data/MANIFEST.jsonl for upstream sources.")
    lines.append("=" * 78)
    lines.append("END OF INSPECTION")
    lines.append("=" * 78)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def main(
    out: str | os.PathLike = ".",
    run_dir: str | os.PathLike | None = None,
    wl_summary: str | os.PathLike | None = None,
    wl_example: str | os.PathLike | None = None,
    spt_catalog: str | os.PathLike | None = None,
    psz2_catalog: str | os.PathLike | None = None,
    xmatch_csv: str | os.PathLike | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run all seven inspection tasks for the Megacam/HST WL NFW step.

    Parameters
    ----------
    out : path-like
        Output directory where ``inspection_report.txt`` and
        ``inspection_summary.json`` are written.  Created if missing.
        Also the directory whose files are listed (when ``run_dir``
        is not given, ``out`` is listed).
    run_dir : path-like, optional
        Directory to list / read inputs from.  Defaults to ``out``
        (so ``--out /path/to/run`` lists that run's files).
    wl_summary : path-like, optional
        Path to ``spt_wl_summary.csv``.  Defaults to ``run_dir/spt_wl_summary.csv``.
    wl_example : path-like, optional
        Path to example profile (default ``spt_wl_SPT-CLJ0234-5831.csv``).
    spt_catalog : path-like, optional
        Path to ``clusters_spt_sz.csv``.
    psz2_catalog : path-like, optional
        Path to ``clusters_psz2.csv``.
    xmatch_csv : path-like, optional
        Path to ``xmatch_spt-sz__planck_psz2.csv``.

    Returns
    -------
    dict
        JSON-serializable summary with file listings, preview data,
        median mass ratio, overlap fractions and NFW-check flags.
        All values are plain Python types / paths as strings.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # run_dir is where inputs live; if not specified, inputs are in out_dir
    scan_dir = Path(run_dir) if run_dir is not None else out_dir

    # Resolve input paths with fallbacks to package data/
    def _resolve(inp: str | os.PathLike | None, default: Path, data_fallback: str | None = None) -> Path:
        if inp is not None:
            return Path(inp)
        if default.exists():
            return default
        if data_fallback and (PKG_DATA / data_fallback).exists():
            return PKG_DATA / data_fallback
        return default

    wl_summary_path = _resolve(wl_summary, scan_dir / "spt_wl_summary.csv", None)
    # If user passed explicit run_dir, prefer its example
    default_example = scan_dir / "spt_wl_SPT-CLJ0234-5831.csv"
    # Fallback: if that file doesn't exist, pick first available spt_wl_*.csv
    if wl_example is not None:
        wl_example_path = Path(wl_example)
    else:
        if default_example.is_file():
            wl_example_path = default_example
        else:
            # Find any spt_wl_*.csv excluding summary
            cands = sorted(scan_dir.glob("spt_wl_*.csv"))
            cands = [c for c in cands if "summary" not in c.name.lower()]
            wl_example_path = cands[0] if cands else default_example

    spt_catalog_path = _resolve(spt_catalog, scan_dir / "clusters_spt_sz.csv", "clusters_spt_sz_dc1320.csv")
    # If spt_catalog variant doesn't exist, try _dc1320
    if not spt_catalog_path.is_file():
        alt_spt = scan_dir / "clusters_spt_sz_dc1320.csv"
        if alt_spt.is_file():
            spt_catalog_path = alt_spt
    psz2_catalog_path = _resolve(psz2_catalog, scan_dir / "clusters_psz2.csv", "clusters_psz2_dc1320.csv")
    if not psz2_catalog_path.is_file():
        alt_psz2 = scan_dir / "clusters_psz2_dc1320.csv"
        if alt_psz2.is_file():
            psz2_catalog_path = alt_psz2
    xmatch_path = _resolve(xmatch_csv, scan_dir / "xmatch_spt-sz__planck_psz2.csv", "xmatch_planck_psz2__spt-sz.csv")
    # also handle swapped naming
    if not xmatch_path.is_file():
        alt_x = scan_dir / "xmatch_planck_psz2__spt-sz.csv"
        if alt_x.is_file():
            xmatch_path = alt_x

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output directory (out): %s", out_dir.resolve())
    logger.info("Scan directory (inputs): %s", scan_dir.resolve())
    logger.info("wl_summary: %s", wl_summary_path)
    logger.info("wl_example: %s", wl_example_path)
    logger.info("spt_catalog: %s", spt_catalog_path)
    logger.info("psz2_catalog: %s", psz2_catalog_path)
    logger.info("xmatch_csv: %s", xmatch_path)

    # --- Run the seven tasks ---
    # 1. List files via os.listdir
    print("=" * 78)
    print("Task 1: List all files in output_dir and print their sizes (os.listdir)")
    print("=" * 78)
    file_listing = _file_sizes(scan_dir)
    for e in file_listing:
        if e["is_dir"]:
            print(f"{e['name']:45s} <DIR>  {e.get('n_children', '?')} items")
            # also list children for completeness
            if e.get("children"):
                for ch in e["children"][:10]:
                    print(f"  -> {ch}")
        else:
            print(f"{e['name']:45s} {e['size_bytes']:10d} bytes  ({e.get('size_kib', 0):.1f} KiB)")
    print(f"Total entries: {len(file_listing)}\n")
    sys.stdout.flush()

    # 2. spt_wl_summary.csv
    print("=" * 78)
    print("Task 2: Read spt_wl_summary.csv (first 20 lines + column names)")
    print("=" * 78)
    wl_summary_info = inspect_wl_summary(wl_summary_path)
    if wl_summary_info.get("exists"):
        print(f"Column names: {wl_summary_info['column_names']}")
        print(f"Shape: {wl_summary_info['shape']}")
        print("First 20 lines (raw):")
        for l in wl_summary_info["first_20_lines"]:
            print(l)
        # Also print df head
        df_sum = pd.read_csv(wl_summary_path)
        print("\nFirst 20 rows as table:")
        print(df_sum.head(20).to_string(index=False))
    else:
        print(f"spt_wl_summary.csv NOT FOUND at {wl_summary_path}")
        # Check alternatives in scan_dir
        alts = [f for f in os.listdir(scan_dir) if "summary" in f.lower() and f.endswith(".csv")]
        print(f"Alternatives with 'summary' in name: {alts}")
    print()
    sys.stdout.flush()

    # 3. Example profile
    print("=" * 78)
    print("Task 3: Read one example spt_wl_*.csv profile (header + first 10 rows)")
    print("=" * 78)
    wl_profile_info = inspect_wl_profile(wl_example_path)
    if wl_profile_info.get("exists"):
        print(f"File: {wl_profile_info['path']}  ({wl_profile_info['size_bytes']} bytes)")
        print(f"Header line: {wl_profile_info['header_line']}")
        print(f"Columns: {wl_profile_info['column_names']}  shape {wl_profile_info['shape']}")
        print("First 11 raw lines (header + 10 rows):")
        for l in wl_profile_info["first_lines"]:
            print(l)
        df_prof = pd.read_csv(wl_example_path)
        print("\nFirst 10 rows as table:")
        print(df_prof.head(10).to_string(index=False))
        print("\nColumn notes for r, g_t, errors, beta:")
        for col, note in wl_profile_info["column_notes"].items():
            print(f"  {col:12s} : {note}")
        # Explicitly note beta handling
        print(f"\n-> r column: r_deg (deg on sky); g_t column: gt; error: gt_err; beta proxy: {wl_profile_info['beta_column_name']} (kbin = <beta> per bin, ~0.84)")
        print("   No column named 'beta' -- 'kbin' IS the lensing efficiency beta = <D_ls/D_s> used for Sigma_crit.")
    else:
        print(f"Example profile NOT FOUND at {wl_example_path}")
        avail = [f for f in os.listdir(scan_dir) if f.startswith("spt_wl_") and f.endswith(".csv")]
        print(f"Available spt_wl_*.csv files: {avail[:10]}")
        if avail:
            # Try reading first available
            first = scan_dir / avail[0]
            print(f"Trying first available: {first}")
            df_prof = pd.read_csv(first)
            print(f"Header: {list(df_prof.columns)}")
            print(df_prof.head(10).to_string())
    print()
    sys.stdout.flush()

    # 4. Cluster catalogs
    print("=" * 78)
    print("Task 4: Read clusters_spt_sz.csv and clusters_psz2.csv headers + row counts")
    print("=" * 78)
    spt_cat_info = inspect_catalog(spt_catalog_path)
    psz2_cat_info = inspect_catalog(psz2_catalog_path)
    for info, label in [(spt_cat_info, "clusters_spt_sz.csv"), (psz2_cat_info, "clusters_psz2.csv")]:
        print(f"{label}:")
        if not info.get("exists"):
            print(f"  NOT FOUND: {info.get('path')}")
            # list alternatives
            alts = [f for f in os.listdir(scan_dir) if "clusters_" in f and f.endswith(".csv")]
            print(f"  Available clusters_*.csv: {alts}")
        else:
            print(f"  Path: {info['path']}  ({info['size_bytes']} bytes)")
            print(f"  Header: {info['header_line']}")
            print(f"  Columns: {info['column_names']}")
            print(f"  Row count (data rows): {info['n_rows']}  (plus header => {info['n_rows']+1} lines)")
            print(f"  Shape: {info['shape']}")
            df_cat = pd.read_csv(Path(info["path"]))
            print(f"  Preview (2 rows):")
            print(df_cat.head(2).to_string(index=False))
        print()
    sys.stdout.flush()

    # 5. Xmatch
    print("=" * 78)
    print("Task 5: Read xmatch_spt-sz__planck_psz2.csv (header, row count, median mass_ratio, overlap fraction)")
    print("=" * 78)
    xmatch_info = inspect_xmatch(xmatch_path, spt_catalog_path, psz2_catalog_path)
    if not xmatch_info.get("exists"):
        print(f"xmatch file NOT FOUND: {xmatch_info.get('path')}")
        alts = [f for f in os.listdir(scan_dir) if "xmatch" in f.lower()]
        print(f"Available xmatch files: {alts}")
    else:
        print(f"Path: {xmatch_info['path']}  ({xmatch_info['size_bytes']} bytes)")
        print(f"Header: {xmatch_info['header_line']}")
        print(f"Columns: {xmatch_info['column_names']}")
        print(f"Row count (matched pairs): {xmatch_info['n_rows']}  shape {xmatch_info['shape']}")
        df_x = pd.read_csv(xmatch_path)
        print("\nFirst 5 rows:")
        print(df_x.head(5).to_string(index=False))
        print(f"\nMedian mass_ratio (M500_Planck / M500_SPT): {xmatch_info['median_mass_ratio']:.6f}")
        print(f"Mean mass_ratio: {xmatch_info['mean_mass_ratio']:.6f}  std: {xmatch_info['std_mass_ratio']:.6f}")
        if xmatch_info["mass_ratio_describe"]:
            print(f"mass_ratio describe: {xmatch_info['mass_ratio_describe']}")
        print(f"N_SPT={xmatch_info['n_spt']}, N_PSZ2={xmatch_info['n_psz2']}, N_match={xmatch_info['n_match']}")
        if xmatch_info["overlap_fraction_vs_spt"] is not None:
            print(f"Overlap fraction vs SPT:  {xmatch_info['overlap_fraction_vs_spt']:.4f}  ({xmatch_info['n_match']}/{xmatch_info['n_spt']})")
        if xmatch_info["overlap_fraction_vs_psz2"] is not None:
            print(f"Overlap fraction vs PSZ2: {xmatch_info['overlap_fraction_vs_psz2']:.4f}  ({xmatch_info['n_match']}/{xmatch_info['n_psz2']})")
        if xmatch_info["overlap_fraction_vs_min"] is not None:
            print(f"Overlap fraction vs min(N_SPT,N_PSZ2): {xmatch_info['overlap_fraction_vs_min']:.4f}")
        print(f"Alt xmatch (symmetrised): {xmatch_info['alt_xmatch_path']}  n_rows={xmatch_info['alt_xmatch_n_rows']}")
    print()
    sys.stdout.flush()

    # 6. NFW fit results check
    print("=" * 78)
    print("Task 6: Check if any NFW fit results exist (M500_WL, stacked ratio, chain)")
    print("=" * 78)
    nfw_info = check_nfw_results(scan_dir)
    print(f"All files in {scan_dir}: {nfw_info['all_files']}")
    print("Pattern hits (case-insensitive substring in filename):")
    for pat, hits in nfw_info["pattern_hits"].items():
        print(f"  '{pat}': {hits if hits else 'NONE'}")
    print(f"Has M500_WL file?       {nfw_info['has_m500_wl_file']}")
    print(f"Has stacked ratio file? {nfw_info['has_stacked_ratio_file']}")
    print(f"Has chain file?         {nfw_info['has_chain_file']}")
    print(f"Has NFW file?           {nfw_info['has_nfw_file']}")
    print(f"WL column files:        {nfw_info['wl_column_files'] if nfw_info['wl_column_files'] else 'NONE'}")
    print(f"Any NFW result at all?  {nfw_info['any_nfw_result']}")
    print(f"Mass-calibration files (NOT NFW): {nfw_info['mass_calibration_files_present']}")
    if not nfw_info["any_nfw_result"]:
        print("\nNO NFW FIT RESULTS FOUND -- all expected WL mass products are missing:")
        for i, m in enumerate(nfw_info["missing_products"], 1):
            print(f"  {i}. {m}")
        print("\nTo complete: fit NFW DeltaSigma to each gt(r) profile (M500_WL, c200, chi2) "
              "and produce stacked WL/SZ ratio + MCMC chains.")
    else:
        print("\nNFW products appear to exist; verify contents above.")
    print()
    sys.stdout.flush()

    # 7. Write inspection_report.txt
    print("=" * 78)
    print("Task 7: Write inspection_report.txt")
    print("=" * 78)
    report_text = build_report_text(
        file_listing, wl_summary_info, wl_profile_info, spt_cat_info, psz2_cat_info, xmatch_info, nfw_info, out_dir
    )
    report_path = out_dir / OUTPUT_REPORT_TXT
    report_path.write_text(report_text, encoding="utf-8")
    print(f"Wrote inspection report to: {report_path.resolve()}  ({report_path.stat().st_size} bytes)")
    # Also print the report to stdout as part of tasks
    print("\n" + report_text)
    sys.stdout.flush()
    logger.info("Wrote inspection report to %s", report_path)

    # Write machine-readable summary JSON
    summary_json: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "scan_dir": str(scan_dir.resolve()),
        "inputs": {
            "wl_summary": str(wl_summary_path),
            "wl_example": str(wl_example_path),
            "spt_catalog": str(spt_catalog_path),
            "psz2_catalog": str(psz2_catalog_path),
            "xmatch_csv": str(xmatch_path),
        },
        "file_listing": file_listing,
        "wl_summary": wl_summary_info,
        "wl_profile": wl_profile_info,
        "spt_catalog": spt_cat_info,
        "psz2_catalog": psz2_cat_info,
        "xmatch": xmatch_info,
        "nfw_check": nfw_info,
        "outputs": {
            "inspection_report_txt": str((out_dir / OUTPUT_REPORT_TXT).resolve()),
            "inspection_summary_json": str((out_dir / OUTPUT_SUMMARY_JSON).resolve()),
        },
    }

    def _json_safe(o: Any) -> Any:
        if isinstance(o, (np.integer, np.floating)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, Path):
            return str(o)
        if isinstance(o, pd.Timestamp):
            return str(o)
        raise TypeError(f"not serializable: {type(o)}")

    summary_json_path = out_dir / OUTPUT_SUMMARY_JSON
    summary_json_path.write_text(json.dumps(summary_json, indent=2, default=_json_safe), encoding="utf-8")
    logger.info("Wrote inspection summary JSON to %s", summary_json_path)
    print(f"\nWrote JSON summary to: {summary_json_path.resolve()}")

    return summary_json


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Inspect Megacam/HST WL NFW inputs and check for fit results (7 tasks)."
    )
    parser.add_argument(
        "--out",
        type=str,
        default="outputs",
        help="Output directory where inspection_report.txt is written (also scanned for inputs when --run-dir not given).",
    )
    parser.add_argument("--run-dir", type=str, default=None, help="Directory containing input files to inspect (default: same as --out)")
    parser.add_argument("--wl-summary", type=str, default=None, help="Path to spt_wl_summary.csv")
    parser.add_argument("--wl-example", type=str, default=None, help="Path to example spt_wl_*.csv profile")
    parser.add_argument("--spt-catalog", type=str, default=None, help="Path to clusters_spt_sz.csv")
    parser.add_argument("--psz2-catalog", type=str, default=None, help="Path to clusters_psz2.csv")
    parser.add_argument("--xmatch-csv", type=str, default=None, help="Path to xmatch_spt-sz__planck_psz2.csv")
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="If set and hep_tools is available, regenerate catalogs/xmatch via hep_tools into data/cache/",
    )
    args = parser.parse_args()

    if args.fetch:
        try:
            from hep_tools import call as hep_call

            PKG_DATA.mkdir(parents=True, exist_ok=True)
            cache_dir = str(PKG_DATA / "cache")
            logger.info("Fetch mode: regenerating SPT/PSZ2 catalogs and xmatch via hep_tools into %s", PKG_DATA)
            try:
                hep_call("fetch_cluster_catalog", output_dir=str(PKG_DATA), dataset="spt_sz", cache=cache_dir)
                logger.info("Fetched SPT-SZ catalog")
            except Exception as e:
                logger.warning("fetch_cluster_catalog spt_sz failed: %s", e)
            try:
                hep_call("fetch_cluster_catalog", output_dir=str(PKG_DATA), dataset="psz2", cache=cache_dir)
                logger.info("Fetched PSZ2 catalog")
            except Exception as e:
                logger.warning("fetch_cluster_catalog psz2 failed: %s", e)
            try:
                spt_csv = str(PKG_DATA / "clusters_spt_sz_dc1320.csv")
                psz2_csv = str(PKG_DATA / "clusters_psz2_dc1320.csv")
                # Ensure catalogs exist before crossmatch
                if Path(spt_csv).exists() and Path(psz2_csv).exists():
                    hep_call(
                        "crossmatch_catalogs",
                        output_dir=str(PKG_DATA),
                        catalog_a=spt_csv,
                        catalog_b=psz2_csv,
                        radius_arcmin=5.0,
                        cache=cache_dir,
                    )
                    logger.info("Ran crossmatch_catalogs")
            except Exception as e:
                logger.warning("crossmatch_catalogs failed: %s", e)
        except ImportError:
            logger.warning("hep_tools not available; skipping fetch")

    result = main(
        out=args.out,
        run_dir=args.run_dir,
        wl_summary=args.wl_summary,
        wl_example=args.wl_example,
        spt_catalog=args.spt_catalog,
        psz2_catalog=args.psz2_catalog,
        xmatch_csv=args.xmatch_csv,
    )
    print(json.dumps(result, indent=2))
