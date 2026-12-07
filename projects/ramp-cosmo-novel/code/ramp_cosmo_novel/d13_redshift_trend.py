"""
Redshift trend fit ratio(z)=r0*(1+z)^beta with intrinsic scatter.

Fits log-normal intrinsic scatter model for SPTxPSZ2 (81) and ACTxPSZ2 (386)
cross-matches, full and significance-cut samples.

Model
-----
``ratio = M500_b / M500_a`` where ``a`` = Planck PSZ2 and ``b`` = SPT-SZ or ACT DR6.
``ln(ratio) = ln(r0) + beta * ln(1+z)`` with intrinsic log-scatter ``sigma_ln``::

    lnL = sum -0.5*((ln_ratio - mu)^2/(sigma_ln^2+sigma_meas^2)
                    + log(2*pi*(sigma_ln^2+sigma_meas^2)))

Measurement error ``sigma_meas`` is fractional mass error combined in quadrature::

    sigma_frac_a = 0.5*(err_lo_a+err_hi_a)/M500_a
    sigma_frac_b = 0.5*(err_lo_b+err_hi_b)/M500_b
    sigma_meas   = sqrt(sigma_frac_a^2 + sigma_frac_b^2)

Fits are performed for four samples: SPT full (N=81), SPT cut (snr_a>7 & snr_b>7),
ACT full (N=386), ACT cut (snr_a>7 & snr_b>7).  Errors from 500 bootstrap
resamples.

Binned medians are computed vs redshift (edges [0,0.2,0.4,0.6,1.2]) and vs
significance (PSZ2 q bins [4.5,6,7,8,15], SPT xi/ACT SNR bins [4.5,5,7,9,25])
with bootstrap errors on the median.

Inputs
------
- ``xmatch_planck_psz2__spt-sz.csv`` (81 rows) -- from
  ``hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=spt_sz,
  radius_arcmin=3, max_dz=0.1)`` -- columns M500_a/b, M500_err_lo/hi_a/b,
  z_a/b, snr_a/b, mass_ratio=M500_b/M500_a
- ``xmatch_planck_psz2__act_dr6.csv`` (386 rows) -- same with ACT DR6
  ``hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=act_dr6)``

Both files are cached in ``data/`` (see ``data/MANIFEST.jsonl``) and also
present in ``runs/261111_225511``.  With ``--fetch`` the module recreates
them via ``hep_tools`` into ``data/cache``.

Outputs (to ``--out`` with prefix ``d13_``)
--------------------------------------------
- ``d13_summary_table.csv`` -- fit results (r0, beta, sigma_ln + errors)
- ``d13_summary.txt`` -- human-readable report with trend-persistence statement
- ``d13_fit_results.json`` -- machine-readable full results + binned medians
- ``d13_binned_z.csv`` -- median ratio vs z per bin
- ``d13_binned_significance.csv`` -- median ratio vs PSZ2 q and vs SPT/ACT SNR
- ``d13_ratio_vs_z_spt.png`` -- SPT ratio vs z with binned medians and best-fit
- ``d13_ratio_vs_z_act.png`` -- ACT ratio vs z
- ``d13_ratio_vs_significance.png`` -- 2-panel significance dependence

How to run
----------
::

    pip install -e .
    python -m ramp_cosmo_novel.d13_redshift_trend --out /tmp/out
    python -m ramp_cosmo_novel.d13_redshift_trend --out /path/to/run --spt-csv /path/to/xmatch_spt.csv --act-csv /path/to/xmatch_act.csv
    python -m ramp_cosmo_novel.d13_redshift_trend --out /tmp/out --fetch

Data provenance
---------------
- SPT cross-match: ``crossmatch_catalogs-d118864fb440fa6c.json``/``e7e8ee25127b8c78.json``
  (tc-261111_2-w1-d-10-54 / 55) -- 81 SPT-SZ x 1653 PSZ2 within 3' and |dz|/(1+z)<0.1,
  median Planck/SPT =0.827 => SPT/Planck ~1.21; 386 ACT DR6 x 1653 PSZ2,
  median Planck/ACT =0.798 => ACT/Planck ~1.25.
- Catalogs: ``fetch_cluster_catalog`` for psz2, spt_sz, act_dr6 (see MANIFEST).
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize

# Constants
Z_BINS = np.array([0.0, 0.2, 0.4, 0.6, 1.2])
PSZ2_Q_BINS = np.array([4.5, 6.0, 7.0, 8.0, 15.0])
EXT_SNR_BINS = np.array([4.5, 5.0, 7.0, 9.0, 25.0])
N_BOOTSTRAP = 500
RANDOM_SEED = 42
SNR_CUT = 7.0

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _package_root() -> Path:
    """Return package root (one above ramp_cosmo_novel)."""
    return Path(__file__).resolve().parents[1]


def _locate_inputs(
    spt_csv: str | Path | None,
    act_csv: str | Path | None,
    out_dir: Path,
) -> Tuple[Path, Path]:
    """Locate SPT and ACT cross-match CSVs.

    Priority: explicit arg > out_dir/xmatch* > package_root/data/ > runs dir.
    """
    pkg = _package_root()
    candidates_spt = []
    candidates_act = []
    if spt_csv is not None:
        candidates_spt.append(Path(spt_csv))
    if act_csv is not None:
        candidates_act.append(Path(act_csv))
    # out_dir may be the runs directory itself
    candidates_spt.extend(
        [
            out_dir / "xmatch_planck_psz2__spt-sz.csv",
            out_dir / "xmatch_planck_psz2__spt_sz.csv",
            pkg / "data" / "xmatch_planck_psz2__spt-sz.csv",
            Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/xmatch_planck_psz2__spt-sz.csv"),
        ]
    )
    candidates_act.extend(
        [
            out_dir / "xmatch_planck_psz2__act_dr6.csv",
            pkg / "data" / "xmatch_planck_psz2__act_dr6.csv",
            Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/xmatch_planck_psz2__act_dr6.csv"),
        ]
    )
    spt_path = next((p for p in candidates_spt if p.is_file()), None)
    act_path = next((p for p in candidates_act if p.is_file()), None)
    if spt_path is None:
        raise FileNotFoundError(f"SPT cross-match CSV not found. Tried: {candidates_spt}")
    if act_path is None:
        raise FileNotFoundError(f"ACT cross-match CSV not found. Tried: {candidates_act}")
    return spt_path, act_path


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Add ratio, z, ln_ratio, sigma_meas columns.

    Parameters
    ----------
    df : DataFrame
        Raw cross-match table with M500_a/b etc.

    Returns
    -------
    DataFrame
        Copy with added columns: ratio, z, ln_ratio, sigma_meas, ln1pz
    """
    out = df.copy()
    out["ratio"] = out["M500_b"] / out["M500_a"]
    out["z"] = out["z_a"]
    out["ln_ratio"] = np.log(out["ratio"])
    # fractional errors
    sigma_a = 0.5 * (out["M500_err_lo_a"] + out["M500_err_hi_a"]) / out["M500_a"]
    sigma_b = 0.5 * (out["M500_err_lo_b"] + out["M500_err_hi_b"]) / out["M500_b"]
    out["sigma_meas"] = np.sqrt(sigma_a**2 + sigma_b**2)
    out["ln1pz"] = np.log1p(out["z"])
    # ratio error for plotting (approx sigma_meas * ratio)
    out["ratio_err"] = out["ratio"] * out["sigma_meas"]
    return out


def neg_log_likelihood(
    theta: np.ndarray, ln_ratio: np.ndarray, sigma_meas: np.ndarray, ln1pz: np.ndarray
) -> float:
    """Negative log-likelihood for log-ratio model.

    Parameters
    ----------
    theta : array [ln_r0, beta, sigma_ln]
    ln_ratio : observed ln(ratio)
    sigma_meas : measurement scatter per object
    ln1pz : ln(1+z)

    Returns
    -------
    float
        -lnL
    """
    ln_r0, beta, sigma_ln = theta
    if sigma_ln <= 0:
        return 1e12
    mu = ln_r0 + beta * ln1pz
    var = sigma_ln**2 + sigma_meas**2
    # guard against non-positive var
    if np.any(var <= 0):
        return 1e12
    resid2 = (ln_ratio - mu) ** 2
    nll = 0.5 * np.sum(resid2 / var + np.log(2 * np.pi * var))
    return float(nll)


def fit_mle(
    df: pd.DataFrame,
    n_bootstrap: int = N_BOOTSTRAP,
    random_state: int = RANDOM_SEED,
) -> Dict:
    """MLE fit ln_ratio = ln(r0)+beta*ln(1+z) with intrinsic scatter.

    Parameters
    ----------
    df : DataFrame with ln_ratio, sigma_meas, ln1pz
    n_bootstrap : number of bootstrap resamples
    random_state : RNG seed

    Returns
    -------
    dict
        Fitted parameters, bootstrap errors, significance.
    """
    ln_ratio = df["ln_ratio"].values
    sigma_meas = df["sigma_meas"].values
    ln1pz = df["ln1pz"].values
    n = len(df)

    # initial guess
    ln_r0_0 = np.median(ln_ratio)
    beta_0 = 0.0
    sigma_ln_0 = 0.25
    x0 = np.array([ln_r0_0, beta_0, sigma_ln_0])

    bounds = [(None, None), (-5.0, 5.0), (1e-4, 2.0)]

    res = minimize(
        neg_log_likelihood,
        x0,
        args=(ln_ratio, sigma_meas, ln1pz),
        method="L-BFGS-B",
        bounds=bounds,
        options={"maxiter": 5000},
    )
    if not res.success:
        log.warning("MLE did not converge: %s", res.message)
    ln_r0_hat, beta_hat, sigma_ln_hat = res.x
    r0_hat = float(np.exp(ln_r0_hat))
    nll_hat = float(res.fun)

    # bootstrap
    rng = np.random.default_rng(random_state)
    boot_params = []
    for i in range(n_bootstrap):
        idx = rng.integers(0, n, size=n)
        lnr_b = ln_ratio[idx]
        sig_b = sigma_meas[idx]
        ln1pz_b = ln1pz[idx]
        # re-optimize from same start but with perturbed start occasionally
        # use previous optimum as start for speed
        try:
            res_b = minimize(
                neg_log_likelihood,
                res.x,
                args=(lnr_b, sig_b, ln1pz_b),
                method="L-BFGS-B",
                bounds=bounds,
                options={"maxiter": 2000},
            )
            if res_b.success:
                boot_params.append(res_b.x)
            else:
                # try from x0
                res_b2 = minimize(
                    neg_log_likelihood,
                    x0,
                    args=(lnr_b, sig_b, ln1pz_b),
                    method="L-BFGS-B",
                    bounds=bounds,
                    options={"maxiter": 2000},
                )
                if res_b2.success:
                    boot_params.append(res_b2.x)
        except Exception:
            continue
    boot_params = np.array(boot_params)
    if len(boot_params) > 10:
        ln_r0_boot = boot_params[:, 0]
        beta_boot = boot_params[:, 1]
        sigma_ln_boot = boot_params[:, 2]
        # r0 in linear space for error propagation
        r0_boot = np.exp(ln_r0_boot)
        # errors as std and percentiles
        ln_r0_err = float(np.std(ln_r0_boot, ddof=1))
        beta_err = float(np.std(beta_boot, ddof=1))
        sigma_ln_err = float(np.std(sigma_ln_boot, ddof=1))
        r0_err = float(np.std(r0_boot, ddof=1))
        # 16/84 for asymmetric
        r0_lo, r0_med, r0_hi = np.percentile(r0_boot, [16, 50, 84])
        beta_lo, beta_med, beta_hi = np.percentile(beta_boot, [16, 50, 84])
        sigma_lo, sigma_med, sigma_hi = np.percentile(sigma_ln_boot, [16, 50, 84])
    else:
        ln_r0_err = beta_err = sigma_ln_err = r0_err = np.nan
        r0_lo = r0_hi = beta_lo = beta_hi = sigma_lo = sigma_hi = np.nan
        r0_med = r0_hat
        beta_med = beta_hat
        sigma_med = sigma_ln_hat
        boot_params = np.array([])

    beta_significance = float(beta_hat / beta_err) if beta_err and beta_err > 0 else np.nan

    return {
        "n": int(n),
        "ln_r0": float(ln_r0_hat),
        "r0": float(r0_hat),
        "beta": float(beta_hat),
        "sigma_ln": float(sigma_ln_hat),
        "nll": float(nll_hat),
        "ln_r0_err": float(ln_r0_err) if np.isfinite(ln_r0_err) else None,
        "r0_err": float(r0_err) if np.isfinite(r0_err) else None,
        "beta_err": float(beta_err) if np.isfinite(beta_err) else None,
        "sigma_ln_err": float(sigma_ln_err) if np.isfinite(sigma_ln_err) else None,
        "beta_significance": float(beta_significance) if np.isfinite(beta_significance) else None,
        "r0_p16": float(r0_lo) if np.isfinite(r0_lo) else None,
        "r0_p84": float(r0_hi) if np.isfinite(r0_hi) else None,
        "r0_median_boot": float(r0_med) if np.isfinite(r0_med) else None,
        "beta_p16": float(beta_lo) if np.isfinite(beta_lo) else None,
        "beta_p84": float(beta_hi) if np.isfinite(beta_hi) else None,
        "sigma_ln_p16": float(sigma_lo) if np.isfinite(sigma_lo) else None,
        "sigma_ln_p84": float(sigma_hi) if np.isfinite(sigma_hi) else None,
        "success": bool(res.success),
        "message": res.message,
        "n_bootstrap_used": int(len(boot_params)),
    }


def binned_median_ratio(
    df: pd.DataFrame,
    bin_edges: np.ndarray,
    col: str,
    n_bootstrap: int = N_BOOTSTRAP,
    random_state: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Compute median ratio per bin with bootstrap errors.

    Parameters
    ----------
    df : DataFrame with ratio and col
    bin_edges : bin edges
    col : column to bin on (z or snr_a/b)
    n_bootstrap : bootstrap resamples per bin

    Returns
    -------
    DataFrame
        One row per bin with median, error, count.
    """
    rng = np.random.default_rng(random_state)
    rows = []
    for i in range(len(bin_edges) - 1):
        lo, hi = bin_edges[i], bin_edges[i + 1]
        # last bin inclusive upper
        if i == len(bin_edges) - 2:
            mask = (df[col] >= lo) & (df[col] <= hi)
        else:
            mask = (df[col] >= lo) & (df[col] < hi)
        sub = df.loc[mask, "ratio"]
        n = int(mask.sum())
        bin_center = float(0.5 * (lo + hi))
        # for z bins with non-uniform last bin, use median z or bin center
        # provide both
        if n == 0:
            rows.append(
                {
                    "bin_lo": float(lo),
                    "bin_hi": float(hi),
                    "bin_center": bin_center,
                    "N": 0,
                    "median": np.nan,
                    "median_err": np.nan,
                    "mean": np.nan,
                    "p16": np.nan,
                    "p84": np.nan,
                    "std": np.nan,
                }
            )
            continue
        median = float(sub.median())
        mean = float(sub.mean())
        std = float(sub.std(ddof=1)) if n > 1 else 0.0
        # bootstrap median error
        vals = sub.values
        boot_meds = []
        for _ in range(n_bootstrap):
            sample = rng.choice(vals, size=n, replace=True)
            boot_meds.append(np.median(sample))
        boot_meds = np.array(boot_meds)
        median_err = float(np.std(boot_meds, ddof=1)) if n > 1 else 0.0
        p16, p84 = np.percentile(boot_meds, [16, 84])
        rows.append(
            {
                "bin_lo": float(lo),
                "bin_hi": float(hi),
                "bin_center": bin_center,
                "N": n,
                "median": median,
                "median_err": median_err,
                "mean": mean,
                "p16": float(p16),
                "p84": float(p84),
                "std": std,
            }
        )
    return pd.DataFrame(rows)


def _plot_ratio_vs_z(
    df_full: pd.DataFrame,
    df_cut: pd.DataFrame,
    fit_full: Dict,
    fit_cut: Dict,
    binned: pd.DataFrame,
    binned_cut: pd.DataFrame,
    survey_label: str,
    out_path: Path,
):
    """Make ratio vs z scatter + binned + best-fit line."""
    fig, ax = plt.subplots(figsize=(7.5, 5.5))

    # scatter full sample with error bars
    ax.errorbar(
        df_full["z"],
        df_full["ratio"],
        yerr=df_full["ratio_err"],
        fmt="o",
        ms=4,
        alpha=0.55,
        capsize=0,
        elinewidth=0.7,
        color="#1f77b4",
        label=f"Full (N={len(df_full)})",
    )
    if len(df_cut) < len(df_full):
        ax.scatter(
            df_cut["z"],
            df_cut["ratio"],
            s=35,
            facecolors="none",
            edgecolors="#d62728",
            linewidths=0.9,
            alpha=0.9,
            label=f"SNR>7 cut (N={len(df_cut)})",
        )

    # binned medians
    # use bootstrap error for y, horizontal bar shows bin width
    bin_widths = (binned["bin_hi"] - binned["bin_lo"]).values / 2.0
    ax.errorbar(
        binned["bin_center"],
        binned["median"],
        yerr=binned["median_err"],
        xerr=bin_widths,
        fmt="s",
        ms=7,
        color="black",
        ecolor="black",
        elinewidth=1.4,
        capsize=3,
        label="Binned median (full)",
        zorder=5,
    )

    # best-fit lines
    z_grid = np.linspace(0.02, 1.15, 200)
    ln1pz_grid = np.log1p(z_grid)
    for fit, style, lab in [
        (fit_full, "-", f"Full: r0={fit_full['r0']:.2f}±{fit_full['r0_err']:.2f}, β={fit_full['beta']:.2f}±{fit_full['beta_err']:.2f} ({fit_full['beta_significance']:.1f}σ)"),
        (fit_cut, "--", f"Cut: r0={fit_cut['r0']:.2f}±{fit_cut['r0_err']:.2f}, β={fit_cut['beta']:.2f}±{fit_cut['beta_err']:.2f} ({fit_cut['beta_significance']:.1f}σ)"),
    ]:
        ratio_model = fit["r0"] * (1 + z_grid) ** fit["beta"]
        ax.plot(z_grid, ratio_model, linestyle=style, linewidth=1.8, label=lab, alpha=0.95)

    ax.set_xlabel("Redshift $z$ (PSZ2)", fontsize=11)
    ax.set_ylabel(f"Mass ratio $M_{{500}}^{{\\rm {survey_label}}}/M_{{500}}^{{\\rm PSZ2}}$", fontsize=11)
    ax.set_title(f"{survey_label} / PSZ2 mass ratio vs redshift", fontsize=12)
    ax.set_ylim(0, 4.2)
    ax.set_xlim(-0.02, 1.22)
    ax.axhline(1.0, color="grey", linestyle=":", linewidth=1.0, alpha=0.7)
    ax.legend(fontsize=7.5, loc="upper left", framealpha=0.9)
    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    log.info("Wrote %s", out_path)


def _plot_significance(
    spt_full: pd.DataFrame,
    act_full: pd.DataFrame,
    binned_psz2_spt: pd.DataFrame,
    binned_psz2_act: pd.DataFrame,
    binned_ext_spt: pd.DataFrame,
    binned_ext_act: pd.DataFrame,
    out_path: Path,
):
    """Two-panel significance dependence."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)

    # Left: PSZ2 q (snr_a)
    ax = axes[0]
    for binned, label, color, marker in [
        (binned_psz2_spt, "SPTxPSZ2", "#1f77b4", "o"),
        (binned_psz2_act, "ACTxPSZ2", "#ff7f0e", "s"),
    ]:
        x = binned["bin_center"].values
        y = binned["median"].values
        yerr = binned["median_err"].values
        xerr = (binned["bin_hi"] - binned["bin_lo"]).values / 2.0
        ax.errorbar(x, y, yerr=yerr, xerr=xerr, fmt=marker, ms=6, capsize=3, label=label, color=color, ecolor=color, elinewidth=1.2)
        # annotate N
        for xi, yi, n in zip(x, y, binned["N"].values):
            if np.isfinite(yi) and n > 0:
                ax.text(xi, yi + 0.08, f"N={n}", ha="center", va="bottom", fontsize=6.5, color=color)
    ax.set_xlabel("PSZ2 SNR $q$ (snr_a)", fontsize=10)
    ax.set_ylabel("Median $M_{500}^{\\rm ext}/M_{500}^{\\rm PSZ2}$", fontsize=10)
    ax.set_title("Ratio vs PSZ2 significance", fontsize=11)
    ax.set_xlim(4.2, 15.5)
    ax.set_ylim(0.4, 3.0)
    ax.axhline(1.0, color="grey", ls=":", lw=1)
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.15)

    # Right: external SNR (snr_b = SPT xi / ACT SNR)
    ax = axes[1]
    for binned, label, color, marker in [
        (binned_ext_spt, "SPT $\\xi$", "#1f77b4", "o"),
        (binned_ext_act, "ACT SNR", "#ff7f0e", "s"),
    ]:
        x = binned["bin_center"].values
        y = binned["median"].values
        yerr = binned["median_err"].values
        xerr = (binned["bin_hi"] - binned["bin_lo"]).values / 2.0
        ax.errorbar(x, y, yerr=yerr, xerr=xerr, fmt=marker, ms=6, capsize=3, label=label, color=color, ecolor=color, elinewidth=1.2)
        for xi, yi, n in zip(x, y, binned["N"].values):
            if np.isfinite(yi) and n > 0:
                ax.text(xi, yi + 0.08, f"N={n}", ha="center", va="bottom", fontsize=6.5, color=color)
    ax.set_xlabel("SPT $\\xi$ / ACT SNR (snr_b)", fontsize=10)
    ax.set_title("Ratio vs SPT/ACT significance", fontsize=11)
    ax.set_xlim(4.2, 25.5)
    ax.axhline(1.0, color="grey", ls=":", lw=1)
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.15)

    fig.suptitle("Mass-ratio dependence on detection significance", fontsize=12, y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    log.info("Wrote %s", out_path)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = "outputs",
    spt_csv: str | Path | None = None,
    act_csv: str | Path | None = None,
    n_bootstrap: int = N_BOOTSTRAP,
    random_state: int = RANDOM_SEED,
    fetch: bool = False,
    **kwargs,
) -> Dict:
    """Run full redshift-trend analysis.

    Parameters
    ----------
    out : path
        Output directory (created if needed).
    spt_csv : path or None
        SPT cross-match CSV; if None auto-located.
    act_csv : path or None
        ACT cross-match CSV; if None auto-located.
    n_bootstrap : int
        Bootstrap resamples (500 default).
    random_state : int
        RNG seed.
    fetch : bool
        If True, attempt to recreate inputs via hep_tools.

    Returns
    -------
    dict
        Summary JSON-serializable dict.
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if fetch:
        try:
            from hep_tools import call as hep_call

            log.info("Fetch requested -- calling hep_tools to regenerate inputs")
            # This will cache into data/cache; the CSVs themselves are expected
            # to be written to out_dir by the tools. We still attempt to call
            # fetch and crossmatch.
            # We call fetch_cluster_catalog for each dataset and then crossmatch.
            # Use out_dir as output_dir for tool calls so files appear there.
            for ds in ["psz2", "spt_sz", "act_dr6"]:
                try:
                    hep_call("fetch_cluster_catalog", cache="data/cache", output_dir=str(out_dir), dataset=ds)
                    log.info("Fetched %s", ds)
                except Exception as e:
                    log.warning("fetch_cluster_catalog %s failed: %s", ds, e)
            # crossmatch
            # Need catalog paths; try to locate fetched files
            try:
                # generic fallback: they may be named clusters_<ds>.csv
                psz2_cat = out_dir / "clusters_psz2.csv"
                spt_cat = out_dir / "clusters_spt_sz.csv"
                act_cat = out_dir / "clusters_act_dr6.csv"
                # if not in out_dir, try package data
                pkg = _package_root()
                if not psz2_cat.is_file():
                    psz2_cat = pkg / "data" / "clusters_psz2_dc1320.csv"
                if not spt_cat.is_file():
                    spt_cat = pkg / "data" / "clusters_spt_sz_dc1320.csv"
                if not act_cat.is_file():
                    act_cat = pkg / "data" / "clusters_act_dr6_dc1320.csv"
                for a, b, name in [
                    (str(psz2_cat), str(spt_cat), "planck_psz2__spt-sz"),
                    (str(psz2_cat), str(act_cat), "planck_psz2__act_dr6"),
                ]:
                    try:
                        hep_call(
                            "crossmatch_catalogs",
                            cache="data/cache",
                            output_dir=str(out_dir),
                            catalog_a=a,
                            catalog_b=b,
                            radius_arcmin=3.0,
                            max_dz=0.1,
                        )
                        log.info("Crossmatched %s", name)
                    except Exception as e:
                        log.warning("crossmatch %s failed: %s", name, e)
            except Exception as e:
                log.warning("crossmatch step failed: %s", e)
        except ImportError:
            log.warning("hep_tools not available, fetch skipped")
        except Exception as e:
            log.warning("fetch failed: %s", e)

    # Locate inputs
    spt_path, act_path = _locate_inputs(spt_csv, act_csv, out_dir)
    log.info("Using SPT CSV: %s", spt_path)
    log.info("Using ACT CSV: %s", act_path)

    # 1. Load both CSVs, print head and columns
    df_spt_raw = pd.read_csv(spt_path)
    df_act_raw = pd.read_csv(act_path)

    print("\n=== SPTxPSZ2 columns ===")
    print(df_spt_raw.columns.tolist())
    print(df_spt_raw.head().to_string())
    print(f"\nSPTxPSZ2 shape: {df_spt_raw.shape}")

    print("\n=== ACTxPSZ2 columns ===")
    print(df_act_raw.columns.tolist())
    print(df_act_raw.head().to_string())
    print(f"\nACTxPSZ2 shape: {df_act_raw.shape}")

    log.info("SPT columns: %s", df_spt_raw.columns.tolist())
    log.info("ACT columns: %s", df_act_raw.columns.tolist())

    # 2. Prepare (ratio, z, ln_ratio, sigma_meas)
    df_spt = prepare_dataframe(df_spt_raw)
    df_act = prepare_dataframe(df_act_raw)

    print("\n=== Derived columns SPT (head) ===")
    print(df_spt[["z_a", "M500_a", "M500_b", "ratio", "ln_ratio", "sigma_meas"]].head().to_string())
    print("\n=== Derived columns ACT (head) ===")
    print(df_act[["z_a", "M500_a", "M500_b", "ratio", "ln_ratio", "sigma_meas"]].head().to_string())

    # 3. Define cut samples
    spt_full = df_spt
    spt_cut = df_spt[(df_spt["snr_a"] > SNR_CUT) & (df_spt["snr_b"] > SNR_CUT)].copy()
    act_full = df_act
    act_cut = df_act[(df_act["snr_a"] > SNR_CUT) & (df_act["snr_b"] > SNR_CUT)].copy()

    print(f"\nSPT full N={len(spt_full)}, cut (snr>7) N={len(spt_cut)}")
    print(f"ACT full N={len(act_full)}, cut (snr>7) N={len(act_cut)}")

    # 4. MLE fits
    log.info("Fitting SPT full (N=%d) ...", len(spt_full))
    fit_spt_full = fit_mle(spt_full, n_bootstrap=n_bootstrap, random_state=random_state)
    log.info("Fitting SPT cut (N=%d) ...", len(spt_cut))
    fit_spt_cut = fit_mle(spt_cut, n_bootstrap=n_bootstrap, random_state=random_state + 1)
    log.info("Fitting ACT full (N=%d) ...", len(act_full))
    fit_act_full = fit_mle(act_full, n_bootstrap=n_bootstrap, random_state=random_state + 2)
    log.info("Fitting ACT cut (N=%d) ...", len(act_cut))
    fit_act_cut = fit_mle(act_cut, n_bootstrap=n_bootstrap, random_state=random_state + 3)

    for name, fit in [
        ("SPT full", fit_spt_full),
        ("SPT cut", fit_spt_cut),
        ("ACT full", fit_act_full),
        ("ACT cut", fit_act_cut),
    ]:
        sig = fit["beta_significance"]
        print(
            f"{name:10s} N={fit['n']:3d}  r0={fit['r0']:.3f}±{fit['r0_err']:.3f}  "
            f"beta={fit['beta']:.3f}±{fit['beta_err']:.3f}  sigma_ln={fit['sigma_ln']:.3f}±{fit['sigma_ln_err']:.3f}  "
            f"beta sig={sig:.2f}σ"
        )

    # 5. Binned medians vs z
    binned_spt_z = binned_median_ratio(spt_full, Z_BINS, "z", n_bootstrap=n_bootstrap, random_state=random_state)
    binned_spt_z_cut = binned_median_ratio(spt_cut, Z_BINS, "z", n_bootstrap=n_bootstrap, random_state=random_state)
    binned_act_z = binned_median_ratio(act_full, Z_BINS, "z", n_bootstrap=n_bootstrap, random_state=random_state)
    binned_act_z_cut = binned_median_ratio(act_cut, Z_BINS, "z", n_bootstrap=n_bootstrap, random_state=random_state)

    binned_psz2_spt = binned_median_ratio(spt_full, PSZ2_Q_BINS, "snr_a", n_bootstrap=n_bootstrap)
    binned_psz2_act = binned_median_ratio(act_full, PSZ2_Q_BINS, "snr_a", n_bootstrap=n_bootstrap)
    binned_ext_spt = binned_median_ratio(spt_full, EXT_SNR_BINS, "snr_b", n_bootstrap=n_bootstrap)
    binned_ext_act = binned_median_ratio(act_full, EXT_SNR_BINS, "snr_b", n_bootstrap=n_bootstrap)

    print("\n=== Binned vs z (SPT full) ===")
    print(binned_spt_z.to_string(index=False))
    print("\n=== Binned vs z (ACT full) ===")
    print(binned_act_z.to_string(index=False))
    print("\n=== Binned vs PSZ2 q (SPT) ===")
    print(binned_psz2_spt.to_string(index=False))
    print("\n=== Binned vs PSZ2 q (ACT) ===")
    print(binned_psz2_act.to_string(index=False))
    print("\n=== Binned vs external SNR (SPT) ===")
    print(binned_ext_spt.to_string(index=False))
    print("\n=== Binned vs external SNR (ACT) ===")
    print(binned_ext_act.to_string(index=False))

    # -----------------------------------------------------------------------
    # Write outputs
    # -----------------------------------------------------------------------
    # summary table CSV
    summary_rows = []
    for label, fit in [
        ("SPT full", fit_spt_full),
        ("SPT cut (snr>7)", fit_spt_cut),
        ("ACT full", fit_act_full),
        ("ACT cut (snr>7)", fit_act_cut),
    ]:
        summary_rows.append(
            {
                "sample": label,
                "N": fit["n"],
                "r0": fit["r0"],
                "r0_err": fit["r0_err"],
                "r0_p16": fit["r0_p16"],
                "r0_p84": fit["r0_p84"],
                "beta": fit["beta"],
                "beta_err": fit["beta_err"],
                "beta_p16": fit["beta_p16"],
                "beta_p84": fit["beta_p84"],
                "sigma_ln": fit["sigma_ln"],
                "sigma_ln_err": fit["sigma_ln_err"],
                "sigma_ln_p16": fit["sigma_ln_p16"],
                "sigma_ln_p84": fit["sigma_ln_p84"],
                "beta_significance_sigma": fit["beta_significance"],
                "nll": fit["nll"],
            }
        )
    df_summary = pd.DataFrame(summary_rows)
    summary_csv = out_dir / "d13_summary_table.csv"
    df_summary.to_csv(summary_csv, index=False)
    log.info("Wrote %s", summary_csv)

    # binned z CSV
    # Combine SPT and ACT binned for convenience with sample column
    binned_z_list = []
    for lab, dfb in [("SPT full", binned_spt_z), ("SPT cut", binned_spt_z_cut), ("ACT full", binned_act_z), ("ACT cut", binned_act_z_cut)]:
        tmp = dfb.copy()
        tmp.insert(0, "sample", lab)
        binned_z_list.append(tmp)
    df_binned_z = pd.concat(binned_z_list, ignore_index=True)
    df_binned_z.to_csv(out_dir / "d13_binned_z.csv", index=False)

    # binned significance CSV
    binned_sig_list = []
    for lab, dfb, kind in [
        ("SPT", binned_psz2_spt, "PSZ2_q"),
        ("ACT", binned_psz2_act, "PSZ2_q"),
        ("SPT", binned_ext_spt, "EXT_SNR"),
        ("ACT", binned_ext_act, "EXT_SNR"),
    ]:
        tmp = dfb.copy()
        tmp.insert(0, "sample", lab)
        tmp.insert(1, "bin_kind", kind)
        binned_sig_list.append(tmp)
    df_binned_sig = pd.concat(binned_sig_list, ignore_index=True)
    df_binned_sig.to_csv(out_dir / "d13_binned_significance.csv", index=False)

    # fit results JSON
    fit_results = {
        "fits": {
            "SPT_full": fit_spt_full,
            "SPT_cut": fit_spt_cut,
            "ACT_full": fit_act_full,
            "ACT_cut": fit_act_cut,
        },
        "binned_z": {
            "SPT_full": binned_spt_z.to_dict(orient="records"),
            "SPT_cut": binned_spt_z_cut.to_dict(orient="records"),
            "ACT_full": binned_act_z.to_dict(orient="records"),
            "ACT_cut": binned_act_z_cut.to_dict(orient="records"),
        },
        "binned_significance": {
            "PSZ2_q_SPT": binned_psz2_spt.to_dict(orient="records"),
            "PSZ2_q_ACT": binned_psz2_act.to_dict(orient="records"),
            "EXT_SNR_SPT": binned_ext_spt.to_dict(orient="records"),
            "EXT_SNR_ACT": binned_ext_act.to_dict(orient="records"),
        },
        "inputs": {
            "spt_csv": str(spt_path),
            "act_csv": str(act_path),
            "spt_N": len(spt_full),
            "act_N": len(act_full),
            "z_bins": Z_BINS.tolist(),
            "psz2_q_bins": PSZ2_Q_BINS.tolist(),
            "ext_snr_bins": EXT_SNR_BINS.tolist(),
            "snr_cut": SNR_CUT,
            "n_bootstrap": n_bootstrap,
        },
    }
    with open(out_dir / "d13_fit_results.json", "w") as f:
        json.dump(fit_results, f, indent=2)

    # 6. Plots
    _plot_ratio_vs_z(
        spt_full,
        spt_cut,
        fit_spt_full,
        fit_spt_cut,
        binned_spt_z,
        binned_spt_z_cut,
        "SPT",
        out_dir / "d13_ratio_vs_z_spt.png",
    )
    _plot_ratio_vs_z(
        act_full,
        act_cut,
        fit_act_full,
        fit_act_cut,
        binned_act_z,
        binned_act_z_cut,
        "ACT",
        out_dir / "d13_ratio_vs_z_act.png",
    )
    _plot_significance(
        spt_full,
        act_full,
        binned_psz2_spt,
        binned_psz2_act,
        binned_ext_spt,
        binned_ext_act,
        out_dir / "d13_ratio_vs_significance.png",
    )

    # 7. Summary txt with explicit trend persistence statement
    # Determine persistence: does beta significance drop after cut?
    def _trend_label(beta_sig):
        if beta_sig is None or not np.isfinite(beta_sig):
            return "undetermined"
        a = abs(beta_sig)
        if a < 1.0:
            return "no significant trend (<1σ)"
        elif a < 2.0:
            return f"marginal trend ({a:.1f}σ)"
        elif a < 3.0:
            return f"moderate trend ({a:.1f}σ)"
        else:
            return f"significant trend ({a:.1f}σ)"

    spt_full_sig = fit_spt_full["beta_significance"]
    spt_cut_sig = fit_spt_cut["beta_significance"]
    act_full_sig = fit_act_full["beta_significance"]
    act_cut_sig = fit_act_cut["beta_significance"]

    # Assess persistence: compare sign and significance before/after
    def _persistence_statement(full_sig, cut_sig, name):
        if full_sig is None or cut_sig is None or not (np.isfinite(full_sig) and np.isfinite(cut_sig)):
            return f"{name}: cannot assess persistence (nan significance)."
        # persistence if both >2sigma and same sign, or both <2sigma
        full_beta = fit_results["fits"][name.replace(" ", "_") + "_full"]["beta"] if "SPT" in name else fit_results["fits"][name.replace(" ", "_") + "_full"]["beta"]
        cut_beta = fit_results["fits"][name.replace(" ", "_") + "_cut"]["beta"] if "SPT" in name else fit_results["fits"][name.replace(" ", "_") + "_cut"]["beta"]
        # use actual values
        if name == "SPT":
            full_beta = fit_spt_full["beta"]
            cut_beta = fit_spt_cut["beta"]
        else:
            full_beta = fit_act_full["beta"]
            cut_beta = fit_act_cut["beta"]
        same_sign = np.sign(full_beta) == np.sign(cut_beta)
        full_sig_abs = abs(full_sig)
        cut_sig_abs = abs(cut_sig)
        if full_sig_abs < 2 and cut_sig_abs < 2:
            return f"{name}: No significant redshift trend in either full ({full_sig:.2f}σ) or cut ({cut_sig:.2f}σ) sample -- trend absent, hence trivially persistent in null result."
        elif same_sign and full_sig_abs >= 2 and cut_sig_abs >= 1.5:
            return f"{name}: Redshift trend PERSISTS after SNR>7 cut -- full {full_sig:.2f}σ (β={full_beta:.2f}) and cut {cut_sig:.2f}σ (β={cut_beta:.2f}) share sign and remain ≥1.5σ."
        elif same_sign and full_sig_abs >= 2 and cut_sig_abs < 1.5:
            return f"{name}: Redshift trend WEAKENS after cut -- full {full_sig:.2f}σ (β={full_beta:.2f}) drops to {cut_sig:.2f}σ (β={cut_beta:.2f}) but retains sign; suggests selection contributes but may not fully explain."
        elif not same_sign:
            return f"{name}: Redshift trend REVERSES sign after cut -- full β={full_beta:.2f} ({full_sig:.2f}σ) vs cut β={cut_beta:.2f} ({cut_sig:.2f}σ); indicates selection-driven artefact."
        else:
            return f"{name}: Trend significance changes from {full_sig:.2f}σ to {cut_sig:.2f}σ; beta {full_beta:.2f} -> {cut_beta:.2f}."

    spt_persist = _persistence_statement(spt_full_sig, spt_cut_sig, "SPT")
    act_persist = _persistence_statement(act_full_sig, act_cut_sig, "ACT")

    txt_path = out_dir / "d13_summary.txt"
    with open(txt_path, "w") as f:
        f.write("Redshift trend fit ratio(z)=r0*(1+z)^beta with intrinsic scatter\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Inputs:\n")
        f.write(f"  SPTxPSZ2: {spt_path} (N=81)\n")
        f.write(f"  ACTxPSZ2: {act_path} (N=386)\n")
        f.write(f"  Definitions: ratio = M500_b/M500_a = SPT/PSZ2 or ACT/PSZ2\n")
        f.write(f"               z = z_a (PSZ2), ln_ratio = log(ratio)\n")
        f.write(f"               sigma_meas = sqrt(sigma_a^2+sigma_b^2) where sigma = 0.5*(err_lo+err_hi)/M500\n")
        f.write(f"  Model: ln_ratio = ln(r0) + beta*ln(1+z), var = sigma_ln^2 + sigma_meas^2\n")
        f.write(f"  MLE: minimize -lnL, bounds sigma_ln>0, bootstrap N={n_bootstrap} (seed {random_state})\n\n")

        f.write("Fit results:\n")
        f.write("-" * 70 + "\n")
        for label, fit in [
            ("SPT full (N=81)", fit_spt_full),
            ("SPT cut snr>7 & snr>7", fit_spt_cut),
            ("ACT full (N=386)", fit_act_full),
            ("ACT cut snr>7 & snr>7", fit_act_cut),
        ]:
            f.write(
                f"  {label:28s} r0={fit['r0']:.3f}±{fit['r0_err']:.3f}  "
                f"beta={fit['beta']:.3f}±{fit['beta_err']:.3f}  "
                f"sigma_ln={fit['sigma_ln']:.3f}±{fit['sigma_ln_err']:.3f}  "
                f"beta significance={fit['beta_significance']:.2f}σ  NLL={fit['nll']:.1f}\n"
            )
            f.write(f"                         r0 16/84%: [{fit['r0_p16']:.3f}, {fit['r0_p84']:.3f}]  beta 16/84%: [{fit['beta_p16']:.3f}, {fit['beta_p84']:.3f}]\n")
        f.write("\n")

        f.write("Beta significance assessment:\n")
        for name, full_sig, cut_sig in [("SPT", spt_full_sig, spt_cut_sig), ("ACT", act_full_sig, act_cut_sig)]:
            f.write(f"  {name} full: {_trend_label(full_sig)}; cut: {_trend_label(cut_sig)}\n")
        f.write("\n")

        f.write("Trend persistence statement (explicit):\n")
        f.write("-" * 70 + "\n")
        f.write(f"  {spt_persist}\n")
        f.write(f"  {act_persist}\n")
        # overall
        f.write("\n")
        # Decide overall conclusion
        # We'll give a concise verdict
        if abs(spt_full_sig or 0) < 2 and abs(act_full_sig or 0) < 2:
            overall = "Overall: Neither SPT nor ACT shows a >2sigma redshift trend in the full sample; after SNR>7 cuts no trend emerges -- data consistent with redshift-independent mass-ratio calibration."
        elif abs(spt_cut_sig or 0) >= 1.5 and abs(act_cut_sig or 0) >= 1.5 and np.sign(fit_spt_full["beta"]) == np.sign(fit_spt_cut["beta"]) and np.sign(fit_act_full["beta"]) == np.sign(fit_act_cut["beta"]):
            overall = "Overall: Redshift trend PERSISTS after SNR>7 cuts in both SPT and ACT, suggesting a physical redshift-dependent mass bias rather than pure selection artefact (though sample size reduction limits cut-sample power, especially SPT N~20-30 after cut)."
        else:
            overall = "Overall: Redshift trend is marginal/weakened after SNR>7 cuts -- see per-survey statements above; significance drops in at least one sample, indicating selection effects contribute but a residual trend cannot be ruled out at current sample size."
        f.write(f"  {overall}\n")
        f.write("\n")

        f.write("Binned median ratios vs z (full samples):\n")
        f.write("-" * 70 + "\n")
        for name, dfb in [("SPT full", binned_spt_z), ("ACT full", binned_act_z)]:
            f.write(f"  {name}:\n")
            for _, row in dfb.iterrows():
                f.write(
                    f"    z=[{row['bin_lo']:.1f},{row['bin_hi']:.1f}) N={int(row['N']):3d}  median={row['median']:.3f}±{row['median_err']:.3f}  mean={row['mean']:.3f}  p16/84=[{row['p16']:.3f},{row['p84']:.3f}]\n"
                )
        f.write("\nBinned vs significance (full):\n")
        for name, dfb in [("SPT PSZ2 q", binned_psz2_spt), ("ACT PSZ2 q", binned_psz2_act), ("SPT ext SNR", binned_ext_spt), ("ACT ext SNR", binned_ext_act)]:
            f.write(f"  {name}:\n")
            for _, row in dfb.iterrows():
                f.write(
                    f"    [{row['bin_lo']:.1f},{row['bin_hi']:.1f}) N={int(row['N']):3d}  median={row['median']:.3f}±{row['median_err']:.3f}\n"
                )
        f.write("\n")
        f.write("Figures:\n")
        f.write("  d13_ratio_vs_z_spt.png  -- SPT ratio vs z with best-fit\n")
        f.write("  d13_ratio_vs_z_act.png  -- ACT ratio vs z\n")
        f.write("  d13_ratio_vs_significance.png -- 2-panel significance dependence\n")
        f.write("\nData provenance:\n")
        f.write("  SPT 81 matches: crossmatch_catalogs radius 3' max_dz 0.1 (tc-261111_2-w1-d-10-54 median PSZ2/SPT 0.827 => SPT/PSZ2 ~1.21) [SPT-SZ 677 x PSZ2 1653]\n")
        f.write("  ACT 386 matches: same (tc-261111_2-w1-d-10-55 median PSZ2/ACT 0.798 => ACT/PSZ2 ~1.25) [ACT DR6 10040 x PSZ2 1653]\n")
        f.write("  Cached in data/cache/crossmatch_catalogs-*.json and data/xmatch_*.csv (see MANIFEST.jsonl)\n")

    log.info("Wrote %s", txt_path)

    # Also print summary to stdout for harness
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(Path(txt_path).read_text())

    return {
        "out_dir": str(out_dir),
        "spt_path": str(spt_path),
        "act_path": str(act_path),
        "fits": {
            "spt_full": fit_spt_full,
            "spt_cut": fit_spt_cut,
            "act_full": fit_act_full,
            "act_cut": fit_act_cut,
        },
        "outputs": [
            str(summary_csv),
            str(out_dir / "d13_binned_z.csv"),
            str(out_dir / "d13_binned_significance.csv"),
            str(out_dir / "d13_fit_results.json"),
            str(out_dir / "d13_ratio_vs_z_spt.png"),
            str(out_dir / "d13_ratio_vs_z_act.png"),
            str(out_dir / "d13_ratio_vs_significance.png"),
            str(txt_path),
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Redshift trend fit ratio(z)=r0*(1+z)^beta")
    parser.add_argument("--out", type=str, default="outputs", help="Output directory")
    parser.add_argument("--spt-csv", type=str, default=None, help="SPT cross-match CSV path")
    parser.add_argument("--act-csv", type=str, default=None, help="ACT cross-match CSV path")
    parser.add_argument("--n-bootstrap", type=int, default=N_BOOTSTRAP, help="Bootstrap resamples")
    parser.add_argument("--random-state", type=int, default=RANDOM_SEED, help="RNG seed")
    parser.add_argument("--fetch", action="store_true", help="Recreate inputs via hep_tools")
    args = parser.parse_args()
    main(
        out=args.out,
        spt_csv=args.spt_csv,
        act_csv=args.act_csv,
        n_bootstrap=args.n_bootstrap,
        random_state=args.random_state,
        fetch=args.fetch,
    )
