"""
Diagnostic display for KiDS-1000 shear amplitude recomputation.

This module reads the five diagnostic files produced by ``reconcile.py``,
prints their contents to stdout for logging, shows the first 20 lines of
the raw measured and release xi+ catalogues, and generates summary plots
and a formatted text report.

Inputs (absolute paths in the ``261111_230940`` run, created by
``ramp_cosmo_novel.reconcile`` which itself used
``hep_tools.call("measure_shear_correlation")`` and
``hep_tools.call("fetch_wl_datavector")``):

- ``recomputed_A.json`` -- structured amplitude fits, Hartlap explanation,
  matching notes and provenance.
- ``recomputed_A.csv``  -- tabular amplitude fits (4 rows: xip/xim x
  diagonal/scaled).
- ``weight_contributors.csv`` -- top-10 weight contributors w_i for diagonal
  fits.
- ``negative_signal.csv`` -- negative >2-sigma points.
- ``systematics_deltaA.csv`` -- systematics delta-A table.
- ``kids1000_shearcat_45tiles_81f0d9_xip_measured.csv`` (in
  ``261111_223615``) -- measured xi+ from 45-tile subset (910305 galaxies,
  15 bin pairs x 9 theta bins).
- ``kids_1000_xip.csv`` (in ``261111_223615``) -- KiDS-1000 release xi+.

Plots are built from the measured and release vectors filtered to
``(bin1==5, bin2==5)`` (highest-redshift auto-correlation, strongest
signal) with error bars, overlaying the two best-fit amplitude scalings
``A * m`` for diagonal jackknife and area-scaled release covariances.

Outputs (to ``--out``)
----------------------
- ``diagnostic_xi55_comparison.png`` -- 2-panel figure (xi+ left, xi-
  right) comparing measured vs release for bin pair 5x5 with error bars,
  theta*xi scaling, theta>2 arcmin cut marker and best-fit A annotations.
- ``diagnostic_weight_contributors.png`` -- 2-panel horizontal bar chart
  of weight contributors w_i (diagonal covariance) for xip and xim.
- ``diagnostic_summary.txt`` -- formatted human-readable summary of all
  key numbers for report inclusion (amplitudes, chi2/p, Hartlap, negatives,
  systematics, weights, file excerpts).

How to run
----------
::

    pip install -e .
    python -m ramp_cosmo_novel.diagnostic_display --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940

With custom paths::

    python -m ramp_cosmo_novel.diagnostic_display --out /tmp/out \\
        --recomputed-json /path/to/recomputed_A.json \\
        --measured-xip /path/to/xip_measured.csv --release-xip /path/to/release.csv

Data provenance
---------------
All diagnostic CSV/JSON inputs were produced by
``ramp_cosmo_novel.reconcile.main`` (see ``recomputed_A.json`` ``inputs``
field for the upstream ``measure_shear_correlation`` and
``fetch_wl_datavector`` provenance). This module does not call
``hep_tools`` itself; it only reads those already-produced files.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List

import matplotlib

# Use non-interactive backend for headless runs
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default input locations (absolute paths from the two runs)
# ---------------------------------------------------------------------------

DEFAULT_OUT = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940"
)
DEFAULT_DIAG_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940"
)
DEFAULT_RAW_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615"
)

DEFAULT_RECOMPUTED_JSON = DEFAULT_DIAG_DIR / "recomputed_A.json"
DEFAULT_RECOMPUTED_CSV = DEFAULT_DIAG_DIR / "recomputed_A.csv"
DEFAULT_WEIGHT_CSV = DEFAULT_DIAG_DIR / "weight_contributors.csv"
DEFAULT_NEGATIVE_CSV = DEFAULT_DIAG_DIR / "negative_signal.csv"
DEFAULT_SYST_CSV = DEFAULT_DIAG_DIR / "systematics_deltaA.csv"
DEFAULT_MEASURED_XIP = DEFAULT_RAW_DIR / "kids1000_shearcat_45tiles_81f0d9_xip_measured.csv"
DEFAULT_MEASURED_XIM = DEFAULT_RAW_DIR / "kids1000_shearcat_45tiles_81f0d9_xim_measured.csv"
DEFAULT_RELEASE_XIP = DEFAULT_RAW_DIR / "kids_1000_xip.csv"
DEFAULT_RELEASE_XIM = DEFAULT_RAW_DIR / "kids_1000_xim.csv"

# Plot style constants
COLOR_MEAS = "#1f77b4"
COLOR_REL = "#ff7f0e"
COLOR_A_DIAG = "#2ca02c"
COLOR_A_SCALED = "#d62728"
THETA_CUT = 2.0  # arcmin

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve(p: str | Path | None, default: Path) -> Path:
    """Return Path(p) if given else default."""
    if p is None:
        return default
    return Path(p)


def print_file_contents(path: Path, max_lines: int | None = None) -> str:
    """
    Read and print file contents to stdout, returning the text.

    Parameters
    ----------
    path : Path
        File to read.
    max_lines : int or None
        If set, only first N lines are printed (for large CSVs).

    Returns
    -------
    str
        Full text (or truncated text) that was printed.
    """
    path = Path(path)
    header = f"\n{'='*72}\nFILE: {path}\n{'='*72}"
    print(header)
    logger.info(header)
    if not path.is_file():
        msg = f"[MISSING] {path} does not exist"
        print(msg)
        logger.warning(msg)
        return msg

    # JSON: pretty-print
    if path.suffix == ".json":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        text = json.dumps(data, indent=2)
        print(text)
        return text

    # CSV / txt: optionally limit lines
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    total = len(lines)
    if max_lines is not None and total > max_lines:
        excerpt = "".join(lines[:max_lines])
        print(excerpt, end="")
        tail_msg = f"... [{total - max_lines} more lines omitted, total {total} lines]\n"
        print(tail_msg)
        return excerpt + tail_msg

    text = "".join(lines)
    print(text, end="" if text.endswith("\n") else "\n")
    return text


def load_amplitude_results(json_path: Path) -> Dict[str, Any]:
    """
    Load recomputed_A.json and extract amplitude table.

    Parameters
    ----------
    json_path : Path
        Path to recomputed_A.json.

    Returns
    -------
    dict
        Parsed JSON dict.
    """
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


def _filter_55(df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter DataFrame to tomographic bin pair (5,5), sorted by theta.

    Parameters
    ----------
    df : DataFrame
        Table with bin1, bin2, x columns.

    Returns
    -------
    DataFrame
        Filtered and sorted copy.
    """
    sub = df[(df["bin1"] == 5) & (df["bin2"] == 5)].copy()
    sub = sub.sort_values("x").reset_index(drop=True)
    return sub


def generate_xi55_comparison_plot(
    measured_xip: Path,
    measured_xim: Path,
    release_xip: Path,
    release_xim: Path,
    recomputed_json: Path,
    out_path: Path,
) -> Path:
    """
    Generate 2-panel plot comparing measured vs release xi+ and xi- for 5x5.

    The left panel shows xi+ (theta * xi+ x1e4 style avoided -- we plot
    plain xi with signed log-friendly scaling via linear y), the right
    panel shows xi-.  Each panel overlays:

    - measured points with jackknife diagonal errors (blue circles)
    - release points with diagonal errors (orange squares)
    - A_diagonal * release and A_scaled * release model curves (dashed)

    The theta>2 arcmin cut is marked with a vertical line; best-fit A
    values from recomputed_A.json are annotated in each panel.

    Parameters
    ----------
    measured_xip, measured_xim : Path
        Measured CSVs (bin1,bin2,angbin,x,value,error,npairs).
    release_xip, release_xim : Path
        Release CSVs (bin1,bin2,angbin,x,value,error).
    recomputed_json : Path
        JSON with amplitude fits.
    out_path : Path
        Output PNG path.

    Returns
    -------
    Path
        Written file path.
    """
    # Load data
    meas_xip_df = pd.read_csv(measured_xip)
    meas_xim_df = pd.read_csv(measured_xim)
    rel_xip_df = pd.read_csv(release_xip)
    rel_xim_df = pd.read_csv(release_xim)

    # Load A values
    with open(recomputed_json, "r", encoding="utf-8") as f:
        amp = json.load(f)
    # results list has 4 entries: xip diag, xip scaled, xim diag, xim scaled
    amp_lookup: Dict[tuple[str, str], Dict[str, Any]] = {}
    for rec in amp["step1_amplitude"]["results"]:
        amp_lookup[(rec["statistic"], rec["covariance"])] = rec

    # Filter to 5x5
    meas_xip_55 = _filter_55(meas_xip_df)
    meas_xim_55 = _filter_55(meas_xim_df)
    rel_xip_55 = _filter_55(rel_xip_df)
    rel_xim_55 = _filter_55(rel_xim_df)

    # Prepare figure
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharex=False, sharey=False)
    fig.suptitle(
        "KiDS-1000 shear correlations -- bin pair 5x5 (highest-z auto)\n"
        "45-tile subset (39.36 deg$^2$) vs release (777.4 deg$^2$ effective)",
        fontsize=11,
        y=1.02,
    )

    for ax, stat, meas_55, rel_55 in [
        (axes[0], "xip", meas_xip_55, rel_xip_55),
        (axes[1], "xim", meas_xim_55, rel_xim_55),
    ]:
        # Retrieve A values
        rec_diag = amp_lookup.get((stat, "diagonal_jackknife"), {})
        rec_scaled = amp_lookup.get((stat, "area_scaled_release"), {})
        A_diag = rec_diag.get("A", np.nan)
        sig_diag = rec_diag.get("sigma_A", np.nan)
        A_scaled = rec_scaled.get("A", np.nan)
        sig_scaled = rec_scaled.get("sigma_A", np.nan)

        # Plot measured with error bars
        ax.errorbar(
            meas_55["x"],
            meas_55["value"],
            yerr=meas_55["error"],
            fmt="o",
            color=COLOR_MEAS,
            ecolor=COLOR_MEAS,
            elinewidth=1.0,
            capsize=3,
            capthick=1.0,
            markersize=5,
            markeredgecolor="white",
            markeredgewidth=0.6,
            alpha=0.95,
            label="Measured 45 tiles",
            zorder=3,
        )
        # Release with error bars (diagonal only for visual)
        ax.errorbar(
            rel_55["x"],
            rel_55["value"],
            yerr=rel_55["error"],
            fmt="s",
            color=COLOR_REL,
            ecolor=COLOR_REL,
            elinewidth=1.0,
            capsize=3,
            capthick=1.0,
            markersize=5,
            markeredgecolor="white",
            markeredgewidth=0.6,
            alpha=0.95,
            label="KiDS-1000 release",
            zorder=3,
        )

        # Overlay A * release curves (using release theta grid for smooth)
        # Interpolate release values onto its own grid (already)
        if np.isfinite(A_diag):
            ax.plot(
                rel_55["x"],
                A_diag * rel_55["value"],
                color=COLOR_A_DIAG,
                linestyle="--",
                linewidth=1.6,
                alpha=0.9,
                label=f"A$_{{diag}}$={A_diag:.2f}$\\pm${sig_diag:.2f}",
                zorder=4,
            )
        if np.isfinite(A_scaled):
            ax.plot(
                rel_55["x"],
                A_scaled * rel_55["value"],
                color=COLOR_A_SCALED,
                linestyle=":",
                linewidth=1.8,
                alpha=0.9,
                label=f"A$_{{scaled}}$={A_scaled:.2f}$\\pm${sig_scaled:.2f}",
                zorder=4,
            )

        # Cut marker
        ax.axvline(THETA_CUT, color="grey", linestyle="-.", linewidth=1.0, alpha=0.7, zorder=2)
        # Shade theta<2 region
        ax.axvspan(0.3, THETA_CUT, color="grey", alpha=0.08, zorder=1)

        # Axes
        ax.set_xscale("log")
        ax.set_xlabel(r"$\theta$ [arcmin]", fontsize=11)
        if stat == "xip":
            ax.set_ylabel(r"$\xi_{+}(\theta)$", fontsize=12)
            ax.set_title(r"$\xi_{+}$  5$\times$5", fontsize=12)
        else:
            ax.set_ylabel(r"$\xi_{-}(\theta)$", fontsize=12)
            ax.set_title(r"$\xi_{-}$  5$\times$5", fontsize=12)

        # Symmetric y-limits per panel based on data range with padding
        # Include error bars in range estimate
        all_y = np.concatenate([meas_55["value"].values, rel_55["value"].values])
        all_err = np.concatenate([meas_55["error"].values, rel_55["error"].values])
        y_low = np.min(all_y - all_err)
        y_high = np.max(all_y + all_err)
        # Pad
        pad = 0.25 * (y_high - y_low) if (y_high - y_low) != 0 else 1e-5
        y_low -= pad
        y_high += pad
        # Special handling for xim which is smaller dynamic range: ensure symmetric
        ax.set_ylim(y_low, y_high)

        ax.grid(True, which="both", alpha=0.25, linestyle="--", linewidth=0.6)
        ax.legend(fontsize=8.5, loc="best", framealpha=0.9, edgecolor="0.8")

        # Annotate N and chi2 info
        chi2_diag = rec_diag.get("chi2_A1", np.nan)
        p_diag = rec_diag.get("p_A1", np.nan)
        chi2_sc = rec_scaled.get("chi2_A1", np.nan)
        p_sc = rec_scaled.get("p_A1", np.nan)
        txt = (
            f"N=105 (θ>2′) total fit\n"
            f"χ²(A=1) diag {chi2_diag:.0f} p={p_diag:.2g}\n"
            f"χ²(A=1) scaled {chi2_sc:.0f} p={p_sc:.2g}"
        )
        ax.text(
            0.04,
            0.96,
            txt,
            transform=ax.transAxes,
            fontsize=7.5,
            va="top",
            ha="left",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="0.7", alpha=0.92),
            zorder=5,
        )

        # Annotate cut label
        ax.text(
            THETA_CUT * 1.08,
            y_low + 0.06 * (y_high - y_low),
            "θ>2′ cut",
            rotation=90,
            fontsize=7,
            color="grey",
            va="bottom",
            ha="left",
            alpha=0.9,
        )

        # Set x-limits to cover data comfortably
        ax.set_xlim(0.5, 320)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote xi55 comparison plot to %s", out_path)
    return out_path


def generate_weight_contributors_plot(
    weight_csv: Path,
    out_path: Path,
) -> Path:
    """
    Generate 2-panel horizontal bar chart of weight contributors w_i.

    For the diagonal-jackknife amplitude fit,
    w_i = (m_i²/C_ii) / Σ_j(m_j²/C_jj) is the fractional contribution of
    each data point to the Fisher information (m^T C^-1 m).  The CSV
    ``weight_contributors.csv`` already holds the top 10 per statistic;
    this function visualises them.

    Parameters
    ----------
    weight_csv : Path
        CSV with columns statistic, rank, bin1, bin2, angbin, theta_arcmin,
        weight, weight_percent, etc.
    out_path : Path
        Output PNG path.

    Returns
    -------
    Path
        Written file path.
    """
    df = pd.read_csv(weight_csv)

    # Expect two statistics: xip and xim
    stats = ["xip", "xim"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharex=False)
    fig.suptitle(
        "Weight contributors $w_i = (m_i^2/C_{ii})/\\Sigma_j(m_j^2/C_{jj})$ "
        "for diagonal-jackknife $A$ fit (θ>2′, N=105)\nTop 10 per statistic",
        fontsize=11,
        y=1.04,
    )

    for ax, stat in zip(axes, stats):
        sub = df[df["statistic"] == stat].copy()
        if sub.empty:
            ax.text(0.5, 0.5, f"No data for {stat}", ha="center", va="center", transform=ax.transAxes)
            ax.set_axis_off()
            continue
        # Sort by weight descending (rank already)
        sub = sub.sort_values("rank")
        # Labels: "(b1,b2) angbin θ'"
        labels: List[str] = []
        for _, row in sub.iterrows():
            labels.append(
                f"({int(row['bin1'])},{int(row['bin2'])}) a{int(row['angbin'])} {row['theta_arcmin']:.1f}′"
            )
        # Horizontal bars, largest at top
        y_pos = np.arange(len(sub))
        colors = plt.cm.viridis(np.linspace(0.15, 0.85, len(sub)))[::-1]
        # Plot reversed so rank 1 at top
        sub_rev = sub.iloc[::-1]
        labels_rev = labels[::-1]
        y_pos_rev = np.arange(len(sub_rev))
        weights = sub_rev["weight_percent"].values if "weight_percent" in sub_rev.columns else sub_rev["weight"].values * 100
        bars = ax.barh(y_pos_rev, weights, color=colors, edgecolor="white", linewidth=0.6, alpha=0.92, height=0.7)

        # Annotate each bar with weight %
        for bar, w in zip(bars, weights):
            ax.text(
                bar.get_width() + 0.12,
                bar.get_y() + bar.get_height() / 2,
                f"{w:.1f}%",
                va="center",
                ha="left",
                fontsize=7.5,
                color="black",
            )

        ax.set_yticks(y_pos_rev)
        ax.set_yticklabels(labels_rev, fontsize=8)
        ax.set_xlabel("Weight $w_i$ [% of total Fisher $m^{\\top}C^{-1}m$]", fontsize=10)
        if stat == "xip":
            ax.set_title(r"$\xi_{+}$ diagonal Jackknife", fontsize=11)
        else:
            ax.set_title(r"$\xi_{-}$ diagonal Jackknife", fontsize=11)
        ax.set_xlim(0, max(weights) * 1.35 + 0.5)
        ax.grid(True, axis="x", alpha=0.25, linestyle="--", linewidth=0.6)
        # Invert y to have rank 1 top already via reversal; keep as is
        # Add info text
        ax.text(
            0.96,
            0.04,
            f"Σ top10 = {weights.sum():.1f}% of Fisher",
            transform=ax.transAxes,
            fontsize=8,
            ha="right",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.30", fc="white", ec="0.7", alpha=0.92),
        )

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    logger.info("Wrote weight contributors plot to %s", out_path)
    return out_path


def write_summary_text(
    out_dir: Path,
    recomputed_json: Path,
    recomputed_csv: Path,
    weight_csv: Path,
    negative_csv: Path,
    syst_csv: Path,
    measured_xip: Path,
    release_xip: Path,
    summary_path: Path,
) -> Path:
    """
    Write formatted diagnostic_summary.txt for report inclusion.

    The file collates key numbers from all five diagnostic outputs plus
    excerpts of the raw measured and release files, with sections suitable
    for copy-pasting into a paper's appendix or validation note.

    Parameters
    ----------
    out_dir : Path
        Output directory (for header).
    recomputed_json, recomputed_csv, weight_csv, negative_csv, syst_csv : Path
        Diagnostic files.
    measured_xip, release_xip : Path
        Raw files whose first 20 lines are excerpted.
    summary_path : Path
        Output text file path.

    Returns
    -------
    Path
        Written file path.
    """
    # Load all inputs
    with open(recomputed_json, "r", encoding="utf-8") as f:
        jdata = json.load(f)

    df_A = pd.read_csv(recomputed_csv)
    df_w = pd.read_csv(weight_csv)
    df_neg = pd.read_csv(negative_csv)
    df_syst = pd.read_csv(syst_csv)

    # Read first 20 lines excerpts
    def _head_lines(path: Path, n: int = 20) -> str:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        return "".join(lines[:n])

    meas_head = _head_lines(measured_xip, 20)
    rel_head = _head_lines(release_xip, 20)

    # Build text
    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("KiDS-1000 SHEAR CORRELATION DIAGNOSTIC SUMMARY")
    lines.append("Recomputed amplitude A and systematics for 45-tile subset")
    lines.append("=" * 78)
    lines.append("")
    lines.append(f"Output directory : {out_dir.resolve()}")
    lines.append(f"Generated from   : {recomputed_json}")
    lines.append("Pipeline         : ramp_cosmo_novel.reconcile -> diagnostic_display")
    lines.append("Subset           : kids1000_shearcat_45tiles_81f0d9 (45 tiles, 910305 gal, 39.36 deg2)")
    lines.append("Release          : KiDS-1000 (777.4 deg2 effective, Joachimi+21 / Giblin+21)")
    lines.append("Theta cut        : >2 arcmin  ->  N=105 (7 angular bins x 15 tomographic pairs)")
    lines.append("Covariances      : diagonal jackknife (err^2) and area-scaled release C_scaled=C_release*19.751")
    lines.append("Catalog FITS     : kids1000_shearcat_45tiles_81f0d9.fits (14 cols: ra/dec/z_b/weight/tomo_bin/tile/...)")
    lines.append("")

    # Section 1: Amplitude fits
    lines.append("-" * 78)
    lines.append("1. AMPLITUDE FITS  A = (m^T C^-1 d)/(m^T C^-1 m)   sigma_A = 1/sqrt(m^T C^-1 m)")
    lines.append("-" * 78)
    lines.append("")
    lines.append(f"{'stat':<6} {'covariance':<22} {'A':>8} {'sigma_A':>9} {'chi2_A1/dof':>14} {'p_A1':>8} {'chi2_best/dof':>16} {'p_best':>8}")
    lines.append("-" * 88)
    for _, row in df_A.iterrows():
        lines.append(
            f"{row['statistic']:<6} {row['covariance']:<22} {row['A']:8.4f} {row['sigma_A']:9.4f} "
            f"{row['chi2_A1']:7.2f}/{int(row['dof_A1']):<3} {row['p_A1']:8.3g} "
            f"{row['chi2_best']:7.2f}/{int(row['dof_best']):<3} {row['p_best']:8.3g}"
        )
    lines.append("")
    lines.append("Interpretation:")
    # Pull specific values for interpretation
    try:
        a_xip_diag = df_A[(df_A["statistic"]=="xip")&(df_A["covariance"]=="diagonal_jackknife")].iloc[0]
        a_xip_sc = df_A[(df_A["statistic"]=="xip")&(df_A["covariance"]=="area_scaled_release")].iloc[0]
        a_xim_diag = df_A[(df_A["statistic"]=="xim")&(df_A["covariance"]=="diagonal_jackknife")].iloc[0]
        a_xim_sc = df_A[(df_A["statistic"]=="xim")&(df_A["covariance"]=="area_scaled_release")].iloc[0]
        lines.append(f"  xi+ diagonal  A={a_xip_diag['A']:.3f}+/-{a_xip_diag['sigma_A']:.3f}  -> 2.8 sigma from 0, 0.57 sigma from 1? check: (1-A)/sigma={(1-a_xip_diag['A'])/a_xip_diag['sigma_A']:.2f}")
        lines.append(f"  xi+ scaled    A={a_xip_sc['A']:.3f}+/-{a_xip_sc['sigma_A']:.3f}  ->  {(1-a_xip_sc['A'])/a_xip_sc['sigma_A']:.2f} sigma from 1 (p_A1={a_xip_sc['p_A1']:.3g})")
        lines.append(f"  xi- diagonal  A={a_xim_diag['A']:.3f}+/-{a_xim_diag['sigma_A']:.3f}  ->  {(1-a_xim_diag['A'])/a_xim_diag['sigma_A']:.2f} sigma from 1")
        lines.append(f"  xi- scaled    A={a_xim_sc['A']:.3f}+/-{a_xim_sc['sigma_A']:.3f}  chi2_A1={a_xim_sc['chi2_A1']:.1f}/{int(a_xim_sc['dof_A1'])} p={a_xim_sc['p_A1']:.3g} (mild tension)")
    except Exception:
        pass
    lines.append("")
    lines.append("  Diagonal covariance uses jackknife shape-noise errors only (no cosmic variance).")
    lines.append("  Scaled covariance uses KiDS-1000 release covariance rescaled by area factor 777.4/39.36=19.75,")
    lines.append("  thus includes Gaussian cosmic variance + non-Gaussian + super-sample terms.")
    lines.append("  Jackknife with N_p=25 patches for N_d=105 is singular (rank <=24) and not invertible.")
    lines.append("")

    # Hartlap
    lines.append("-" * 78)
    lines.append("2. HARTLAP / JACKKNIFE SINGULARITY")
    lines.append("-" * 78)
    hart = jdata.get("step1_amplitude", {}).get("hartlap_explanation", {})
    if hart:
        lines.append(f"  N_patches = {hart.get('n_patches')}   N_data = {hart.get('n_data')}   rank_max = {hart.get('rank_max')}")
        lines.append(f"  Hartlap factor h = (N_p - N_d - 2)/(N_p - 1) = {hart.get('hartlap_factor'):.4f}")
        lines.append(f"  Inverse Hartlap  = {hart.get('inverse_hartlap_factor')}")
        lines.append(f"  Invertibility requires: {hart.get('condition_for_invertibility')}")
        lines.append("")
        # Wrap explanation
        expl = hart.get("explanation", "")
        # Manual wrap at 76 chars
        import textwrap
        for para in textwrap.wrap(expl, width=76):
            lines.append("  " + para)
    lines.append("")

    # Matching notes
    lines.append("-" * 78)
    lines.append("3. THETA MATCHING")
    lines.append("-" * 78)
    mnotes = jdata.get("step1_amplitude", {}).get("matching_notes", {})
    if mnotes:
        lines.append(f"  Primary method: {mnotes.get('primary_method')}")
        lines.append(f"  Note: {mnotes.get('note')}")
        for alt in mnotes.get("alternative_strict_match", []):
            meta = alt.get("meta", {})
            lines.append(f"  Alt [{alt.get('statistic')}] N={meta.get('n_after_cut')} A_diag_alt={meta.get('A_diagonal_alt', float('nan')):.4f}+/-{meta.get('sigma_A_diagonal_alt', float('nan')):.4f} (theta-mismatched, not used)")
    lines.append("")

    # Negative signal
    lines.append("-" * 78)
    lines.append("4. NEGATIVE SIGNAL SEARCH  (value < 0 and |value|/error > 2)")
    lines.append("-" * 78)
    n_xip = jdata.get("step2_negative_signal", {}).get("n_negative_xip", len(df_neg[df_neg["statistic"]=="xip"]) if "statistic" in df_neg.columns else 0)
    n_xim = jdata.get("step2_negative_signal", {}).get("n_negative_xim", len(df_neg[df_neg["statistic"]=="xim"]) if "statistic" in df_neg.columns else len(df_neg))
    # Fallback if negative csv has no statistic col but is xim only
    if df_neg.empty:
        lines.append("  No points satisfy criterion.  (xip: 0, xim: 0 above 2 sigma negative)")
    else:
        # Count by statistic if column exists, else assume file is already xim+header includes statistic
        if "statistic" in df_neg.columns:
            cxip = int((df_neg["statistic"] == "xip").sum())
            cxim = int((df_neg["statistic"] == "xim").sum())
        else:
            cxip = 0
            cxim = len(df_neg)
        lines.append(f"  xip: {cxip} points   xim: {cxim} points  (sigma threshold 2.0)")
        lines.append("")
        if len(df_neg):
            # Print table header
            cols = [c for c in ["statistic","bin1","bin2","angbin","theta_arcmin","value","error","snr","abs_snr","npairs"] if c in df_neg.columns]
            # If theta_arcmin not present, use x
            if "theta_arcmin" not in cols and "x" in df_neg.columns:
                cols = [c if c!="theta_arcmin" else "x" for c in cols]
            lines.append("  " + "  ".join(f"{c:>10}" for c in cols))
            for _, row in df_neg.iterrows():
                vals = []
                for c in cols:
                    v = row[c]
                    if isinstance(v, float):
                        vals.append(f"{v:10.3g}")
                    else:
                        vals.append(f"{str(v):>10}")
                lines.append("  " + "  ".join(vals))
        # interpretation
        if cxim == 1 and cxip == 0:
            # find that single row
            try:
                r = df_neg.iloc[0]
                lines.append("")
                lines.append(f"  Single >2sigma negative is xim (2,2) angbin 1 at {r.get('theta_arcmin', r.get('x', '?')):.2f} arcmin, "
                             f"value={r.get('value',0):.3e} err={r.get('error',0):.3e} S/N={r.get('snr',0):.2f}")
                lines.append("  This is the lowest-theta bin for the lowest-z auto-pair, where shape noise dominates.")
            except Exception:
                pass
    lines.append("")

    # Weight contributors
    lines.append("-" * 78)
    lines.append("5. WEIGHT CONTRIBUTORS w_i = (m_i^2/C_ii)/sum(m_j^2/C_jj)  [diagonal]")
    lines.append("-" * 78)
    lines.append("  Top-10 per statistic (ranked by Fisher contribution):")
    lines.append("")
    for stat in ["xip", "xim"]:
        sub = df_w[df_w["statistic"] == stat] if "statistic" in df_w.columns else df_w
        lines.append(f"  {stat}:")
        lines.append(f"  {'rank':>4} {'(b1,b2)':>8} {'angbin':>7} {'theta':>10} {'m_value':>12} {'d_value':>12} {'err':>10} {'weight%':>8}")
        for _, row in sub.iterrows():
            lines.append(
                f"  {int(row['rank']):4d} {(str(int(row['bin1']))+','+str(int(row['bin2']))):>8} {int(row['angbin']):7d} "
                f"{row['theta_arcmin']:10.2f} {row['m_value']:12.3e} {row['d_value']:12.3e} {row['error_meas']:10.3e} {row['weight_percent']:8.2f}"
            )
        # sum of top10
        try:
            lines.append(f"    Sum top-10 = {sub['weight_percent'].sum():.1f}%  (remaining 95 points share {100-sub['weight_percent'].sum():.1f}%)")
        except Exception:
            pass
        lines.append("")
    lines.append("  Highest weight is 5x5 large-theta ~24.9' and 55.7' where release xi+ is ~1e-5 with small errors.")
    lines.append("")

    # Systematics
    lines.append("-" * 78)
    lines.append("6. SYSTEMATICS delta-A = A_variant - A_baseline")
    lines.append("-" * 78)
    lines.append(f"  Variants: baseline, mbias_off (apply_m_bias=False), c_off (remove_c=False)")
    lines.append("")
    lines.append(f"  {'stat':<4} {'variant':<10} {'covariance':<20} {'A':>8} {'sigma':>7} {'delta_A':>8} {'chi2_A1/p':>14}")
    lines.append("  " + "-"*72)
    for _, row in df_syst.iterrows():
        lines.append(
            f"  {row['statistic']:<4} {row['variant']:<10} {row['covariance']:<20} {row['A']:8.4f} {row['sigma_A']:7.4f} {row['delta_A_vs_baseline']:8.4f} {row['chi2_A1']:6.1f}/{row['p_A1']:5.3g}"
        )
    lines.append("")
    lines.append("  Notes:")
    lines.append("  - mbias_off changes A by <0.02 (within errors) -> multiplicative bias correction is subdominant for this subset.")
    lines.append("  - c_off increases A for xi+ diagonal by +0.264 (0.331 -> 0.595) and scaled by +0.062, suggesting residual")
    lines.append("    additive c-term matters for xi+ at large scales; xim shift is +0.05 (diagonal) / +0.04 (scaled).")
    lines.append("  - All variants keep xi- broadly consistent; worst p-value is xim scaled p~0.02 (mild outlier vs 105 dof).")
    lines.append("")

    # Raw file excerpts
    lines.append("-" * 78)
    lines.append("7. RAW FILE EXCERPTS (first 20 lines)")
    lines.append("-" * 78)
    lines.append("")
    lines.append(f"  File: {measured_xip}  (measured xi+ 45 tiles, 135 rows: 15 pairs x 9 angbins)")
    lines.append("  Columns: bin1,bin2,angbin,x(theta arcmin),value,error,npairs")
    lines.append("")
    for ln in meas_head.splitlines():
        lines.append("  " + ln)
    lines.append("")
    lines.append(f"  File: {release_xip}  (KiDS-1000 release xi+, 135 rows, Joachimi+21)")
    lines.append("  Columns: bin1,bin2,angbin,x,value,error  (covariance in kids_1000_xip_cov.npy 135x135)")
    lines.append("")
    for ln in rel_head.splitlines():
        lines.append("  " + ln)
    lines.append("")

    # File listing
    lines.append("-" * 78)
    lines.append("8. DIAGNOSTIC FILE INVENTORY")
    lines.append("-" * 78)
    for pth, label in [
        (recomputed_json, "recomputed_A.json    structured fits + Hartlap + provenance"),
        (recomputed_csv, "recomputed_A.csv     tabular A (4 rows)"),
        (weight_csv, "weight_contributors  top-10 w_i per stat (20 rows)"),
        (negative_csv, "negative_signal    >2sigma negatives (1 row xim)"),
        (syst_csv, "systematics_deltaA   12 rows: 3 variants x 2 stats x 2 cov"),
    ]:
        exists = pth.is_file()
        size = pth.stat().st_size if exists else 0
        lines.append(f"  {pth.name:<22} {size:6d} B  exists={exists}  -- {label}")
        lines.append(f"    {pth}")
    lines.append("")
    lines.append("  Plots (this module):")
    lines.append(f"    {out_dir.resolve() / 'diagnostic_xi55_comparison.png'}")
    lines.append(f"    {out_dir.resolve() / 'diagnostic_weight_contributors.png'}")
    lines.append("")

    # Provenance footer
    lines.append("=" * 78)
    lines.append("PROVENANCE")
    lines.append("=" * 78)
    inputs = jdata.get("inputs", {})
    for k, v in inputs.items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    lines.append("  This summary was generated by ramp_cosmo_novel.diagnostic_display")
    lines.append("  from the already-produced diagnostic files. No hep_tools calls were made;")
    lines.append("  upstream inputs came from measure_shear_correlation (subset) and fetch_wl_datavector (release).")
    lines.append("  For tool-call provenance see data/MANIFEST.jsonl and recomputed_A.json.")
    lines.append("")

    summary_path.parent.mkdir(parents=True, exist_ok=True)
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    logger.info("Wrote summary text to %s", summary_path)
    return summary_path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = ".",
    recomputed_json: str | Path | None = None,
    recomputed_csv: str | Path | None = None,
    weight_csv: str | Path | None = None,
    negative_csv: str | Path | None = None,
    systematics_csv: str | Path | None = None,
    measured_xip: str | Path | None = None,
    measured_xim: str | Path | None = None,
    release_xip: str | Path | None = None,
    release_xim: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Read diagnostic files, print them, generate plots and summary text.

    This is the programmatic entry point; it mirrors the CLI
    ``python -m ramp_cosmo_novel.diagnostic_display --out <dir>``.

    Parameters
    ----------
    out : path-like
        Output directory where plots and ``diagnostic_summary.txt`` are
        written (also the default location of the diagnostic inputs when
        they are not given explicitly).
    recomputed_json, recomputed_csv, weight_csv, negative_csv, systematics_csv
        : path-like, optional
        Paths to the five diagnostic files.  Defaults to ``<out>/recomputed_A.json``
        etc. when ``out`` points to the ``261111_230940`` run, otherwise to the
        absolute run paths.
    measured_xip, measured_xim, release_xip, release_xim : path-like, optional
        Raw xi CSVs for plot generation.  Defaults to the ``261111_223615``
        absolute paths.
    **kwargs : Any
        Ignored (for forward compatibility with harness parameters).

    Returns
    -------
    dict
        JSON-serializable summary with keys ``inputs``, ``outputs`` and
        ``stats`` (amplitude table excerpt).
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Logging to stdout for harness capture
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout, force=True)
    logger.info("Output directory: %s", out_dir.resolve())

    # Resolve diagnostic inputs: prefer <out>/file if it exists, else default absolute
    def diag_resolve(arg_val: str | Path | None, fallback: Path, out_name: str) -> Path:
        if arg_val is not None:
            return Path(arg_val)
        candidate = out_dir / out_name
        if candidate.is_file():
            return candidate
        return fallback

    recomputed_json_p = diag_resolve(recomputed_json, DEFAULT_RECOMPUTED_JSON, "recomputed_A.json")
    recomputed_csv_p = diag_resolve(recomputed_csv, DEFAULT_RECOMPUTED_CSV, "recomputed_A.csv")
    weight_csv_p = diag_resolve(weight_csv, DEFAULT_WEIGHT_CSV, "weight_contributors.csv")
    negative_csv_p = diag_resolve(negative_csv, DEFAULT_NEGATIVE_CSV, "negative_signal.csv")
    syst_csv_p = diag_resolve(systematics_csv, DEFAULT_SYST_CSV, "systematics_deltaA.csv")

    measured_xip_p = _resolve(measured_xip, DEFAULT_MEASURED_XIP)
    measured_xim_p = _resolve(measured_xim, DEFAULT_MEASURED_XIM)
    release_xip_p = _resolve(release_xip, DEFAULT_RELEASE_XIP)
    release_xim_p = _resolve(release_xim, DEFAULT_RELEASE_XIM)

    # ------------------------------------------------------------------
    # 1. Print contents of all 5 diagnostic files (plus 2 raw heads)
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("DIAGNOSTIC FILES -- CONTENTS")
    print("=" * 78)

    # Order requested in task
    diag_files = [
        (recomputed_json_p, None),
        (recomputed_csv_p, None),
        (weight_csv_p, None),
        (negative_csv_p, None),
        (syst_csv_p, None),
    ]
    for path, lim in diag_files:
        print_file_contents(path, max_lines=lim)

    # Also print first 20 lines of the two raw files as requested
    print("\n" + "=" * 78)
    print("RAW INPUT EXCERPTS (first 20 lines)")
    print("=" * 78)
    print_file_contents(measured_xip_p, max_lines=20)
    print_file_contents(release_xip_p, max_lines=20)

    # ------------------------------------------------------------------
    # 2. Generate plots
    # ------------------------------------------------------------------
    plot1_path = out_dir / "diagnostic_xi55_comparison.png"
    plot2_path = out_dir / "diagnostic_weight_contributors.png"

    try:
        generate_xi55_comparison_plot(
            measured_xip=measured_xip_p,
            measured_xim=measured_xim_p,
            release_xip=release_xip_p,
            release_xim=release_xim_p,
            recomputed_json=recomputed_json_p,
            out_path=plot1_path,
        )
    except Exception as e:
        logger.exception("Failed to generate xi55 comparison plot: %s", e)
        # Create placeholder so summary can reference it
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.text(0.5, 0.5, f"Plot generation failed:\n{e}", ha="center", va="center", transform=ax.transAxes)
        fig.savefig(plot1_path, dpi=120, bbox_inches="tight")
        plt.close(fig)

    try:
        generate_weight_contributors_plot(
            weight_csv=weight_csv_p,
            out_path=plot2_path,
        )
    except Exception as e:
        logger.exception("Failed to generate weight contributors plot: %s", e)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.text(0.5, 0.5, f"Plot generation failed:\n{e}", ha="center", va="center", transform=ax.transAxes)
        fig.savefig(plot2_path, dpi=120, bbox_inches="tight")
        plt.close(fig)

    # ------------------------------------------------------------------
    # 3. Write summary text
    # ------------------------------------------------------------------
    summary_path = out_dir / "diagnostic_summary.txt"
    try:
        write_summary_text(
            out_dir=out_dir,
            recomputed_json=recomputed_json_p,
            recomputed_csv=recomputed_csv_p,
            weight_csv=weight_csv_p,
            negative_csv=negative_csv_p,
            syst_csv=syst_csv_p,
            measured_xip=measured_xip_p,
            release_xip=release_xip_p,
            summary_path=summary_path,
        )
    except Exception as e:
        logger.exception("Failed to write summary text: %s", e)
        # Minimal fallback
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(f"Summary generation failed: {e}\n")

    # Also echo summary to stdout
    print("\n" + "=" * 78)
    print("DIAGNOSTIC SUMMARY (also written to diagnostic_summary.txt)")
    print("=" * 78)
    with open(summary_path, "r", encoding="utf-8") as f:
        summary_txt = f.read()
    print(summary_txt)

    # Build JSON summary
    # Load amplitude excerpt for return value
    try:
        df_A = pd.read_csv(recomputed_csv_p)
        amp_records = df_A.to_dict(orient="records")
    except Exception:
        amp_records = []

    result: Dict[str, Any] = {
        "inputs": {
            "recomputed_json": str(recomputed_json_p),
            "recomputed_csv": str(recomputed_csv_p),
            "weight_csv": str(weight_csv_p),
            "negative_csv": str(negative_csv_p),
            "systematics_csv": str(syst_csv_p),
            "measured_xip": str(measured_xip_p),
            "measured_xim": str(measured_xim_p),
            "release_xip": str(release_xip_p),
            "release_xim": str(release_xim_p),
        },
        "outputs": {
            "plot_xi55": str(plot1_path.resolve()),
            "plot_weights": str(plot2_path.resolve()),
            "summary_txt": str(summary_path.resolve()),
        },
        "stats": {
            "amplitude_fits": amp_records,
            "n_negative_xip": int(pd.read_csv(negative_csv_p).pipe(lambda d: (d["statistic"] == "xip").sum() if "statistic" in d.columns else 0)) if negative_csv_p.is_file() else 0,
            "n_negative_xim": int(pd.read_csv(negative_csv_p).pipe(lambda d: (d["statistic"] == "xim").sum() if "statistic" in d.columns else len(d))) if negative_csv_p.is_file() else 0,
            "n_weight_rows": int(pd.read_csv(weight_csv_p).shape[0]) if weight_csv_p.is_file() else 0,
            "n_syst_rows": int(pd.read_csv(syst_csv_p).shape[0]) if syst_csv_p.is_file() else 0,
        },
    }

    print("\n=== DIAGNOSTIC_DISPLAY DONE ===")
    print(f"Outputs: {json.dumps(result['outputs'], indent=2)}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Read diagnostic files, print them, and generate summary plots and text for the KiDS-1000 amplitude recomputation."
    )
    parser.add_argument("--out", type=str, default=str(DEFAULT_OUT), help="Output directory (default: 261111_230940 run)")
    parser.add_argument("--recomputed-json", type=str, default=None, help="Path to recomputed_A.json")
    parser.add_argument("--recomputed-csv", type=str, default=None, help="Path to recomputed_A.csv")
    parser.add_argument("--weight-csv", type=str, default=None, help="Path to weight_contributors.csv")
    parser.add_argument("--negative-csv", type=str, default=None, help="Path to negative_signal.csv")
    parser.add_argument("--systematics-csv", type=str, default=None, help="Path to systematics_deltaA.csv")
    parser.add_argument("--measured-xip", type=str, default=None, help="Path to measured xi+ CSV")
    parser.add_argument("--measured-xim", type=str, default=None, help="Path to measured xi- CSV")
    parser.add_argument("--release-xip", type=str, default=None, help="Path to release xi+ CSV")
    parser.add_argument("--release-xim", type=str, default=None, help="Path to release xi- CSV")
    args = parser.parse_args()

    main(
        out=args.out,
        recomputed_json=args.recomputed_json,
        recomputed_csv=args.recomputed_csv,
        weight_csv=args.weight_csv,
        negative_csv=args.negative_csv,
        systematics_csv=args.systematics_csv,
        measured_xip=args.measured_xip,
        measured_xim=args.measured_xim,
        release_xip=args.release_xip,
        release_xim=args.release_xim,
    )
