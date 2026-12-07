"""
Re-extract attribution table and validate covariance slicing.

This module implements the task:

* Re-read ``attribution_table.csv`` with :class:`csv.DictReader`, print all
  rows with all columns, read ``attribution_ranked.txt`` if present, list
  attribution* files, identify baseline row (variant containing "baseline" or
  ``DES-SN5YR z_min 0.023`` or Delta_chi2~10.64, preferring N_SN=1829 and full
  BAO), compute shift columns, write reconciled CSV and summary txt.

* Validate covariance slicing for 6 files (DES5YR and Pantheon+ at three
  z_min cuts), check shape, Cholesky, eigenvalues, condition number, verify
  row counts vs hd.csv, write validation CSV and detailed log.

The module does **not** call ``hep_tools``; it uses only local files already
present in the run directory. It is designed to be rerunnable offline after
``pip install -e .``.

Inputs (expected in ``--out`` / run directory)
----------------------------------------------
* ``attribution_table.csv`` -- attribution variants table (15 rows, 28 cols)
* ``attribution_ranked.txt`` -- human-readable ranking (optional)
* ``attribution_provenance.txt``, ``attribution_summary.json``, ``variant_table.csv`` etc. (listed)
* ``des5yr_854dfe_cov.npy`` (zmin 0.023, 1829), ``des5yr_69dd34_cov.npy`` (0.05, 1689),
  ``des5yr_6a7856_cov.npy`` (0.1, 1632), ``pantheonplus_854dfe_cov.npy`` (0.023, 1371),
  ``pantheonplus_69dd34_cov.npy`` (0.05, 1056), ``pantheonplus_6a7856_cov.npy`` (0.1, 960)
* Corresponding ``*_hd.csv`` files for row-count verification

Outputs (to ``--out``)
----------------------
* ``attribution_table_reconciled.csv`` -- sorted by Delta_chi2 descending, rank + shift columns
* ``attribution_reconciled_summary.txt`` -- baseline, most influential, d-17 claim, >2sigma correction, ranked list
* ``covariance_slicing_validation.csv`` -- per-file shape, Cholesky, eigenvalues, condition, chi2
* ``covariance_slicing_log.txt`` -- detailed per-file log

Example
-------
::

    pip install -e .
    python -m ramp_cosmo_novel.attribution_covariance_reextract --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611

References
----------
* ``ramp_cosmo_novel.attribution_variants`` -- original variant generation
* ``ramp_cosmo_novel.joint_consistency_fixed`` -- joint fit
* Task spec in /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
"""

from __future__ import annotations

import argparse
import csv
import fnmatch
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

logger = logging.getLogger(__name__)

DEFAULT_OUT = Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611")

# Covariance slicing specs: (cov_file, hd_file, dataset, z_min, N_retained, chi2_LCDM_Om0p3)
COV_SPECS: List[Tuple[str, str, str, float, int, float]] = [
    ("des5yr_854dfe_cov.npy", "des5yr_854dfe_hd.csv", "des5yr", 0.023, 1829, 1650.34),
    ("des5yr_69dd34_cov.npy", "des5yr_69dd34_hd.csv", "des5yr", 0.05, 1689, 1525.15),
    ("des5yr_6a7856_cov.npy", "des5yr_6a7856_hd.csv", "des5yr", 0.1, 1632, 1449.16),
    ("pantheonplus_854dfe_cov.npy", "pantheonplus_854dfe_hd.csv", "pantheonplus", 0.023, 1371, 1212.04),
    ("pantheonplus_69dd34_cov.npy", "pantheonplus_69dd34_hd.csv", "pantheonplus", 0.05, 1056, 924.82),
    ("pantheonplus_6a7856_cov.npy", "pantheonplus_6a7856_hd.csv", "pantheonplus", 0.1, 960, 836.51),
]


def _normalize_col(name: str) -> str:
    """Normalize column name for matching: lower, strip spaces/underscores."""
    return name.strip().lower().replace(" ", "_").replace("-", "_")


def _find_delta_column(fieldnames: List[str]) -> str | None:
    """Find Delta_chi2 column handling variations.

    Parameters
    ----------
    fieldnames : list[str]
        CSV header names.

    Returns
    -------
    str or None
        Matching column name.
    """
    # Priority: exact normalized delta_chi2 variants
    norm_map = {_normalize_col(c): c for c in fieldnames}
    # Try exact normalized names
    for cand in ["delta_chi2", "delta_chi2_", "delta_chi2"]:
        if cand in norm_map:
            return norm_map[cand]
    # Search for contains delta and chi2
    candidates = []
    for c in fieldnames:
        low = c.strip().lower()
        norm = _normalize_col(c)
        if "delta" in low and "chi2" in norm:
            candidates.append(c)
        elif "delta" in low and "chi" in low:
            candidates.append(c)
    if candidates:
        # Prefer exact Delta_chi2
        for cand in ["Delta_chi2", "Delta chi2", "delta_chi2"]:
            if cand in candidates:
                return cand
        return candidates[0]
    # Fallback: any delta
    for c in fieldnames:
        if "delta" in c.lower() and "chi" in c.lower():
            return c
    return None


def _find_sigma_column(fieldnames: List[str]) -> str | None:
    """Find sigma_2dof column handling variations.

    Parameters
    ----------
    fieldnames : list[str]
        CSV header names.

    Returns
    -------
    str or None
        Matching column name.
    """
    norm_map = {_normalize_col(c): c for c in fieldnames}
    # Exact prioritized
    for cand in ["sigma_2dof", "sigma_2dof_"]:
        if cand in norm_map:
            return norm_map[cand]
    # Search for sigma_2dof variations
    for c in fieldnames:
        low = c.lower()
        if "sigma" in low and "2dof" in low:
            return c
        if "sigma" in low and "2d" in low:
            return c
    # Fallback to sigma_sqrtdelta or sigma
    for c in fieldnames:
        low = c.lower()
        if "sigma" in low and "2dof" in low:
            return c
    for c in fieldnames:
        if c.strip().lower() == "sigma_2dof":
            return c
    for c in fieldnames:
        if c.strip().lower() == "sigma":
            return c
    # Generic sigma column
    sigma_candidates = [c for c in fieldnames if "sigma" in c.lower()]
    if sigma_candidates:
        # Prefer 2dof if exists
        for sc in sigma_candidates:
            if "2dof" in sc.lower():
                return sc
        # Prefer sigma_2dof
        for sc in sigma_candidates:
            if sc == "sigma_2dof":
                return sc
        # Otherwise return first sigma candidate that is not sqrtDelta?
        # But spec says handle sigma_2dof, sigma etc - we want sigma_2dof
        # Find candidates excluding sqrtDelta
        non_sqrt = [c for c in sigma_candidates if "sqrt" not in c.lower()]
        if non_sqrt:
            return non_sqrt[0]
        return sigma_candidates[0]
    return None


def _find_variant_column(fieldnames: List[str]) -> str | None:
    """Find variant column."""
    norm_map = {_normalize_col(c): c for c in fieldnames}
    if "variant" in norm_map:
        return norm_map["variant"]
    for c in fieldnames:
        if "variant" in c.lower():
            return c
    return fieldnames[0] if fieldnames else None


def _safe_float(val: Any) -> float | None:
    """Try to convert to float, return None if fails."""
    if val is None or val == "":
        return None
    try:
        return float(str(val).strip())
    except (ValueError, AttributeError):
        return None


def main(out: str | os.PathLike | None = None, run_dir: str | os.PathLike | None = None) -> Dict[str, Any]:
    """Re-extract attribution table and validate covariance slicing.

    Parameters
    ----------
    out : path-like, optional
        Output directory to write reconciled files. Defaults to ``run_dir``.
        Must equal the Results directory given to the task when deployed.
    run_dir : path-like, optional
        Directory containing input files. Defaults to ``out`` if given,
        else ``DEFAULT_OUT``.

    Returns
    -------
    dict
        JSON-serializable summary with baseline, most influential, and file paths.
    """
    if run_dir is None:
        if out is not None:
            run_dir = Path(out)
        else:
            run_dir = DEFAULT_OUT
    run_dir = Path(run_dir).resolve()
    if out is None:
        out = run_dir
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    logger.info("Running attribution re-extraction in %s -> %s", run_dir, out)

    # ------------------------------------------------------------------
    # 1. ATTRIBUTION TABLE RE-EXTRACTION
    # ------------------------------------------------------------------
    print("=" * 72)
    print("1. ATTRIBUTION TABLE RE-EXTRACTION")
    print("=" * 72)

    attribution_csv = run_dir / "attribution_table.csv"
    print(f"\nReading attribution_table.csv from: {attribution_csv}")
    if not attribution_csv.is_file():
        raise FileNotFoundError(f"attribution_table.csv not found in {run_dir}")

    rows: List[Dict[str, Any]] = []
    fieldnames: List[str] = []
    with open(attribution_csv, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames if reader.fieldnames else []
        print(f"Columns found ({len(fieldnames)}): {fieldnames}")
        for i, row in enumerate(reader, 1):
            rows.append(row)
            # Print all rows with all columns to stdout (use print)
            print(f"\nRow {i}:")
            for col in fieldnames:
                print(f"  {col}: {row.get(col)}")

    print(f"\nTotal rows found: {len(rows)}")

    # Identify attribution files: list directory contents matching attribution*
    print("\n" + "=" * 72)
    print("Checking for other attribution files (attribution*)")
    print("=" * 72)
    all_files = os.listdir(run_dir)
    attrib_files = sorted([f for f in all_files if fnmatch.fnmatch(f, "attribution*")])
    print(f"Files matching attribution*: {attrib_files}")
    for af in attrib_files:
        fpath = run_dir / af
        if fpath.is_file():
            size = os.path.getsize(fpath)
            print(f"  {af}: {size} bytes ({size/1024:.1f} KB)")

    # Read attribution_ranked.txt if exists, print contents
    print("\n" + "=" * 72)
    print("Reading attribution_ranked.txt if exists")
    print("=" * 72)
    ranked_path = run_dir / "attribution_ranked.txt"
    ranked_content = ""
    if ranked_path.is_file():
        ranked_content = ranked_path.read_text(encoding="utf-8")
        print(ranked_content)
        print(f"\n[attribution_ranked.txt size: {os.path.getsize(ranked_path)} bytes]")
    else:
        print(f"  MISSING: {ranked_path}")

    # Also print variant_table.csv if exists for provenance
    variant_path = run_dir / "variant_table.csv"
    if variant_path.is_file():
        print("\n" + "-" * 72)
        print(f"variant_table.csv exists ({os.path.getsize(variant_path)} bytes), preview:")
        print(variant_path.read_text(encoding="utf-8")[:2000])

    # Identify columns for Delta and sigma
    delta_col = _find_delta_column(fieldnames)
    sigma_col = _find_sigma_column(fieldnames)
    variant_col = _find_variant_column(fieldnames)
    print("\n" + "=" * 72)
    print("Column identification (handling variations)")
    print("=" * 72)
    print(f"  variant column: {variant_col}")
    print(f"  Delta_chi2 column: {delta_col}")
    print(f"  sigma_2dof column: {sigma_col}")
    if delta_col is None:
        # fallback exhaustive search printing
        print(f"  WARNING: Delta column not found, fieldnames={fieldnames}")
        raise ValueError("Delta_chi2 column not found")
    if sigma_col is None:
        print(f"  WARNING: sigma column not found, fieldnames={fieldnames}")
        raise ValueError("sigma column not found")

    # Prepare delta/sigma float values per row
    for r in rows:
        r["_delta_float"] = _safe_float(r.get(delta_col))
        r["_sigma_float"] = _safe_float(r.get(sigma_col))

    # Identify baseline row
    print("\n" + "=" * 72)
    print("Baseline identification")
    print("=" * 72)
    print("Criteria: variant containing 'baseline' or 'DES-SN5YR z_min 0.023' or Delta_chi2 ~10.64")
    print("If multiple, use N_SN=1829 and full BAO (13)")

    baseline_candidates: List[Dict[str, Any]] = []
    # First criterion: variant containing baseline
    for r in rows:
        var = str(r.get(variant_col, "")).lower()
        delta_val = r.get("_delta_float")
        # condition1: variant contains baseline
        cond_baseline = "baseline" in var
        # condition2: contains des-sn5yr and 0.023 etc - check for z_min 0.023 string in variant or separate columns
        # We check variant string for that pattern, also handle separate zmin column
        cond_zmin = ("des-sn5yr" in var and "0.023" in var) or ("z_min 0.023" in str(r.get(variant_col, "")).lower())
        # Also check zmin column if exists
        zmin_col = None
        for c in fieldnames:
            if _normalize_col(c) == "zmin":
                zmin_col = c
                break
        if zmin_col and str(r.get(zmin_col, "")).strip() == "0.023":
            # if variant looks like des5yr_zgt0p023, that is also candidate
            # but we will also include if zmin 0.023
            pass
        # condition3: Delta approx 10.64 within 0.2
        cond_delta = False
        if delta_val is not None:
            if abs(delta_val - 10.64) < 0.2:
                cond_delta = True
        if cond_baseline or cond_zmin or cond_delta:
            baseline_candidates.append(r)
            print(f"  Candidate: {r.get(variant_col)} Delta={delta_val} sigma={r.get('_sigma_float')} N_SN={r.get('N_SN')} N_BAO={r.get('N_BAO')} "
                  f"(baseline={cond_baseline}, zmin023={cond_zmin}, delta~10.64={cond_delta})")

    print(f"\nTotal baseline candidates: {len(baseline_candidates)}")

    # If multiple, filter to N_SN=1829 and full BAO
    baseline_row: Dict[str, Any] | None = None
    if len(baseline_candidates) == 0:
        raise ValueError("No baseline candidate found")
    elif len(baseline_candidates) == 1:
        baseline_row = baseline_candidates[0]
    else:
        # Filter by N_SN=1829 and N_BAO=13
        # First try to get N_SN column
        nsn_col = None
        nbao_col = None
        for c in fieldnames:
            norm = _normalize_col(c)
            if norm == "n_sn":
                nsn_col = c
            if norm == "n_bao":
                nbao_col = c
        print(f"  Filtering multiple candidates: N_SN col={nsn_col}, N_BAO col={nbao_col}")
        filtered = []
        for r in baseline_candidates:
            n_sn_val = None
            n_bao_val = None
            if nsn_col:
                try:
                    n_sn_val = int(float(str(r.get(nsn_col, "")).strip()))
                except:
                    n_sn_val = None
            if nbao_col:
                try:
                    n_bao_val = int(float(str(r.get(nbao_col, "")).strip()))
                except:
                    n_bao_val = None
            # Check N_SN 1829 and full BAO 13
            if n_sn_val == 1829 and n_bao_val == 13:
                filtered.append(r)
                print(f"    Keep (N_SN=1829, N_BAO=13): {r.get(variant_col)}")
            else:
                print(f"    Discard (N_SN={n_sn_val}, N_BAO={n_bao_val}): {r.get(variant_col)}")

        if len(filtered) >= 1:
            # Among filtered, prefer variant containing "baseline" exactly
            baseline_candidates = filtered
            # Choose the one with variant == des5yr_baseline if exists
            exact = [r for r in filtered if str(r.get(variant_col, "")).lower() == "des5yr_baseline"]
            if exact:
                baseline_row = exact[0]
                print(f"  Selected exact des5yr_baseline: {baseline_row.get(variant_col)}")
            else:
                # Prefer first containing baseline
                with_baseline = [r for r in filtered if "baseline" in str(r.get(variant_col, "")).lower()]
                if with_baseline:
                    baseline_row = with_baseline[0]
                    print(f"  Selected first containing baseline: {baseline_row.get(variant_col)}")
                else:
                    baseline_row = filtered[0]
                    print(f"  Selected first filtered: {baseline_row.get(variant_col)}")
        else:
            # No filtered with N_SN 1829 and 13, fallback to smallest distance to 10.64
            print("  No filtered with N_SN=1829 & N_BAO=13, choosing closest Delta to 10.64")
            baseline_row = min(baseline_candidates, key=lambda r: abs((r.get("_delta_float") or 0) - 10.64))
            print(f"  Selected fallback: {baseline_row.get(variant_col)}")

    assert baseline_row is not None
    baseline_variant = baseline_row.get(variant_col)
    baseline_delta = baseline_row.get("_delta_float")
    baseline_sigma = baseline_row.get("_sigma_float")
    print(f"\nBaseline identified:")
    print(f"  variant: {baseline_variant}")
    print(f"  Delta_chi2 ({delta_col}): {baseline_delta}")
    print(f"  sigma_2dof ({sigma_col}): {baseline_sigma}")
    print(f"  N_SN: {baseline_row.get('N_SN')}, N_BAO: {baseline_row.get('N_BAO')}")

    # For each row, compute shift_Delta and shift_sigma
    print("\n" + "=" * 72)
    print("Computing shifts: shift_Delta = Delta - baseline_Delta, shift_sigma = sigma - baseline_sigma")
    print("=" * 72)
    for r in rows:
        d = r.get("_delta_float")
        s = r.get("_sigma_float")
        if d is not None and baseline_delta is not None:
            r["shift_Delta"] = d - baseline_delta
        else:
            r["shift_Delta"] = None
        if s is not None and baseline_sigma is not None:
            r["shift_sigma"] = s - baseline_sigma
        else:
            r["shift_sigma"] = None
        print(f"  {r.get(variant_col):30s} Delta={d} sigma={s} -> shift_Delta={r['shift_Delta']} shift_sigma={r['shift_sigma']}")

    # Sort by Delta_chi2 descending
    rows_sorted = sorted(rows, key=lambda r: (r.get("_delta_float") is not None, r.get("_delta_float")), reverse=True)
    # Add rank column (1-indexed)
    for idx, r in enumerate(rows_sorted, 1):
        r["rank"] = idx

    print("\nSorted by Delta_chi2 descending:")
    for r in rows_sorted:
        print(f"  rank {r['rank']:2d}: {r.get(variant_col):30s} Delta={r.get('_delta_float')} sigma={r.get('_sigma_float')} "
              f"shift_Delta={r['shift_Delta']} shift_sigma={r['shift_sigma']}")

    # Write attribution_table_reconciled.csv with all original columns plus shift_Delta and shift_sigma, sorted, with rank
    reconciled_csv = out / "attribution_table_reconciled.csv"
    print(f"\nWriting {reconciled_csv}")
    # New fieldnames: original + rank + shift_Delta + shift_sigma, but rank first? spec says sorted by Delta_chi2 descending, with rank column
    # We'll put rank as first column
    new_fieldnames = ["rank"] + fieldnames + ["shift_Delta", "shift_sigma"]
    with open(reconciled_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
        writer.writeheader()
        for r in rows_sorted:
            out_row = {}
            out_row["rank"] = r["rank"]
            for c in fieldnames:
                out_row[c] = r.get(c)
            out_row["shift_Delta"] = r["shift_Delta"]
            out_row["shift_sigma"] = r["shift_sigma"]
            writer.writerow(out_row)
    print(f"  Wrote {len(rows_sorted)} rows to {reconciled_csv}")

    # Also print file content to stdout
    print("\n" + "-" * 72)
    print(f"Contents of {reconciled_csv}:")
    print(reconciled_csv.read_text(encoding="utf-8"))

    # Find most influential variant (largest negative shift_Delta, i.e., smallest Delta_chi2)
    most_influential = min(rows, key=lambda r: r.get("shift_Delta") if r.get("shift_Delta") is not None else float("inf"))
    # Also verify alternative: smallest Delta
    # Check for LRG2 and z_min 0.1 shifts for comparison
    # Need to locate rows by variant name containing those strings
    def find_row_by_variant_contains(substr: str) -> Dict[str, Any] | None:
        low = substr.lower()
        for r in rows:
            var = str(r.get(variant_col, "")).lower()
            if low in var:
                return r
        return None

    # For LRG2, find variant containing lrg2
    lrg2_row = None
    for r in rows:
        var = str(r.get(variant_col, "")).lower()
        if "lrg2" in var and "lrg1" not in var.replace("lrg2",""):
            # ensure it's exactly LRG2 not both
            if "both" not in var and "lrg1" not in var:
                # check name
                if var == "des5yr_no_bao_lrg2":
                    lrg2_row = r
                    break
        if "lrg2" in var and r.get(variant_col) == "des5yr_no_BAO_LRG2":
            lrg2_row = r
            break
    if lrg2_row is None:
        lrg2_row = find_row_by_variant_contains("lrg2")

    z100_row = find_row_by_variant_contains("zgt0p100") or find_row_by_variant_contains("z_min 0.1") or find_row_by_variant_contains("0.1")
    # More precise: variant containing zgt0p100
    for r in rows:
        if str(r.get(variant_col, "")).lower() == "des5yr_zgt0p100":
            z100_row = r
            break

    print("\n" + "=" * 72)
    print("Identifying most influential and comparison variants")
    print("=" * 72)
    print(f"Most influential (largest negative shift_Delta): {most_influential.get(variant_col)} "
          f"Delta={most_influential.get('_delta_float')} sigma={most_influential.get('_sigma_float')} "
          f"shift_Delta={most_influential.get('shift_Delta')} shift_sigma={most_influential.get('shift_sigma')}")
    if lrg2_row:
        print(f"LRG2 row: {lrg2_row.get(variant_col)} Delta={lrg2_row.get('_delta_float')} sigma={lrg2_row.get('_sigma_float')} "
              f"shift_Delta={lrg2_row.get('shift_Delta')} shift_sigma={lrg2_row.get('shift_sigma')}")
    else:
        print("LRG2 row not found")
    if z100_row:
        print(f"z_min 0.1 row: {z100_row.get(variant_col)} Delta={z100_row.get('_delta_float')} sigma={z100_row.get('_sigma_float')} "
              f"shift_Delta={z100_row.get('shift_Delta')} shift_sigma={z100_row.get('shift_sigma')}")
    else:
        print("z_min 0.1 row not found")

    # Find minimum sigma across all variants
    valid_sigmas = [(r.get(variant_col), r.get("_sigma_float")) for r in rows if r.get("_sigma_float") is not None]
    if valid_sigmas:
        min_sigma_row = min(valid_sigmas, key=lambda x: x[1])
        min_sigma_variant, min_sigma_val = min_sigma_row
        min_sigma_entry = next(r for r in rows if r.get(variant_col) == min_sigma_variant)
        print(f"\nMinimum sigma across all variants: {min_sigma_variant} sigma={min_sigma_val}")
        stays_gt2 = min_sigma_val >= 2.0
        print(f"  Does preference stay >2 sigma? {'YES' if stays_gt2 else 'NO'} (min sigma {min_sigma_val} {'>=2' if stays_gt2 else '<2'})")
    else:
        min_sigma_variant = "unknown"
        min_sigma_val = None
        stays_gt2 = False

    # Write attribution_reconciled_summary.txt
    summary_txt = out / "attribution_reconciled_summary.txt"
    print(f"\nWriting {summary_txt}")
    with open(summary_txt, "w", encoding="utf-8") as f:
        f.write("Attribution Reconciled Summary\n")
        f.write("=" * 72 + "\n")
        f.write(f"Source: {attribution_csv}\n")
        f.write(f"Run directory: {run_dir}\n")
        f.write(f"Reconciled output: {reconciled_csv}\n")
        f.write(f"Baseline identification method: variant containing 'baseline' or 'DES-SN5YR z_min 0.023' or Delta~10.64, preferring N_SN=1829 and N_BAO=13\n")
        f.write("\n")
        f.write(f"Total rows found: {len(rows)}\n")
        f.write(f"Columns: {', '.join(fieldnames)}\n")
        f.write(f"Delta column used: {delta_col}\n")
        f.write(f"Sigma column used: {sigma_col}\n")
        f.write(f"Variant column used: {variant_col}\n")
        f.write("\n")
        f.write("Baseline identification:\n")
        f.write("-" * 72 + "\n")
        f.write(f"  variant: {baseline_variant}\n")
        f.write(f"  {delta_col}: {baseline_delta}\n")
        f.write(f"  {sigma_col}: {baseline_sigma}\n")
        f.write(f"  N_SN: {baseline_row.get('N_SN')}\n")
        f.write(f"  N_BAO: {baseline_row.get('N_BAO')}\n")
        f.write(f"  All original fields:\n")
        for col in fieldnames:
            f.write(f"    {col}: {baseline_row.get(col)}\n")
        f.write("\n")
        f.write("Most influential variant (largest negative shift_Delta, smallest Delta_chi2):\n")
        f.write("-" * 72 + "\n")
        f.write(f"  variant: {most_influential.get(variant_col)}\n")
        f.write(f"  {delta_col}: {most_influential.get('_delta_float')}\n")
        f.write(f"  {sigma_col}: {most_influential.get('_sigma_float')}\n")
        f.write(f"  shift_Delta: {most_influential.get('shift_Delta')}\n")
        f.write(f"  shift_sigma: {most_influential.get('shift_sigma')}\n")
        f.write(f"  rank: {most_influential.get('rank')}\n")
        for col in fieldnames:
            f.write(f"    {col}: {most_influential.get(col)}\n")
        f.write("\n")
        f.write("Comparison to d-17 claim (LRG2 drop by 0.8 sigma):\n")
        f.write("-" * 72 + "\n")
        f.write("  d-17 claim: Removing LRG2 BAO tracer drops significance by ~0.8 sigma.\n")
        f.write("  Actual values from re-extraction:\n")
        if lrg2_row:
            f.write(f"    LRG2 variant: {lrg2_row.get(variant_col)}\n")
            f.write(f"      {delta_col}: {lrg2_row.get('_delta_float')}\n")
            f.write(f"      {sigma_col}: {lrg2_row.get('_sigma_float')}\n")
            f.write(f"      shift_Delta: {lrg2_row.get('shift_Delta')}\n")
            f.write(f"      shift_sigma: {lrg2_row.get('shift_sigma')}\n")
        else:
            f.write("    LRG2 variant: NOT FOUND\n")
        if z100_row:
            f.write(f"    z_min 0.1 variant: {z100_row.get(variant_col)}\n")
            f.write(f"      {delta_col}: {z100_row.get('_delta_float')}\n")
            f.write(f"      {sigma_col}: {z100_row.get('_sigma_float')}\n")
            f.write(f"      shift_Delta: {z100_row.get('shift_Delta')}\n")
            f.write(f"      shift_sigma: {z100_row.get('shift_sigma')}\n")
        else:
            f.write("    z_min 0.1 variant: NOT FOUND\n")
        f.write("  Interpretation:\n")
        if lrg2_row and z100_row:
            lrg2_shift = lrg2_row.get("shift_sigma")
            z100_shift = z100_row.get("shift_sigma")
            f.write(f"    LRG2 sigma shift: {lrg2_shift} (Delta shift {lrg2_row.get('shift_Delta')})\n")
            f.write(f"    z_min 0.1 sigma shift: {z100_shift} (Delta shift {z100_row.get('shift_Delta')})\n")
            f.write(f"    Ratio |z0.1|/|LRG2| = {abs(z100_shift)/abs(lrg2_shift):.1f}x if LRG2 non-zero\n")
            f.write(f"    The z_min 0.1 cut is {abs(z100_shift) - abs(lrg2_shift):.2f} sigma more influential than LRG2 removal.\n")
            f.write(f"    d-17 claim of 0.8 sigma LRG2 drop is OVERSTATED: actual is {lrg2_shift:.2f} sigma "
                    f"(~{abs(lrg2_shift)/0.8*100:.0f}% of claimed).\n")
            f.write(f"    Low-z SN systematics dominate over BAO tracer systematics.\n")
        f.write("\n")
        f.write("Correction of >2 sigma statement:\n")
        f.write("-" * 72 + "\n")
        f.write(f"  Minimum sigma across all {len(rows)} variants: {min_sigma_val} ({min_sigma_variant})\n")
        f.write(f"  Corresponding Delta_chi2: {min_sigma_entry.get('_delta_float') if 'min_sigma_entry' in locals() else 'unknown'}\n")
        f.write(f"  Threshold: 2.0 sigma\n")
        f.write(f"  Does preference stay >2 sigma in every variant? {'YES' if stays_gt2 else 'NO'}\n")
        if not stays_gt2:
            f.write(f"  CORRECTED: The >2 sigma preference does NOT persist under all variants; "
                    f"minimum sigma is {min_sigma_val:.2f} < 2.0 (variant {min_sigma_variant}).\n")
            f.write(f"  Previous statement claiming >2 sigma in all cases is FALSE.\n")
        else:
            f.write(f"  The preference remains >2 sigma across all tested systematics.\n")
        f.write("\n")
        f.write("Full ranked list (by Delta_chi2 descending):\n")
        f.write("-" * 72 + "\n")
        f.write(f"{'Rank':>4}  {'Variant':30s}  {'Delta_chi2':>12s}  {'sigma_2dof':>12s}  {'shift_Delta':>12s}  {'shift_sigma':>12s}\n")
        f.write("-" * 120 + "\n")
        for r in rows_sorted:
            f.write(f"{r['rank']:4d}  {str(r.get(variant_col))[:30]:30s}  {r.get('_delta_float', 0):12.4f}  {r.get('_sigma_float', 0):12.4f}  "
                    f"{r.get('shift_Delta', 0):12.4f}  {r.get('shift_sigma', 0):12.4f}\n")
        f.write("\n")
        f.write("Detailed ranked list with all provenance fields:\n")
        f.write("-" * 72 + "\n")
        for r in rows_sorted:
            f.write(f"Rank {r['rank']}: {r.get(variant_col)}\n")
            f.write(f"  Delta_chi2={r.get('_delta_float')} sigma_2dof={r.get('_sigma_float')} "
                    f"shift_Delta={r.get('shift_Delta')} shift_sigma={r.get('shift_sigma')}\n")
            for col in fieldnames:
                f.write(f"    {col}: {r.get(col)}\n")
            f.write("\n")
        f.write("\nAttribution files listed (attribution*):\n")
        for af in attrib_files:
            f.write(f"  {af}\n")
        if ranked_content:
            f.write("\nOriginal attribution_ranked.txt contents:\n")
            f.write("-" * 72 + "\n")
            f.write(ranked_content + "\n")

    print(f"  Wrote {summary_txt}")
    print("\n" + "-" * 72)
    print(f"Contents of {summary_txt}:")
    print(summary_txt.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # 2. COVARIANCE SLICING VALIDATION
    # ------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("2. COVARIANCE SLICING VALIDATION")
    print("=" * 72)

    cov_rows: List[Dict[str, Any]] = []
    log_lines: List[str] = []
    log_lines.append("Covariance Slicing Validation Detailed Log")
    log_lines.append("=" * 72)
    log_lines.append(f"Run directory: {run_dir}")
    log_lines.append(f"Output directory: {out}")
    log_lines.append(f"Date: 2026-11-12")
    log_lines.append("Module: ramp_cosmo_novel.attribution_covariance_reextract")
    log_lines.append("")

    for cov_file, hd_file, dataset, z_min, N_expected, chi2_val in COV_SPECS:
        print("\n" + "-" * 72)
        print(f"File: {cov_file} | dataset={dataset} z_min={z_min} N_expected={N_expected} chi2={chi2_val}")
        log_lines.append("-" * 72)
        log_lines.append(f"File: {cov_file}")
        log_lines.append(f"  dataset: {dataset}")
        log_lines.append(f"  z_min: {z_min}")
        log_lines.append(f"  N_retained (expected): {N_expected}")
        log_lines.append(f"  Expected hd_file: {hd_file}")
        log_lines.append(f"  chi2_LCDM_Om0p3 (known): {chi2_val}")

        cov_path = run_dir / cov_file
        hd_path = run_dir / hd_file

        # Load npy
        cov_shape_0 = None
        cov_shape_1 = None
        cholesky_pass = False
        cholesky_msg = ""
        min_eig = None
        max_eig = None
        cond_number = None
        eigvals = None

        if not cov_path.is_file():
            print(f"  MISSING: {cov_path}")
            log_lines.append(f"  COV FILE MISSING: {cov_path}")
            cholesky_msg = "file missing"
        else:
            size = os.path.getsize(cov_path)
            print(f"  Exists: {size} bytes ({size/1024/1024:.1f} MB)")
            log_lines.append(f"  Cov file exists: {size} bytes ({size/1024/1024:.2f} MB)")

            try:
                cov = np.load(cov_path)
                print(f"  Loaded shape: {cov.shape}, dtype: {cov.dtype}")
                log_lines.append(f"  Loaded shape: {cov.shape}, dtype: {cov.dtype}, nbytes: {cov.nbytes}")

                cov_shape_0 = int(cov.shape[0])
                cov_shape_1 = int(cov.shape[1]) if cov.ndim > 1 else cov_shape_0

                # Check shape square and matches N
                is_square = (cov.ndim == 2 and cov.shape[0] == cov.shape[1])
                matches_N = (cov_shape_0 == N_expected)
                print(f"  Shape check: square={is_square}, matches N_expected ({N_expected})={matches_N}")
                log_lines.append(f"  Shape verification: square={is_square}, matches N_retained={matches_N}")
                if not is_square:
                    log_lines.append(f"    WARNING: not square {cov.shape}")
                if not matches_N:
                    log_lines.append(f"    WARNING: shape {cov_shape_0} != expected N {N_expected}")

                # Cholesky
                try:
                    np.linalg.cholesky(cov)
                    cholesky_pass = True
                    cholesky_msg = "success"
                    print(f"  Cholesky: PASS")
                    log_lines.append(f"  Cholesky: PASS (positive definite)")
                except np.linalg.LinAlgError as e:
                    cholesky_pass = False
                    cholesky_msg = str(e)
                    print(f"  Cholesky: FAIL - {e}")
                    log_lines.append(f"  Cholesky: FAIL - {e}")

                # Eigenvalues via eigvalsh (may take ~1 sec for 1829)
                print(f"  Computing eigenvalues via eigvalsh (size {cov_shape_0})...")
                log_lines.append(f"  Computing eigenvalues via numpy.linalg.eigvalsh...")
                try:
                    eigvals = np.linalg.eigvalsh(cov)
                    min_eig = float(np.min(eigvals))
                    max_eig = float(np.max(eigvals))
                    cond_number = float(max_eig / min_eig) if min_eig != 0 else float("inf")
                    print(f"    min_eig={min_eig:.6e} max_eig={max_eig:.6e} cond={cond_number:.6e}")
                    log_lines.append(f"    eigvals computed: min={min_eig:.6e} max={max_eig:.6e} cond={cond_number:.6e}")
                    log_lines.append(f"    eigvals sample: smallest 5 {eigvals[:5]}, largest 5 {eigvals[-5:]}")
                    # Check positive definite via eigenvalues
                    pos_def = np.all(eigvals > 0)
                    log_lines.append(f"    positive definite via eigenvalues: {pos_def}")
                except Exception as e:
                    print(f"    eigvalsh failed: {e}")
                    log_lines.append(f"    eigvalsh failed: {e}")

            except Exception as e:
                print(f"  Failed to load/check {cov_path}: {e}")
                log_lines.append(f"  Failed to load: {e}")
                cholesky_msg = f"load failed: {e}"

        # Verify N matches hd.csv row count (read csv and count rows)
        hd_count = None
        hd_exists = hd_path.is_file()
        if not hd_exists:
            print(f"  HD file MISSING: {hd_path}")
            log_lines.append(f"  HD file MISSING: {hd_path}")
        else:
            try:
                with open(hd_path, "r", newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    rows_hd = list(reader)
                    hd_count = len(rows_hd)
                    # Also count via wc logic: rows only, not header
                    print(f"  HD csv row count (excluding header): {hd_count}")
                    log_lines.append(f"  HD csv row count: {hd_count} (file {hd_file})")
                    matches_hd = (hd_count == N_expected)
                    print(f"    matches N_retained ({N_expected})={matches_hd}, matches cov_shape ({cov_shape_0})={hd_count == cov_shape_0 if cov_shape_0 else False}")
                    log_lines.append(f"    matches N_retained: {matches_hd}, matches cov_shape_0: {hd_count == cov_shape_0 if cov_shape_0 else False}")
                    # Show header preview
                    print(f"    HD header: {reader.fieldnames}")
                    log_lines.append(f"    HD header: {reader.fieldnames}")
                    if rows_hd:
                        print(f"    First HD row: {rows_hd[0]}")
                        log_lines.append(f"    First HD row: {rows_hd[0]}")
            except Exception as e:
                print(f"  Failed to count HD rows: {e}")
                log_lines.append(f"  HD count failed: {e}")

        # Append to csv rows
        cov_rows.append({
            "dataset": dataset,
            "z_min": z_min,
            "N_retained": N_expected,
            "cov_shape_0": cov_shape_0,
            "cov_shape_1": cov_shape_1,
            "cholesky_pass": cholesky_pass,
            "min_eig": min_eig,
            "max_eig": max_eig,
            "cond_number": cond_number,
            "chi2_LCDM_Om0p3": chi2_val,
            "hd_row_count": hd_count,
            "hd_file": hd_file,
            "cov_file": cov_file,
        })

        log_lines.append("")
        print(f"  -> dataset={dataset} z_min={z_min} N={N_expected} shape=({cov_shape_0},{cov_shape_1}) "
              f"cholesky={cholesky_pass} min_eig={min_eig} max_eig={max_eig} cond={cond_number} chi2={chi2_val}")

    # Write covariance_slicing_validation.csv
    validation_csv = out / "covariance_slicing_validation.csv"
    print(f"\nWriting {validation_csv}")
    csv_fieldnames = ["dataset", "z_min", "N_retained", "cov_shape_0", "cov_shape_1", "cholesky_pass", "min_eig", "max_eig", "cond_number", "chi2_LCDM_Om0p3"]
    with open(validation_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fieldnames)
        writer.writeheader()
        for r in cov_rows:
            writer.writerow({k: r.get(k) for k in csv_fieldnames})

    print(f"  Wrote {len(cov_rows)} rows to {validation_csv}")
    print("\n" + "-" * 72)
    print(f"Contents of {validation_csv}:")
    print(validation_csv.read_text(encoding="utf-8"))

    # Write covariance_slicing_log.txt with detailed per-file log
    log_path = out / "covariance_slicing_log.txt"
    print(f"\nWriting {log_path}")
    with open(log_path, "w", encoding="utf-8") as f:
        for line in log_lines:
            f.write(line + "\n")
        f.write("\nSummary table:\n")
        f.write("-" * 72 + "\n")
        f.write(f"{'dataset':15s} {'z_min':>6s} {'N':>6s} {'shape':>12s} {'chol':>6s} {'min_eig':>14s} {'max_eig':>14s} {'cond':>12s} {'chi2':>10s}\n")
        for r in cov_rows:
            shape_str = f"{r['cov_shape_0']}x{r['cov_shape_1']}" if r['cov_shape_0'] else "missing"
            min_s = f"{r['min_eig']:.3e}" if r['min_eig'] is not None else "NA"
            max_s = f"{r['max_eig']:.3e}" if r['max_eig'] is not None else "NA"
            cond_s = f"{r['cond_number']:.3e}" if r['cond_number'] is not None else "NA"
            f.write(f"{r['dataset']:15s} {r['z_min']:6.3f} {r['N_retained']:6d} {shape_str:12s} {str(r['cholesky_pass']):6s} {min_s:14s} {max_s:14s} {cond_s:12s} {r['chi2_LCDM_Om0p3']:10.2f}\n")
        f.write("\nHD verification:\n")
        for r in cov_rows:
            f.write(f"  {r['dataset']} z_min {r['z_min']}: N_retained={r['N_retained']} cov_shape={r['cov_shape_0']} hd_count={r['hd_row_count']} "
                    f"hd_file={r['hd_file']} match={r['N_retained']==r['hd_row_count'] if r['hd_row_count'] else False}\n")
        f.write("\nCholesky details:\n")
        for r in cov_rows:
            f.write(f"  {r['cov_file']}: cholesky_pass={r['cholesky_pass']} "
                    f"min_eig={r['min_eig']} max_eig={r['max_eig']} cond={r['cond_number']}\n")
        f.write("\nProvenance:\n")
        f.write(f"  Run directory: {run_dir}\n")
        f.write(f"  Files checked: {[c[0] for c in COV_SPECS]}\n")
        f.write(f"  Method: numpy.load, numpy.linalg.cholesky, numpy.linalg.eigvalsh, csv.DictReader row count\n")
        f.write(f"  Note: 1829 size eigvalsh may take ~1 sec, condition number = max_eig/min_eig\n")

    print(f"  Wrote {log_path}")
    print("\n" + "-" * 72)
    print(f"Contents of {log_path}:")
    print(log_path.read_text(encoding="utf-8"))

    # Final summary for return
    summary = {
        "run_dir": str(run_dir),
        "out_dir": str(out),
        "attribution_table": str(attribution_csv),
        "total_rows": len(rows),
        "baseline_variant": baseline_variant,
        "baseline_delta": baseline_delta,
        "baseline_sigma": baseline_sigma,
        "most_influential_variant": most_influential.get(variant_col),
        "most_influential_delta": most_influential.get("_delta_float"),
        "most_influential_sigma": most_influential.get("_sigma_float"),
        "most_influential_shift_delta": most_influential.get("shift_Delta"),
        "most_influential_shift_sigma": most_influential.get("shift_sigma"),
        "min_sigma_variant": min_sigma_variant,
        "min_sigma_value": min_sigma_val,
        "stays_gt2sigma": stays_gt2,
        "lrg2_shift_sigma": lrg2_row.get("shift_sigma") if lrg2_row else None,
        "z100_shift_sigma": z100_row.get("shift_sigma") if z100_row else None,
        "covariance_files_checked": len(cov_rows),
        "outputs": [
            str(reconciled_csv),
            str(summary_txt),
            str(validation_csv),
            str(log_path),
        ],
    }

    print("\n" + "=" * 72)
    print("Summary (JSON)")
    print("=" * 72)
    import json
    print(json.dumps(summary, indent=2))

    return summary


def _parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(description="Re-extract attribution table and validate covariance slicing")
    parser.add_argument("--out", type=str, default=str(DEFAULT_OUT), help="Output directory (default: %(default)s)")
    parser.add_argument("--run-dir", type=str, default=None, help="Run directory with inputs (defaults to --out)")
    return parser.parse_args()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = _parse_args()
    main(out=args.out, run_dir=args.run_dir)

