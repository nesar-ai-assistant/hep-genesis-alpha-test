"""Frontier research battery for hep-genesis-agent (10-day ramp, 2026-12-23 → 2027-01-02).

Nesar's ask: truly innovative, research-level questions that *combine* the MCP
server ecosystem (3-5 servers per run) and, where it is natural, HPC dispatch
(Polaris / Perlmutter via the bundled alcf-tools / nersc-tools + set_dispatch).

Design rules for every topic:
- A sharp, falsifiable research question (not a survey), with a stated
  deliverable (number with error, exclusion contour, consistency verdict).
- Requires >=3 MCP servers whose outputs must be *chained* (output of one is
  the input/prior of another) - not run side by side.
- An explicit "novelty hook": something a literature search alone cannot
  answer, so the agent has to compute.
- A "kill criterion" the critic can use to decide whether the hypothesis
  survived.
- hpc=True topics contain an embarrassingly-parallel grid/scan that the agent
  is told to dispatch to HPC (with --allow-hpc) when the local cost is high.

Servers (names are explicit: name=command:... so tool-name prefixes are valid
for Anthropic models - an unnamed command: spec yields 'serve-bbn.sh__tool',
which Claude-on-Argo rejects with tools.N.custom.name 400).
"""

SERVER_SCRIPTS = dict(
    sbbn="serve-sbbn.sh", idm="serve-idm.sh", hydro="serve-hydro.sh",
    bbn="serve-bbn.sh", gaia="serve-gaia.sh", spectra="serve-spectra.sh",
    lattice="serve-lattice.sh", sn="serve-sn.sh", galaxy="serve-galaxy.sh",
    cmb="serve-cmb.sh", wl="serve-wl.sh", clusters="serve-clusters.sh",
    desc="serve-desc.sh",
)

# Pass-2 adversarial and pass-3 synthesis prompts (same project/board).
PASS2 = (
    "ADVERSARIAL REVIEW of the prior run on this board: '{title}'. Act as a hostile referee. "
    "(1) List the three load-bearing claims of the current answer. (2) For each, design and EXECUTE one "
    "computation that could falsify it: a different dataset, a different server's independent estimate of "
    "the same quantity, a contrasting parameter point, or a systematic shift of realistic size. (3) Find one "
    "2025-2026 paper that disagrees and quantify the disagreement with tools. (4) Apply the kill criterion: "
    "'{kill}'. Post findings that explicitly say SURVIVED / WEAKENED / KILLED for each claim, with numbers."
)
PASS3 = (
    "SYNTHESIS for '{title}'. Using the full board (original + adversarial findings), produce the "
    "research-grade answer: the headline number(s) with uncertainty budget (statistical, modelling, "
    "emulator/tool systematics listed separately), a one-paragraph statement of what is NEW relative to "
    "the literature found, the single most decisive follow-up computation (and its HPC cost estimate if it "
    "needs a facility), and a draft abstract (<=200 words) suitable for an arXiv note. Run any final "
    "computation needed to close an open direction, then write the report."
)

TOPICS = [
    # ---------------------------------------------------------------- 1
    dict(slug="neff-tension-bridge", title="Can one ΔN_eff reconcile BBN, CMB and the H0 ladder?",
         servers=["bbn", "sbbn", "cmb", "sn", "galaxy"], hpc=True,
         kill="the ΔN_eff needed to move H0 by >=2 km/s/Mpc is excluded at >2σ by joint Yp+D/H",
         query=(
             "Research question: is there a single value of extra radiation ΔN_eff (from a thermalised eV-scale "
             "sterile neutrino or dark radiation) that simultaneously (a) keeps primordial Yp and D/H within 2σ "
             "of observation, (b) is allowed by Planck/ACT CMB, and (c) shifts the inferred H0 from BAO+CMB "
             "toward the SN-ladder value enough to matter? Chain the servers: scan ΔN_eff in [0,0.6] with the "
             "BBN tools (scan_bbn_grid over ΔN_eff × ω_b; dispatch the 2-D grid to HPC if it is >200 points), "
             "translate a thermalised sterile neutrino's mixing into ΔN_eff with the sterile-nu tools "
             "(check_sterile_nu_sbl_anomaly at the SBL best fit), use the CMB chain tools for the N_eff-H0 "
             "degeneracy direction, and refit DESI DR2 BAO (fit_bao_cosmology) and Pantheon+ (fit_sn_cosmology) "
             "to see how much the H0/r_d inference moves under the r_d shrinkage implied by each ΔN_eff. "
             "Deliverable: the allowed ΔN_eff window from each probe, their overlap (or proof of none), and "
             "the maximum H0 shift achievable inside the overlap.")),
    # ---------------------------------------------------------------- 2
    dict(slug="baryon-s8-closure", title="Is the S8 tension a baryonic-feedback artifact? A three-probe closure test",
         servers=["hydro", "wl", "clusters", "desc", "cmb"], hpc=True,
         kill="the feedback strength required to close S8 over-depletes cluster gas fractions by >2σ",
         query=(
             "Research question: can AGN feedback strong enough to explain the DES Y3/KiDS cosmic-shear S8 deficit "
             "relative to Planck survive the cluster gas-fraction and thermal-profile constraints? Chain: (1) with "
             "the hydro emulator predict Pk_ratio (baryonic suppression) across its feedback parameter range at "
             "z=0.5 and z=1; (2) feed those suppression curves into the DESI CCL tools (ccl_baryon_boost or a "
             "modified P(k)) and compute ξ± for a DES-Y3-like n(z) to find the suppression needed to move S8 from "
             "the Planck value to the WL value; (3) for the SAME emulator parameters predict cluster gas density "
             "(CGD) and temperature (CTP) profiles and compare their implied gas fractions with the cluster "
             "server's weak-lensing masses / mass-calibration comparisons; (4) get the Planck S8 and the WL "
             "chains from the CMB and WL servers. A dense feedback-parameter scan of steps (1)-(3) is a natural "
             "HPC job; dispatch it if local evaluation exceeds ~10 minutes. Deliverable: the feedback region that "
             "closes S8, the region allowed by clusters, and whether they overlap.")),
    # ---------------------------------------------------------------- 3
    dict(slug="sterile-dm-multimessenger", title="Sterile-neutrino DM: the last open window after BBN, X-ray, Lyα and structure",
         servers=["sbbn", "bbn", "spectra", "galaxy", "hydro"], hpc=True,
         kill="no (m_s, sin²2θ) point with Ω_s ≥ 0.1 Ω_DM survives all four constraints",
         query=(
             "Research question: map the surviving (m_s, sin²2θ) window for sterile-neutrino dark matter after "
             "combining BBN (sterile-nu and BBN servers), X-ray line limits (predict_sterile_nu_xray_line versus the "
             "3.5 keV line and NuSTAR/XMM limits from the literature), the small-scale matter power-spectrum cutoff "
             "(compute the WDM-like suppression with the spectra server's P(k) for the equivalent thermal-relic "
             "mass and compare with Lyα bounds), and galaxy/satellite abundance proxies (GSMF low-mass end from "
             "the hydro emulator). Run scan_sterile_nu_parameters on a fine grid (dispatch to HPC if >400 points) "
             "and overlay all constraints with plot_sterile_nu_exclusion. Novelty hook: quantify how much of the "
             "window is closed by the BBN-only constraint versus the structure-formation constraint, and whether "
             "resonant (Shi-Fuller) production reopens any of it. Deliverable: exclusion plot + the area fraction "
             "of the window that survives.")),
    # ---------------------------------------------------------------- 4
    dict(slug="dark-energy-systematics-audit", title="Is DESI's w0wa preference driven by one SN sample's calibration?",
         servers=["sn", "galaxy", "cmb", "desc"], hpc=False,
         kill="w0wa preference drops below 2σ under any single plausible SN systematic shift",
         query=(
             "Research question: decompose the DESI DR2 BAO + CMB + SN evidence for evolving dark energy into "
             "per-sample contributions. (1) Fit w0waCDM to DESI DR2 BAO alone and with a Planck Gaussian prior "
             "(fit_bao_cosmology). (2) Combine separately with Pantheon+, DES-SN5YR and Union3 (fit_sn_cosmology, "
             "compare_sn_samples). (3) Introduce a redshift-dependent magnitude offset Δm(z) = δ·(z>0.1) of "
             "realistic size (0.01-0.04 mag, cf. the DES Dovekie recalibration and host-mass-step evolution) "
             "and re-fit with standardize_sn_salt2 where catalog-level data exist. (4) Cross-check the "
             "distance-redshift relation with the CCL tools. Deliverable: Δχ²(w0wa vs ΛCDM) per SN sample, the "
             "δ needed to erase each preference, and a verdict on whether the signal is calibration-limited.")),
    # ---------------------------------------------------------------- 5
    dict(slug="qcd-transition-relics", title="QCD crossover imprints: from lattice EoS to relic abundance and BBN",
         servers=["lattice", "idm", "bbn", "sbbn"], hpc=False,
         kill="the lattice-EoS correction changes the relic density by <1% for all masses tested",
         query=(
             "Research question: by how much does using the lattice-QCD equation of state (g_*, g_*s through the "
             "crossover at T≈155 MeV) instead of an ideal-gas step change (a) the freeze-out abundance of "
             "WIMPs/inelastic DM with masses 3-30 GeV (freeze-out temperature near the crossover) and (b) "
             "sterile-neutrino Dodelson-Widrow production peaking at T≈130 MeV (m_s/keV)^(1/3)? Use the lattice "
             "server (compute_qcd_eos, speed of sound, HRG) to get g_*(T); use the inelastic-DM tools for relic "
             "density versus mass (scan masses whose x_f places T_f in 100-300 MeV) and the sterile-nu tools for "
             "production fractions; propagate any change in N_eff/entropy to BBN. Novelty hook: produce a "
             "correction table Δ(Ωh²)/Ωh² versus mass attributable purely to the EoS treatment, and state which "
             "mass range needs lattice-accurate thermodynamics for a 1% relic prediction.")),
    # ---------------------------------------------------------------- 6
    dict(slug="cluster-cosmology-crosscheck", title="Cluster counts vs CMB σ8 with a physically modelled hydrostatic bias",
         servers=["clusters", "hydro", "cmb", "wl"], hpc=True,
         kill="the (1-b) required for counts–CMB concordance lies outside the hydro emulator's feedback range",
         query=(
             "Research question: derive the hydrostatic mass bias (1-b) from first principles with the hydro "
             "emulator (cluster CGD/CTP profiles → hydrostatic mass vs true mass across feedback parameters and "
             "z=0.1-0.5), then ask whether that physically modelled bias reconciles Planck PSZ2/eRASS1/ACT DR6 "
             "cluster counts (predict_cluster_counts_lcdm with the real selection function) with the Planck CMB "
             "σ8 (CMB chain tools), cross-checked against weak-lensing masses (fit_cluster_wl_mass, "
             "compare_mass_calibration). Dispatch the feedback × redshift × σ8 count-prediction grid to HPC if "
             "large. Deliverable: (1-b)(z, feedback) from the emulator, the (1-b) required by counts, and the "
             "tension in σ.")),
    # ---------------------------------------------------------------- 7
    dict(slug="gaia-wd-cooling-axions", title="White-dwarf luminosity function as a probe of extra cooling",
         servers=["gaia", "lattice", "bbn"], hpc=False,
         kill="the Gaia WDLF slope at M_bol 8-12 matches standard cooling within errors, leaving no room for extra cooling",
         query=(
             "Research question: use the Gaia 100-pc white-dwarf sample to place an independent bound on anomalous "
             "stellar cooling (axion-electron coupling g_ae or neutrino magnetic moment). (1) Build the white-dwarf "
             "luminosity function from Gaia (plot_white_dwarfs, plot_gaia_luminosity_function, quality filters); "
             "(2) fit its slope in the regime where neutrino/axion cooling competes with photon cooling; (3) "
             "compare with the standard-cooling expectation (literature) and convert a slope excess/deficit into "
             "a g_ae bound using published scaling; (4) sanity-check that the implied extra relativistic degrees "
             "of freedom are BBN-safe (BBN server). Novelty hook: do this end-to-end from public Gaia data within "
             "the agent and compare the bound to the red-giant tip and WD-pulsation bounds.")),
    # ---------------------------------------------------------------- 8
    dict(slug="fisher-vs-real-data", title="Do LSST-Y1 forecasts match what current data actually deliver?",
         servers=["desc", "wl", "galaxy", "sn"], hpc=True,
         kill="forecast σ(S8) is within 20% of the real DES Y3 posterior width after scaling for area/depth",
         query=(
             "Research question: calibrate forecast optimism. (1) With augur, build a DES-Y3-like (not LSST) "
             "shear-only Fisher forecast (area 4143 deg², n_eff≈5.6/arcmin², DES Y3 n(z)) and compute "
             "σ(S8), σ(Ω_m); (2) compare with the actual DES Y3 chain widths from the WL server "
             "(analyze_wl_chain); (3) identify which nuisance (IA, photo-z shifts, shear bias, baryons) closes "
             "the gap by adding them one at a time; (4) apply the calibrated optimism factor to the LSST-Y1 "
             "forecast and to a joint WL+BAO(DESI)+SN forecast. If a firecrown chain is needed to validate the "
             "Fisher ellipse, run it on HPC (firecrown_run_chain with dispatch). Deliverable: optimism factor per "
             "parameter and an honest LSST-Y1 S8 forecast.")),
    # ---------------------------------------------------------------- 9
    dict(slug="inelastic-dm-full-chain", title="Inelastic DM: relic target vs direct detection vs BBN in one consistent model",
         servers=["idm", "bbn", "sbbn", "lattice"], hpc=True,
         kill="no mass-splitting δ gives the correct relic density while evading XENONnT/LZ and BBN",
         query=(
             "Research question: for inelastic (pseudo-Dirac) dark matter with mass 10 GeV-2 TeV and splitting "
             "δ = 1-300 keV, find the parameter region that simultaneously gives Ωh²=0.12 (compute_relic_density), "
             "evades current direct detection including annual modulation (check_all_constraints, "
             "predict_annual_modulation, scan_mass_splitting), and is safe from late decays of the excited state "
             "altering BBN (use the BBN tools to bound injected energy / ΔN_eff). Use the lattice EoS for g_* "
             "at freeze-out below 1 GeV. The (m, δ) grid is a natural HPC job—dispatch if >300 points. "
             "Deliverable: the viable (m, δ) region map and the next-generation experiment that would close it.")),
    # ---------------------------------------------------------------- 10
    dict(slug="growth-index-consistency", title="Is the growth of structure consistent with GR given expansion history?",
         servers=["galaxy", "wl", "clusters", "cmb", "sn"], hpc=False,
         kill="the fitted growth index γ is within 1σ of 0.55 using all probes",
         query=(
             "Research question: fit the growth index γ (f = Ω_m(z)^γ) jointly from redshift-space distortions "
             "(plot_fsigma8 data from the galaxy server), cluster counts (cluster server LCDM-count predictions vs "
             "observed), and weak-lensing S8 (WL chains), with the expansion history fixed by SN (Pantheon+) + "
             "BAO (DESI DR2) + CMB θ*. Quantify the deviation from γ=0.55 (GR), test whether it is driven by one "
             "probe, and check whether a w0wa background (from topic DESI fits) shifts γ back. Deliverable: γ ± σ "
             "for each probe and combined, and a consistency verdict.")),
]


def server_args(keys, scripts_dir):
    """Named --servers specs (name=command:...) — valid tool-name prefixes."""
    return " ".join(f"--servers {k}=command:{scripts_dir}/{SERVER_SCRIPTS[k]}" for k in keys)
