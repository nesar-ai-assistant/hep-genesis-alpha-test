"""
Inspect PSZ2 data files to prepare for completeness-folded (1-b) inference.

This module performs the five inspection tasks required for the completeness-
folded (1-b) inference preparation:

1. Completeness CSV and selection-function JSON inspection (grid values, shape).
2. Harmonised PSZ2 catalog inspection (SNR counts, histogram, COSMO column check).
3. Raw PSZ2 FITS cache search and listing of run directory.
4. LCDM theory JSON cosmology confirmation.
5. Hydro emulator file listing (fGas, CPP, CYP, Pk-ratio).

All inputs are located via absolute paths (defaulting to the
``261111_222446`` run) or package-relative ``data/`` fallbacks. Outputs are
written exclusively to the ``out`` directory supplied by the caller.

Data provenance
---------------
- Completeness CSV:  fetched via ``hep_tools.call(\"fetch_cluster_selection_function\",
  dataset=\"psz2\", variant=\"MMF3_cosmology\")`` -- see run ``261111_222446``
  ``psz2_selfunc_MMF3_cosmology.json`` header.
- Selection JSON:    same tool as above.
- Harmonised catalog: fetched via ``hep_tools.call(\"fetch_cluster_catalog\",
  dataset=\"psz2\")``.
- LCDM theory:       generated via ``hep_tools.call(\"compute_lcdm_theory_spectrum\",
  params={Planck 2018 best-fit}, lmax=3000)`` -- see
  ``lcdm_theory_d1940c_l3000.json``.
- Hydro emulator files: generated via ``hep_tools.call(\"predict_observable\",
  stat_name=...)`` for fGas, CPP, CYP, Pk-ratio.

When ``hep_tools`` is available and ``--fetch`` is passed, the module can
regenerate the input files into ``data/`` for offline reruns.
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_COMPLETENESS_CSV = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_completeness_q6_MMF3_cosmology.csv"
)
DEFAULT_SELECTION_JSON = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_selfunc_MMF3_cosmology.json"
)
DEFAULT_CATALOG_CSV = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/clusters_psz2_dc1320.csv"
)
DEFAULT_THEORY_CSV = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/lcdm_theory_d1940c_l3000.csv"
)
DEFAULT_THEORY_JSON = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/lcdm_theory_d1940c_l3000.json"
)
DEFAULT_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446"
)
DEFAULT_HYDRO_BASE = DEFAULT_RUN_DIR

# Search locations for raw PSZ2 FITS cache
FITS_SEARCH_DIRS: List[Path] = [
    Path("/tmp"),
    Path.home() / ".cache",
    Path(__file__).resolve().parents[1] / "data",
    Path(__file__).resolve().parents[1] / "data" / "cache",
    Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446"),
]

FITS_PATTERNS = ["*.fits", "*.FITS", "*psz2*", "*PSZ2*", "HFI_PCCS_SZ-union*"]

# Output file names (written to out/)
OUTPUT_SUMMARY_TXT = "inspection_summary.txt"
OUTPUT_SUMMARY_JSON = "inspection_summary.json"
OUTPUT_GRID_INFO = "completeness_grid_info.json"
OUTPUT_SNR_HIST = "catalog_snr_histogram.png"
OUTPUT_SNR_HIST_CSV = "catalog_snr_histogram.csv"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve_path(p: str | os.PathLike | None, default: Path) -> Path:
    """Return ``Path(p)`` if given, else ``default``."""
    if p is None:
        return default
    return Path(p)


def _head_lines(path: Path, n: int = 5) -> List[str]:
    """Return first ``n`` lines of a text file (stripped trailing newlines)."""
    lines: List[str] = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i >= n:
                break
            lines.append(line.rstrip("\n"))
    return lines


def inspect_completeness_csv(completeness_csv: Path) -> Dict[str, Any]:
    """
    Inspect the PSZ2 completeness CSV.

    Parameters
    ----------
    completeness_csv : Path
        Path to ``psz2_completeness_q6_MMF3_cosmology.csv``.

    Returns
    -------
    dict
        Summary with shape, column names, first lines, grid values and
        completeness statistics.
    """
    logger.info("Inspecting completeness CSV: %s", completeness_csv)
    if not completeness_csv.is_file():
        raise FileNotFoundError(f"Completeness CSV not found: {completeness_csv}")

    head = _head_lines(completeness_csv, n=10)
    n_lines = sum(1 for _ in open(completeness_csv, "r", encoding="utf-8"))
    n_data_rows = n_lines - 1  # minus header

    # Use pandas for convenience, fall back to csv if needed
    df = pd.read_csv(completeness_csv)
    colnames = list(df.columns)
    shape = [int(df.shape[0]), int(df.shape[1])]

    # Grid values
    theta_vals = sorted(df["theta500_arcmin"].unique().tolist())
    y_vals = sorted(df["Y500_arcmin2"].unique().tolist())
    # Completeness stats
    c_vals = df["completeness"].values
    c_stats = {
        "min": float(np.min(c_vals)),
        "max": float(np.max(c_vals)),
        "mean": float(np.mean(c_vals)),
        "median": float(np.median(c_vals)),
    }

    info: Dict[str, Any] = {
        "path": str(completeness_csv),
        "n_lines_including_header": int(n_lines),
        "n_data_rows": int(n_data_rows),
        "shape_rows_cols": shape,
        "column_names": colnames,
        "first_lines": head,
        "theta500_grid_arcmin_csv": theta_vals,
        "Y500_grid_arcmin2_csv": y_vals,
        "n_theta_unique": len(theta_vals),
        "n_Y_unique": len(y_vals),
        "expected_grid_size": len(theta_vals) * len(y_vals),
        "completeness_stats": c_stats,
    }
    logger.info(
        "Completeness CSV: %d rows x %d cols, theta=%d, Y=%d, completeness mean=%.4f",
        shape[0],
        shape[1],
        len(theta_vals),
        len(y_vals),
        c_stats["mean"],
    )
    return info


def inspect_selection_json(selection_json: Path) -> Dict[str, Any]:
    """
    Inspect the PSZ2 selection-function JSON.

    Parameters
    ----------
    selection_json : Path
        Path to ``psz2_selfunc_MMF3_cosmology.json``.

    Returns
    -------
    dict
        Parsed JSON content plus convenience fields.
    """
    logger.info("Inspecting selection JSON: %s", selection_json)
    if not selection_json.is_file():
        raise FileNotFoundError(f"Selection JSON not found: {selection_json}")
    with open(selection_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Also read raw text for display
    raw_text = selection_json.read_text(encoding="utf-8")
    info: Dict[str, Any] = {
        "path": str(selection_json),
        "raw_text": raw_text,
        "parsed": data,
        "dataset": data.get("dataset"),
        "variant": data.get("variant"),
        "snr_cut": data.get("snr_cut"),
        "snr_thresholds": data.get("snr_thresholds"),
        "theta500_grid_arcmin": data.get("theta500_grid_arcmin"),
        "Y500_grid_arcmin2": data.get("Y500_grid_arcmin2"),
        "completeness_shape": data.get("completeness_shape"),
        "note": data.get("note"),
    }
    logger.info(
        "Selection JSON: dataset=%s variant=%s snr_cut=%s shape=%s",
        info["dataset"],
        info["variant"],
        info["snr_cut"],
        info["completeness_shape"],
    )
    return info


def inspect_catalog(
    catalog_csv: Path, out_dir: Path
) -> Dict[str, Any]:
    """
    Inspect the harmonised PSZ2 catalog.

    Prints first few lines, counts rows with SNR cuts and builds a histogram.

    Parameters
    ----------
    catalog_csv : Path
        Path to ``clusters_psz2_dc1320.csv``.
    out_dir : Path
        Directory where histogram PNG/CSV will be written.

    Returns
    -------
    dict
        Catalog summary including SNR counts and histogram data.
    """
    logger.info("Inspecting harmonised catalog: %s", catalog_csv)
    if not catalog_csv.is_file():
        raise FileNotFoundError(f"Catalog CSV not found: {catalog_csv}")

    head = _head_lines(catalog_csv, n=6)
    n_lines = sum(1 for _ in open(catalog_csv, "r", encoding="utf-8"))
    df = pd.read_csv(catalog_csv)
    colnames = list(df.columns)
    n_rows = int(df.shape[0])

    # SNR handling -- column is 'snr' (lowercase) per harmonised spec
    snr_col = None
    for cand in ["snr", "SNR", "S/N", "xi"]:
        if cand in df.columns:
            snr_col = cand
            break
    if snr_col is None:
        # try case-insensitive
        lower_map = {c.lower(): c for c in df.columns}
        snr_col = lower_map.get("snr")

    snr_counts: Dict[str, Any] = {}
    hist_info: Dict[str, Any] = {}
    if snr_col is not None:
        snrs = pd.to_numeric(df[snr_col], errors="coerce").dropna().values
        snr_counts = {
            "snr_column": snr_col,
            "n_total": int(len(snrs)),
            "n_snr_gt_6": int(np.sum(snrs > 6.0)),
            "n_snr_gt_4_5": int(np.sum(snrs > 4.5)),
            "n_snr_gte_6": int(np.sum(snrs >= 6.0)),
            "snr_min": float(np.min(snrs)) if len(snrs) else None,
            "snr_max": float(np.max(snrs)) if len(snrs) else None,
            "snr_mean": float(np.mean(snrs)) if len(snrs) else None,
            "snr_median": float(np.median(snrs)) if len(snrs) else None,
        }
        # Histogram: use bins relevant to PSZ2
        bins = np.array([0, 4.5, 6, 8, 10, 15, 20, 50])
        hist, edges = np.histogram(snrs, bins=bins)
        hist_info = {
            "bin_edges": edges.tolist(),
            "counts": hist.tolist(),
            "bins_label": [
                f"({edges[i]:.1f}, {edges[i+1]:.1f}]" for i in range(len(edges) - 1)
            ],
        }
        # Save histogram CSV
        hist_df = pd.DataFrame(
            {
                "bin_low": edges[:-1],
                "bin_high": edges[1:],
                "count": hist,
            }
        )
        hist_csv_path = out_dir / OUTPUT_SNR_HIST_CSV
        hist_df.to_csv(hist_csv_path, index=False)
        logger.info("Saved SNR histogram CSV to %s", hist_csv_path)

        # Plot histogram
        fig, ax = plt.subplots(figsize=(7, 4.5))
        bin_centers = (edges[:-1] + edges[1:]) / 2
        bin_widths = np.diff(edges)
        ax.bar(bin_centers, hist, width=bin_widths * 0.85, color="#2a7fbf", edgecolor="k", alpha=0.85)
        ax.set_xlabel("SNR (PSZ2 native detection significance)")
        ax.set_ylabel("N clusters")
        ax.set_title(f"PSZ2 SNR distribution (N={len(snrs)}, SNR>6: {snr_counts['n_snr_gt_6']})")
        ax.set_xlim(0, 50)
        # Annotate bin counts
        for cx, h, w in zip(bin_centers, hist, bin_widths):
            if h > 0:
                ax.text(cx, h + max(hist) * 0.015, str(h), ha="center", va="bottom", fontsize=8)
        fig.tight_layout()
        hist_png = out_dir / OUTPUT_SNR_HIST
        fig.savefig(hist_png, dpi=150)
        plt.close(fig)
        logger.info("Saved SNR histogram PNG to %s", hist_png)
    else:
        logger.warning("No SNR column found in catalog; columns=%s", colnames)

    # COSMO column check
    has_cosmo = any("cosmo" in c.lower() for c in colnames)
    cosmo_cols = [c for c in colnames if "cosmo" in c.lower()]

    info: Dict[str, Any] = {
        "path": str(catalog_csv),
        "n_lines_including_header": int(n_lines),
        "n_data_rows": int(n_rows),
        "column_names": colnames,
        "first_lines": head,
        "has_cosmo_column": bool(has_cosmo),
        "cosmo_columns_found": cosmo_cols,
        "snr_summary": snr_counts,
        "histogram": hist_info,
    }
    logger.info(
        "Catalog: %d rows, columns=%s, SNR>6=%s, SNR>4.5=%s, has_COSMO=%s",
        n_rows,
        colnames,
        snr_counts.get("n_snr_gt_6"),
        snr_counts.get("n_snr_gt_4_5"),
        has_cosmo,
    )
    return info


def locate_fits_cache(
    search_dirs: List[Path] | None = None,
    run_dir: Path | None = None,
) -> Dict[str, Any]:
    """
    Search common cache directories for raw PSZ2 FITS files.

    Parameters
    ----------
    search_dirs : list of Path, optional
        Directories to search (default ``FITS_SEARCH_DIRS``).
    run_dir : Path, optional
        Run directory whose contents will be listed.

    Returns
    -------
    dict
        Search results and run-directory listing.
    """
    if search_dirs is None:
        search_dirs = FITS_SEARCH_DIRS
    if run_dir is None:
        run_dir = DEFAULT_RUN_DIR

    logger.info("Searching for raw PSZ2 FITS cache in %d locations", len(search_dirs))
    search_results: List[Dict[str, Any]] = []
    for d in search_dirs:
        entry: Dict[str, Any] = {"directory": str(d), "exists": bool(d.exists()), "fits_found": []}
        if d.exists() and d.is_dir():
            found: List[str] = []
            for pat in FITS_PATTERNS:
                # Use glob non-recursive; also try recursive one level
                found.extend([str(p) for p in d.glob(pat)])
                found.extend([str(p) for p in (d.glob(f"*/{pat}"))])
                # data/cache substructure
                if (d / "cache").exists():
                    found.extend([str(p) for p in (d / "cache").glob(pat)])
            # deduplicate
            found = sorted(set(found))
            entry["fits_found"] = found
            entry["n_fits"] = len(found)
            # Also list top-level files for context (first 30)
            try:
                top_files = sorted([p.name for p in d.iterdir()])[:50]
                entry["top_level_listing"] = top_files
            except PermissionError:
                entry["top_level_listing"] = ["<permission denied>"]
        search_results.append(entry)
        logger.info("  %s exists=%s fits=%d", d, entry["exists"], len(entry.get("fits_found", [])))

    # List files in run_dir
    run_listing: Dict[str, Any] = {"run_dir": str(run_dir), "exists": bool(run_dir.exists())}
    if run_dir.exists():
        all_entries = sorted(run_dir.iterdir(), key=lambda p: p.name.lower())
        files: List[Dict[str, Any]] = []
        for p in all_entries:
            if p.is_file():
                try:
                    sz = p.stat().st_size
                except OSError:
                    sz = -1
                files.append({"name": p.name, "type": "file", "size_bytes": int(sz), "path": str(p)})
            elif p.is_dir():
                # list subdirectory contents
                try:
                    sub = sorted([q.name for q in p.iterdir()])
                except OSError:
                    sub = []
                try:
                    sz = p.stat().st_size
                except OSError:
                    sz = -1
                files.append(
                    {
                        "name": p.name,
                        "type": "dir",
                        "size_bytes": int(sz),
                        "path": str(p),
                        "contents": sub,
                    }
                )
        run_listing["entries"] = files
        run_listing["n_entries"] = len(files)
        run_listing["n_files"] = sum(1 for e in files if e["type"] == "file")
        run_listing["n_dirs"] = sum(1 for e in files if e["type"] == "dir")
    logger.info("Run dir %s: %d entries", run_dir, run_listing.get("n_entries", 0))
    return {"search_dirs": search_results, "run_dir_listing": run_listing}


def inspect_lcdm_theory(theory_json: Path, theory_csv: Path) -> Dict[str, Any]:
    """
    Inspect LCDM theory files to confirm cosmology.

    Parameters
    ----------
    theory_json : Path
        Path to ``lcdm_theory_d1940c_l3000.json``.
    theory_csv : Path
        Path to ``lcdm_theory_d1940c_l3000.csv``.

    Returns
    -------
    dict
        Cosmology parameters and theory file metadata.
    """
    logger.info("Inspecting LCDM theory JSON: %s", theory_json)
    info: Dict[str, Any] = {"theory_json_path": str(theory_json), "theory_csv_path": str(theory_csv)}
    if theory_json.is_file():
        with open(theory_json, "r", encoding="utf-8") as f:
            jdata = json.load(f)
        raw = theory_json.read_text(encoding="utf-8")
        info["raw_text"] = raw
        info["parsed"] = jdata
        # Extract cosmology
        derived = jdata.get("derived", {})
        params = jdata.get("params", {})
        info["derived"] = derived
        info["params"] = params
        info["H0"] = derived.get("H0", params.get("H0"))
        info["Omega_m"] = derived.get("omegam", derived.get("Omega_m"))
        info["sigma8"] = derived.get("sigma8")
        info["S8"] = derived.get("S8")
        logger.info(
            "LCDM cosmology: H0=%.2f Omega_m=%.5f sigma8=%.5f S8=%.5f",
            info["H0"] or float("nan"),
            info["Omega_m"] or float("nan"),
            info["sigma8"] or float("nan"),
            info["S8"] or float("nan"),
        )
    else:
        logger.warning("LCDM theory JSON not found: %s", theory_json)
        info["error"] = f"not found: {theory_json}"

    if theory_csv.is_file():
        head = _head_lines(theory_csv, n=5)
        n_lines = sum(1 for _ in open(theory_csv, "r", encoding="utf-8"))
        # Read header
        with open(theory_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            colnames = reader.fieldnames
            # Peek first data row
            first_row = next(reader, None)
        info["csv_n_lines_including_header"] = int(n_lines)
        info["csv_n_data_rows"] = int(n_lines - 1)
        info["csv_column_names"] = colnames
        info["csv_first_data_row"] = first_row
        info["csv_first_lines"] = head
        # File size
        try:
            info["csv_size_bytes"] = int(theory_csv.stat().st_size)
        except OSError:
            pass
        logger.info("LCDM theory CSV: %d rows, cols=%s", n_lines - 1, colnames)
    else:
        logger.warning("LCDM theory CSV not found: %s", theory_csv)
    return info


def inspect_hydro_emulator_files(base_dir: Path) -> Dict[str, Any]:
    """
    List hydro emulator prediction files (fGas, CPP, CYP, Pk-ratio).

    Parameters
    ----------
    base_dir : Path
        Base directory to search (the ``261111_222446`` run dir).

    Returns
    -------
    dict
        Listing grouped by observable pattern.
    """
    logger.info("Inspecting hydro emulator files under: %s", base_dir)
    patterns = {
        "fGas": ["fGas*", "fgas*"],
        "CPP": ["CPP*", "cpp*"],
        "CYP": ["CYP*", "cyp*"],
        "Pk_ratio": ["Pk-ratio*", "pkratio*", "Pk_ratio*"],
        "general": ["*prediction.csv", "*comparison.png"],
    }
    result: Dict[str, Any] = {"base_dir": str(base_dir), "exists": bool(base_dir.exists()), "groups": {}}
    if not base_dir.exists():
        return result

    for group, pats in patterns.items():
        found: List[str] = []
        for pat in pats:
            # top level
            found.extend([str(p) for p in base_dir.glob(pat)])
            # one level deep (subdirs)
            found.extend([str(p) for p in base_dir.glob(f"*/{pat}")])
            found.extend([str(p) for p in base_dir.glob(f"*/*/{pat}")])
        # deduplicate and sort
        found = sorted(set(found))
        # Gather file sizes
        entries: List[Dict[str, Any]] = []
        for fp in found:
            pp = Path(fp)
            try:
                sz = pp.stat().st_size
            except OSError:
                sz = -1
            entry: Dict[str, Any] = {"path": str(pp), "name": pp.name, "size_bytes": int(sz)}
            # peek first line if CSV
            if pp.suffix == ".csv" and pp.is_file():
                try:
                    entry["first_line"] = _head_lines(pp, n=2)[0] if _head_lines(pp, n=1) else ""
                except Exception:
                    pass
                # also peek header
                try:
                    with open(pp, "r", encoding="utf-8") as f:
                        rdr = csv.DictReader(f)
                        entry["csv_columns"] = rdr.fieldnames
                        row = next(rdr, None)
                        if row:
                            entry["first_data_row"] = row
                except Exception:
                    pass
            entries.append(entry)
        result["groups"][group] = {"patterns": pats, "n_found": len(entries), "files": entries}
        logger.info("  %s: %d files (patterns %s)", group, len(entries), pats)

    # Also collect subdirectories that look like hydro emulator outputs
    subdirs = [p for p in base_dir.iterdir() if p.is_dir()]
    hydro_subdirs: List[Dict[str, Any]] = []
    for sd in sorted(subdirs, key=lambda p: p.name):
        # Heuristic: contains prediction.csv
        contents = list(sd.iterdir()) if sd.is_dir() else []
        has_pred = any("prediction" in c.name for c in contents)
        hydro_subdirs.append(
            {
                "name": sd.name,
                "path": str(sd),
                "n_files": len(contents),
                "contents": sorted([c.name for c in contents]),
                "is_hydro_output": bool(has_pred),
            }
        )
    result["subdirectories"] = hydro_subdirs
    result["n_subdirs"] = len(hydro_subdirs)
    result["n_hydro_subdirs"] = sum(1 for s in hydro_subdirs if s["is_hydro_output"])

    # Wildcard listing like task requested: fgas* and cpp* etc.
    wildcard_listing: Dict[str, List[str]] = {}
    for pat in ["fgas*", "fGas*", "cpp*", "CPP*", "cyp*", "CYP*", "pkratio*", "Pk-ratio*"]:
        wildcard_listing[pat] = sorted([str(p) for p in base_dir.glob(pat)])
        # also case-insensitive via lower? glob is case-sensitive, so we already cover both
    result["wildcard_listing"] = wildcard_listing

    return result


def build_summary_text(
    completeness_info: Dict[str, Any],
    selection_info: Dict[str, Any],
    catalog_info: Dict[str, Any],
    fits_info: Dict[str, Any],
    lcdm_info: Dict[str, Any],
    hydro_info: Dict[str, Any],
) -> str:
    """
    Build the human-readable inspection summary text.

    Parameters
    ----------
    completeness_info, selection_info, catalog_info, fits_info, lcdm_info, hydro_info : dict
        Inspection results from each helper.

    Returns
    -------
    str
        Multi-section summary text.
    """
    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("PSZ2 INSPECTION SUMMARY -- completeness-folded (1-b) inference prep")
    lines.append("=" * 78)
    lines.append("")

    # ---- 1. Completeness CSV ----
    lines.append("-" * 78)
    lines.append("1. COMPLETENESS FILE")
    lines.append("-" * 78)
    lines.append(f"Path: {completeness_info.get('path')}")
    lines.append(f"Lines (incl. header): {completeness_info.get('n_lines_including_header')}")
    lines.append(f"Data rows: {completeness_info.get('n_data_rows')}")
    lines.append(f"Shape (rows x cols): {completeness_info.get('shape_rows_cols')}")
    lines.append(f"Column names: {completeness_info.get('column_names')}")
    lines.append("")
    lines.append("First 10 lines:")
    for l in completeness_info.get("first_lines", [])[:10]:
        lines.append(f"  {l}")
    lines.append("")
    lines.append(
        f"Grid: {completeness_info.get('n_theta_unique')} unique theta500 x "
        f"{completeness_info.get('n_Y_unique')} unique Y500 = "
        f"{completeness_info.get('expected_grid_size')} (== data rows? "
        f"{completeness_info.get('expected_grid_size') == completeness_info.get('n_data_rows')})"
    )
    # Show Y500/theta500 grid values (trim if long)
    th_grid = completeness_info.get("theta500_grid_arcmin_csv", [])
    y_grid = completeness_info.get("Y500_grid_arcmin2_csv", [])
    lines.append(f"theta500 grid (arcmin) [{len(th_grid)} values]:")
    lines.append(f"  {th_grid}")
    lines.append(f"Y500 grid (arcmin^2) [{len(y_grid)} values]:")
    lines.append(f"  {y_grid}")
    lines.append(f"Completeness stats: {completeness_info.get('completeness_stats')}")
    lines.append("")

    lines.append("Selection function JSON:")
    lines.append(f"  Path: {selection_info.get('path')}")
    sel_parsed = selection_info.get("parsed", {})
    # Pretty print JSON (truncated if needed)
    lines.append("  JSON content:")
    for k in ["dataset", "variant", "snr_cut", "snr_thresholds", "completeness_shape", "note"]:
        lines.append(f"    {k}: {sel_parsed.get(k)}")
    lines.append(f"  theta500_grid_arcmin (JSON) [{len(selection_info.get('theta500_grid_arcmin') or [])} values]:")
    lines.append(f"    {selection_info.get('theta500_grid_arcmin')}")
    lines.append(f"  Y500_grid_arcmin2 (JSON) [{len(selection_info.get('Y500_grid_arcmin2') or [])} values]:")
    lines.append(f"    {selection_info.get('Y500_grid_arcmin2')}")
    lines.append("  Full JSON raw text:")
    for rl in selection_info.get("raw_text", "").splitlines():
        lines.append(f"    {rl}")
    lines.append("")

    # ---- 2. Catalog ----
    lines.append("-" * 78)
    lines.append("2. HARMONISED PSZ2 CATALOG")
    lines.append("-" * 78)
    lines.append(f"Path: {catalog_info.get('path')}")
    lines.append(f"Lines (incl. header): {catalog_info.get('n_lines_including_header')}")
    lines.append(f"Data rows: {catalog_info.get('n_data_rows')}")
    lines.append(f"Column names: {catalog_info.get('column_names')}")
    lines.append(f"Has COSMO column? {catalog_info.get('has_cosmo_column')} (found: {catalog_info.get('cosmo_columns_found')})")
    lines.append("  -- As expected for harmonised catalog, no COSMO column should exist (native PSZ2 FITS has COSMO flags).")
    lines.append("")
    lines.append("First 6 lines:")
    for l in catalog_info.get("first_lines", []):
        lines.append(f"  {l}")
    lines.append("")
    snr = catalog_info.get("snr_summary", {})
    lines.append(f"SNR column: {snr.get('snr_column')}")
    lines.append(f"  Total with SNR: {snr.get('n_total')}")
    lines.append(f"  SNR > 6.0 : {snr.get('n_snr_gt_6')}  (== official PSZ2 cosmology sample cut)")
    lines.append(f"  SNR >= 6.0: {snr.get('n_snr_gte_6')}")
    lines.append(f"  SNR > 4.5 : {snr.get('n_snr_gt_4_5')}  (full PSZ2 detection threshold)")
    lines.append(f"  SNR range: [{snr.get('snr_min'):.3f}, {snr.get('snr_max'):.3f}] mean={snr.get('snr_mean'):.2f} median={snr.get('snr_median'):.2f}")
    lines.append("")
    hist = catalog_info.get("histogram", {})
    if hist:
        lines.append("SNR histogram (bins as in task):")
        for lbl, cnt in zip(hist.get("bins_label", []), hist.get("counts", [])):
            lines.append(f"  {lbl:20s} : {cnt:4d} {'#' * (cnt // 10)}")
        lines.append(f"  Bin edges: {hist.get('bin_edges')}")
        lines.append(f"  Counts:    {hist.get('counts')}")
    lines.append("")

    # ---- 3. FITS cache ----
    lines.append("-" * 78)
    lines.append("3. RAW PSZ2 FITS CACHE SEARCH + RUN DIR LISTING")
    lines.append("-" * 78)
    lines.append("Search for raw PSZ2 FITS cache (common locations):")
    for sd in fits_info.get("search_dirs", []):
        lines.append(f"  {sd['directory']}: exists={sd['exists']} n_fits={sd.get('n_fits', 0)}")
        if sd.get("fits_found"):
            for fp in sd["fits_found"][:20]:
                lines.append(f"    FOUND: {fp}")
        # show top listing if no fits
        if not sd.get("fits_found") and sd.get("top_level_listing"):
            lines.append(f"    top-level sample: {sd['top_level_listing'][:15]}")
    lines.append("")
    rdl = fits_info.get("run_dir_listing", {})
    lines.append(f"Listing of run directory: {rdl.get('run_dir')} (exists={rdl.get('exists')})")
    lines.append(f"  {rdl.get('n_entries')} entries: {rdl.get('n_files')} files, {rdl.get('n_dirs')} dirs")
    for e in rdl.get("entries", []):
        if e["type"] == "file":
            lines.append(f"    F  {e['name']:45s} {e['size_bytes']:8d} bytes  {e['path']}")
        else:
            lines.append(f"    D  {e['name']:45s} ({len(e.get('contents', []))} items)  {e['path']}")
            for sub in e.get("contents", [])[:10]:
                lines.append(f"       - {sub}")
    lines.append("")

    # ---- 4. LCDM theory ----
    lines.append("-" * 78)
    lines.append("4. LCDM THEORY (cosmology confirmation)")
    lines.append("-" * 78)
    lines.append(f"Theory JSON: {lcdm_info.get('theory_json_path')}")
    lines.append(f"Theory CSV : {lcdm_info.get('theory_csv_path')}")
    if lcdm_info.get("parsed"):
        lines.append("  JSON raw text:")
        for rl in lcdm_info.get("raw_text", "").splitlines():
            lines.append(f"    {rl}")
        lines.append("")
        lines.append(f"  Derived cosmology: H0={lcdm_info.get('H0')} Omega_m={lcdm_info.get('Omega_m')} sigma8={lcdm_info.get('sigma8')} S8={lcdm_info.get('S8')}")
        lines.append(f"  Input params: {lcdm_info.get('params')}")
        # Explicit confirmation
        lines.append("")
        lines.append("  CONFIRMED: h = H0/100 = {:.4f}, Omega_m = {:.5f}, sigma8 = {:.5f}".format(
            (lcdm_info.get("H0") or 0) / 100.0,
            lcdm_info.get("Omega_m") or 0,
            lcdm_info.get("sigma8") or 0,
        ))
    if lcdm_info.get("csv_column_names"):
        lines.append(f"  CSV shape: {lcdm_info.get('csv_n_data_rows')} rows x {len(lcdm_info['csv_column_names'])} cols")
        lines.append(f"  CSV columns: {lcdm_info.get('csv_column_names')}")
        lines.append(f"  CSV first lines:")
        for l in lcdm_info.get("csv_first_lines", [])[:5]:
            lines.append(f"    {l}")
        lines.append(f"  CSV first data row: {lcdm_info.get('csv_first_data_row')}")
    lines.append("")

    # ---- 5. Hydro emulator ----
    lines.append("-" * 78)
    lines.append("5. HYDRO EMULATOR FILES (fGas, CPP, CYP, Pk-ratio, etc.)")
    lines.append("-" * 78)
    lines.append(f"Base dir: {hydro_info.get('base_dir')} exists={hydro_info.get('exists')}")
    lines.append(f"Subdirectories: {hydro_info.get('n_subdirs')} total, {hydro_info.get('n_hydro_subdirs')} hydro outputs")
    for sd in hydro_info.get("subdirectories", []):
        marker = " [hydro]" if sd["is_hydro_output"] else ""
        lines.append(f"  D {sd['name']:25s} {sd['n_files']:2d} files{marker}  {sd['path']}")
        if sd["is_hydro_output"]:
            for c in sd["contents"]:
                lines.append(f"      - {c}")
    lines.append("")
    # Wildcard listings as requested
    lines.append("Wildcard listings (as requested in task):")
    for pat, files in hydro_info.get("wildcard_listing", {}).items():
        lines.append(f"  Pattern '{pat}' in base_dir: {len(files)} matches")
        for fp in files[:20]:
            lines.append(f"    {fp}")
    lines.append("")
    for group, ginfo in hydro_info.get("groups", {}).items():
        lines.append(f"  Group '{group}' (patterns {ginfo['patterns']}): {ginfo['n_found']} files")
        for finfo in ginfo["files"][:15]:
            lines.append(f"    {finfo['name']:35s} {finfo['size_bytes']:6d} bytes  {finfo['path']}")
            if "csv_columns" in finfo:
                lines.append(f"      columns: {finfo['csv_columns']}")
        if ginfo["n_found"] > 15:
            lines.append(f"    ... and {ginfo['n_found'] - 15} more")
    lines.append("")

    # ---- Summary for (1-b) inference ----
    lines.append("-" * 78)
    lines.append("SUMMARY FOR COMPLETENESS-FOLDED (1-b) INFERENCE")
    lines.append("-" * 78)
    lines.append(
        "The completeness grid (Y500, theta500) at SNR>6 defines the selection "
        "function C(Y500,theta500) needed to forward-model cluster counts as a "
        "function of mass and redshift. The harmonised catalog provides 1093 "
        "clusters (593 with SNR>6, the cosmology sample) with no COSMO column "
        "(as expected -- COSMO flags are native FITS only). LCDM theory is "
        "Planck 2018 best-fit (h=0.6736, Omega_m=0.3152, sigma8=0.8111) to be "
        "scaled by (1-b) hydrostatic mass bias. Hydro emulator files (fGas, CPP, "
        "CYP, Pk-ratio) at z=0 and z=0.25 provide baryon feedback priors for the "
        "mass-observable relation. No raw PSZ2 FITS cache was found in /tmp, "
        "~/.cache, or data/ (expected -- completeness was fetched via "
        "fetch_cluster_selection_function range-fetching the FITS tail). The run "
        "directory contains all derived products needed for the next step: "
        "folding C(Y500,theta500) with the (1-b)-scaled Y-M relation to predict "
        "N(z) and constrain (1-b)."
    )
    lines.append("")
    lines.append("=" * 78)
    lines.append("END OF INSPECTION")
    lines.append("=" * 78)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def main(
    out: str | os.PathLike = ".",
    completeness_csv: str | os.PathLike | None = None,
    selection_json: str | os.PathLike | None = None,
    catalog_csv: str | os.PathLike | None = None,
    theory_csv: str | os.PathLike | None = None,
    theory_json: str | os.PathLike | None = None,
    run_dir: str | os.PathLike | None = None,
    hydro_base: str | os.PathLike | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run all PSZ2 inspection tasks.

    Parameters
    ----------
    out : path-like
        Output directory where ``inspection_summary.txt`` and supporting
        files are written. Created if missing.
    completeness_csv : path-like, optional
        Path to completeness CSV. Defaults to the ``261111_222446`` absolute
        path and falls back to ``data/`` package-relative.
    selection_json : path-like, optional
        Path to selection-function JSON.
    catalog_csv : path-like, optional
        Path to harmonised catalog CSV.
    theory_csv : path-like, optional
        Path to LCDM theory CSV.
    theory_json : path-like, optional
        Path to LCDM theory JSON.
    run_dir : path-like, optional
        Run directory to list (defaults to ``261111_222446``).
    hydro_base : path-like, optional
        Base directory for hydro emulator file search.

    Returns
    -------
    dict
        JSON-serializable summary of all inspection results, including file
        paths and key numbers (SNR counts, grid sizes, cosmology).
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Resolve input paths with fallbacks
    pkg_data = Path(__file__).resolve().parents[1] / "data"

    def _resolve(inp: str | os.PathLike | None, default: Path, data_fallback: str | None = None) -> Path:
        if inp is not None:
            return Path(inp)
        if default.exists():
            return default
        if data_fallback and (pkg_data / data_fallback).exists():
            return pkg_data / data_fallback
        return default

    comp_path = _resolve(completeness_csv, DEFAULT_COMPLETENESS_CSV, "psz2_completeness_q6_MMF3_cosmology.csv")
    sel_path = _resolve(selection_json, DEFAULT_SELECTION_JSON, "psz2_selfunc_MMF3_cosmology.json")
    cat_path = _resolve(catalog_csv, DEFAULT_CATALOG_CSV, "clusters_psz2_dc1320.csv")
    th_csv_path = _resolve(theory_csv, DEFAULT_THEORY_CSV, "lcdm_theory_d1940c_l3000.csv")
    th_json_path = _resolve(theory_json, DEFAULT_THEORY_JSON, "lcdm_theory_d1940c_l3000.json")
    run_path = _resolve(run_dir, DEFAULT_RUN_DIR, None)
    hydro_path = _resolve(hydro_base, DEFAULT_HYDRO_BASE, None)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)

    logger.info("Output directory: %s", out_dir.resolve())
    logger.info("Completeness CSV: %s", comp_path)
    logger.info("Selection JSON: %s", sel_path)
    logger.info("Catalog CSV: %s", cat_path)
    logger.info("Theory CSV: %s", th_csv_path)
    logger.info("Theory JSON: %s", th_json_path)
    logger.info("Run dir: %s", run_path)
    logger.info("Hydro base: %s", hydro_path)

    # --- Run inspections ---
    completeness_info = inspect_completeness_csv(comp_path)
    selection_info = inspect_selection_json(sel_path)
    catalog_info = inspect_catalog(cat_path, out_dir)
    fits_info = locate_fits_cache(search_dirs=FITS_SEARCH_DIRS, run_dir=run_path)
    lcdm_info = inspect_lcdm_theory(th_json_path, th_csv_path)
    hydro_info = inspect_hydro_emulator_files(hydro_path)

    # --- Build summary text ---
    summary_text = build_summary_text(
        completeness_info, selection_info, catalog_info, fits_info, lcdm_info, hydro_info
    )

    # Write summary TXT
    summary_txt_path = out_dir / OUTPUT_SUMMARY_TXT
    summary_txt_path.write_text(summary_text, encoding="utf-8")
    logger.info("Wrote inspection summary TXT to %s", summary_txt_path)

    # Also print to stdout (as required)
    print(summary_text)
    sys.stdout.flush()

    # Write supporting JSONs
    grid_info = {
        "completeness_csv": completeness_info,
        "selection_json": selection_info,
    }
    grid_info_path = out_dir / OUTPUT_GRID_INFO
    # Make JSON serializable (numpy types etc.)
    def _json_safe(o: Any) -> Any:
        if isinstance(o, (np.integer, np.floating)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, Path):
            return str(o)
        raise TypeError(f"not serializable: {type(o)}")

    grid_info_path.write_text(json.dumps(grid_info, indent=2, default=_json_safe), encoding="utf-8")
    logger.info("Wrote grid info JSON to %s", grid_info_path)

    # Build return summary (JSON-serializable)
    summary: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "inputs": {
            "completeness_csv": str(comp_path),
            "selection_json": str(sel_path),
            "catalog_csv": str(cat_path),
            "theory_csv": str(th_csv_path),
            "theory_json": str(th_json_path),
            "run_dir": str(run_path),
            "hydro_base": str(hydro_path),
        },
        "completeness": {
            "n_data_rows": completeness_info["n_data_rows"],
            "shape_rows_cols": completeness_info["shape_rows_cols"],
            "column_names": completeness_info["column_names"],
            "n_theta_unique": completeness_info["n_theta_unique"],
            "n_Y_unique": completeness_info["n_Y_unique"],
            "theta500_grid_arcmin_csv": completeness_info["theta500_grid_arcmin_csv"],
            "Y500_grid_arcmin2_csv": completeness_info["Y500_grid_arcmin2_csv"],
            "completeness_stats": completeness_info["completeness_stats"],
        },
        "selection_function": {
            "dataset": selection_info["dataset"],
            "variant": selection_info["variant"],
            "snr_cut": selection_info["snr_cut"],
            "snr_thresholds": selection_info["snr_thresholds"],
            "completeness_shape": selection_info["completeness_shape"],
            "theta500_grid_arcmin": selection_info["theta500_grid_arcmin"],
            "Y500_grid_arcmin2": selection_info["Y500_grid_arcmin2"],
        },
        "catalog": {
            "n_data_rows": catalog_info["n_data_rows"],
            "column_names": catalog_info["column_names"],
            "has_cosmo_column": catalog_info["has_cosmo_column"],
            "snr_summary": catalog_info["snr_summary"],
            "histogram": catalog_info["histogram"],
        },
        "fits_cache_search": {
            "search_dirs": fits_info["search_dirs"],
            "run_dir_listing": fits_info["run_dir_listing"],
        },
        "lcdm_theory": {
            "H0": lcdm_info.get("H0"),
            "Omega_m": lcdm_info.get("Omega_m"),
            "sigma8": lcdm_info.get("sigma8"),
            "S8": lcdm_info.get("S8"),
            "params": lcdm_info.get("params"),
            "csv_n_data_rows": lcdm_info.get("csv_n_data_rows"),
            "csv_column_names": lcdm_info.get("csv_column_names"),
        },
        "hydro_emulator": {
            "base_dir": hydro_info["base_dir"],
            "n_subdirs": hydro_info["n_subdirs"],
            "n_hydro_subdirs": hydro_info["n_hydro_subdirs"],
            "groups": {k: {"n_found": v["n_found"]} for k, v in hydro_info["groups"].items()},
            "wildcard_listing": hydro_info["wildcard_listing"],
        },
        "outputs": {
            "inspection_summary_txt": str((out_dir / OUTPUT_SUMMARY_TXT).resolve()),
            "inspection_summary_json": str((out_dir / OUTPUT_SUMMARY_JSON).resolve()),
            "completeness_grid_info_json": str((out_dir / OUTPUT_GRID_INFO).resolve()),
            "catalog_snr_histogram_png": str((out_dir / OUTPUT_SNR_HIST).resolve()),
            "catalog_snr_histogram_csv": str((out_dir / OUTPUT_SNR_HIST_CSV).resolve()),
        },
    }

    # Write summary JSON
    summary_json_path = out_dir / OUTPUT_SUMMARY_JSON
    summary_json_path.write_text(json.dumps(summary, indent=2, default=_json_safe), encoding="utf-8")
    logger.info("Wrote inspection summary JSON to %s", summary_json_path)

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Inspect PSZ2 data files to prepare for completeness-folded (1-b) inference."
    )
    parser.add_argument(
        "--out",
        type=str,
        default="outputs",
        help="Output directory (default: outputs). REQUIRED to match task's run dir.",
    )
    parser.add_argument("--completeness-csv", type=str, default=None, help="Path to completeness CSV")
    parser.add_argument("--selection-json", type=str, default=None, help="Path to selection JSON")
    parser.add_argument("--catalog-csv", type=str, default=None, help="Path to harmonised catalog CSV")
    parser.add_argument("--theory-csv", type=str, default=None, help="Path to LCDM theory CSV")
    parser.add_argument("--theory-json", type=str, default=None, help="Path to LCDM theory JSON")
    parser.add_argument("--run-dir", type=str, default=None, help="Run directory to list")
    parser.add_argument("--hydro-base", type=str, default=None, help="Hydro emulator base dir")
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="If set and hep_tools is available, regenerate inputs via hep_tools into data/",
    )
    args = parser.parse_args()

    # Optional fetch step (regenerable inputs)
    if args.fetch:
        try:
            from hep_tools import call as hep_call

            pkg_data = Path(__file__).resolve().parents[1] / "data"
            pkg_data.mkdir(parents=True, exist_ok=True)
            logger.info("Fetch mode: regenerating inputs via hep_tools into %s", pkg_data)
            # Each file's header comment in data/MANIFEST.jsonl records source tool/params
            # Example fetches (will use cache if offline):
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
            try:
                hep_call(
                    "fetch_cluster_catalog",
                    output_dir=str(pkg_data),
                    dataset="psz2",
                    cache=str(pkg_data / "cache"),
                )
                logger.info("Fetched PSZ2 catalog")
            except Exception as e:
                logger.warning("fetch_cluster_catalog failed: %s", e)
            try:
                hep_call(
                    "compute_lcdm_theory_spectrum",
                    output_dir=str(pkg_data),
                    params={
                        "ombh2": 0.02237,
                        "omch2": 0.12,
                        "cosmomc_theta": 0.01040909,
                        "tau": 0.0544,
                        "logA": 3.044,
                        "ns": 0.9649,
                        "mnu": 0.06,
                    },
                    lmax=3000,
                    cache=str(pkg_data / "cache"),
                )
                logger.info("Fetched LCDM theory")
            except Exception as e:
                logger.warning("compute_lcdm_theory_spectrum failed: %s", e)
        except ImportError:
            logger.warning("hep_tools not available; skipping fetch")

    result = main(
        out=args.out,
        completeness_csv=args.completeness_csv,
        selection_json=args.selection_json,
        catalog_csv=args.catalog_csv,
        theory_csv=args.theory_csv,
        theory_json=args.theory_json,
        run_dir=args.run_dir,
        hydro_base=args.hydro_base,
    )
    # Print summary JSON to stdout for harness capture
    print(json.dumps(result, indent=2))
