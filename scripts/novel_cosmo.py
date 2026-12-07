#!/usr/bin/env python
"""Novel multi-server cosmo jobs for hep-genesis-agent (2026-11-04).

usage: python scripts/novel_cosmo.py <job_id> [followup_text_file]
Runs one job (initial query, or a follow-up in the same --chat) and logs to
runs/2026-11-04-cosmo-novel/<job_id>[-fN].out
"""
import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "hep-genesis-testing"
SCR = ROOT / "scripts"
OUT = ROOT / "runs" / "2026-11-04-cosmo-novel"
OUT.mkdir(parents=True, exist_ok=True)
S = {k: f"command:{SCR}/serve-{v}.sh" for k, v in
     dict(SN="sn", GAL="galaxy", CMB="cmb", WL="wl", CLU="clusters", HYD="hydro", SBBN="sbbn").items()}

JOBS = {
    # ---------------- quick ----------------
    "Q1-sn-hoststep": dict(mode="quick", servers=["SN", "GAL"], query=(
        "Research question: is the SN Ia host-mass step redshift-dependent, and does that propagate into "
        "Omega_m at a level comparable to the Pantheon+ vs DES-SN5YR vs DESI-BAO spread? Work from the "
        "catalog level, not the released Hubble diagram: (1) with standardize_sn_salt2 re-standardise "
        "Pantheon+ from its per-SN SALT2 parameters separately for z<0.1 and z>0.1 (exclude calibrators), and "
        "report alpha, beta, gamma (mass step), sigma_int with errors for each split and their significance of "
        "difference; (2) do the same for DES-SN5YR if available; (3) translate any gamma shift into a "
        "distance-modulus tilt between the low-z anchor and the Hubble-flow sample and estimate (analytically or "
        "with fit_sn_cosmology) the induced Delta Omega_m; (4) compare that Delta Omega_m with the offset between "
        "the SN Omega_m values and DESI DR2 BAO Omega_m from fit_bao_cosmology (no CMB prior). Conclude whether "
        "a z-evolving host step could plausibly explain the SN-BAO Omega_m difference. Give numbers and plots.")),
    "Q2-psz2-massbias": dict(mode="quick", servers=["CLU", "CMB", "HYD"], query=(
        "Research question: what hydrostatic mass bias (1-b) does the Planck PSZ2 cosmology sample require to be "
        "consistent with a Planck-CMB sigma_8, once the real survey completeness is folded in, and is that value "
        "physically plausible given baryonic feedback? Steps: (1) get sigma_8 and Omega_m for the Planck 2018 "
        "best fit from compute_lcdm_theory_spectrum (your own camb evaluation); (2) fetch the PSZ2 selection "
        "function with fetch_cluster_selection_function and the PSZ2 catalog, and with predict_cluster_counts_lcdm "
        "predict N(z) above the effective completeness limit with a sigma8_scan; (3) because a mass bias rescales "
        "M500 -> (1-b) M500, find the (1-b) that matches the observed counts at the CMB sigma_8 (scan m500_min "
        "as M_lim/(1-b)); (4) use the hydro emulator (fGas / cluster gas profiles) to judge whether the "
        "non-thermal pressure/feedback needed for that (1-b) is within the range spanned by the emulator's "
        "feedback parameters. Report the inferred (1-b) with an uncertainty from Poisson counts, compare with "
        "CCCP/WtG/CMB-lensing calibrations (0.6-0.8), and state clearly which inputs are published results used only "
        "for comparison.")),
    "Q3-kids-baryons": dict(mode="quick", servers=["WL", "HYD", "CMB"], query=(
        "Research question: my own xi_plus measured from a KiDS-1000 shear-catalogue subset comes out ~0.86x the "
        "released data vector. Separate the candidate explanations: (a) sample variance of the subset, (b) "
        "baryonic suppression of small-scale power, (c) a genuinely lower S_8. Steps: (1) fetch_shear_catalog "
        "for a small set of KiDS-N tiles (max_tiles<=6) in one tomographic bin (bin 5), measure xi_+/- with "
        "measure_shear_correlation (npatch>=8 for jackknife errors), and compare with the released xi with "
        "compare_measured_with_published_xi; quote the amplitude ratio as a function of theta (split at ~10 arcmin); "
        "(2) use the hydro emulator Pk-ratio at z~0.5-1 for weak and strong AGN-feedback points and estimate the "
        "fractional suppression of xi_+ below/above 10 arcmin (argue the k-theta mapping); (3) state what S_8 "
        "shift would be needed to give the measured ratio, using xi_+ ~ S_8^~2.5 scaling, and compare with Planck "
        "(CMB server) and with the released KiDS S_8 (comparison only). Which explanation does the scale "
        "dependence of the ratio favour?")),
    # ---------------- research ----------------
    "R1-dde-lowz": dict(mode="research", servers=["SN", "GAL", "CMB"], query=(
        "Is the DESI DR2 BAO + CMB + SN preference for evolving dark energy (w0>-1, wa<0) driven by the low-redshift "
        "supernova sample, by SN standardisation choices, or by the BAO alone? Build the analysis from catalog-level "
        "and summary-statistic data with these MCP servers: re-standardise Pantheon+ and DES-SN5YR from per-SN SALT2 "
        "parameters (vary the low-z cut zmin in {0.01, 0.023, 0.05, 0.1} and the host-mass-step treatment), fit "
        "w0wa to SN alone and SN+DESI DR2 BAO, and add a CMB constraint that you derive yourself (e.g. a "
        "theta_*/omega_b h^2 compression computed with camb, not the published chain as a prior). Quantify how the "
        "w0-wa tension with LCDM (in sigma) moves with each choice, survey the 2025-2026 literature on this question "
        "(Efstathiou 2025, DES-SN5YR recalibration / 'Dovekie', Union3), and identify which single choice moves the "
        "result most. Report published DESI/DES numbers only as comparison.")),
    "R2-cluster-wl-calib": dict(mode="research", servers=["CLU", "WL", "CMB"], query=(
        "Can cluster abundances and cosmic shear be reconciled with the Planck CMB through a single, "
        "self-consistent cluster mass calibration? Use the cluster server's SPT-SZ Megacam weak-lensing shear "
        "profiles to fit NFW masses yourself and calibrate the SZ mass-observable relation, cross-match SPT/ACT/"
        "PSZ2 catalogs to transfer the calibration to PSZ2 (mass-bias 1-b), then predict counts with the real "
        "selection functions and infer sigma_8 (Omega_m from a CMB-derived prior you compute). Compare the "
        "resulting S_8 with cosmic-shear S_8 from the weak-lensing server's summary statistics (your own "
        "chi^2 over xi+/- data vectors scaled by S_8, released chains only as comparison) and with Planck. Survey "
        "the 2024-2026 literature (SPT-3G/DES clusters Bocquet+24, eRASS1 Ghirardini+24, ACT DR6 clusters, "
        "KiDS-Legacy) and identify the dominant systematic in each probe.")),
}


def main():
    job = sys.argv[1]
    spec = JOBS[job]
    follow = sys.argv[2] if len(sys.argv) > 2 else None
    query = Path(follow).read_text().strip() if follow else spec["query"]
    tag = Path(follow).stem if follow else "initial"
    servers = " ".join(f"--servers {shlex.quote(S[k])}" for k in spec["servers"])
    chat = job.lower()
    if spec["mode"] == "quick":
        mode = f"--quick --chat {chat} --max-rounds 40"
        if follow:  # follow-ups ask for bootstraps/likelihoods/projections -> allow code
            mode += " --coding --coding-auto"
    else:
        mode = (f"--chat {chat} --auto --max-waves 3 --workers 4 --max-tool-calls 160 --wall-clock 110")
        if follow:
            mode += " --coding --coding-auto"
    cmd = (f'source {SCR}/test-env.sh >/dev/null 2>&1; cd {ROOT}; "$HG_BIN" {shlex.quote(query)} '
           f"{servers} --project ramp-cosmo-novel {mode}")
    log = OUT / f"{job}-{tag}.out"
    (OUT / f"{job}-{tag}.query.txt").write_text(query + "\n")
    with open(log, "w") as fh:
        rc = subprocess.call(["bash", "-lc", cmd], stdout=fh, stderr=subprocess.STDOUT,
                             env={**os.environ, "MPLBACKEND": "Agg"})
    print(f"{job} {tag} rc={rc} log={log}")


if __name__ == "__main__":
    main()
