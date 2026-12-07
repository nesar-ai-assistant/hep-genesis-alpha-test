"""
ACT-PSZ2 redshift evolution analysis (d24).

Fits redshift trend ratio(z)=r0*(1+z)^beta with log-normal intrinsic scatter
for ACT DR6 x Planck PSZ2 cross-matches, before and after SNR>7 cuts.
Also reports binned medians vs z and vs significance, diagnostic plots,
and significance-dependence assessment.

Inputs
------
- ``xmatch_planck_psz2__act_dr6.csv`` (386 rows) -- from
  ``hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=act_dr6,
  radius_arcmin=3, max_dz=0.1)`` -- cached in
  ``data/xmatch_planck_psz2__act_dr6.csv`` and in
  ``runs/261112_023719/xmatch_planck_psz2__act_dr6.csv``.
- ``clusters_psz2_dc1320.csv`` (1093 rows, psz2 harmonised) and
  ``clusters_act_dr6_dc1320.csv`` (10040 rows) -- from
  ``hep_tools.call("fetch_cluster_catalog", dataset=psz2|act_dr6)``.

Method
------
``ratio = M500_b / M500_a`` where ``a``=PSZ2, ``b``=ACT;
``ln(ratio) = ln(r0)+beta*ln(1+z)`` with ``var = sigma_ln^2+sigma_meas^2``,
``sigma_meas = sqrt(sigma_a^2+sigma_b^2)``,
``sigma = 0.5*(err_lo+err_hi)/M500``.
MLE via ``scipy.optimize.minimize`` L-BFGS-B, bootstrap 500 for errors.
Binned medians vs z ([0,0.2,0.4,0.6,1.2]) and vs SNR
(PSZ2 q [4.5,6,7,8,15], ACT SNR [4.5,5,7,9,25]) with bootstrap median errors.

Outputs (to ``--out``)
-----------------------
- ``d24_summary_table.csv`` -- fit table (r0, beta, sigma_ln + errors, N)
- ``d24_fit_results.json`` -- machine-readable fits + binned medians + inputs
- ``d24_binned_z.csv`` -- median ratio vs z
- ``d24_binned_significance.csv`` -- median ratio vs PSZ2 q and vs ACT SNR
- ``d24_ratio_vs_z.png`` -- scatter + binned medians + best-fit lines
- ``d24_ratio_vs_significance.png`` -- 2-panel significance dependence
- ``d24_ratio_hist.png`` -- ratio distribution histogram
- ``d24_summary.txt`` -- human-readable report
- ``d24_z_snr_scatter.png`` -- z vs SNR diagnostic

How to run
----------
::

    pip install -e .
    python -m ramp_cosmo_novel.d24_run --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
    python ramp_cosmo_novel/d24_run.py  # from code directory, uses default outdir
    python ramp_cosmo_novel/d24_run.py --out /tmp/out --n-bootstrap 500

Data provenance
---------------
- Cross-match: ``crossmatch_catalogs-d118864fb440fa6c.json`` (tc-261111_2-w1-d-10-55)
  386 ACT DR6 x 1653 PSZ2, median PSZ2/ACT=0.798 => ACT/PSZ2 ~1.25.
  Cached in ``data/cache/crossmatch_catalogs-*.json`` and ``data/xmatch_*.csv``.
- Catalogs: ``fetch_cluster_catalog`` for psz2, act_dr6 (see ``data/MANIFEST.jsonl``).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd, numpy as np, json, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# ---------------------------------------------------------------------------
# Config / paths
# ---------------------------------------------------------------------------
DEFAULT_OUTDIR = Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719")
Z_BINS = np.array([0.0, 0.2, 0.4, 0.6, 1.2])
PSZ2_Q_BINS = np.array([4.5, 6.0, 7.0, 8.0, 15.0])
ACT_SNR_BINS = np.array([4.5, 5.0, 7.0, 9.0, 25.0])
N_BOOTSTRAP = 500
RANDOM_SEED = 42
SNR_CUT = 7.0


def _package_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _locate_matched(outdir: Path) -> Path:
    """Locate cross-match CSV: explicit outdir > package data > fallback."""
    candidates = [
        outdir / "xmatch_planck_psz2__act_dr6.csv",
        _package_root() / "data" / "xmatch_planck_psz2__act_dr6.csv",
        Path("/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/xmatch_planck_psz2__act_dr6.csv"),
    ]
    for p in candidates:
        if p.is_file():
            return p
    return candidates[0]


# ---------------------------------------------------------------------------
# Helpers (same as d13)
# ---------------------------------------------------------------------------

def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Add ratio, z, ln_ratio, sigma_meas, ln1pz."""
    out = df.copy()
    out["ratio"] = out["M500_b"] / out["M500_a"]
    out["z"] = out["z_a"]
    out["ln_ratio"] = np.log(out["ratio"])
    sigma_a = 0.5 * (out["M500_err_lo_a"] + out["M500_err_hi_a"]) / out["M500_a"]
    sigma_b = 0.5 * (out["M500_err_lo_b"] + out["M500_err_hi_b"]) / out["M500_b"]
    out["sigma_meas"] = np.sqrt(sigma_a**2 + sigma_b**2)
    out["ln1pz"] = np.log1p(out["z"])
    out["ratio_err"] = out["ratio"] * out["sigma_meas"]
    return out


def neg_log_likelihood(theta, ln_ratio, sigma_meas, ln1pz):
    ln_r0, beta, sigma_ln = theta
    if sigma_ln <= 0:
        return 1e12
    mu = ln_r0 + beta * ln1pz
    var = sigma_ln**2 + sigma_meas**2
    if np.any(var <= 0):
        return 1e12
    resid2 = (ln_ratio - mu) ** 2
    nll = 0.5 * np.sum(resid2 / var + np.log(2 * np.pi * var))
    return float(nll)


def fit_mle(df, n_bootstrap=N_BOOTSTRAP, random_state=RANDOM_SEED):
    ln_ratio = df["ln_ratio"].values
    sigma_meas = df["sigma_meas"].values
    ln1pz = df["ln1pz"].values
    n = len(df)
    ln_r0_0 = np.median(ln_ratio)
    beta_0 = 0.0
    sigma_ln_0 = 0.25
    x0 = np.array([ln_r0_0, beta_0, sigma_ln_0])
    bounds = [(None, None), (-5.0, 5.0), (1e-4, 2.0)]
    res = minimize(neg_log_likelihood, x0, args=(ln_ratio, sigma_meas, ln1pz),
                   method="L-BFGS-B", bounds=bounds, options={"maxiter": 5000})
    ln_r0_hat, beta_hat, sigma_ln_hat = res.x
    r0_hat = float(np.exp(ln_r0_hat))
    nll_hat = float(res.fun)
    rng = np.random.default_rng(random_state)
    boot_params = []
    for i in range(n_bootstrap):
        idx = rng.integers(0, n, size=n)
        lnr_b = ln_ratio[idx]
        sig_b = sigma_meas[idx]
        ln1pz_b = ln1pz[idx]
        try:
            res_b = minimize(neg_log_likelihood, res.x, args=(lnr_b, sig_b, ln1pz_b),
                             method="L-BFGS-B", bounds=bounds, options={"maxiter": 2000})
            if res_b.success:
                boot_params.append(res_b.x)
            else:
                res_b2 = minimize(neg_log_likelihood, x0, args=(lnr_b, sig_b, ln1pz_b),
                                  method="L-BFGS-B", bounds=bounds, options={"maxiter": 2000})
                if res_b2.success:
                    boot_params.append(res_b2.x)
        except Exception:
            continue
    boot_params = np.array(boot_params)
    if len(boot_params) > 10:
        ln_r0_boot = boot_params[:, 0]
        beta_boot = boot_params[:, 1]
        sigma_ln_boot = boot_params[:, 2]
        r0_boot = np.exp(ln_r0_boot)
        ln_r0_err = float(np.std(ln_r0_boot, ddof=1))
        beta_err = float(np.std(beta_boot, ddof=1))
        sigma_ln_err = float(np.std(sigma_ln_boot, ddof=1))
        r0_err = float(np.std(r0_boot, ddof=1))
        r0_lo, r0_med, r0_hi = np.percentile(r0_boot, [16, 50, 84])
        beta_lo, beta_med, beta_hi = np.percentile(beta_boot, [16, 50, 84])
        sigma_lo, sigma_med, sigma_hi = np.percentile(sigma_ln_boot, [16, 50, 84])
    else:
        ln_r0_err = beta_err = sigma_ln_err = r0_err = np.nan
        r0_lo = r0_hi = beta_lo = beta_hi = sigma_lo = sigma_hi = np.nan
        r0_med = r0_hat
        beta_med = beta_hat
        sigma_med = sigma_ln_hat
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


def binned_median_ratio(df, bin_edges, col, n_bootstrap=N_BOOTSTRAP, random_state=RANDOM_SEED):
    rng = np.random.default_rng(random_state)
    rows = []
    for i in range(len(bin_edges) - 1):
        lo, hi = bin_edges[i], bin_edges[i + 1]
        if i == len(bin_edges) - 2:
            mask = (df[col] >= lo) & (df[col] <= hi)
        else:
            mask = (df[col] >= lo) & (df[col] < hi)
        sub = df.loc[mask, "ratio"]
        n = int(mask.sum())
        bin_center = float(0.5 * (lo + hi))
        if n == 0:
            rows.append({"bin_lo": float(lo), "bin_hi": float(hi), "bin_center": bin_center,
                         "N": 0, "median": np.nan, "median_err": np.nan, "mean": np.nan,
                         "p16": np.nan, "p84": np.nan, "std": np.nan})
            continue
        median = float(sub.median())
        mean = float(sub.mean())
        std = float(sub.std(ddof=1)) if n > 1 else 0.0
        vals = sub.values
        boot_meds = []
        for _ in range(n_bootstrap):
            sample = rng.choice(vals, size=n, replace=True)
            boot_meds.append(np.median(sample))
        boot_meds = np.array(boot_meds)
        median_err = float(np.std(boot_meds, ddof=1)) if n > 1 else 0.0
        p16, p84 = np.percentile(boot_meds, [16, 84])
        rows.append({"bin_lo": float(lo), "bin_hi": float(hi), "bin_center": bin_center,
                     "N": n, "median": median, "median_err": median_err, "mean": mean,
                     "p16": float(p16), "p84": float(p84), "std": std})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_ratio_vs_z(df_full, df_cut, fit_full, fit_cut, binned, binned_cut, out_path, label="ACT"):
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.errorbar(df_full["z"], df_full["ratio"], yerr=df_full["ratio_err"],
                fmt="o", ms=4, alpha=0.45, capsize=0, elinewidth=0.7, color="#1f77b4",
                label=f"Full (N={len(df_full)})")
    if len(df_cut) < len(df_full):
        ax.scatter(df_cut["z"], df_cut["ratio"], s=38, facecolors="none",
                   edgecolors="#d62728", linewidths=1.0, alpha=0.95,
                   label=f"SNR>7 cut (N={len(df_cut)})")
    bin_widths = (binned["bin_hi"] - binned["bin_lo"]).values / 2.0
    ax.errorbar(binned["bin_center"], binned["median"], yerr=binned["median_err"],
                xerr=bin_widths, fmt="s", ms=7, color="black", ecolor="black",
                elinewidth=1.4, capsize=3, label="Binned median (full)", zorder=5)
    z_grid = np.linspace(0.02, 1.15, 200)
    for fitd, style, lab in [
        (fit_full, "-", f"Full: r0={fit_full['r0']:.2f}±{fit_full['r0_err']:.2f}, β={fit_full['beta']:.2f}±{fit_full['beta_err']:.2f} ({fit_full['beta_significance']:.1f}σ)"),
        (fit_cut, "--", f"Cut: r0={fit_cut['r0']:.2f}±{fit_cut['r0_err']:.2f}, β={fit_cut['beta']:.2f}±{fit_cut['beta_err']:.2f} ({fit_cut['beta_significance']:.1f}σ)"),
    ]:
        ratio_model = fitd["r0"] * (1 + z_grid) ** fitd["beta"]
        ax.plot(z_grid, ratio_model, linestyle=style, linewidth=1.9, label=lab, alpha=0.98)
    ax.set_xlabel("Redshift $z$ (PSZ2)", fontsize=11)
    ax.set_ylabel(f"Mass ratio $M_{{500}}^{{\\rm {label}}}/M_{{500}}^{{\\rm PSZ2}}$", fontsize=11)
    ax.set_title(f"{label} / PSZ2 mass ratio vs redshift", fontsize=12)
    ax.set_ylim(0, 4.5)
    ax.set_xlim(-0.02, 1.22)
    ax.axhline(1.0, color="grey", linestyle=":", linewidth=1.0, alpha=0.7)
    ax.legend(fontsize=7.5, loc="upper left", framealpha=0.9)
    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    print(f"Wrote {out_path}")


def plot_significance(binned_psz2, binned_ext, out_path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    ax = axes[0]
    x = binned_psz2["bin_center"].values
    y = binned_psz2["median"].values
    yerr = binned_psz2["median_err"].values
    xerr = (binned_psz2["bin_hi"] - binned_psz2["bin_lo"]).values / 2.0
    ax.errorbar(x, y, yerr=yerr, xerr=xerr, fmt="o", ms=6, capsize=3, color="#1f77b4", ecolor="#1f77b4", elinewidth=1.2, label="PSZ2 q")
    for xi, yi, n in zip(x, y, binned_psz2["N"].values):
        if np.isfinite(yi) and n > 0:
            ax.text(xi, yi + 0.08, f"N={n}", ha="center", va="bottom", fontsize=7, color="#1f77b4")
    ax.set_xlabel("PSZ2 SNR $q$ (snr_a)", fontsize=10)
    ax.set_ylabel("Median $M_{500}^{\\rm ACT}/M_{500}^{\\rm PSZ2}$", fontsize=10)
    ax.set_title("Ratio vs PSZ2 significance", fontsize=11)
    ax.set_xlim(4.2, 15.5)
    ax.set_ylim(0.4, 3.0)
    ax.axhline(1.0, color="grey", ls=":", lw=1)
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.15)
    ax = axes[1]
    x = binned_ext["bin_center"].values
    y = binned_ext["median"].values
    yerr = binned_ext["median_err"].values
    xerr = (binned_ext["bin_hi"] - binned_ext["bin_lo"]).values / 2.0
    ax.errorbar(x, y, yerr=yerr, xerr=xerr, fmt="s", ms=6, capsize=3, color="#ff7f0e", ecolor="#ff7f0e", elinewidth=1.2, label="ACT SNR")
    for xi, yi, n in zip(x, y, binned_ext["N"].values):
        if np.isfinite(yi) and n > 0:
            ax.text(xi, yi + 0.08, f"N={n}", ha="center", va="bottom", fontsize=7, color="#ff7f0e")
    ax.set_xlabel("ACT SNR (snr_b)", fontsize=10)
    ax.set_title("Ratio vs ACT significance", fontsize=11)
    ax.set_xlim(4.2, 25.5)
    ax.axhline(1.0, color="grey", ls=":", lw=1)
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.15)
    fig.suptitle("ACT/PSZ2 mass-ratio dependence on detection significance", fontsize=12, y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_path}")


# ---------------------------------------------------------------------------
# Core analysis (also used by standalone snippet)
# ---------------------------------------------------------------------------

def run_analysis(outdir: Path, matched_path: Path, df: pd.DataFrame, n_bootstrap=N_BOOTSTRAP, random_state=RANDOM_SEED):
    """Run full fits and produce outputs to outdir."""
    print(f"Columns: {df.columns.tolist()}")
    print(df.head(2).to_string())
    print(f"N={len(df)}")
    for c in df.columns:
        print(c, df[c].iloc[0] if len(df) > 0 else "empty")

    # Compute R and z (handle both naming conventions)
    if 'M500_a' in df.columns and 'M500_b' in df.columns:
        R = df['M500_b'].values / df['M500_a'].values
        z = df['z_a'].values
        snr_a = df['snr_a'].values if 'snr_a' in df.columns else df['SNR_a'].values if 'SNR_a' in df.columns else np.ones(len(df))*10
        snr_b = df['snr_b'].values if 'snr_b' in df.columns else df['SNR_b'].values if 'SNR_b' in df.columns else np.ones(len(df))*10
    elif 'mass_ratio' in df.columns:
        R = df['mass_ratio'].values
        z = df['z_a'].values if 'z_a' in df.columns else df['z'].values
        snr_a = df['snr_a'].values if 'snr_a' in df.columns else np.ones(len(df))*10
        snr_b = df['snr_b'].values if 'snr_b' in df.columns else np.ones(len(df))*10
    else:
        raise ValueError(f"Cannot find mass columns, have: {df.columns.tolist()}")

    print(f"R median {np.median(R):.3f} mean {np.mean(R):.3f}")
    print(f"z median {np.median(z):.3f} range {z.min():.3f}-{z.max():.3f}")
    print(f"snr_a median {np.median(snr_a):.2f} range {snr_a.min():.1f}-{snr_a.max():.1f}")
    print(f"snr_b median {np.median(snr_b):.2f} range {snr_b.min():.1f}-{snr_b.max():.1f}")

    # Prepare dataframe for fits
    df_prep = prepare_dataframe(df)
    print("\nPrepared:", df_prep[["z","ratio","ln_ratio","sigma_meas"]].head().to_string())
    print(f"sigma_meas median {np.median(df_prep['sigma_meas']):.3f} mean {np.mean(df_prep['sigma_meas']):.3f}")

    # Split samples
    full = df_prep
    cut = df_prep[(df_prep["snr_a"] > SNR_CUT) & (df_prep["snr_b"] > SNR_CUT)].copy()
    print(f"\nFull N={len(full)}, SNR>7 cut N={len(cut)}")

    # MLE fits
    print(f"\nFitting full (N={len(full)}) ...")
    fit_full = fit_mle(full, n_bootstrap=n_bootstrap, random_state=random_state)
    print(f"Fitting cut (N={len(cut)}) ...")
    fit_cut = fit_mle(cut, n_bootstrap=n_bootstrap, random_state=random_state+1)

    for name, fit in [("ACT full", fit_full), ("ACT cut", fit_cut)]:
        print(f"{name:12s} r0={fit['r0']:.3f}±{fit['r0_err']:.3f} beta={fit['beta']:.3f}±{fit['beta_err']:.3f} sigma_ln={fit['sigma_ln']:.3f}±{fit['sigma_ln_err']:.3f} beta_sig={fit['beta_significance']:.2f}σ NLL={fit['nll']:.1f}")

    # Binned medians vs z
    binned_z = binned_median_ratio(full, Z_BINS, "z", n_bootstrap=n_bootstrap, random_state=random_state)
    binned_z_cut = binned_median_ratio(cut, Z_BINS, "z", n_bootstrap=n_bootstrap, random_state=random_state)
    print("\nBinned vs z (full):")
    print(binned_z.to_string(index=False))
    print("\nBinned vs z (cut):")
    print(binned_z_cut.to_string(index=False))

    # Binned vs significance
    binned_psz2 = binned_median_ratio(full, PSZ2_Q_BINS, "snr_a", n_bootstrap=n_bootstrap)
    binned_act = binned_median_ratio(full, ACT_SNR_BINS, "snr_b", n_bootstrap=n_bootstrap)
    print("\nBinned vs PSZ2 q:")
    print(binned_psz2.to_string(index=False))
    print("\nBinned vs ACT SNR:")
    print(binned_act.to_string(index=False))

    # Spearman correlation and simple linear regression diagnostics
    from scipy.stats import spearmanr, pearsonr
    # log vs ln1pz
    ln_ratio = full["ln_ratio"].values
    ln1pz = full["ln1pz"].values
    spear_r, spear_p = spearmanr(z, np.log(R))
    pear_r, pear_p = pearsonr(ln1pz, ln_ratio)
    # Weighted linear fit for reference
    # Ordinary least squares on ln_ratio vs ln1pz
    coeffs = np.polyfit(ln1pz, ln_ratio, 1)
    print(f"\nSpearman z vs logR: r={spear_r:.3f} p={spear_p:.3e}")
    print(f"Pearson ln1pz vs lnR: r={pear_r:.3f} p={pear_p:.3e}")
    print(f"OLS lnR = lnr0 + beta*ln1pz: beta={coeffs[0]:.3f} lnr0={coeffs[1]:.3f} r0={np.exp(coeffs[1]):.3f}")

    # -----------------------------------------------------------------------
    # Outputs
    # -----------------------------------------------------------------------
    outdir.mkdir(parents=True, exist_ok=True)

    # Summary table CSV
    summary_rows = []
    for label, fit in [("ACT full", fit_full), ("ACT cut (snr>7)", fit_cut)]:
        summary_rows.append({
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
            "spearman_r": float(spear_r) if label=="ACT full" else np.nan,
            "spearman_p": float(spear_p) if label=="ACT full" else np.nan,
            "ols_beta": float(coeffs[0]) if label=="ACT full" else np.nan,
            "ols_lnr0": float(coeffs[1]) if label=="ACT full" else np.nan,
        })
    df_summary = pd.DataFrame(summary_rows)
    df_summary.to_csv(outdir / "d24_summary_table.csv", index=False)
    print(f"Wrote {outdir / 'd24_summary_table.csv'}")

    # Binned z CSV
    binned_z_all = []
    for lab, dfb in [("ACT full", binned_z), ("ACT cut", binned_z_cut)]:
        tmp = dfb.copy()
        tmp.insert(0, "sample", lab)
        binned_z_all.append(tmp)
    pd.concat(binned_z_all, ignore_index=True).to_csv(outdir / "d24_binned_z.csv", index=False)

    # Binned significance CSV
    binned_sig_all = []
    for lab, dfb, kind in [("ACT", binned_psz2, "PSZ2_q"), ("ACT", binned_act, "ACT_SNR")]:
        tmp = dfb.copy()
        tmp.insert(0, "sample", lab)
        tmp.insert(1, "bin_kind", kind)
        binned_sig_all.append(tmp)
    pd.concat(binned_sig_all, ignore_index=True).to_csv(outdir / "d24_binned_significance.csv", index=False)

    # Fit results JSON
    fit_results = {
        "fits": {"ACT_full": fit_full, "ACT_cut": fit_cut},
        "binned_z": {"ACT_full": binned_z.to_dict(orient="records"), "ACT_cut": binned_z_cut.to_dict(orient="records")},
        "binned_significance": {"PSZ2_q": binned_psz2.to_dict(orient="records"), "ACT_SNR": binned_act.to_dict(orient="records")},
        "diagnostics": {
            "R_median": float(np.median(R)),
            "R_mean": float(np.mean(R)),
            "R_std": float(np.std(R, ddof=1)),
            "z_median": float(np.median(z)),
            "z_min": float(z.min()),
            "z_max": float(z.max()),
            "snr_a_median": float(np.median(snr_a)),
            "snr_b_median": float(np.median(snr_b)),
            "spearman_r": float(spear_r),
            "spearman_p": float(spear_p),
            "pearson_r": float(pear_r),
            "pearson_p": float(pear_p),
            "ols_beta": float(coeffs[0]),
            "ols_lnr0": float(coeffs[1]),
            "ols_r0": float(np.exp(coeffs[1])),
        },
        "inputs": {
            "matched_csv": str(matched_path),
            "N": len(df),
            "N_full": len(full),
            "N_cut": len(cut),
            "z_bins": Z_BINS.tolist(),
            "psz2_q_bins": PSZ2_Q_BINS.tolist(),
            "act_snr_bins": ACT_SNR_BINS.tolist(),
            "snr_cut": SNR_CUT,
            "n_bootstrap": n_bootstrap,
            "seed": random_state,
        }
    }
    def _sanitize(obj):
        if isinstance(obj, dict):
            return {k: _sanitize(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple)):
            return [_sanitize(v) for v in obj]
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj) if np.isfinite(obj) else None
        if isinstance(obj, (np.ndarray,)):
            return [_sanitize(v) for v in obj.tolist()]
        if isinstance(obj, (np.bool_,)):
            return bool(obj)
        if isinstance(obj, bytes):
            return obj.decode("utf-8", errors="ignore")
        if isinstance(obj, float) and not np.isfinite(obj):
            return None
        return obj
    with open(outdir / "d24_fit_results.json", "w") as f:
        json.dump(_sanitize(fit_results), f, indent=2, allow_nan=False)
    print(f"Wrote {outdir / 'd24_fit_results.json'}")

    # Plots
    plot_ratio_vs_z(full, cut, fit_full, fit_cut, binned_z, binned_z_cut, outdir / "d24_ratio_vs_z.png", label="ACT")
    plot_significance(binned_psz2, binned_act, outdir / "d24_ratio_vs_significance.png")

    # Ratio histogram
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.hist(R, bins=30, color="#1f77b4", alpha=0.7, edgecolor="black", linewidth=0.5)
    ax.axvline(np.median(R), color="red", ls="--", label=f"median {np.median(R):.2f}")
    ax.axvline(np.mean(R), color="orange", ls=":", label=f"mean {np.mean(R):.2f}")
    ax.axvline(1.0, color="grey", ls=":", lw=1)
    ax.set_xlabel("Ratio $R = M_{500}^{ACT} / M_{500}^{PSZ2}$")
    ax.set_ylabel("Count")
    ax.set_title(f"ACT/PSZ2 ratio distribution (N={len(R)})")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    fig.savefig(outdir / "d24_ratio_hist.png", dpi=180)
    plt.close(fig)
    print(f"Wrote {outdir / 'd24_ratio_hist.png'}")

    # z vs SNR scatter
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    sc = axes[0].scatter(z, snr_a, c=np.log(R), cmap="coolwarm", vmin=np.log(0.5), vmax=np.log(2.0), s=18, alpha=0.8, edgecolors="k", linewidths=0.2)
    axes[0].set_xlabel("z (PSZ2)")
    axes[0].set_ylabel("PSZ2 SNR (snr_a)")
    axes[0].set_title("PSZ2 SNR vs z (color=logR)")
    axes[0].grid(True, alpha=0.15)
    axes[1].scatter(z, snr_b, c=np.log(R), cmap="coolwarm", vmin=np.log(0.5), vmax=np.log(2.0), s=18, alpha=0.8, edgecolors="k", linewidths=0.2)
    axes[1].set_xlabel("z (PSZ2)")
    axes[1].set_title("ACT SNR vs z (color=logR)")
    axes[1].grid(True, alpha=0.15)
    cbar = fig.colorbar(sc, ax=axes, shrink=0.9, label="ln(R)")
    fig.suptitle("Significance vs redshift colored by mass ratio", fontsize=11)
    fig.tight_layout()
    fig.savefig(outdir / "d24_z_snr_scatter.png", dpi=180)
    plt.close(fig)
    print(f"Wrote {outdir / 'd24_z_snr_scatter.png'}")

    # Per-z-bin boxplot-style summary
    fig, ax = plt.subplots(figsize=(7, 4.5))
    # For each z bin, show violin-ish: just errorbar of median ± std
    bin_centers = binned_z["bin_center"].values
    medians = binned_z["median"].values
    errs = binned_z["median_err"].values
    stds = binned_z["std"].values
    ns = binned_z["N"].values
    ax.errorbar(bin_centers, medians, yerr=errs, fmt="o", ms=7, color="black", ecolor="black", capsize=4, label="median ± bootstrap err")
    # Show std as shaded
    for xc, med, sd, n in zip(bin_centers, medians, stds, ns):
        if np.isfinite(med):
            ax.fill_between([xc-0.07, xc+0.07], med-sd, med+sd, color="steelblue", alpha=0.25)
            ax.text(xc, med+sd+0.12, f"N={int(n)}", ha="center", fontsize=7)
    ax.set_xlabel("Redshift $z$")
    ax.set_ylabel("Median $R = ACT/PSZ2$")
    ax.set_title("Binned ACT/PSZ2 ratio vs redshift")
    ax.set_xlim(-0.05, 1.25)
    ax.set_ylim(0.3, 3.2)
    ax.axhline(1.0, color="grey", ls=":")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    fig.savefig(outdir / "d24_binned_z_detail.png", dpi=180)
    plt.close(fig)
    print(f"Wrote {outdir / 'd24_binned_z_detail.png'}")

    # Summary txt
    def trend_label(sig):
        if sig is None or not np.isfinite(sig):
            return "undetermined"
        a = abs(sig)
        if a < 1: return f"no significant trend ({a:.1f}σ)"
        elif a < 2: return f"marginal ({a:.1f}σ)"
        elif a < 3: return f"moderate ({a:.1f}σ)"
        else: return f"significant ({a:.1f}σ)"

    full_sig = fit_full["beta_significance"]
    cut_sig = fit_cut["beta_significance"]
    full_beta = fit_full["beta"]
    cut_beta = fit_cut["beta"]
    same_sign = np.sign(full_beta) == np.sign(cut_beta)
    if abs(full_sig or 0) < 2 and abs(cut_sig or 0) < 2:
        persist = f"No significant redshift trend in either full ({full_sig:.2f}σ) or cut ({cut_sig:.2f}σ) -- consistent with redshift-independent calibration (trivially persistent null)."
    elif same_sign and abs(full_sig or 0) >= 2 and abs(cut_sig or 0) >= 1.5:
        persist = f"Redshift trend PERSISTS after SNR>7 cut -- full {full_sig:.2f}σ (β={full_beta:.2f}) and cut {cut_sig:.2f}σ (β={cut_beta:.2f}) share sign and remain ≥1.5σ; suggests physical evolution not purely selection."
    elif same_sign and abs(full_sig or 0) >= 2 and abs(cut_sig or 0) < 1.5:
        persist = f"Redshift trend WEAKENS after cut -- full {full_sig:.2f}σ (β={full_beta:.2f}) drops to {cut_sig:.2f}σ (β={cut_beta:.2f}) but retains sign; selection contributes but residual not ruled out (cut N={len(cut)} smaller)."
    elif not same_sign:
        persist = f"Redshift trend REVERSES sign after cut -- full β={full_beta:.2f} ({full_sig:.2f}σ) vs cut β={cut_beta:.2f} ({cut_sig:.2f}σ); indicates selection-driven artefact."
    else:
        persist = f"Trend changes from {full_sig:.2f}σ to {cut_sig:.2f}σ; beta {full_beta:.2f}->{cut_beta:.2f}."

    txt_path = outdir / "d24_summary.txt"
    with open(txt_path, "w") as f:
        f.write("ACT-PSZ2 redshift evolution analysis (d24)\n")
        f.write("="*70 + "\n\n")
        f.write(f"Inputs:\n  matched: {matched_path} (N={len(df)})\n")
        f.write(f"  also: {outdir / 'clusters_psz2_dc1320.csv'} (N=1093) and clusters_act_dr6_dc1320.csv (N=10040)\n")
        f.write(f"  cross-match: hep_tools.crossmatch_catalogs radius 3' max_dz 0.1 (tc ACT 386 matches median PSZ2/ACT 0.798 => ACT/PSZ2 ~1.25)\n\n")
        f.write(f"Definitions: R = M500_b/M500_a = ACT/PSZ2, z=z_a, snr_a=PSZ2 q, snr_b=ACT SNR\n")
        f.write(f"Model: lnR = ln(r0) + beta*ln(1+z), var=sigma_ln^2+sigma_meas^2 where sigma_meas=sqrt(sigma_a^2+sigma_b^2) sigma=0.5*(err_lo+err_hi)/M500\n")
        f.write(f"MLE via scipy.optimize.minimize L-BFGS-B, bootstrap N={n_bootstrap} seed {random_state}\n\n")
        f.write(f"Sample statistics:\n  R median {np.median(R):.3f} mean {np.mean(R):.3f} std {np.std(R, ddof=1):.3f} range [{R.min():.3f},{R.max():.3f}]\n")
        f.write(f"  z median {np.median(z):.3f} mean {np.mean(z):.3f} range [{z.min():.3f},{z.max():.3f}]\n")
        f.write(f"  snr_a median {np.median(snr_a):.2f} [{snr_a.min():.1f},{snr_a.max():.1f}] snr_b median {np.median(snr_b):.2f} [{snr_b.min():.1f},{snr_b.max():.1f}]\n")
        f.write(f"  full N={len(full)} cut N={len(cut)} (snr_a>7 & snr_b>7)\n\n")
        f.write("Fit results:\n")
        for label, fit in [("ACT full", fit_full), ("ACT cut SNR>7", fit_cut)]:
            f.write(f"  {label:16s} N={fit['n']:3d} r0={fit['r0']:.3f}±{fit['r0_err']:.3f} [{fit['r0_p16']:.3f},{fit['r0_p84']:.3f}] "
                    f"beta={fit['beta']:.3f}±{fit['beta_err']:.3f} [{fit['beta_p16']:.3f},{fit['beta_p84']:.3f}] "
                    f"sigma_ln={fit['sigma_ln']:.3f}±{fit['sigma_ln_err']:.3f} beta_sig={fit['beta_significance']:.2f}σ NLL={fit['nll']:.1f}\n")
        f.write(f"\nDiagnostics:\n  Spearman z vs logR r={spear_r:.3f} p={spear_p:.3e}\n  Pearson ln1pz vs lnR r={pear_r:.3f} p={pear_p:.3e}\n")
        f.write(f"  OLS beta={coeffs[0]:.3f} lnr0={coeffs[1]:.3f} r0={np.exp(coeffs[1]):.3f}\n\n")
        f.write(f"Trend assessment: full {trend_label(full_sig)}; cut {trend_label(cut_sig)}\n")
        f.write(f"Persistence: {persist}\n\n")
        f.write("Binned medians vs z (full):\n")
        for _, row in binned_z.iterrows():
            f.write(f"  z=[{row['bin_lo']:.1f},{row['bin_hi']:.1f}) N={int(row['N']):3d} median={row['median']:.3f}±{row['median_err']:.3f} mean={row['mean']:.3f} std={row['std']:.3f} p16/84=[{row['p16']:.3f},{row['p84']:.3f}]\n")
        f.write("\nBinned vs PSZ2 q:\n")
        for _, row in binned_psz2.iterrows():
            f.write(f"  [{row['bin_lo']:.1f},{row['bin_hi']:.1f}) N={int(row['N']):3d} median={row['median']:.3f}±{row['median_err']:.3f}\n")
        f.write("\nBinned vs ACT SNR:\n")
        for _, row in binned_act.iterrows():
            f.write(f"  [{row['bin_lo']:.1f},{row['bin_hi']:.1f}) N={int(row['N']):3d} median={row['median']:.3f}±{row['median_err']:.3f}\n")
        f.write("\nOutputs:\n")
        for name in ["d24_summary_table.csv","d24_fit_results.json","d24_binned_z.csv","d24_binned_significance.csv","d24_ratio_vs_z.png","d24_ratio_vs_significance.png","d24_ratio_hist.png","d24_z_snr_scatter.png","d24_binned_z_detail.png","d24_summary.txt"]:
            f.write(f"  {outdir / name}\n")
        f.write("\nData provenance: cross-match via hep_tools crossmatch_catalogs (see data/cache/crossmatch_catalogs-*.json, data/MANIFEST.jsonl); catalogs via fetch_cluster_catalog psz2/act_dr6.\n")
    print(f"Wrote {txt_path}")
    print("\n" + "="*70)
    print(Path(txt_path).read_text())
    print("="*70)
    return fit_results


def main(out: str | Path | None = None, matched_csv: str | Path | None = None, n_bootstrap: int = N_BOOTSTRAP, seed: int = RANDOM_SEED, **kwargs):
    """Entry point for `python -m ramp_cosmo_novel.d24_run --out <dir>`."""
    if out is None:
        outdir = DEFAULT_OUTDIR
    else:
        outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)
    # allow --out alias and legacy --outdir
    if matched_csv is None:
        matched_path = _locate_matched(outdir)
    else:
        matched_path = Path(matched_csv)
    if not matched_path.is_file():
        # try default outdir fallback
        fallback = DEFAULT_OUTDIR / "xmatch_planck_psz2__act_dr6.csv"
        if fallback.is_file():
            matched_path = fallback
        else:
            raise FileNotFoundError(f"Matched CSV not found: {matched_path} (tried {fallback})")
    psz2_path = outdir / "clusters_psz2_dc1320.csv"
    act_path = outdir / "clusters_act_dr6_dc1320.csv"
    # Also try package data fallbacks for catalogs (not strictly needed)
    df = pd.read_csv(matched_path)
    # Also handle psz2/act catalogs if needed for provenance
    if psz2_path.is_file():
        print(f"Found PSZ2 catalog: {psz2_path} N={len(pd.read_csv(psz2_path))}")
    if act_path.is_file():
        print(f"Found ACT catalog: {act_path} N={len(pd.read_csv(act_path))}")
    run_analysis(outdir, matched_path, df, n_bootstrap=n_bootstrap, random_state=seed)
    out_files = sorted(os.listdir(outdir))
    print("\nOutputs in", outdir)
    for fn in out_files:
        if fn.startswith("d24"):
            print(" ", fn)
    print("DONE")
    return {"outdir": str(outdir), "matched": str(matched_path), "n": len(df)}


# ---------------------------------------------------------------------------
# Standalone execution (required by task): exact snippet + continuation
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    # argparse interface with --out
    parser = argparse.ArgumentParser(description="ACT-PSZ2 redshift evolution (d24)")
    parser.add_argument("--out", type=str, default=str(DEFAULT_OUTDIR), help="Output directory")
    parser.add_argument("--matched-csv", type=str, default=None, help="Matched CSV path override")
    parser.add_argument("--n-bootstrap", type=int, default=N_BOOTSTRAP, help="Bootstrap resamples")
    parser.add_argument("--seed", type=int, default=RANDOM_SEED, help="RNG seed")
    args = parser.parse_args()

    outdir = Path(args.out)
    # --- BEGIN exact snippet required by task ---
    matched_path = Path(args.matched_csv) if args.matched_csv else outdir / "xmatch_planck_psz2__act_dr6.csv"
    # fallback to package data if outdir file missing (for generic --out)
    if not matched_path.is_file():
        alt = DEFAULT_OUTDIR / "xmatch_planck_psz2__act_dr6.csv"
        if alt.is_file():
            matched_path = alt
    psz2_path = outdir / "clusters_psz2_dc1320.csv"
    act_path = outdir / "clusters_act_dr6_dc1320.csv"

    df = pd.read_csv(matched_path)
    print("Columns:", df.columns.tolist())
    print(df.head(2).to_string())
    print(f"N={len(df)}")

    for c in df.columns:
        print(c, df[c].iloc[0] if len(df)>0 else "empty")

    if 'M500_a' in df.columns and 'M500_b' in df.columns:
        R = df['M500_b'].values / df['M500_a'].values
        z = df['z_a'].values
        snr_a = df['snr_a'].values if 'snr_a' in df.columns else df['SNR_a'].values if 'SNR_a' in df.columns else np.ones(len(df))*10
        snr_b = df['snr_b'].values if 'snr_b' in df.columns else df['SNR_b'].values if 'SNR_b' in df.columns else np.ones(len(df))*10
    elif 'mass_ratio' in df.columns:
        R = df['mass_ratio'].values
        z = df['z_a'].values if 'z_a' in df.columns else df['z'].values
        snr_a = df['snr_a'].values if 'snr_a' in df.columns else np.ones(len(df))*10
        snr_b = df['snr_b'].values if 'snr_b' in df.columns else np.ones(len(df))*10
    else:
        raise ValueError(f"Cannot find mass columns, have: {df.columns.tolist()}")

    print(f"R median {np.median(R):.3f} mean {np.mean(R):.3f}")
    print(f"z median {np.median(z):.3f} range {z.min():.3f}-{z.max():.3f}")
    print(f"snr_a median {np.median(snr_a):.2f} range {snr_a.min():.1f}-{snr_a.max():.1f}")
    print(f"snr_b median {np.median(snr_b):.2f} range {snr_b.min():.1f}-{snr_b.max():.1f}")
    # --- END exact snippet ---

    # Continue with full analysis (fits, binned, plots)
    # Reuse run_analysis which repeats snippet diagnostics but also does fits
    # To avoid duplicate reads, we already have df; call detailed part directly
    # We'll just call main logic via run_analysis without re-printing header
    # But run_analysis will re-print same header; that's fine for logging
    # For clean execution we call run_analysis
    run_analysis(outdir, matched_path, df, n_bootstrap=args.n_bootstrap, random_state=args.seed)

    print("DONE")
    # List output files with os.listdir as required
    print("Files in outdir:", os.listdir(outdir))
    for fn in sorted(os.listdir(outdir)):
        if fn.startswith("d24"):
            print(fn, (outdir / fn).stat().st_size, "bytes")
