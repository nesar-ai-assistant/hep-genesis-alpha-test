"""
Aggregate and verify all results for final report.

Reads task outputs from the current run (``261112_001258``) and released
cosmology fits from the companion run (``261111_222442``), prints a
comprehensive report to stdout and to ``aggregate_report.txt``, and
creates a combined 3-panel figure ``final_summary.png``:

* Panel 1: ``gamma(z)`` for Pantheon+ and DES-SN5YR with bootstrap errors.
* Panel 2: ``beta(z)`` for both samples with bootstrap errors.
* Panel 3: ``Omega_m`` per sample for (a) global, (b) ``gamma(z)``,
  (c) ``beta(z)`` from task 4, plus released HD values and DESI DR2 BAO
  band.

The module is **pack-shaped** (no ``hep_tools`` calls) and rerunnable
offline: ``pip install -e .`` then ``python -m ramp_cosmo_novel.aggregate_results
--out <dir>`` reproduces every output.  Input CSVs/JSONs are located via
``--out`` (current run) and ``--released-run`` (released fits) or,
when absent, inferred as sibling directory ``261111_222442`` next to
``--out``.

Data provenance
---------------
* ``task1_bootstrap_results.csv``, ``task1_deltas.csv`` from
  ``ramp_cosmo_novel.bootstrap_tripp`` (100 bootstraps per split,
  diagonal Tripp MLE).
* ``task2_gamma_z.csv``, ``task2_gamma_z_linearfit.json`` from
  ``ramp_cosmo_novel.gamma_z_bins`` (5 redshift bins).
* ``task3_contamination.txt`` / ``.json`` from
  ``ramp_cosmo_novel.des_contamination``.
* ``task4_omega_results.{txt,json}`` from
  ``ramp_cosmo_novel.omega_propagation`` (grid Om in [0.05,0.65]).
* Released fits ``sn_pantheon_lcdm/fit_pantheonplus_lcdm_e89ae1_summary.json``,
  ``sn_des5yr_lcdm/fit_des5yr_lcdm_cb446b_summary.json``,
  ``sn_union3_lcdm/fit_union3_lcdm_cb446b_summary.json``,
  ``bao_desi_dr2_fit/bao_fit_desi_dr2.json`` from
  ``hep_tools.call("fit_sn_cosmology", ...)`` and
  ``hep_tools.call("fit_bao_cosmology", dataset="desi_dr2")`` in
  ``runs/261111_222442`` (see ``data/MANIFEST.jsonl`` and
  ``data/cache/``).
* ``inspection_summary.json`` from ``ramp_cosmo_novel.inspect_sn_salt2``
  (column checks, HOST_LOGMASS stats).

Outputs (to ``--out``)
-----------------------
* ``aggregate_report.txt`` -- full report (all 9 items).
* ``final_summary.png`` -- 3-panel figure (150 dpi, ~15x5 in).

Reuse: no hep_tools calls; all inputs are pre-fetched files.
"""

from __future__ import annotations

import argparse
import io
import json
import logging
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# Package data fallback
PKG_DATA = Path(__file__).resolve().parents[1] / "data"

# Output filenames
OUTPUT_TXT = "aggregate_report.txt"
OUTPUT_PNG = "final_summary.png"

# Released-run filenames (relative to released_run)
RELEASED_PANTHEON = Path("sn_pantheon_lcdm/fit_pantheonplus_lcdm_e89ae1_summary.json")
RELEASED_DES = Path("sn_des5yr_lcdm/fit_des5yr_lcdm_cb446b_summary.json")
RELEASED_UNION3 = Path("sn_union3_lcdm/fit_union3_lcdm_cb446b_summary.json")
RELEASED_BAO = Path("bao_desi_dr2_fit/bao_fit_desi_dr2.json")

# Alternative names for robustness (different hash suffixes)
ALT_PANTHEON_PATTERNS = ["sn_pantheon_lcdm/*.json", "sn_comparison_contours/*pantheonplus*.json"]
ALT_DES_PATTERNS = ["sn_des5yr_lcdm/*.json", "sn_comparison_contours/*des5yr*.json"]
ALT_UNION3_PATTERNS = ["sn_union3_lcdm/*.json", "sn_comparison_contours/*union3*.json"]
ALT_BAO_PATTERNS = ["bao_desi_dr2_fit/*.json", "bao_desi_dr2*.json"]


def _resolve_released_run(out_dir: Path, released_run: str | Path | None) -> Path | None:
    """
    Resolve released run directory.

    Parameters
    ----------
    out_dir : Path
        Current run output directory (``--out``).
    released_run : path-like or None
        Explicit override.

    Returns
    -------
    Path or None
        Released run path if it exists, else None (with warning).
    """
    if released_run is not None:
        p = Path(released_run)
        if p.is_dir():
            return p
        logger.warning("Provided --released-run not found: %s", p)
        return p  # still return for attempted reads
    # Infer sibling: out_dir / "../261111_222442"
    cand = out_dir.parent / "261111_222442"
    if cand.is_dir():
        return cand
    # Glob sibling runs
    siblings = list(out_dir.parent.glob("261111_222442"))
    if siblings:
        return siblings[0]
    # Fallback: check default absolute if exists (for this machine)
    # Avoid hardcoding machine prefix; try to find any directory containing sn_pantheon_lcdm
    for cand2 in out_dir.parent.glob("*"):
        if (cand2 / "sn_pantheon_lcdm").is_dir() and (cand2 / "bao_desi_dr2_fit").is_dir():
            # pick the one that is not out_dir
            if cand2.resolve() != out_dir.resolve():
                return cand2
    logger.warning("Could not infer released run; tried %s", cand)
    return cand


def _find_released_file(released_run: Path, relative: Path, alt_patterns: List[str]) -> Path | None:
    """
    Find released cosmology JSON with fallback patterns.

    Parameters
    ----------
    released_run : Path
        Released run dir.
    relative : Path
        Expected relative path.
    alt_patterns : list of str
        Glob patterns relative to released_run.

    Returns
    -------
    Path or None
    """
    cand = released_run / relative
    if cand.is_file():
        return cand
    for pat in alt_patterns:
        hits = list(released_run.glob(pat))
        if hits:
            # Prefer the one matching the expected hash if possible, else first
            # For pantheon, prefer e89ae1 or any
            for h in hits:
                if "summary" in h.name:
                    return h
            return hits[0]
    return None


def _parse_released_sn_json(path: Path) -> Dict[str, Any]:
    """
    Parse released SN LCDM summary JSON.

    Extract Om (best_fit.Om), Om_err (marginals_1d.Om.sd or derived),
    chi2 (chi2_min), dof, and raw content.

    Parameters
    ----------
    path : Path
        JSON file path.

    Returns
    -------
    dict
        Parsed values with keys Om, Om_err, chi2, dof, n_sn, raw.
    """
    data = json.loads(path.read_text())
    # Om: best_fit.Om or best_fit.Om or marginalised Om
    Om = np.nan
    if "best_fit" in data and isinstance(data["best_fit"], dict):
        Om = data["best_fit"].get("Om", np.nan)
    if not np.isfinite(Om) and "Om" in data:
        Om = data["Om"]
    # Om_err: marginals_1d.Om.sd or lo68/hi68
    Om_err = np.nan
    Om_lo68 = np.nan
    Om_hi68 = np.nan
    marg = data.get("marginals_1d", {}).get("Om", {})
    if marg:
        Om_err = marg.get("sd", np.nan)
        Om_lo68 = marg.get("lo68", np.nan)
        Om_hi68 = marg.get("hi68", np.nan)
        # if sd missing, derive from lo68/hi68
        if not np.isfinite(Om_err) and np.isfinite(Om_lo68) and np.isfinite(Om_hi68):
            Om_err = 0.5 * (Om_hi68 - Om_lo68)
    # chi2
    chi2 = data.get("chi2_min", data.get("chi2", np.nan))
    dof = data.get("dof", data.get("ndof", np.nan))
    n_sn = data.get("n_sn", np.nan)
    return {
        "path": str(path),
        "Om": float(Om) if np.isfinite(Om) else float("nan"),
        "Om_err": float(Om_err) if np.isfinite(Om_err) else float("nan"),
        "Om_lo68": float(Om_lo68) if np.isfinite(Om_lo68) else float("nan"),
        "Om_hi68": float(Om_hi68) if np.isfinite(Om_hi68) else float("nan"),
        "chi2": float(chi2) if np.isfinite(chi2) else float("nan"),
        "dof": int(dof) if np.isfinite(dof) else None,
        "n_sn": int(n_sn) if np.isfinite(n_sn) else None,
        "raw": data,
    }


def _parse_released_bao_json(path: Path) -> Dict[str, Any]:
    """
    Parse DESI DR2 BAO fit JSON.

    Parameters
    ----------
    path : Path
        JSON file path.

    Returns
    -------
    dict
        Parsed Om, Om_err, chi2, raw.
    """
    data = json.loads(path.read_text())
    Om = np.nan
    Om_err = np.nan
    chi2 = data.get("chi2_min", data.get("chi2", np.nan))
    ndof = data.get("ndof", data.get("dof", np.nan))
    # Try best_fit Om
    if "best_fit" in data and isinstance(data["best_fit"], dict):
        Om = data["best_fit"].get("Om", np.nan)
    if not np.isfinite(Om) and "marginalised" in data:
        Om = data["marginalised"].get("Om", np.nan)
    if not np.isfinite(Om) and "Om" in data:
        Om = data["Om"]
    # Om_err from marginalised Om_sigma
    if "marginalised" in data and isinstance(data["marginalised"], dict):
        Om_err = data["marginalised"].get("Om_sigma", np.nan)
        if not np.isfinite(Om_err):
            Om_err = data["marginalised"].get("Om_err", np.nan)
    if not np.isfinite(Om_err):
        Om_err = data.get("Om_sigma", data.get("Om_err", np.nan))
    return {
        "path": str(path),
        "Om": float(Om) if np.isfinite(Om) else float("nan"),
        "Om_err": float(Om_err) if np.isfinite(Om_err) else float("nan"),
        "chi2": float(chi2) if np.isfinite(chi2) else float("nan"),
        "dof": int(ndof) if np.isfinite(ndof) else None,
        "raw": data,
    }


def _format_table(df: pd.DataFrame, max_rows: int | None = None) -> str:
    """
    Format DataFrame as aligned text table.

    Parameters
    ----------
    df : DataFrame
        Table to format.
    max_rows : int or None
        Truncate after this many rows (None = all).

    Returns
    -------
    str
        String table.
    """
    if max_rows is not None and len(df) > max_rows:
        # show head + truncation note
        head = df.head(max_rows)
        tail_note = f"\n... truncated {len(df) - max_rows} rows ..."
        return head.to_string(index=False) + tail_note
    return df.to_string(index=False)


def _section(lines: List[str], title: str) -> None:
    """
    Append a section header to lines list.

    Parameters
    ----------
    lines : list of str
        Accumulator.
    title : str
        Section title.
    """
    lines.append("")
    lines.append("=" * 78)
    lines.append(title)
    lines.append("=" * 78)


def main(
    out: str | Path = ".",
    released_run: str | Path | None = None,
    current_run: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Aggregate all task results and create combined figure.

    Parameters
    ----------
    out : path-like
        Output directory where ``aggregate_report.txt`` and
        ``final_summary.png`` are written.  Also used as the default
        location of task1-4 files (``task1_*.csv`` etc.).  Created if
        missing.
    released_run : path-like, optional
        Directory containing released cosmology fits
        (``sn_pantheon_lcdm/``, ``sn_des5yr_lcdm/``, ``sn_union3_lcdm/``,
        ``bao_desi_dr2_fit/``).  If not given, inferred as sibling
        ``261111_222442`` next to ``out``.
    current_run : path-like, optional
        Directory containing task1-4 outputs.  Defaults to ``out``.

    Returns
    -------
    dict
        JSON-serializable summary with output paths and parsed values.
    """
    t0 = time.time()
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Resolve input dirs
    if current_run is not None:
        cur_dir = Path(current_run)
    else:
        cur_dir = out_dir

    rel_dir = _resolve_released_run(out_dir, released_run)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output dir: %s", out_dir.resolve())
    logger.info("Current run dir (task1-4): %s", cur_dir.resolve() if cur_dir.exists() else cur_dir)
    if rel_dir is not None:
        logger.info("Released run dir: %s", rel_dir.resolve() if rel_dir.exists() else rel_dir)
    else:
        logger.warning("Released run not resolved")

    # Accumulate report lines; also print to stdout via helper
    report_lines: List[str] = []

    def _print(s: str = "") -> None:
        """Print to stdout and append to report."""
        print(s)
        report_lines.append(s)

    def _add_many(text: str) -> None:
        """Add multiline text to both stdout and report."""
        for line in text.splitlines():
            _print(line)

    # Header
    _print("=" * 78)
    _print("AGGREGATE REPORT -- ramp-cosmo-novel final verification")
    _print("=" * 78)
    _print(f"Generated: {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    _print(f"Current run (task outputs): {cur_dir.resolve() if cur_dir.exists() else cur_dir}")
    _print(f"Released run (cosmology fits): {rel_dir.resolve() if rel_dir and rel_dir.exists() else rel_dir}")
    _print(f"Output dir: {out_dir.resolve()}")
    _print("")

    # ------------------------------------------------------------------
    # 1. task1_bootstrap_results.csv
    # ------------------------------------------------------------------
    _section(report_lines, "1. task1_bootstrap_results.csv -- Bootstrap Tripp fits (4 splits, 100 resamples)")
    p1 = cur_dir / "task1_bootstrap_results.csv"
    if p1.is_file():
        df1 = pd.read_csv(p1)
        _print(f"File: {p1}  ({p1.stat().st_size} bytes, {len(df1)} rows, {len(df1.columns)} cols)")
        _print(f"Columns: {list(df1.columns)}")
        _print("")
        txt = df1.to_csv(index=False)
        _add_many(txt.rstrip())
        # Also pretty table
        _print("")
        _print("Pretty table:")
        _add_many(_format_table(df1))
    else:
        _print(f"WARNING: not found: {p1}")

    # ------------------------------------------------------------------
    # 2. task1_deltas.csv
    # ------------------------------------------------------------------
    _section(report_lines, "2. task1_deltas.csv -- Delta(gamma, beta, alpha) high - low (bootstrap errors)")
    p2 = cur_dir / "task1_deltas.csv"
    if p2.is_file():
        df2 = pd.read_csv(p2)
        _print(f"File: {p2}  ({p2.stat().st_size} bytes, {len(df2)} rows)")
        _print(f"Columns: {list(df2.columns)}")
        _print("")
        _add_many(df2.to_csv(index=False).rstrip())
        _print("")
        _add_many(_format_table(df2))
        # Interpret
        _print("")
        for _, row in df2.iterrows():
            sample = row.get("sample", "?")
            _print(f"  {sample}: Delta_gamma={row.get('Delta_gamma', np.nan):.5f} +- {row.get('Delta_gamma_err', np.nan):.5f} "
                   f"({row.get('Delta_gamma_sigma', np.nan):.2f} sigma)  "
                   f"Delta_beta={row.get('Delta_beta', np.nan):.5f} +- {row.get('Delta_beta_err', np.nan):.5f} "
                   f"({row.get('Delta_beta_sigma', np.nan):.2f} sigma)  "
                   f"Delta_alpha={row.get('Delta_alpha', np.nan):.5f} ({row.get('Delta_alpha_sigma', np.nan):.2f} sigma)")
    else:
        _print(f"WARNING: not found: {p2}")

    # ------------------------------------------------------------------
    # 3. task2_gamma_z.csv
    # ------------------------------------------------------------------
    _section(report_lines, "3. task2_gamma_z.csv -- Gamma(z) and Beta(z) in 5 redshift bins (10 rows)")
    p3 = cur_dir / "task2_gamma_z.csv"
    df_gamma = None
    if p3.is_file():
        df_gamma = pd.read_csv(p3)
        _print(f"File: {p3}  ({p3.stat().st_size} bytes, {len(df_gamma)} rows)")
        _print(f"Columns: {list(df_gamma.columns)}")
        _print("")
        _add_many(df_gamma.to_csv(index=False).rstrip())
        _print("")
        _add_many(_format_table(df_gamma))
    else:
        _print(f"WARNING: not found: {p3}")

    # ------------------------------------------------------------------
    # 4. task2_gamma_z_linearfit.json
    # ------------------------------------------------------------------
    _section(report_lines, "4. task2_gamma_z_linearfit.json -- Weighted linear trends gamma(z)=gamma0+gamma1*z, beta(z)=beta0+beta1*z")
    p4 = cur_dir / "task2_gamma_z_linearfit.json"
    linearfit_data = None
    if p4.is_file():
        txt4 = p4.read_text()
        _print(f"File: {p4}  ({p4.stat().st_size} bytes)")
        _print("")
        _add_many(txt4.rstrip())
        try:
            linearfit_data = json.loads(txt4)
            # Summarise key numbers
            _print("")
            _print("Summary of linear fits:")
            for sample in ["pantheonplus", "des5yr"]:
                if sample in linearfit_data:
                    d = linearfit_data[sample]
                    _print(f"  {sample}: gamma0={d.get('gamma0', np.nan):.5f} +- {d.get('gamma0_err', np.nan):.5f}  "
                           f"gamma1={d.get('gamma1', np.nan):.5f} +- {d.get('gamma1_err', np.nan):.5f} "
                           f"(sigma={d.get('gamma1_sigma', np.nan):.2f}, chi2={d.get('chi2_gamma', np.nan):.2f} dof={d.get('dof_gamma', '?')})")
                    _print(f"            beta0={d.get('beta0', np.nan):.5f} +- {d.get('beta0_err', np.nan):.5f}  "
                           f"beta1={d.get('beta1', np.nan):.5f} +- {d.get('beta1_err', np.nan):.5f} "
                           f"(sigma={d.get('beta1_sigma', np.nan):.2f}, chi2={d.get('chi2_beta', np.nan):.2f})")
        except Exception as exc:
            _print(f"  (JSON parse failed: {exc})")
    else:
        _print(f"WARNING: not found: {p4}")

    # ------------------------------------------------------------------
    # 5. task3_contamination.txt
    # ------------------------------------------------------------------
    _section(report_lines, "5. task3_contamination.txt -- DES contamination checks (columns, sentinels, P(Ia), leverage)")
    p5 = cur_dir / "task3_contamination.txt"
    if p5.is_file():
        txt5 = p5.read_text()
        _print(f"File: {p5}  ({p5.stat().st_size} bytes)")
        _print("")
        _add_many(txt5.rstrip())
    else:
        _print(f"WARNING: not found: {p5}")
        # try json fallback
        p5j = cur_dir / "task3_contamination.json"
        if p5j.is_file():
            _print(f"Fallback JSON: {p5j}")
            _add_many(p5j.read_text()[:5000])

    # ------------------------------------------------------------------
    # 6. task4_omega_results.txt
    # ------------------------------------------------------------------
    _section(report_lines, "6. task4_omega_results.txt -- End-to-end Omega_m propagation (3 scenarios per sample)")
    p6 = cur_dir / "task4_omega_results.txt"
    if p6.is_file():
        txt6 = p6.read_text()
        _print(f"File: {p6}  ({p6.stat().st_size} bytes)")
        _print("")
        _add_many(txt6.rstrip())
    else:
        _print(f"WARNING: not found: {p6}")

    # ------------------------------------------------------------------
    # 7. task4_omega_results.json -- key sections
    # ------------------------------------------------------------------
    _section(report_lines, "7. task4_omega_results.json -- Key sections: tripp_fits, results, released, verdict")
    p7 = cur_dir / "task4_omega_results.json"
    omega_data = None
    if p7.is_file():
        txt7 = p7.read_text()
        try:
            omega_data = json.loads(txt7)
        except Exception as exc:
            _print(f"File: {p7}  (JSON parse failed: {exc})")
            _add_many(txt7[:8000])
        else:
            # Print only key sections to avoid huge grid dump
            key_sections = {}
            for k in ["tripp_fits", "results", "released", "verdict"]:
                if k in omega_data:
                    key_sections[k] = omega_data[k]
            # For results, strip chi2_grid/Om_grid if present in full_results
            # But 'results' already stripped; just pretty print
            _print(f"File: {p7}  ({p7.stat().st_size} bytes, {len(txt7)} chars)")
            _print(f"Top-level keys: {list(omega_data.keys())}")
            _print("")
            _print(json.dumps(key_sections, indent=2, default=str))
            _print("")
            # Also highlight verdict lines
            if "verdict" in omega_data and isinstance(omega_data["verdict"], dict):
                v = omega_data["verdict"]
                if "text_lines" in v:
                    _print("Verdict text_lines:")
                    for line in v["text_lines"]:
                        _print(f"  {line}")
                if "overall" in v:
                    _print(f"Overall: {v['overall']}")
    else:
        _print(f"WARNING: not found: {p7}")

    # ------------------------------------------------------------------
    # 8. Released cosmology -- Om, Om_err, chi2
    # ------------------------------------------------------------------
    _section(report_lines, "8. Released cosmology fits from runs/261111_222442 -- Om, Om_err, chi2")
    _print("Reading 4 released fits: Pantheon+, DES5YR, Union3 (LCDM), and DESI DR2 BAO (LCDM)")
    released_parsed: Dict[str, Any] = {}
    if rel_dir is None or not rel_dir.exists():
        _print(f"WARNING: released run dir not found: {rel_dir}")
    else:
        # Pantheon+
        pant_path = _find_released_file(rel_dir, RELEASED_PANTHEON, ALT_PANTHEON_PATTERNS)
        des_path = _find_released_file(rel_dir, RELEASED_DES, ALT_DES_PATTERNS)
        union_path = _find_released_file(rel_dir, RELEASED_UNION3, ALT_UNION3_PATTERNS)
        bao_path = _find_released_file(rel_dir, RELEASED_BAO, ALT_BAO_PATTERNS)

        mapping = [
            ("Pantheon+ LCDM (sn_pantheon_lcdm)", pant_path),
            ("DES-5YR LCDM (sn_des5yr_lcdm)", des_path),
            ("Union3 LCDM (sn_union3_lcdm)", union_path),
            ("DESI DR2 BAO LCDM (bao_desi_dr2_fit)", bao_path),
        ]
        for label, fpath in mapping:
            _print("")
            _print(f"--- {label} ---")
            if fpath is None or not fpath.exists():
                # Try to construct expected path for message
                _print(f"  NOT FOUND (searched {rel_dir} / {label})")
                continue
            _print(f"  File: {fpath}  ({fpath.stat().st_size} bytes)")
            try:
                if "bao" in label.lower():
                    parsed = _parse_released_bao_json(fpath)
                else:
                    parsed = _parse_released_sn_json(fpath)
                released_parsed[label] = parsed
                _print(f"  Om = {parsed['Om']:.5f}  Om_err = {parsed['Om_err']:.5f}  chi2 = {parsed['chi2']:.2f}  "
                       f"dof = {parsed.get('dof', '?')}  n_sn = {parsed.get('n_sn', '?')}")
                if np.isfinite(parsed.get("Om_lo68", np.nan)):
                    _print(f"  lo68={parsed['Om_lo68']:.5f} hi68={parsed['Om_hi68']:.5f}")
                # Also dump a snippet of raw JSON keys
                _print(f"  raw keys: {list(parsed['raw'].keys())}")
                # For SN, also print best_fit and marginals
                if "marginals_1d" in parsed["raw"]:
                    om_marg = parsed["raw"]["marginals_1d"].get("Om", {})
                    _print(f"  marginals_1d.Om: mean={om_marg.get('mean', '?')} sd={om_marg.get('sd', '?')} "
                           f"lo68={om_marg.get('lo68', '?')} hi68={om_marg.get('hi68', '?')}")
            except Exception as exc:
                _print(f"  Failed to parse {fpath}: {exc}")
                import traceback
                _print(traceback.format_exc())

        # Summary table
        _print("")
        _print("Summary table (Om, Om_err, chi2):")
        _print(f"  {'Dataset':<35s} {'Om':>8s} {'Om_err':>8s} {'chi2':>8s} {'dof':>5s} {'chi2/dof':>8s}")
        for label, _ in mapping:
            if label in released_parsed:
                p = released_parsed[label]
                chi2dof = p["chi2"] / p["dof"] if np.isfinite(p["chi2"]) and p["dof"] and p["dof"] != 0 else np.nan
                _print(f"  {label:<35s} {p['Om']:8.4f} {p['Om_err']:8.4f} {p['chi2']:8.1f} {str(p.get('dof','?')):>5s} "
                       f"{chi2dof:8.3f}" if np.isfinite(chi2dof) else f"  {label:<35s} {p['Om']:8.4f} {p['Om_err']:8.4f} {p['chi2']:8.1f} {str(p.get('dof','?')):>5s} {'nan':>8s}")

    # ------------------------------------------------------------------
    # 9. inspection_summary.json -- column info
    # ------------------------------------------------------------------
    _section(report_lines, "9. inspection_summary.json -- Column info and HOST_LOGMASS stats")
    p9 = cur_dir / "inspection_summary.json"
    alt_p9 = rel_dir / "inspection_summary.json" if rel_dir else None
    found_inspection = False
    for cand in [p9, alt_p9]:
        if cand and cand.is_file():
            txt9 = cand.read_text()
            _print(f"File: {cand}  ({cand.stat().st_size} bytes)")
            try:
                insp = json.loads(txt9)
                # Pretty print column info
                for key in ["pantheon", "des"]:
                    if key in insp and isinstance(insp[key], dict):
                        info = insp[key]
                        _print("")
                        _print(f"--- {key} ---")
                        _print(f"  path: {info.get('path', '?')}")
                        _print(f"  n_rows={info.get('n_rows', '?')} n_cols={info.get('n_cols', '?')}")
                        _print(f"  columns ({len(info.get('columns', []))}): {info.get('columns', [])}")
                        _print(f"  header_line: {info.get('header_line', '')}")
                        cc = info.get("column_checks", {})
                        if cc:
                            _print(f"  column_checks:")
                            for ck, cv in cc.items():
                                _print(f"    {ck}: exists={cv.get('exists', '?')} matches={cv.get('matches', [])}")
                        hlm = info.get("host_logmass_stats", {})
                        if hlm:
                            _print(f"  host_logmass_stats: n_total={hlm.get('n_total', '?')} n_le0={hlm.get('n_le0', '?')} "
                                   f"n_eq_minus9={hlm.get('n_eq_minus9', '?')} mean={hlm.get('mean', '?'):.4f} median={hlm.get('median', '?'):.4f}")
                            if "describe" in hlm:
                                _print(f"    describe: {hlm['describe']}")
                # Also print summaries section if present
                if "summaries" in insp:
                    _print("")
                    _print("Tripp summaries (standardize_sn_salt2 at Om=0.3):")
                    for k, v in insp["summaries"].items():
                        if isinstance(v, dict) and "data" in v:
                            d = v["data"]
                            _print(f"  {k}: N={d.get('n_sn', '?')} alpha={d.get('alpha', '?'):.5f} beta={d.get('beta', '?'):.5f} "
                                   f"gamma={d.get('gamma', '?'):.5f} sigma={d.get('sigma_int', '?'):.5f} chi2/dof={d.get('chi2_per_dof', '?'):.3f}")
                        elif isinstance(v, dict):
                            # direct
                            if "alpha" in v:
                                _print(f"  {k}: {v}")
                # Full JSON dump at end (truncated)
                _print("")
                _print("Full inspection_summary.json (pretty):")
                _add_many(json.dumps(insp, indent=2, default=str))
                found_inspection = True
            except Exception as exc:
                _print(f"  JSON parse failed: {exc}")
                _add_many(txt9[:8000])
                found_inspection = True
            break
    if not found_inspection:
        _print(f"WARNING: inspection_summary.json not found in {cur_dir} nor {alt_p9}")

    # Footer before figure
    _print("")
    _print("=" * 78)
    _print("End of textual report -- figure generation follows")
    _print("=" * 78)

    # ------------------------------------------------------------------
    # Write aggregate_report.txt
    # ------------------------------------------------------------------
    txt_path = out_dir / OUTPUT_TXT
    txt_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    logger.info("Wrote %s (%d lines, %d bytes)", txt_path, len(report_lines), txt_path.stat().st_size)
    _print(f"\nSaved aggregate report to: {txt_path} ({txt_path.stat().st_size} bytes)")

    # ------------------------------------------------------------------
    # Figure: 3 panels
    # ------------------------------------------------------------------
    _print("")
    _print("Generating final_summary.png (3 panels)...")

    # Load data for figure
    # Panel 1 & 2 need task2_gamma_z.csv already loaded as df_gamma
    # If not loaded, try again
    if df_gamma is None and p3.is_file():
        try:
            df_gamma = pd.read_csv(p3)
        except Exception as exc:
            logger.warning("Failed to reload task2 CSV for figure: %s", exc)
            df_gamma = None

    # Panel 3 needs task4 omega results
    # Already have omega_data if loaded; else try to load
    if omega_data is None and p7.is_file():
        try:
            omega_data = json.loads(p7.read_text())
        except Exception as exc:
            logger.warning("Failed to reload task4 json for figure: %s", exc)
            omega_data = None

    # Parse released for figure: need same dict but keyed by simple names
    # Use released_parsed already; if empty, try to reload quickly
    fig_released: Dict[str, Dict[str, Any]] = {}
    if released_parsed:
        # Map to simple keys
        for label, parsed in released_parsed.items():
            if "Pantheon" in label:
                fig_released["pantheonplus_released"] = parsed
            elif "DES-5YR" in label:
                fig_released["des5yr_released"] = parsed
            elif "Union3" in label:
                fig_released["union3_released"] = parsed
            elif "BAO" in label:
                fig_released["bao"] = parsed
    # Fallback: try to read from omega_data released if available
    if not fig_released and omega_data and "released" in omega_data:
        rel = omega_data["released"]
        for k in ["pantheonplus_released", "des5yr_released", "bao"]:
            if k in rel:
                # rel[k] already contains Om, Om_sd, chi2 etc.
                # Normalize to Om_err
                vv = rel[k]
                fig_released[k] = {
                    "Om": vv.get("Om", np.nan),
                    "Om_err": vv.get("Om_sd", vv.get("Om_sigma", vv.get("Om_err", np.nan))),
                    "chi2": vv.get("chi2", np.nan),
                    "dof": vv.get("dof", None),
                }
                if "Om_sigma" in vv:
                    fig_released[k]["Om_err"] = vv["Om_sigma"]

    # Create figure
    png_path = out_dir / OUTPUT_PNG
    try:
        fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharex=False, sharey=False)
        fig.suptitle("Final Summary -- Host-step redshift trend & $\\Omega_m$ propagation", fontsize=13, y=1.02)

        # Colors/markers
        col_pant = "#1f77b4"
        col_des = "#ff7f0e"
        # Panel 1: gamma(z)
        ax1 = axes[0]
        if df_gamma is not None and not df_gamma.empty:
            for sample, color, marker, label in [
                ("pantheonplus", col_pant, "o", "Pantheon+"),
                ("des5yr", col_des, "s", "DES-5YR"),
            ]:
                sub = df_gamma[df_gamma["sample"] == sample].sort_values("zmean")
                if sub.empty:
                    continue
                ax1.errorbar(
                    sub["zmean"].values,
                    sub["gamma"].values,
                    yerr=sub["gamma_err"].values,
                    fmt=marker,
                    color=color,
                    ecolor=color,
                    elinewidth=1.2,
                    capsize=3,
                    markersize=6,
                    label=label,
                )
                # Annotate N
                for _, row in sub.iterrows():
                    ax1.text(row["zmean"], row["gamma"] + row["gamma_err"] + 0.015, f"{int(row['N'])}",
                             ha="center", va="bottom", fontsize=6, color=color, alpha=0.8)
            ax1.axhline(0, color="gray", ls=":", lw=1)
            ax1.set_xlabel(r"$z_{\mathrm{mean}}$")
            ax1.set_ylabel(r"$\gamma$ (host mass step) [mag]")
            ax1.set_title("Panel 1: $\\gamma(z)$ -- mass-step vs redshift")
            ax1.legend(fontsize=9, loc="best")
            ax1.grid(True, alpha=0.3)
            ax1.set_xlim(-0.02, 1.0)
            # Set ylim symmetric around 0 for readability
            if not df_gamma["gamma"].isna().all():
                gmin = (df_gamma["gamma"] - df_gamma["gamma_err"]).min()
                gmax = (df_gamma["gamma"] + df_gamma["gamma_err"]).max()
                pad = 0.08
                ax1.set_ylim(min(gmin - pad, -0.15), max(gmax + pad, 0.30))
            # Add linear fit trends if available
            if linearfit_data:
                x_line = np.linspace(0, 0.9, 100)
                for sample, color, ls in [("pantheonplus", col_pant, "--"), ("des5yr", col_des, "-.")]:
                    if sample in linearfit_data:
                        d = linearfit_data[sample]
                        y_line = d.get("gamma0", 0) + d.get("gamma1", 0) * x_line
                        ax1.plot(x_line, y_line, color=color, ls=ls, lw=1.2, alpha=0.6)
                # Add text box with trend slopes
                txt = ""
                for sample in ["pantheonplus", "des5yr"]:
                    if sample in linearfit_data:
                        d = linearfit_data[sample]
                        txt += f"{sample[:4]}: $\\gamma_1$={d.get('gamma1', 0):.3f}$\\pm${d.get('gamma1_err', 0):.3f} ({d.get('gamma1_sigma', 0):.1f}$\\sigma$)\\n"
                ax1.text(0.02, 0.02, txt, transform=ax1.transAxes, fontsize=7, va="bottom", ha="left",
                         bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7))
        else:
            ax1.text(0.5, 0.5, "No task2_gamma_z.csv", ha="center", va="center", transform=ax1.transAxes)
            ax1.set_title("Panel 1: gamma(z)")

        # Panel 2: beta(z)
        ax2 = axes[1]
        if df_gamma is not None and not df_gamma.empty:
            for sample, color, marker, label in [
                ("pantheonplus", col_pant, "o", "Pantheon+"),
                ("des5yr", col_des, "s", "DES-5YR"),
            ]:
                sub = df_gamma[df_gamma["sample"] == sample].sort_values("zmean")
                if sub.empty:
                    continue
                ax2.errorbar(
                    sub["zmean"].values,
                    sub["beta"].values,
                    yerr=sub["beta_err"].values,
                    fmt=marker,
                    color=color,
                    ecolor=color,
                    elinewidth=1.2,
                    capsize=3,
                    markersize=6,
                    label=label,
                )
            ax2.set_xlabel(r"$z_{\mathrm{mean}}$")
            ax2.set_ylabel(r"$\beta$ (colour coefficient)")
            ax2.set_title("Panel 2: $\\beta(z)$ -- colour dependence vs redshift")
            ax2.legend(fontsize=9, loc="best")
            ax2.grid(True, alpha=0.3)
            ax2.set_xlim(-0.02, 1.0)
            # ylim
            if not df_gamma["beta"].isna().all():
                bmin = (df_gamma["beta"] - df_gamma["beta_err"]).min()
                bmax = (df_gamma["beta"] + df_gamma["beta_err"]).max()
                pad = 0.3
                ax2.set_ylim(min(bmin - pad, 2.2), max(bmax + pad, 4.0))
            if linearfit_data:
                x_line = np.linspace(0, 0.9, 100)
                for sample, color, ls in [("pantheonplus", col_pant, "--"), ("des5yr", col_des, "-.")]:
                    if sample in linearfit_data:
                        d = linearfit_data[sample]
                        y_line = d.get("beta0", 3) + d.get("beta1", 0) * x_line
                        ax2.plot(x_line, y_line, color=color, ls=ls, lw=1.2, alpha=0.6)
                txt = ""
                for sample in ["pantheonplus", "des5yr"]:
                    if sample in linearfit_data:
                        d = linearfit_data[sample]
                        txt += f"{sample[:4]}: $\\beta_1$={d.get('beta1', 0):.3f}$\\pm${d.get('beta1_err', 0):.3f} ({d.get('beta1_sigma', 0):.1f}$\\sigma$)\\n"
                ax2.text(0.02, 0.02, txt, transform=ax2.transAxes, fontsize=7, va="bottom", ha="left",
                         bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7))
        else:
            ax2.text(0.5, 0.5, "No task2 data", ha="center", va="center", transform=ax2.transAxes)
            ax2.set_title("Panel 2: beta(z)")

        # Panel 3: Omega_m comparison
        ax3 = axes[2]
        # Collect Omega_m values
        # Structure: for each sample, 3 scenarios + released
        # Also union3 and bao
        # x positions: 0,1,2,3 for Pantheon+ ; 5,6,7,8 for DES ; 10 for Union3
        # BAO band spanning all x
        x_labels: List[str] = []
        x_positions: List[float] = []

        # Helper to extract Om and err from omega_data results
        def _get_task4_omega(sample: str, scenario: str) -> Tuple[float, float, float]:
            if omega_data and "results" in omega_data and sample in omega_data["results"]:
                r = omega_data["results"][sample].get(scenario, {})
                Om = r.get("Om", np.nan)
                # errors: Om_err_low/high or Om_err
                e_low = r.get("Om_err_low", r.get("Om_err", np.nan))
                e_high = r.get("Om_err_high", r.get("Om_err", np.nan))
                e_mean = r.get("Om_err_mean", np.nan)
                # if low/high available, return asymmetric; else symmetric
                if np.isfinite(e_low) and np.isfinite(e_high):
                    return float(Om), float(e_low), float(e_high)
                elif np.isfinite(e_mean):
                    return float(Om), float(e_mean), float(e_mean)
                else:
                    return float(Om), float("nan"), float("nan")
            elif omega_data and "full_results" in omega_data and sample in omega_data["full_results"]:
                r = omega_data["full_results"][sample].get(scenario, {})
                Om = r.get("Om", np.nan)
                e_low = r.get("Om_err_low", np.nan)
                e_high = r.get("Om_err_high", np.nan)
                return float(Om), float(e_low), float(e_high)
            return np.nan, np.nan, np.nan

        # Build points
        points: List[Dict[str, Any]] = []

        # Pantheon+ scenarios
        for scen, lbl, x in [("global", "global\n(a)", 0), ("gamma_z", r"$\gamma(z)$" + "\n(b)", 1), ("beta_z", r"$\beta(z)$" + "\n(c)", 2)]:
            Om, e_low, e_high = _get_task4_omega("pantheonplus", scen)
            if np.isfinite(Om):
                points.append({"x": x, "Om": Om, "e_low": e_low, "e_high": e_high,
                               "label": f"Pantheon+ {scen}", "marker": "o" if scen == "global" else ("s" if "gamma" in scen else "D"),
                               "color": "#1f77b4" if scen == "global" else ("#ff7f0e" if "gamma" in scen else "#2ca02c"),
                               "sample": "pantheonplus"})
                x_positions.append(x)
                x_labels.append(lbl)

        # Pantheon+ released
        if "pantheonplus_released" in fig_released:
            pr = fig_released["pantheonplus_released"]
            Om = pr["Om"]
            err = pr["Om_err"]
            if np.isfinite(Om):
                points.append({"x": 3, "Om": Om, "e_low": err, "e_high": err, "label": "Pantheon+ released\n(full cov)",
                               "marker": "*", "color": "#d62728", "sample": "pantheonplus"})
                x_positions.append(3)
                x_labels.append("released\n(HD)")

        # Gap spacer at 4
        # DES scenarios
        for scen, lbl, x in [("global", "global\n(a)", 5), ("gamma_z", r"$\gamma(z)$" + "\n(b)", 6), ("beta_z", r"$\beta(z)$" + "\n(c)", 7)]:
            Om, e_low, e_high = _get_task4_omega("des5yr", scen)
            if np.isfinite(Om):
                points.append({"x": x, "Om": Om, "e_low": e_low, "e_high": e_high,
                               "label": f"DES {scen}", "marker": "o" if scen == "global" else ("s" if "gamma" in scen else "D"),
                               "color": "#1f77b4" if scen == "global" else ("#ff7f0e" if "gamma" in scen else "#2ca02c"),
                               "sample": "des5yr"})
                x_positions.append(x)
                x_labels.append(lbl)

        if "des5yr_released" in fig_released:
            pr = fig_released["des5yr_released"]
            Om = pr["Om"]
            err = pr["Om_err"]
            if np.isfinite(Om):
                points.append({"x": 8, "Om": Om, "e_low": err, "e_high": err, "label": "DES released\n(full cov)",
                               "marker": "*", "color": "#d62728", "sample": "des5yr"})
                x_positions.append(8)
                x_labels.append("released\n(HD)")

        # Union3 released at 10
        if "union3_released" in fig_released:
            ur = fig_released["union3_released"]
            Om = ur["Om"]
            err = ur["Om_err"]
            if np.isfinite(Om):
                points.append({"x": 10, "Om": Om, "e_low": err, "e_high": err, "label": "Union3 released",
                               "marker": "P", "color": "#9467bd", "sample": "union3"})
                x_positions.append(10)
                x_labels.append("Union3\nreleased")

        # Plot BAO band first (background)
        bao_Om = np.nan
        bao_err = np.nan
        if "bao" in fig_released:
            bao_Om = fig_released["bao"]["Om"]
            bao_err = fig_released["bao"]["Om_err"]
            if np.isfinite(bao_Om) and np.isfinite(bao_err):
                ax3.axhspan(bao_Om - bao_err, bao_Om + bao_err, color="gray", alpha=0.25, zorder=0)
                ax3.axhline(bao_Om, color="gray", ls="--", lw=1.5, alpha=0.8, label=f"DESI BAO $\\Omega_m$={bao_Om:.3f}$\\pm${bao_err:.3f}")
                # Add text
                ax3.text(0.02, 0.95, f"BAO {bao_Om:.3f}$\\pm${bao_err:.3f}", transform=ax3.transAxes,
                         fontsize=8, va="top", ha="left", bbox=dict(boxstyle="round,pad=0.3", fc="lightgray", alpha=0.7))

        # Plot points
        for pt in points:
            # Use asymmetric errors
            yerr = [[pt["e_low"]], [pt["e_high"]]] if np.isfinite(pt["e_low"]) and np.isfinite(pt["e_high"]) else None
            ax3.errorbar(pt["x"], pt["Om"], yerr=yerr, fmt=pt["marker"], color=pt["color"], ecolor=pt["color"],
                         capsize=3, markersize=7 if pt["marker"] == "*" else 6, elinewidth=1.2, zorder=3,
                         label=pt["label"] if pt["marker"] in ["*", "P"] else None)

        # For task4 diagonal points, we want legend entries too; create custom
        # Add legend handles for scenario colors
        from matplotlib.lines import Line2D
        legend_handles = [
            Line2D([0], [0], marker="o", color="#1f77b4", linestyle="None", markersize=6, label="global (diag, a)"),
            Line2D([0], [0], marker="s", color="#ff7f0e", linestyle="None", markersize=6, label=r"$\gamma(z)$ (b)"),
            Line2D([0], [0], marker="D", color="#2ca02c", linestyle="None", markersize=6, label=r"$\beta(z)$ (c)"),
            Line2D([0], [0], marker="*", color="#d62728", linestyle="None", markersize=9, label="released HD (full cov)"),
            Line2D([0], [0], marker="P", color="#9467bd", linestyle="None", markersize=7, label="Union3 released"),
            Line2D([0], [0], color="gray", lw=4, alpha=0.3, label=f"DESI BAO $\\pm1\\sigma$"),
        ]
        ax3.set_xticks(x_positions)
        ax3.set_xticklabels(x_labels, fontsize=7, rotation=0)
        ax3.set_ylabel(r"$\Omega_m$")
        ax3.set_title("Panel 3: $\\Omega_m$ -- global vs $\\gamma(z)$ / $\\beta(z)$ & released")
        ax3.grid(True, axis="y", alpha=0.3)
        ax3.set_xlim(-0.7, 10.7)
        # ylim to cover all Om +- err with pad
        all_oms = [pt["Om"] for pt in points if np.isfinite(pt["Om"])]
        all_errs = [max(pt["e_low"], pt["e_high"]) for pt in points if np.isfinite(pt["e_low"])]
        if all_oms:
            omin = min([o - e for o, e in zip(all_oms, all_errs)]) if all_errs else min(all_oms)
            omax = max([o + e for o, e in zip(all_oms, all_errs)]) if all_errs else max(all_oms)
            if np.isfinite(bao_Om) and np.isfinite(bao_err):
                omin = min(omin, bao_Om - 2 * bao_err)
                omax = max(omax, bao_Om + 2 * bao_err)
            pad = 0.03
            ax3.set_ylim(omin - pad, omax + pad)
        else:
            ax3.set_ylim(0.25, 0.45)

        # Add sample separators
        ax3.axvline(3.7, color="k", ls=":", lw=0.8, alpha=0.5)
        ax3.axvline(8.7, color="k", ls=":", lw=0.8, alpha=0.5)
        ax3.text(1.5, ax3.get_ylim()[1] - 0.01, "Pantheon+", ha="center", va="top", fontsize=8, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.2", fc="lightblue", alpha=0.5))
        ax3.text(6.5, ax3.get_ylim()[1] - 0.01, "DES-5YR", ha="center", va="top", fontsize=8, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.2", fc="lightsalmon", alpha=0.5))
        ax3.legend(handles=legend_handles, fontsize=7, loc="lower right", framealpha=0.9)

        # Annotate Delta_Om for task4
        if omega_data and "results" in omega_data:
            y0 = ax3.get_ylim()[0] + 0.015
            for sample, x_base in [("pantheonplus", 1), ("des5yr", 6)]:
                if sample in omega_data["results"]:
                    r = omega_data["results"][sample]
                    dg = r.get("delta_Om_gamma_z", np.nan)
                    dg_err = r.get("delta_Om_gamma_z_err", np.nan)
                    db = r.get("delta_Om_beta_z", np.nan)
                    db_err = r.get("delta_Om_beta_z_err", np.nan)
                    if np.isfinite(dg):
                        ax3.text(x_base, y0, rf"$\Delta\Omega_m^{{\gamma}}$={dg:+.4f}$\pm${dg_err:.4f}",
                                 fontsize=6, ha="center", va="bottom", color="#ff7f0e",
                                 bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.8))
                    if np.isfinite(db):
                        ax3.text(x_base + 0.5, y0 + 0.015, rf"$\Delta\Omega_m^{{\beta}}$={db:+.4f}$\pm${db_err:.4f}",
                                 fontsize=6, ha="center", va="bottom", color="#2ca02c",
                                 bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.8))

        fig.tight_layout(rect=[0, 0, 1, 0.96])
        fig.savefig(png_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info("Wrote %s (%d bytes)", png_path, png_path.stat().st_size)
        _print(f"Saved final figure to: {png_path} ({png_path.stat().st_size} bytes)")
    except Exception as exc:
        logger.warning("Figure generation failed: %s", exc)
        import traceback
        traceback.print_exc()
        _print(f"Figure generation failed: {exc}")

    elapsed = time.time() - t0
    logger.info("Done in %.1f sec", elapsed)
    _print(f"\nDone in {elapsed:.1f} sec. Outputs in {out_dir.resolve()}")

    # Build summary
    summary: Dict[str, Any] = {
        "out_dir": str(out_dir.resolve()),
        "current_run": str(cur_dir.resolve()) if cur_dir.exists() else str(cur_dir),
        "released_run": str(rel_dir.resolve()) if rel_dir and rel_dir.exists() else str(rel_dir) if rel_dir else None,
        "elapsed_sec": float(elapsed),
        "outputs": {
            "aggregate_report": str((out_dir / OUTPUT_TXT).resolve()),
            "final_summary_png": str((out_dir / OUTPUT_PNG).resolve()),
        },
        "inputs_found": {
            "task1_bootstrap_results": (cur_dir / "task1_bootstrap_results.csv").is_file(),
            "task1_deltas": (cur_dir / "task1_deltas.csv").is_file(),
            "task2_gamma_z": (cur_dir / "task2_gamma_z.csv").is_file(),
            "task2_linearfit": (cur_dir / "task2_gamma_z_linearfit.json").is_file(),
            "task3_contamination_txt": (cur_dir / "task3_contamination.txt").is_file(),
            "task4_omega_txt": (cur_dir / "task4_omega_results.txt").is_file(),
            "task4_omega_json": (cur_dir / "task4_omega_results.json").is_file(),
            "inspection_summary": (cur_dir / "inspection_summary.json").is_file(),
            "released_pantheon": released_parsed.get("Pantheon+ LCDM (sn_pantheon_lcdm)", {}).get("path") is not None if released_parsed else False,
            "released_des": released_parsed.get("DES-5YR LCDM (sn_des5yr_lcdm)", {}).get("path") is not None if released_parsed else False,
        },
        "released_parsed": {k: {"Om": v["Om"], "Om_err": v["Om_err"], "chi2": v["chi2"], "dof": v.get("dof")} for k, v in released_parsed.items()} if released_parsed else {},
    }

    # Also print summary JSON to stdout for harness
    print(json.dumps(summary, indent=2, default=str))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Aggregate and verify all results for final report")
    parser.add_argument("--out", type=str, default=".", help="Output directory (also current run dir)")
    parser.add_argument("--released-run", type=str, default=None,
                        help="Released cosmology run dir (default: sibling 261111_222442 next to --out)")
    parser.add_argument("--current-run", type=str, default=None,
                        help="Current run dir for task1-4 files (default: --out)")
    args = parser.parse_args()
    result = main(out=args.out, released_run=args.released_run, current_run=args.current_run)
    sys.exit(0)
