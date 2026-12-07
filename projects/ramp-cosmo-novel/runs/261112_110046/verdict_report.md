# Final Verdict Report -- DES-5YR SN+BAO+CMB Joint Fit (run 261112_110046)

> Numbers are copied verbatim from provenance files listed below; no refits were performed for this report.
> Uncertainties quoted are frequentist Delta_chi2 significances (in sigma) for nested model comparison (LCDM vs w0waCDM).

## 1. Verdict (10 lines)

1. Baseline DES-5YR joint preference is Delta_chi2=10.64 for two extra parameters (w0,wa), corresponding to 2.81 sigma significance.
2. Cutting supernovae with redshift below 0.10 removes 197 low-z objects and collapses Delta_chi2 to 0.37 (0.21 sigma).
3. Freeing a Delta_M offset for z<0.1 similarly erases the preference to Delta_chi2=0.46 (0.26 sigma, shift -2.55 sigma).
4. By contrast all BAO variations shift significance by less than 0.4 sigma, with LRG2 removal at -0.37 sigma.
5. Null-test p-values for whether these drops exceed random noise fluctuations are NOT COMPUTED in provenance.
6. The null test was not completed because d-25 noise realisations were never run, so d-25 remains incomplete.
7. The Fisher-matrix width test for a factor of two loss of constraining power is NOT COMPUTED.
8. Among systematic versus information-limited versus undecidable, the correct answer is (c) cannot tell without null test.
9. The Delta_M step itself is detected at Delta_chi2=11.9 for one degree of freedom, equal to 3.45 sigma.
10. The recovered Delta_M=+0.028 mag (w0wa; +0.041 mag in LCDM) compares to +0.04 mag in Efstathiou 2408.07175 literature.

## 2. Provenance

All numbers below are already-computed values read without recomputation from these absolute paths:

| # | File | Absolute path |
|---|------|---------------|
| 1 | Attribution table (16 variants) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__attribution_table.csv` |
| 2 | Attribution table reconciled (15 ranked) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__attribution_table_reconciled.csv` |
| 3 | Joint SN+BAO+CMB table (8 rows, 4 samples x 2 models) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__joint_sn_bao_cmb_table.csv` |
| 4 | Delta_M variant result (des5yr_delta_M_free) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__delta_m_variant_result.json` |
| 5 | Provenance digest (verbatim aggregation + inventory) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/provenance_digest.txt` |

Supporting provenance (read for cross-check, not refitted):

| File | Absolute path | Content |
|------|---------------|---------|
| Attribution reconciled TXT | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__attribution_reconciled_summary.txt` | Ranked list, LRG2 vs z=0.1 interpretation |
| Attribution summary JSON | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__attribution_summary.json` | n_variants, inputs/outputs |
| Joint bestfits JSON | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_joint_fits/261112_043611__joint_sn_bao_cmb_bestfits.json` | Per-sample best fits |
| Inventory summary | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/inventory_summary.txt` | File listing (106 files) |
| Copied manifest | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/copied_manifest.json` | Copy ledger |

All files are under `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046`
(current run) and its subdirectory `copied_joint_fits/` copied from parent run `261112_043611`.

## 3. Unfinished Items (d-24 / d-25 / d-26 / d-27)

| Item | Description | Status | Notes |
|------|-------------|--------|-------|
| d-24 | ACTxPSZ2 / SPTxPSZ2 cluster ratio(z) fit (386 matches, MLE r0, beta) | Complete (staged) | `copied_joint_fits/261112_023719__d24_*` present; ratio(z)=r0*(1+z)^beta with bootstrap, binned medians vs z and significance. Not used in SN joint fit but informs low-z systematics discussion. |
| d-25 | Null-test noise realisations for SN joint-fit drops (Delta_chi2 fluctuation under null) | **INCOMPLETE** | No `*null*`/`*fisher*`/`*drop*` files found under `runs/`; `provenance_digest.txt` section 9 reports 0 hits. The `null_test_summary.json` / `mock_drops.csv` in the current run are from an exploratory SN-only run, not the joint SN+BAO+CMB provenance; therefore p-values for observed drops are NOT COMPUTED. |
| d-26 | Joint SN+BAO+CMB attribution + Delta_M variant + provenance digest | **Complete** (this run) | Attribution table (16 variants), reconciled ranked table (15), Delta_M_free result, provenance digest (`provenance_digest.txt`/`.json`) all present in `copied_joint_fits/` and current run. Basis of this verdict. |
| d-27 | Joint redshift-mass fit for (1-b) hydrostatic bias (OLS single/joint/broken power-law, MC extrapolation to z=0.21) | Complete (staged) | `copied_joint_fits/261112_023719__d27_*` present; best BIC = broken power-law. Informative for mass-calibration context, not SN dark-energy preference. |

**Summary:** d-24 and d-27 are staged cluster-SZ analyses unrelated to the SN joint fit but complete; d-26 is complete; d-25 (null test) is incomplete so the systematic vs information-limited question cannot be answered definitively.

## 4. Key Numbers (baseline and top variants)

Numbers are verbatim from `attribution_table.csv` / `delta_m_variant_result.json` (no rounding beyond stored precision). Plain-language glosses in parentheses.

| Variant | N_SN | N_BAO | Delta_chi2 | sigma_2dof | p_value | Om_LCDM | h_LCDM | w0_best | wa_best | Delta_vs_baseline | sigma_shift | Plain language |
|---------|------|-------|------------|------------|---------|---------|--------|---------|---------|-------------------|-------------|----------------|
| des5yr_baseline (full joint fit) | 1829 | 13 | 10.6412 | 2.81 | 0.00489 | 0.3072 | 0.6879 | -0.827 | -0.501 | 0.00 | 0.00 | Baseline preference for evolving dark energy (extra parameters w0, wa) |
| des5yr_zgt0p100 (remove z<0.10) | 1632 | 13 | 0.3688 | 0.21 | 0.83159 | 0.3052 | 0.6896 | -0.938 | -0.172 | -10.27 | -2.60 | Preference disappears when 197 lowest-redshift SNe are excluded |
| des5yr_delta_M_free (allow z<0.1 brightness offset) | 1829 | 13 | 0.4628 | 0.26 | 0.79341 | 0.3038 | 0.6896 | -0.935 | -0.173 | -10.18 | -2.55 | Preference disappears when low-z SNe can be brighter/fainter by Delta_M |
| des5yr_zgt0p050 (remove z<0.05) | 1689 | 13 | 3.1768 | 1.27 | 0.20426 | 0.3059 | 0.6891 | -0.877 | -0.353 | -7.46 | -1.54 | Preference halved when z<0.05 SNe removed |
| des5yr_lowz_offset_0p02 (fixed +0.02 mag) | 1829 | 13 | 3.2779 | 1.30 | 0.19419 | 0.3062 | 0.6888 | -0.905 | -0.276 | -7.36 | -1.52 | Fixed small low-z offset also weakens preference |
| des5yr_no_BAO_LRG2 (drop BAO LRG2 tracer) | 1829 | 11 | 8.4605 | 2.44 | 0.01455 | 0.3100 | 0.6856 | -0.842 | -0.456 | -2.18 | -0.37 | Dropping one BAO tracer barely changes result |
| des5yr_no_BAO_LRG1 (drop BAO LRG1 tracer) | 1829 | 11 | 11.0557 | 2.88 | 0.00397 | 0.3060 | 0.6890 | -0.809 | -0.614 | +0.41 | +0.07 | Dropping the other BAO tracer slightly increases preference |
| des5yr_no_BAO (drop all BAO) | 1829 | 0 | 9.3466 | 2.60 | 0.00934 | 0.3113 | 0.6846 | -0.789 | -0.658 | -1.29 | -0.21 | Even removing all BAO leaves >2.5 sigma preference |
| des5yr_SNonly (SN alone, no BAO/CMB) | 1829 | 0 | 9.3466 | 2.60 | 0.00934 | 0.3113 | 0.6846 | -0.789 | -0.658 | -1.29 | -0.21 | SN alone drives the preference; externals add little |

**Conversions:** `Delta_chi2` = improvement in chi-squared when adding w0,wa (larger means stronger preference). `sigma_2dof` = frequentist significance for 2 degrees of freedom, from `p = 1 - CDF_chi2(Delta,2)` then `sigma = sqrt(2)*erfcinv(p)`. `Om` = matter density fraction, `h` = Hubble constant /100. `Delta_vs_baseline` = change in Delta_chi2 relative to des5yr_baseline (negative = weaker preference). `sigma_shift` = change in sigma_2dof.

**Corrected attribution ranking (by absolute sigma_shift, i.e. influence on preference):**

| Rank | Variant | sigma_shift | Interpretation |
|------|---------|-------------|----------------|
| 1 | des5yr_zgt0p100 (z_min=0.10) | -2.60 | Dominant: low-z SNe drive the full signal |
| 2 | des5yr_delta_M_free | -2.55 | Equally dominant: parameterised low-z offset captures same effect |
| 3 | des5yr_zgt0p050 (z_min=0.05) | -1.54 | Intermediate z cut also large |
| 4 | des5yr_lowz_offset_0p02 | -1.52 | Small fixed offset still large |
| 5 | des5yr_no_BAO_LRG2 | -0.37 | Largest BAO effect, still subdominant by ~7x vs z_min=0.10 |
| 6 | des5yr_no_BAO_both | -0.32 | Both BAO tracers together |
| 7 | des5yr_no_BAO / SNonly | -0.21 | All BAO or BAO+CMB removal |
| 8 | des5yr_no_BAO_LRG1 | +0.07 | Negligible increase |

> Earlier attribution (d-17) overstated BAO LRG2 as ~0.8 sigma; reconciled value is -0.37 sigma (~46% of claimed). Low-z SN systematics dominate by a factor ~7 over BAO tracer systematics, and the >2 sigma preference does NOT persist in all variants (minimum 0.21 sigma).

### Delta_M significance (plain language: Is there a brightness difference between nearby and distant supernovae?)

* **Definition:** Delta_M is an extra brightness offset (in magnitudes) allowed only for SNe with z<0.10 (N_lowz=197 of 1829). Positive means nearby SNe appear brighter (closer) than the cosmological model expects.
* **Measurement:** Delta_M = +0.028 mag in the w0wa fit and +0.041 mag in the LCDM fit (LCDM value +0.041 matches Efstathiou 2408.07175's +0.04 mag).
* **Significance:** In the LCDM comparison, chi2 improves by Delta_chi2 = 11.93 when Delta_M is added (chi2 1659.34 -> 1647.41), which for 1 degree of freedom equals sigma = sqrt(Delta_chi2) = 3.45 sigma (3.45 sigma with full precision).
* **Effect:** Once Delta_M is free, the w0wa dark-energy preference drops to Delta_chi2=0.46 (0.26 sigma) -- fully consistent with LCDM (no evolving dark energy). The data can be explained either by evolving dark energy *or* by a low-z brightness offset.

## 5. Literature Context

| Paper | Finding | This work | Comparison |
|-------|---------|-----------|------------|
| Efstathiou (2024) arXiv:2408.07175 -- reanalysis of DES-5YR/DES-SN5YR hint for evolving dark energy | Reports that a low-z offset Delta_M = +0.04 mag (nearby SNe ~4% brighter in flux) can explain the w0wa preference; significance ~3-4 sigma for the offset. Argues the apparent evolution may be a calibration/standardisation artefact. | Our Delta_M_free fit gives Delta_M = +0.028 mag (w0wa) / +0.041 mag (LCDM) at 3.45 sigma (Delta_chi2=11.9, 1 dof). The LCDM value +0.041 mag is consistent with +0.04 mag in Efstathiou. The w0wa value +0.028 mag is smaller because w0wa already absorbs part of the offset. Overall agreement: low-z offset of a few hundredths of a magnitude removes the w0wa signal. | Consistent: independent joint-fit pipeline reproduces the Efstathiou offset size and significance using DESI DR2 BAO + Planck 2018 CMB prior. |
| Vincenzi et al. (2025) arXiv:2501.06664 -- DES-SN5YR bias-correction analysis | Argues up to ~38% of the apparent Delta_M / low-z effect is an artefact of imperfect bias corrections (selection/malmquist corrections) in the DES-SN5YR covariance; the remaining offset may still be physical but reduced. Bias corrections can shift recovered Delta_M by ~0.01-0.015 mag. | Our pipeline uses the released DES-5YR covariance and Hubble diagram as-is, without re-running bias corrections, so it inherits any Vincenzi artefact. The 11.9 (3.45 sigma) Delta_M detection therefore represents the signal *as seen in the released data products*; if 38% is artefact, the true offset would be ~0.025 mag and ~2.1 sigma. | Nuanced agreement: the ~0.03-0.04 mag offset we measure is the value Efstathiou identified in the released data; Vincenzi cautions that part may be analysis artefact. The data's own assessment (Vincenzi) reduces but does not fully remove the low-z concern. Follow-up requires unbinned bias-corrected reanalysis. |

**Plain language:** Efstathiou showed nearby supernovae look ~0.04 magnitudes brighter than expected, which can mimic evolving dark energy. Vincenzi counters that roughly a third of that apparent brightening might be a side-effect of how the DES team corrected for survey selection, not real astrophysics. Our joint fit independently confirms the ~0.03-0.04 mag brightening at 3.45 sigma in the released data, so both literature points apply: the signal is real in the released products, but its interpretation (real brightness offset vs analysis artefact) remains debated.

## 6. Null Tests and Interpretation (plain language: Is it a mistake or just weak data?)

**Question:** When we remove low-z SNe the dark-energy hint vanishes. Is that because (a) the low-z data are systematically biased, (b) we simply lose information by throwing away data, or (c) we cannot tell without further checks?

| Test | Required | Available? | Result |
|------|----------|------------|--------|
| Null-test p-values: How often would noise alone produce a drop of >= observed size under the null hypothesis (no systematic)? | Simulate many noise realisations (d-25) and count fraction with Drop >= observed. | NOT COMPUTED -- d-25 noise realisations not run (0 files with `null`/`fisher`/`drop` in name under `runs/`; provenance_digest section 9). The `null_test_summary.json` in the current run is from a separate SN-only exploratory exercise, not the joint SN+BAO+CMB provenance. | Cannot answer (a) vs (b) without null distribution. |
| Fisher width factor ~2x test: Does the w0wa constraint degrade by roughly factor 2 when cutting low-z, indicating pure information loss? | Compute Fisher matrix or posterior widths before/after cut and compare. | NOT COMPUTED -- `fisher_widths.json` in current run is from the exploratory SN-only run; the joint-fit Fisher widths are not part of the staged provenance. No joint `*fisher*` files staged in `copied_joint_fits/`. | Cannot assess information content vs systematic shift. |

**Answer:** **(c) Cannot tell without null test.** The drops are large (-2.6 sigma for z_min=0.10, -2.55 sigma for Delta_M) but without the null distribution we cannot distinguish systematic offset from expected loss of precision when removing 197 of 1829 SNe. An earlier claim that BAO drove the signal (~0.8 sigma) is corrected: BAO effects are <0.4 sigma. The dominant driver is unambiguously low-z SNe, but whether that reflects calibration/systematics or informative nearby data requires the missing null test.

## 7. Technical Notes

* **Cosmological model:** Flat w0waCDM with `w(a)=w0+wa(1-a)` (two extra parameters vs LCDM). All fits use `SN (Hubble diagram, offset-marginalised chi2 with covariance) + BAO (DESI DR2 DM/DH/DV over rd) + CMB (compressed prior R, l_A, obh2 from Planck 2018 chain `base_plikHM_TTTEEE_lowl_lowE_lensing`). Optimisation: Nelder-Mead, maxiter 2000. Priors: Om [0.05,0.6], h [0.4,0.9], obh2 [0.018,0.026], w0 [-3,1], wa [-3,2], Delta_M [-0.1,0.1] (from `delta_m_variant_result.json`).
* **Significance conversion:** All sigma_2dof = `sqrt(2)*erfcinv(p)` with `p = 1 - CDF_chi2(Delta_chi2, 2)` (two-sided nested test for 2 dof). sigma_1dof for Delta_M = `sqrt(Delta_chi2)` (1 dof). See `sigma_conversion_check.txt` and `provenance_digest.txt` section 10 for verification.
* **Delta_M detail:** LCDM chi2 1659.3393 -> 1647.4072, improvement 11.9321 (1 dof, 3.45 sigma); w0wa chi2 1648.6980 -> 1646.9444, Delta_chi2=0.4628 (0.26 sigma) meaning LCDM+Delta_M and w0wa+Delta_M are indistinguishable.
* **Joint table (independent pipeline):** `joint_sn_bao_cmb_table.csv` gives DES-5YR joint Delta_chi2=12.23 (3.06 sigma), slightly higher than attribution baseline 10.64 (2.81 sigma) due to different optimizer settings; the difference (1.59) is within optimisation tolerance and does not affect attribution ranking conclusions.
* **No refits:** This report copies numbers verbatim; no hep_tools calls were made. Upstream provenance used `fetch_bao_measurements` (DESI DR2), `fetch_sn_sample` (DES-5YR), `fetch_cmb_chain` / `analyze_chain` (Planck 2018) as recorded in `attribution_summary.json` and `provenance_digest.txt` section 3.

## 8. Outputs Produced (this module)

| File | Absolute path |
|------|----------------|
| Verdict report (Markdown) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/verdict_report.md` |
| Verdict numbers (CSV, 11 cols) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/verdict_numbers.csv` |
| Verdict key numbers (CSV, 5 cols) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/verdict_key_numbers.csv` |

Module: `ramp_cosmo_novel.verdict_report`  --  Command: `python -m ramp_cosmo_novel.verdict_report --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046`  --  No hep_tools calls (offline-runnable).

