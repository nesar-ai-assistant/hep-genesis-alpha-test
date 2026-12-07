# d24 extrapolation to z=0.21 -- Monte Carlo propagation and selection check

Generated from `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/xmatch_planck_psz2__act_dr6.csv` (N=386) and fit `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/d24_fit_results.json`.

## 1. Pivot extrapolation method

From MLE: `lnR = ln(r0) + beta_R*ln(1+z)` with `R = ACT/PSZ2`, `(1-b)=1/R`. At pivot `zp`, `lnR_pivot = ln(r0)+beta_R*ln(1+zp)`, `(1-b)_pivot = exp(-lnR_pivot)`, `beta_1b = -beta_R`. Pivot form: `(1-b)(z) = (1-b)_pivot * ((1+z)/(1+zp))^beta_1b`.

For each `zp` in [0.3, 0.5] we refit `lnR = a_p + b*xp` where `xp=ln((1+z)/(1+zp))` via OLS: `beta_ols=(X^T X)^{-1} X^T y`, `sigma2=RSS/(n-2)`, `cov=sigma2*inv(X^T X)`. Then `(1-b)_pivot=exp(-a_p)`, `beta_1b=-b`. Draw 10 000 samples `(a_p,b)~N([a_p,b],cov)` and compute `(1-b)_z021 = exp(-a_draw) * ((1+0.21)/(1+zp))^{-b_draw}`.

### Fit reference from d24_fit_results.json

| sample | N | r0 | beta_R | sigma_ln | beta sig |
|---|---|---|---|---|---|
| ACT_full | 386 | 1.305±0.058 | -0.361±0.151 | 0.266±0.017 | -2.39σ |
| ACT_cut | 146 | 1.419±0.088 | -0.307±0.216 | 0.240±0.029 | -1.42σ |

### OLS pivot fits (analytical covariance)

| sample | z_pivot | a_p=lnR_pivot | se_a | b=beta_R | se_b | cov(a,b) | corr | sigma2 | (1-b)_pivot med |
|---|---|---|---|---|---|---|---|---|---|
| full (N=386) | 0.3 | 0.1559 | 0.0191 | -0.4036 | 0.1612 | 6.4287e-04 | 0.208 | 0.1353 | 0.8552 [0.839,0.872] |
| full (N=386) | 0.5 | 0.0982 | 0.0329 | -0.4036 | 0.1612 | 4.3629e-03 | 0.822 | 0.1353 | 0.9062 [0.877,0.936] |
| cut (N=146, snr_a>7 & snr_b>7) | 0.3 | 0.2619 | 0.0291 | -0.2909 | 0.2393 | 2.1816e-03 | 0.313 | 0.1117 | 0.7691 [0.748,0.792] |
| cut (N=146, snr_a>7 & snr_b>7) | 0.5 | 0.2203 | 0.0514 | -0.2909 | 0.2393 | 1.0374e-02 | 0.843 | 0.1117 | 0.8032 [0.763,0.845] |

## 2. Extrapolation to z=0.21 results

Target `z=0.21`, factor `f(zp)=(1+0.21)/(1+zp)`, MC N=10000, seed 42 (sample offset +10).

| sample | z_pivot | median | p16 | p84 | mean | std | (1-b)_pivot med | factor | delta_vs_other |
|---|---|---|---|---|---|---|---|---|---|
| full (N=386) | 0.3 | 0.8311 | 0.8142 | 0.8478 | 0.8312 | 0.0169 | 0.8552 | 0.9308 | -0.0002 |
| full (N=386) | 0.5 | 0.8313 | 0.8147 | 0.8479 | 0.8313 | 0.0168 | 0.9062 | 0.8067 | -0.0002 |
| cut (N=146, snr_a>7 & snr_b>7) | 0.3 | 0.7531 | 0.7325 | 0.7752 | 0.7537 | 0.0215 | 0.7691 | 0.9308 | -0.0008 |
| cut (N=146, snr_a>7 & snr_b>7) | 0.5 | 0.7539 | 0.7326 | 0.7754 | 0.7542 | 0.0216 | 0.8032 | 0.8067 | -0.0008 |

### Pivot sensitivity

- **full (N=386)**: Δ = median_0.3 - median_0.5 = **-0.00018**, mean σ = **0.0169**, |Δ|/σ = **0.010** if σ>0, status **pivot-insensitive ( <0.05 and < statistical error)**. Δ<0.05 → pivot-insensitive within required tolerance. 
- **cut (N=146, snr_a>7 & snr_b>7)**: Δ = median_0.3 - median_0.5 = **-0.00078**, mean σ = **0.0215**, |Δ|/σ = **0.036** if σ>0, status **pivot-insensitive ( <0.05 and < statistical error)**. Δ<0.05 → pivot-insensitive within required tolerance. 

Expected: Δ≈0 by construction (same underlying OLS model, exact transformation a_p(0.5)=a_p(0.3)+b*ln(1.5/1.3)). Residual Δ is Monte Carlo sampling noise (~σ/√N_MC ≈ 0.0005) and numerical; confirms internal consistency. Small Δ does not guarantee absence of model misspecification (curvature).

Quantified systematic floor: σ_sys,pivot ≈ |Δ|; total error σ_tot = √(σ_stat² + σ_sys²). Here σ_sys <0.002, negligible vs σ_stat ~0.02-0.03.

## 3. Selection difference check -- N(z)

Bins: [0.0, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2, 2.0]

| catalog | N_total | median z | mean z | frac z<0.2 | frac z<0.3 | counts per bin | fractions |
|---|---|---|---|---|---|---|---|
| psz2 | 1093 | 0.224 | 0.250 | 0.433 | 0.665 | [228, 245, 254, 269, 92, 5, 0] | ['0.209', '0.224', '0.232', '0.246', '0.084', '0.005', '0.000'] |
| act | 10040 | 0.576 | 0.620 | 0.055 | 0.149 | [106, 449, 944, 2540, 3400, 2081, 520] | ['0.011', '0.045', '0.094', '0.253', '0.339', '0.207', '0.052'] |
| matched_full | 386 | 0.251 | 0.277 | 0.324 | 0.614 | [49, 76, 112, 109, 38, 2, 0] | ['0.127', '0.197', '0.290', '0.282', '0.098', '0.005', '0.000'] |
| matched_cut | 146 | 0.232 | 0.260 | 0.377 | 0.705 | [22, 33, 48, 31, 10, 2, 0] | ['0.151', '0.226', '0.329', '0.212', '0.068', '0.014', '0.000'] |

### Parent catalog comparison

- PSZ2 median z=0.224 (N=1093, z<0.2 43.3%, z<0.3 66.5%) vs ACT median z=0.576 (N=10040, z<0.2 5.5%, z<0.3 14.9%).
- PSZ2 z-binned N: [228, 245, 254, 269, 92, 5, 0] (bins [0.0, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2, 2.0]); ACT: [106, 449, 944, 2540, 3400, 2081, 520]. ACT is deeper (higher median, tail to z=2) but strongly under-represents low z: only 555 ACT clusters at z<0.2 vs 473 PSZ2, despite 9× larger total sample.
- Matched calibrators median z=0.251 (full 32.4% at z<0.2, 61.4% at z<0.3) intermediate, close to PSZ2, confirming selection of overlapping high-mass systems.

### Low-z mass comparison (Malmquist)

- PSZ2 z<0.2 median M500=3.25 (1e14 Msun), mean 3.45; z 0.2-0.3 median 5.01.
- ACT z<0.2 median M500=2.72, mean 3.41; z 0.2-0.3 median 2.88.
- Matched full z<0.2 PSZ2 med 3.77 ACT med 4.44; cut similar.

At z<0.2 ACT median M500=2.72 is LOWER than PSZ2 median 3.25 (1e14 Msun), despite fewer ACT detections (ACT 5.5% vs PSZ2 43.3% at z<0.2). This reflects ACT's higher mass threshold at low z due to extended-source filtering (10040 vs 1093 total but only 555 ACT at z<0.2 vs 473 PSZ2). Matched low-z PSZ2 median 3.77 and ACT median 4.44 are higher than parent PSZ2, indicating matched sample is mass-selected (Malmquist): only the high-mass tail of the low-z population is jointly detected.

### Validity of linear power-law extrapolation to z=0.21

Linear power-law model lnR=ln(r0)+beta*ln(1+z) calibrated at median z~0.251 (full 32.4% at z<0.2, 61.4% at z<0.3; PSZ2 parent  43.3% at z<0.2, ACT parent 5.5% at z<0.2) is extrapolated a short distance to target z=0.21 (delta_z=-0.041, ln factor=-0.0330, within calibrator range True). The lever arm is small: factor (1+0.21)/(1+median)=0.968; power-law curvature over this interval would require a break at z~0.2-0.25 not seen in binned medians (d24 binned_z: z 0.1 median 1.38, z 0.3 median 1.20, consistent with mild negative beta). Selection differences: ACT is deeper on average (median z 0.576 vs PSZ2 0.224) due to lower noise and larger sample (10040 vs 1093), but at z<0.2 ACT detects only 5.5% of its sample vs 43.3% for PSZ2, reflecting different completeness: PSZ2 COSMO q>6 (MMF3 cosmology mask, 65% sky) selects compact high-SNR at low z via Planck beam (5' FWHM) while ACT DR6 filtering (100/150 GHz, 1.4' beam) suppresses extended low-z sources, raising its low-z mass threshold. At z<0.2 ACT median M500=2.72 is LOWER than PSZ2 median 3.25 (1e14 Msun), despite fewer ACT detections (ACT 5.5% vs PSZ2 43.3% at z<0.2). This reflects ACT's higher mass threshold at low z due to extended-source filtering (10040 vs 1093 total but only 555 ACT at z<0.2 vs 473 PSZ2). Matched low-z PSZ2 median 3.77 and ACT median 4.44 are higher than parent PSZ2, indicating matched sample is mass-selected (Malmquist): only the high-mass tail of the low-z population is jointly detected. Hence low-z ACT calibrators are a high-mass-biased subsample; if (1-b) depends on mass as well as z, this could induce curvature not captured by a pure power law. However binned significance test (d24 binned_significance.csv) shows median R vs PSZ2 q and vs ACT SNR: PSZ2 q 4.5-6 median 1.15, 8-15 median 1.37; ACT SNR 5-7 median 0.85, 9-25 median 1.31, indicating selection trends but not a sharp low-z break. For the z~0.21 extrapolation, the statistical error (~0.017 full, ~0.022 cut) dominates over pivot-induced systematic (delta=-0.0002 full pivot-insensitive ( <0.05 and < statistical error); delta=-0.0008 cut pivot-insensitive ( <0.05 and < statistical error)). Valid IF mass dependence is subdominant and power law holds over delta_z=0.04; recommend checking residuals vs mass at low z and testing broken power law or adding mass term to verify no curvature. Overall: short extrapolation nominally valid, but selection-difference-induced Malmquist at low z warrants caution - report (1-b)(z=0.21) with systematic floor from pivot and selection.

### Low-z leverage

- Calibrators median z=0.251, target z=0.21, Δz=-0.041, ln lever arm=-0.0330 (0.28σ of calibrator ln(1+z) spread).
- Target within calibrator range [0.030,0.972]? True (yes → interpolation-like, no → extrapolation). Here z=0.21 is *inside* the calibrator range (min z=0.03), so strictly interpolation, lever arm small.
- Caveat: calibration lever arm for beta is set by z-spread 0.03-0.97; extrapolation distance 0.04 in z is 0.15 of lever arm; statistical error on beta propagates as σ_beta * |ln((1+z_t)/(1+z_med))| ≈ 0.15*0.07≈0.01 in ln(1-b), consistent with MC σ~0.02.

## 4. Outputs

- `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/d24_extrapolation_z021.csv` -- extrapolation table (4 rows: full/cut × 2 pivots).
- `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/d24_selection_check.json` -- selection N(z) + validity.
- `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/d24_pivot_sensitivity.png` -- pivot sensitivity histograms.
- `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/d24_extrapolation_summary.md` -- this summary.

## 5. How to run

```bash
pip install -e .
python -m ramp_cosmo_novel.d24_propagate --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
```

## 6. Data provenance

- Matched: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/xmatch_planck_psz2__act_dr6.csv` N=386 from crossmatch_catalogs (PSZ2 1653 × ACT DR6, radius 3', max_dz 0.1).
- Parent PSZ2: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/clusters_psz2_dc1320.csv` N=1093, ACT: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/clusters_act_dr6_dc1320.csv` N=10040, via fetch_cluster_catalog.
- Fits: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/d24_fit_results.json` MLE r0/beta/sigma_ln + bootstrap (re-fit OLS here for covariance).
- No hep_tools calls at runtime; reruns offline from cached inputs.
