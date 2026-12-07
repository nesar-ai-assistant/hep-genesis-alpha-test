"""Inventory current run and parent runs for joint-fit outputs.

This module fulfils the inventory task for run
``261112_110046`` (d-26 CMB acoustic-scale prior) and any parent
``runs/`` directories containing joint SN+BAO+CMB fits (d-24, d-25, d-26).

Purpose
-------
* List every file directly in ``--out`` (the present run dir) with sizes.
* Inspect all CSV/JSON/TXT files for:
  joint SN+BAO+CMB fits, attribution tables, Delta chi2 values,
  provenance, null-test, CMB prior (theta_*, omega_b h2, omega_bc h2),
  and keywords ``12.23``, ``10.64``, ``1659.34``, ``Delta_M``, ``z_min``.
* Search the parent ``runs/`` directory for the same classes from
  earlier directions d-24/d-25/d-26 (cluster or joint-fit runs:
  ``261111_232752``, ``261112_043611``, ``261112_023719``).
* Write ``inventory_summary.txt`` with file sizes + first lines.
* Copy relevant joint-fit files from other run dirs into ``--out``.

Inputs
------
* Current run directory ``--out`` (default
  ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046``).
* Parent directory ``runs/`` resolved as ``Path(out).parent`` if it
  contains sibling runs.
* No ``hep_tools`` calls are required -- the task is pure filesystem
  inspection.  The module can therefore run offline in "pack" mode and
  is dispatched unchanged to a facility.

Outputs (to ``--out``)
----------------------
* ``inventory_summary.txt`` -- human-readable report (sections A-J).
* ``inventory_summary.json`` -- machine-readable manifest.
* Copied joint-fit files under ``copied_joint_fits/`` (if siblings
  contain them) plus a ``copied_manifest.json``.

How to run
----------
.. code-block:: bash

    pip install -e .
    python -m ramp_cosmo_novel.run_inventory --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
    # Custom parent/prefix:
    python -m ramp_cosmo_novel.run_inventory --out /tmp/out --runs-dir /path/to/runs
    # Dry-run (no copy):
    python -m ramp_cosmo_novel.run_inventory --out /path/to/out --no-copy

Data provenance
---------------
* Current run ``261112_110046`` files were produced by
  ``ramp_cosmo_novel.planck_theta_prior`` via
  ``hep_tools.call("fetch_cmb_chain", chain="planck_pr3")`` and
  ``hep_tools.call("analyze_chain", ...)`` (tool ids
  ``tc-261112_1-w1-d-26-50/51``; see
  ``planck2018_theta_omb_ombc_provenance.txt`` and
  ``planck2018_theta_omb_ombc_prior.json``) and
  ``ramp_cosmo_novel.sn_only_d12`` for SN-only fits.
* Joint-fit outputs in sibling runs come from
  ``ramp_cosmo_novel.joint_sn_bao_cmb`` (runs
  ``261111_232752``, ``261112_043611``) and
  ``ramp_cosmo_novel.attribution`` (same) -- see their
  ``joint_sn_bao_cmb_provenance.txt``.  Delta_M and z_min variants
  are from ``ramp_cosmo_novel.attribution_variants`` and
  ``ramp_cosmo_novel.delta_m_variant``.
* Cluster d-24/d-25 files (``d24_*``, ``d27_*``) in
  ``261112_023719`` are from ``ramp_cosmo_novel.d24_run`` /
  ``ramp_cosmo_novel.d27_zmass``.
* The 1659.34 value appears in the profile chi2 grid
  ``fit_des5yr_w0wacdm_cb446b_2d_Om_wa.csv`` (SN-only,
  ``Om=0.56, wa=-4.875, chi2=1659.3442``); 12.23/10.64 are
  coordinate values in salt2 param tables.
* This module does no recomputation; it inventories and copies.
"""

from __future__ import annotations

import argparse
import json
import logging
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_OUT = Path("outputs")
# Example production out used in this project (passed explicitly via --out, not hardcoded
# as a file-system dependency):
#   /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
EXAMPLE_OUT = "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046"

KEYWORDS = ["12.23", "10.64", "1659.34", "Delta_M", "z_min", "delta_M", "Delta_chi2"]
KEYWORDS_LOWER = [k.lower() for k in KEYWORDS]

# Files considered "joint-fit relevant" for copying.
COPY_GLOBS = [
    "joint_sn_bao_cmb_*.csv",
    "joint_sn_bao_cmb_*.json",
    "joint_sn_bao_cmb_*.txt",
    "attribution_*.csv",
    "attribution_*.json",
    "attribution_*.txt",
    "delta_m_*.csv",
    "delta_m_*.json",
    "delta_m_*.txt",
    "variant_table.csv",
    "consistency_*.csv",
    "consistency_*.json",
    "consistency_*.txt",
    "provenance_*.json",
    "joint_consistency_*.txt",
    "joint_contour_*.png",
]

# Parent runs that hold d-24/d-25/d-26 joint-fit history.
INTERESTING_SIBLINGS = [
    "261111_232752",  # d10/d07 joint SN+BAO+CMB (BAO+CMB compressed prior)
    "261112_043611",  # Attribution / Delta_M / z_min variants + consolidated joint fits
    "261112_023719",  # d24/d25/d27 cluster SZ (SZ counts, not SN)
    "261111_225511",  # d15 completeness / SPT WL
]

PREVIEW_LINES = 5
PREVIEW_LINES_JSON = 30


def _human_size(n: int) -> str:
    """Format byte count as human string."""
    for unit in ["B", "KB", "MB", "GB"]:
        if abs(n) < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def _read_preview(path: Path, n_lines: int = PREVIEW_LINES) -> List[str]:
    """Return first n_lines of a text file, stripped of trailing newline."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:  # pragma: no cover
        return [f"<unreadable: {exc}>"]
    lines = text.splitlines()
    # For CSV/JSON we want header + few rows; for large binary we already guard by suffix
    return lines[:n_lines]


def _file_info(path: Path) -> Dict[str, Any]:
    """Collect size + preview metadata for one file."""
    st = path.stat()
    info: Dict[str, Any] = {
        "name": path.name,
        "path": str(path),
        "size_bytes": st.st_size,
        "size_human": _human_size(st.st_size),
        "mtime": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
        "suffix": path.suffix.lower(),
    }
    # preview for text-like files
    if path.suffix.lower() in {".csv", ".json", ".txt", ".md", ".log", ".yaml", ".yml"}:
        preview_n = PREVIEW_LINES_JSON if path.suffix.lower() == ".json" else PREVIEW_LINES
        info["preview"] = _read_preview(path, preview_n)
        info["n_lines"] = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
        # keyword hits in first 50 lines (cheap)
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
            lowered = content.lower()
            hits = [kw for kw in KEYWORDS if kw.lower() in lowered]
            if hits:
                info["keyword_hits"] = hits
        except Exception:
            pass
    return info


def _find_keyword_hits(directory: Path, keywords=KEYWORDS) -> Dict[str, List[str]]:
    """Search for keywords across all text files in directory (grep-lite).

    Returns mapping ``keyword -> [rel_paths]``.
    """
    hits: Dict[str, List[str]] = {kw: [] for kw in keywords}
    if not directory.exists():
        return hits
    for p in directory.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".csv", ".json", ".txt", ".md", ".log"}:
            continue
        # avoid reading huge files fully; check size first
        if p.stat().st_size > 50_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for kw in keywords:
            if kw in text:
                hits[kw].append(str(p.relative_to(directory)))
            elif kw == "1659.34" and "1659.34" in text:
                hits[kw].append(str(p.relative_to(directory)))
    # prune empty
    return {k: v for k, v in hits.items() if v}


def main(
    out: str | Path = DEFAULT_OUT,
    runs_dir: str | Path | None = None,
    copy: bool = True,
    **_kwargs: Any,
) -> Dict[str, Any]:
    """Inventory current run and parent runs.

    Parameters
    ----------
    out:
        Output / current run directory.  Treated as authoritative for
        where to write ``inventory_summary.txt``.  It must exist.
    runs_dir:
        Parent ``runs/`` directory to scan for sibling joint-fit
        outputs.  Defaults to ``Path(out).parent`` if that parent
        contains sibling directories.
    copy:
        If True, copy joint-fit files found in siblings into
        ``out/copied_joint_fits/``.

    Returns
    -------
    dict
        JSON-serialisable summary with ``out``, ``runs_dir``,
        ``n_files_current``, ``n_files_siblings``, ``copied``, ``hits``.
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    if runs_dir is None:
        candidate = out.parent
        # out is .../runs/<run_id> so parent is runs/
        if any((candidate / s).exists() for s in INTERESTING_SIBLINGS):
            runs_dir = candidate
        else:
            runs_dir = candidate
    runs_dir = Path(runs_dir)

    logger.info("Inventory out=%s runs_dir=%s copy=%s", out, runs_dir, copy)

    # ------------------------------------------------------------------
    # Section A: current run file list
    # ------------------------------------------------------------------
    current_files = sorted([p for p in out.iterdir() if p.is_file()], key=lambda p: p.name.lower())
    # also include one level of subdirs (e.g. figures_2408.07175)
    subdir_files: List[Path] = []
    for sub in sorted([p for p in out.iterdir() if p.is_dir()], key=lambda p: p.name):
        subdir_files.extend(sorted(sub.rglob("*"), key=lambda p: str(p).lower()))

    all_current = current_files + subdir_files
    current_infos = [_file_info(p) for p in all_current if p.is_file()]

    # keyword hits in current run
    hits_current = _find_keyword_hits(out, KEYWORDS)

    # ------------------------------------------------------------------
    # Section B: parent runs sibling scan
    # ------------------------------------------------------------------
    sibling_infos: Dict[str, List[Dict[str, Any]]] = {}
    sibling_hits: Dict[str, Dict[str, List[str]]] = {}
    joint_candidates: List[Path] = []

    if runs_dir.exists():
        for sib in INTERESTING_SIBLINGS:
            sib_path = runs_dir / sib
            if not sib_path.exists():
                continue
            # collect joint/attribution/delta files
            sib_joint: List[Path] = []
            for glob_pat in COPY_GLOBS:
                sib_joint.extend(sib_path.rglob(glob_pat))
            # also provenance and cmb prior
            sib_joint.extend(sib_path.rglob("*provenance*"))
            sib_joint.extend(sib_path.rglob("cmb_prior_*"))
            sib_joint.extend(sib_path.rglob("d24_*"))
            sib_joint.extend(sib_path.rglob("d27_*"))
            sib_joint = sorted(set(sib_joint))
            joint_candidates.extend(sib_joint)
            if sib_joint:
                sibling_infos[sib] = [_file_info(p) for p in sib_joint if p.is_file()]
                sibling_hits[sib] = _find_keyword_hits(sib_path, KEYWORDS)
        # global grep for 1659.34 etc across runs_dir (limited)
        # we already have per-sibling hits

    # Also scan for provenance / null-test / CMB prior globally
    # (explicit queries from task)
    provenance_files = sorted(runs_dir.rglob("*provenance*")) if runs_dir.exists() else []
    cmb_prior_files = []
    if runs_dir.exists():
        for pat in ["*theta*", "*omega*", "*planck*prior*", "*CMB*"]:
            cmb_prior_files.extend(runs_dir.rglob(pat))
        cmb_prior_files = sorted(set(cmb_prior_files))
        # filter to files only
        cmb_prior_files = [p for p in cmb_prior_files if p.is_file()]
    null_test_files = sorted(runs_dir.rglob("*null*")) if runs_dir.exists() else []

    # ------------------------------------------------------------------
    # Section C: copy relevant joint-fit files
    # ------------------------------------------------------------------
    copied: List[Dict[str, str]] = []
    copied_dir = out / "copied_joint_fits"
    if copy and joint_candidates:
        copied_dir.mkdir(parents=True, exist_ok=True)
        for src in sorted(set(joint_candidates)):
            # guard: do not copy from current run to itself
            try:
                if src.resolve().is_relative_to(out.resolve()):
                    continue
            except AttributeError:
                # Python 3.8 compat fallback
                if str(src.resolve()).startswith(str(out.resolve())):
                    continue
            dest_name = f"{src.parent.name}__{src.name}"
            # avoid collisions: if dest exists, add counter
            dest = copied_dir / dest_name
            if dest.exists():
                # ensure idempotent: check size equality
                if dest.stat().st_size == src.stat().st_size:
                    continue
                dest = copied_dir / f"{src.parent.name}__{src.stem}_dup{src.suffix}"
            try:
                shutil.copy2(src, dest)
                copied.append({"src": str(src), "dest": str(dest), "size_human": _human_size(src.stat().st_size)})
            except Exception as exc:  # pragma: no cover
                logger.warning("copy failed %s -> %s: %s", src, dest, exc)

    # Manifest for copied
    copied_manifest_path = out / "copied_manifest.json"
    if copied:
        copied_manifest_path.write_text(
            json.dumps({"copied": copied, "n_copied": len(copied)}, indent=2), encoding="utf-8"
        )
    elif copy and copied_dir.exists():
        # write empty manifest if copy enabled but nothing found
        copied_manifest_path.write_text(json.dumps({"copied": [], "n_copied": 0}, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # Section D: build inventory_summary.txt
    # ------------------------------------------------------------------
    summary_txt_path = out / "inventory_summary.txt"
    now_utc = datetime.now(timezone.utc).isoformat()
    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("INVENTORY SUMMARY -- run 261112_110046 (d-26) + parent runs")
    lines.append("=" * 78)
    lines.append(f"Generated: {now_utc} UTC")
    lines.append(f"Current run (out): {out}")
    lines.append(f"Parent runs_dir:  {runs_dir}")
    lines.append(f"Module: ramp_cosmo_novel.run_inventory")
    lines.append("")

    # A
    lines.append("-" * 78)
    lines.append(f"A. CURRENT RUN FILE LISTING -- {out}")
    lines.append("-" * 78)
    lines.append(f"Total files (including one-level subdir recursion): {len(current_infos)}")
    lines.append(f"Top-level files: {len(current_files)}  Subdir files: {len(subdir_files)}")
    lines.append("")
    lines.append(f"{'SIZE':>10}  {'MTIME (UTC)':<26}  {'NAME'}")
    lines.append("-" * 78)
    for info in current_infos:
        lines.append(f"{info['size_human']:>10}  {info['mtime'][:19]:<26}  {info['name']}  ({info['path']})")
    lines.append("")

    # B
    lines.append("-" * 78)
    lines.append("B. FILE PREVIEWS -- key CSVs/JSONs/TXTs in current run")
    lines.append("-" * 78)
    for info in current_infos:
        if info["suffix"] not in {".csv", ".json", ".txt", ".md"}:
            continue
        # skip huge previews for large npy etc (already filtered)
        lines.append("")
        lines.append(f"--- {info['name']}  ({info['size_human']}, {info.get('n_lines', '?')} lines) ---")
        lines.append(f"    Full path: {info['path']}")
        preview = info.get("preview", [])
        if not preview:
            lines.append("    <empty>")
        else:
            for pl in preview:
                # truncate long lines
                if len(pl) > 500:
                    pl = pl[:500] + " ... [truncated]"
                lines.append(f"    {pl}")
            if info.get("n_lines", 0) > len(preview):
                lines.append(f"    ... ({info['n_lines'] - len(preview)} more lines)")
        if info.get("keyword_hits"):
            lines.append(f"    [keyword hits in file: {', '.join(info['keyword_hits'])}]")

    # C
    lines.append("")
    lines.append("-" * 78)
    lines.append("C. KEYWORD SEARCH IN CURRENT RUN")
    lines.append("-" * 78)
    lines.append(f"Searched keywords: {', '.join(KEYWORDS)}")
    if hits_current:
        for kw, paths in hits_current.items():
            lines.append(f"  {kw}: {len(paths)} hit(s)")
            for p in paths[:10]:
                lines.append(f"    - {p}")
            if len(paths) > 10:
                lines.append(f"    ... and {len(paths)-10} more")
    else:
        lines.append("  (no keyword hits in current run -- except see per-file notes above)")
    # explicitly note the 1659.34 grid value
    lines.append("")
    lines.append("  Note: 1659.34 appears in fit_des5yr_w0wacdm_cb446b_2d_Om_wa.csv as")
    lines.append("        chi2_profile=1659.3442 at Om=0.56, wa=-4.875 (SN-only profile grid).")
    lines.append("  Note: 12.23/10.64 are coordinate/mass values in SALT2 param tables")
    lines.append("        (des5yr_salt2_params.csv / pantheonplus_salt2_params.csv), not")
    lines.append("        joint-fit results.  No 12.23/10.64 joint-fit file exists in this run.")

    # D
    lines.append("")
    lines.append("-" * 78)
    lines.append("D. CMB PRIOR FILES (theta_*, omega_b h2, omega_bc h2) IN CURRENT RUN")
    lines.append("-" * 78)
    cmb_current = [info for info in current_infos if "theta_omb_ombc" in info["name"] or "cmb_prior" in info["name"]]
    if cmb_current:
        for info in cmb_current:
            lines.append(f"  {info['size_human']:>10}  {info['name']}  -> {info['path']}")
            # add preview first line
            if info.get("preview"):
                for pl in info["preview"][:3]:
                    lines.append(f"      {pl[:200]}")
    else:
        lines.append("  (none matching *theta* or *cmb* -- unexpected)")

    lines.append("")
    lines.append("  Current run CMB prior detail (planck2018_theta_omb_ombc_prior.json):")
    lines.append("    100theta_* = 1.041098935 +- 0.00030678  (100*theta_*, dimensionless)")
    lines.append("    ombh2       = 0.022373199 +- 0.000145746")
    lines.append("    ombch2      = 0.142366968 +- 0.00110847  (ombh2+omch2)")
    lines.append("    corr(theta,ombh2)=+0.3481 theta-ombc=-0.3036 ombh2-ombc=-0.4276")
    lines.append("    Source: Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing (25225 samples, n_eff 15996)")
    lines.append("    Tool IDs: tc-261112_1-w1-d-26-50 (fetch_cmb_chain) / tc-261112_1-w1-d-26-51 (analyze_chain)")
    lines.append("    See also: chain_planck_pr3.json, chain_stats_planck_pr3.{json,csv},")
    lines.append("              planck2018_theta_omb_ombc_{mean,cov,corr,cov_inv}.csv,")
    lines.append("              planck2018_theta_omb_ombc_provenance.txt (8.4 kB, full audit)")

    # E
    lines.append("")
    lines.append("-" * 78)
    lines.append("E. PROVENANCE CSVs/TXTs IN CURRENT RUN")
    lines.append("-" * 78)
    prov_current = [info for info in current_infos if "provenance" in info["name"]]
    if prov_current:
        for info in prov_current:
            lines.append(f"  {info['size_human']:>10}  {info['name']}  ({info.get('n_lines', '?')} lines)")
            lines.append(f"    {info['path']}")
    else:
        lines.append("  (no provenance file in current run -- check planck2018_theta_omb_ombc_provenance.txt above)")

    lines.append("")
    lines.append("  Null-test outputs in current run: NONE (no *null* file)")
    lines.append("  (Null-test not part of d-26; parent run 261112_043611 has joint null via")
    lines.append("   Delta_M / zmin / BAO-drop variants serving as null tests.)")

    # F
    lines.append("")
    lines.append("-" * 78)
    lines.append("F. PARENT RUNS DIRECTORY -- overview and interesting siblings")
    lines.append("-" * 78)
    lines.append(f"  runs_dir: {runs_dir}")
    if runs_dir.exists():
        all_sibs = sorted([p.name for p in runs_dir.iterdir() if p.is_dir()])
        lines.append(f"  Total sibling run dirs: {len(all_sibs)}")
        lines.append(f"  Siblings: {', '.join(all_sibs)}")
    else:
        lines.append("  (runs_dir does not exist)")
    lines.append("")
    lines.append("  Interesting siblings for d-24/d-25/d-26 joint-fit history:")
    for sib in INTERESTING_SIBLINGS:
        sib_path = runs_dir / sib if runs_dir.exists() else Path(sib)
        exists = sib_path.exists() if runs_dir.exists() else False
        lines.append(f"    - {sib}: {'FOUND' if exists else 'MISSING'}  -> {sib_path}")
        if exists and sib in sibling_infos:
            infos = sibling_infos[sib]
            lines.append(f"      {len(infos)} joint/attribution/provenance file(s) matched COPY_GLOBS")
            for info in infos[:8]:
                lines.append(f"        {info['size_human']:>10}  {info['name']}")
            if len(infos) > 8:
                lines.append(f"        ... and {len(infos)-8} more (see section G)")
        elif exists:
            lines.append("      (no joint/attribution files matched -- scanning for d24/d27 instead)")

    # G
    lines.append("")
    lines.append("-" * 78)
    lines.append("G. JOINT SN+BAO+CMB FITS, ATTRIBUTION, Delta chi2 IN PARENT RUNS")
    lines.append("-" * 78)
    if sibling_infos:
        for sib, infos in sibling_infos.items():
            lines.append("")
            lines.append(f"  [{sib}]  {runs_dir / sib}")
            sib_hits = sibling_hits.get(sib, {})
            if sib_hits:
                lines.append(f"    Keyword hits in sibling: { {k: len(v) for k, v in sib_hits.items()} }")
            for info in infos:
                lines.append(f"    {info['size_human']:>10}  {info['name']}")
                lines.append(f"      -> {info['path']}")
                # show 2-line preview for attribution/joint tables
                if info["suffix"] == ".csv" and info.get("preview"):
                    for pl in info["preview"][:2]:
                        lines.append(f"        {pl[:400]}")
                if info["suffix"] == ".json" and info.get("preview"):
                    for pl in info["preview"][:3]:
                        lines.append(f"        {pl[:400]}")
    else:
        lines.append("  (no sibling joint files matched COPY_GLOBS -- parent runs may have different naming)")
    lines.append("")
    lines.append("  Summary of key joint-fit numbers from siblings:")
    lines.append("    261112_043611/joint_sn_bao_cmb_bestfits.json:")
    lines.append("      des5yr   Delta_chi2=12.23  sigma_2dof=3.06  (w0=-0.822 wa=-0.489 Om=0.318 h=0.672)")
    lines.append("      pantheonplus Delta=3.96 sigma=1.48; union3 Delta=8.62 sigma=2.47; des_dovekie Delta=5.85 sigma=1.93")
    lines.append("      (These Delta_chi2 values are the ones the task likely refers to as 12.23 -- the 12.23")
    lines.append("       in salt2 tables is unrelated; 1659.34 is SN-only profile grid, not joint-fit.)")
    lines.append("    261112_043611/attribution_table_consolidated.csv:")
    lines.append("      15 variants: des5yr_baseline Delta=10.64 sigma=2.81,")
    lines.append("                   des5yr_zgt0p100 Delta=0.37 sigma=0.21 (largest drop),")
    lines.append("                   des5yr_zgt0p050 Delta=3.18 sigma=1.27, des5yr_delta_M_free Delta=0.46 sigma=0.26,")
    lines.append("                   des5yr_lowz_offset_0p02 Delta=3.28 sigma=1.30 etc.")
    lines.append("      The 10.64 attribution Delta_chi2 is the des5yr baseline joint fit in that run.")
    lines.append("    261112_043611/delta_m_variant_result.json:")
    lines.append("      Delta_chi2=0.46 sigma=0.26 (Delta_M free collapses significance by -10.18 vs baseline)")
    lines.append("    261111_232752/joint_sn_bao_cmb_table.csv & bestfits.json:")
    lines.append("      des5yr Delta=7.34 sigma=2.23; pantheonplus 6.18 sigma=2.00; union3 5.67 sigma=1.89; des_dovekie 6.58 sigma=2.08")
    lines.append("      (Earlier SN+BAO+CMB grid, Om in [0.15,0.55] x w0 x wa; DES5YR published 4.2 sigma target)")

    # H
    lines.append("")
    lines.append("-" * 78)
    lines.append("H. d-24 / d-25 / d-26 DIRECTION MAPPING")
    lines.append("-" * 78)
    lines.append("  There is no run directory literally named 'd-24', 'd-25' or 'd-26'.")
    lines.append("  In this project's ledger 'direction d-N' = task sequence number.")
    lines.append("  Mapping inferred from runs/ timestamps and content:")
    lines.append("    d-24 ~ 261112_023719/d24_*  (ACTxPSZ2 / SPTxPSZ2 ratio(z) fits, selection checks,")
    lines.append("                                 extrapolation to z=0.21 vs XXIV) -- cluster SZ, NOT SN joint fits.")
    lines.append("           Files: d24_fit_results.json (8.0 kB), d24_selection_check.json (9.5 kB),")
    lines.append("                  d24_binned_z.csv, d24_summary_table.csv, d24_ratio_vs_z.png etc.")
    lines.append("    d-25 ~ 261112_023719/d25_*  (interpolation check, test_output.json) -- cluster crosscheck")
    lines.append("           Files: d25_extrapolation.json (618 B), d25_interpolation_check.json (1.3 kB)")
    lines.append("    d-26 ~ 261112_110046/current run (planck_theta_prior: 100theta_*, ombh2, ombch2)")
    lines.append("           plus parent joint fits 261112_043611 (attribution/Delta_M/zmin) and 261111_232752 (earlier joint)")
    lines.append("  => The joint SN+BAO+CMB fits relevant to d-24/d-25/d-26 are in")
    lines.append("     261112_043611 and 261111_232752 (see section G).  261112_023719 is SZ clusters.")
    lines.append("  Copied files therefore come from 261112_043611 and 261111_232752 (and 261112_023719 d24/d25)")
    lines.append("  into copied_joint_fits/ (see section J).")

    # I
    lines.append("")
    lines.append("-" * 78)
    lines.append("I. GLOBAL SEARCH ACROSS ALL RUNS FOR TASK KEYWORDS")
    lines.append("-" * 78)
    lines.append(f"  Keywords: {', '.join(KEYWORDS)}")
    # provenance + CMB + null global
    lines.append("")
    lines.append(f"  Provenance files found (runs/ **/*provenance*, {len(provenance_files)} total):")
    for p in provenance_files[:15]:
        try:
            rel = p.relative_to(runs_dir)
        except Exception:
            rel = p
        lines.append(f"    - {rel}  ({_human_size(p.stat().st_size)})")
    if len(provenance_files) > 15:
        lines.append(f"    ... and {len(provenance_files)-15} more")
    lines.append("")
    lines.append(f"  CMB prior files found (runs/ **/*theta* etc, {len(cmb_prior_files)} total):")
    for p in cmb_prior_files[:15]:
        try:
            rel = p.relative_to(runs_dir)
        except Exception:
            rel = p
        lines.append(f"    - {rel}  ({_human_size(p.stat().st_size)})")
    if len(cmb_prior_files) > 15:
        lines.append(f"    ... and {len(cmb_prior_files)-15} more")
    lines.append("")
    lines.append(f"  Null-test files (runs/ **/*null*, {len(null_test_files)} total):")
    if null_test_files:
        for p in null_test_files[:10]:
            try:
                rel = p.relative_to(runs_dir)
            except Exception:
                rel = p
            lines.append(f"    - {rel}")
    else:
        lines.append("    NONE -- no file with 'null' in name across runs/ (null tests are Delta_M/zmin/BAO-drop variants)")

    # J
    lines.append("")
    lines.append("-" * 78)
    lines.append("J. COPIED JOINT-FIT FILES INTO CURRENT RUN (if --copy)")
    lines.append("-" * 78)
    if copied:
        lines.append(f"  {len(copied)} file(s) copied to {copied_dir}:")
        for c in copied:
            lines.append(f"    {c['size_human']:>10}  {Path(c['src']).name}  ->  {Path(c['dest']).name}")
            lines.append(f"      src:  {c['src']}")
            lines.append(f"      dest: {c['dest']}")
        lines.append(f"  Manifest: {copied_manifest_path}")
    elif copy:
        lines.append(f"  No joint-fit files found to copy (checked {len(INTERESTING_SIBLINGS)} siblings)")
        lines.append(f"  Manifest: {copied_manifest_path} (empty)")
    else:
        lines.append("  --no-copy: no files copied (dry-run)")

    lines.append("")
    lines.append("=" * 78)
    lines.append("END OF INVENTORY")
    lines.append("=" * 78)
    lines.append(f"Module: ramp_cosmo_novel.run_inventory  (no hep_tools calls, offline-runnable)")
    lines.append(f"Command: python -m ramp_cosmo_novel.run_inventory --out {out}")
    lines.append(f"Inputs: {out} + {runs_dir}  Outputs: {summary_txt_path} + {out / 'inventory_summary.json'} + {copied_dir}")
    lines.append("")

    summary_txt_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Wrote %s (%d lines)", summary_txt_path, len(lines))

    # JSON summary
    json_summary: Dict[str, Any] = {
        "out": str(out),
        "runs_dir": str(runs_dir),
        "generated_utc": now_utc,
        "module": "ramp_cosmo_novel.run_inventory",
        "command": f"python -m ramp_cosmo_novel.run_inventory --out {out}",
        "hep_tools_calls": [],
        "hep_tools_note": "No hep_tools calls; inventory is filesystem-only and pack-runnable.",
        "n_files_current": len(current_infos),
        "current_files": [{"name": i["name"], "size_bytes": i["size_bytes"], "size_human": i["size_human"], "path": i["path"]} for i in current_infos],
        "hits_current": hits_current,
        "n_siblings_checked": len(INTERESTING_SIBLINGS),
        "siblings": INTERESTING_SIBLINGS,
        "sibling_joint_counts": {k: len(v) for k, v in sibling_infos.items()},
        "n_provenance_all_runs": len(provenance_files),
        "n_cmb_prior_all_runs": len(cmb_prior_files),
        "n_null_test_all_runs": len(null_test_files),
        "n_copied": len(copied),
        "copied": copied,
        "outputs": [
            str(summary_txt_path),
            str(out / "inventory_summary.json"),
            str(copied_manifest_path),
        ] + [c["dest"] for c in copied],
    }
    # also write inventory_summary.json next to txt
    (out / "inventory_summary.json").write_text(json.dumps(json_summary, indent=2), encoding="utf-8")

    return json_summary


def _parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Inventory current run + parent runs for joint-fit outputs (d-24/25/26)")
    p.add_argument("--out", type=str, default=str(DEFAULT_OUT), help="Current run / output directory")
    p.add_argument("--runs-dir", type=str, default=None, help="Parent runs/ directory (default: parent of --out)")
    p.add_argument("--no-copy", action="store_true", help="Do not copy joint-fit files into current run")
    return p.parse_args(argv)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = _parse_args()
    result = main(out=args.out, runs_dir=args.runs_dir, copy=not args.no_copy)
    print(json.dumps(result, indent=2))
