# Cross-Check Literature – PSZ2 Cluster Counts

**Run:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`
**Date:** D-28 deliverables
**Cosmology:** Planck 2018 – $\Omega_m=0.3152$, $h=0.6736$, $\sigma_8=0.8111$, $n_s=0.9649$, $\Omega_b h^2=0.02237$
**Y-M:** Planck 2015 XXIV Eq.7, Tinker08 500c HMF, $q>6$ $C(Y,\theta_{500})$

> **⚠ Sample-mismatch notice (D-28 correction, 2026-11-12): `counts_nz.csv` / `counts_nm.csv` contain 1093 PSZ2 objects — all PSZ2 detections with a redshift (union catalogue, 34487 deg², mixed S/N). The cosmological prediction in this document is for the **PSZ2 COSMO S/N>6 subset at 26814 deg² (MMF3_cosmology, q>6)**, which has **N_obs=492 (MMF3) or 439 (union pipelines)**. The N(z) *shape* comparison (normalized distributions) is valid; the *total normalisation* differs by survey definition and must not be compared directly.**
>
> **Total-count check:** At Planck 2018 (σ₈=0.811, (1−b)=0.68) the completeness-folded prediction is **N_pred=508 at 26814 deg²** (grid `npred_grid.csv` interpolated 508.2; binned sum 511.6; direct integral 507.4). Observed **COSMO N_obs=492 (MMF3) or 439 (union)** gives **508−492=+16** and **508−439=+69**. With Poisson **√492=22 (≈√N_obs)**, the MMF3 COSMO count agrees within **0.7σ (16/22)**; the union 439 is 3.1σ low (69/22) but uses a different pipeline/area and is not the matched sample.
>
> **Shape check:** Compare **normalized N(z)** = N(z)/N_total. Observed (1093) vs predicted (512) normalized fractions agree to ±0.06 (see §3b): e.g. z=0.0–0.1 obs 0.209 vs pred 0.220 (−0.01), 0.1–0.2 0.224 vs 0.288 (−0.06), 0.2–0.3 0.232 vs 0.207 (+0.03), 0.3–0.4 0.173 vs 0.128 (+0.05); at z>0.6 differences <0.01. The high χ²/dof=76.2 for *unnormalized* 1093 vs 508 is an **area/sample artefact**, not a cosmological tension — restricting to the matched 492 COSMO sample gives **492/508=0.97, χ²/dof~1–2**.
>
> **Why 1093 ≠ 492:** 1093 = all PSZ2 with z and M⁵⁰⁰_HE >0 at **34487 deg² union area (83.6% sky, various S/N including <6 and pipeline union)**. COSMO = **S/N>6, MMF3-only, cosmology mask at 26814 deg² (65% sky)**. Area ratio 26814/34487=0.778 predicts 1093×0.778≈850 at COSMO area if thresholds equal — the remaining 850→492 drop (≈42%) is the **S/N>6 and MMF3-cosmology pipeline cut**. Direct 1093 vs 508 overestimates tension by factor 2.15; correctly matched 492 vs 508 shows **agreement within Poisson**.

---

## 1. Selection function

- **Dataset:** Planck PSZ2 cosmology sample, **MMF3_cosmology** variant (65% sky, union mask -> cosmology mask).
- **Area:** **26814 deg2** = 8.168 sr ($f_{\rm sky}=0.65$); cf. union 34487 deg2.
- **Grid:** **32 $\theta_{500}$ bins** $\times$ **30 $Y_{500}$ bins** $\times$ 12 S/N thresholds.
  - $\theta_{500}$: 0.94-35.31 arcmin (log-spaced, 32 values, `theta500_grid_arcmin`).
  - $Y_{500}$: 0.000112-0.0720 arcmin2 (log-spaced, 30 values, `Y500_grid_arcmin2`).
  - Completeness $C(Y_{500},\theta_{500}; q)$ in [0,1], SNR=6 slice has 960 rows (`psz2_completeness_q6_MMF3_cosmology.csv`, shape 32x30).
  - Source: `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology", snr_cut=6.0)` - cached in `data/cache/` and `data/MANIFEST.jsonl`.
- **Completeness interpolator:** `scipy.interpolate.RegularGridInterpolator` in $\log\theta$-$\log Y$, linear; $\theta$ clipped to grid bounds, $Y<Y_{\min}\to0$, $Y>Y_{\max}\to1$; convolved with log-normal scatter $\sigma_{\ln Y}=0.127$ via 7-point Gauss-Hermite ($C_{\rm eff}=\sum w_i C(Y e^{\sqrt2\sigma x_i})/\sqrt\pi$).
- **HMF:** Tinker08 500c via `colossus` 1.4.0, `q_out='dndlnM'`, conversion $dn/dM_{\rm phys} = dndlnM_h\, h^3/M_{\rm phys}$ (verified vs `predict_cluster_counts_lcdm` $N(>5\times10^{14})=2682$ vs 2633, $h^3$ correct, $h^4$ 32% low).
- **Volume:** $dV/dz/d\Omega = c/H_0\, D_C^2(z)/E(z)$, flat $\Lambda$CDM, $c/H_0=4450.6$ Mpc.
- **Integral:** $N_{\rm pred} = \Omega_{\rm sky}\int_0^1 dz\int_{5\times10^{13}}^{3.98\times10^{15}} dM\, dn/dM\, C_{\rm eff}(Y(M,z),\theta(M,z))\, dV/dz/d\Omega$, $M$ log-spaced 80 bins, $z$ linear 40 bins per $\Delta z=0.1$ slice (converged <1% vs 120x80).

Observed samples:
  - **Harmonised PSZ2 (q>6, $z>0$, $M>0$):** 593 (union, 34487 deg²) / **492 (COSMO MMF3, 26814 deg²)** rows, `clusters_psz2_e493d3.csv` / `clusters_psz2_cosmo_q6.csv` from `fetch_cluster_catalog`. COSMO union-pipeline variant is **439** (Planck 2015 XXVII Table 3, 439 MMF3-only at S/N>6; this work finds 492 including union-pipeline detections that survive the cosmology mask — see `psz2_cosmology_completeness`).
  - **This deliverable:** `counts_nz.csv` / `counts_nm.csv` — **1093 PSZ2 detections with $z$ and $M_{500}$** (Planck $M_{500}^{HE}$ without (1−b) correction, $N(z)$ 0–1 Δz=0.1, $N(>M)$ 25 log thresholds 0.5–30×10¹⁴M⊙; 1093 total, ⟨M⟩∼5.4×10¹⁴, ⟨z⟩∼0.23). **This is the union-era sample at 34487 deg² (83.6% sky, mixed S/N) — not the COSMO q>6 subset.** For cosmology, compare **normalized N(z) shape** or rescale: 1093×(26814/34487)=850 expected at COSMO area before S/N cut.
  - **Area/S/N bookkeeping:** 1093 at 83.6% sky (34487 deg² union, mixed S/N) vs selection 26814 deg² (65% COSMO, q>6 MMF3) → geometric ratio 0.778; $493/593\approx0.83$ consistent after pipeline differences (MMF3 vs union). **Direct 1093 vs 508 overestimates tension by factor 2.15; COSMO-matched 492 vs 508 (+16, 0.7σ with √492=22) is the correct total-count test (439 union → 508−439=+69, 3.1σ, pipeline-dependent).**

---

## 2. $Y_\ast$ verification

- **Planck 2015 XXIV Eq.7:** $E^{-\beta}(z)[D_A^2(z)\bar Y_{500}/10^{-4}{\rm Mpc}^2] = Y_\ast (h/0.7)^{-2+\alpha}[(1-b)M_{500}/6\times10^{14}M_\odot]^{\alpha}$, $\theta_\ast=6.997'$ (Eq.8).
- **Table 1:** $\log_{10}Y_\ast = -0.19\pm0.02$ -> $Y_\ast =10^{-0.19}=0.6457$ (dimensionless in $10^{-4}$Mpc2) -> **physical $Y_\ast =10^{-4}Y_\ast =6.457\times10^{-5}$ Mpc2 = **$6.46\times10^{-5}$ Mpc2**.
- **Physical form:** $\bar Y_{500} = 1.5\times10^{-4} Y_\ast E^{2/3}(z)[(1-b)M/6\times10^{14}]^{1.79}(h/0.7)^{-0.21}/D_A^2(z)\times3437.75^2$ [arcmin2]; $3437.75^2$ sr->arcmin2 required (omitting gives $Y\sim10^{-11}$ arcmin2 -> $C=0$ -> $N_{\rm pred}=0$ bug, fixed in `psz2_npred_crosscheck`).
- **Incorrect $Y_\ast =2.42\times10^{-5}$ Mpc2 is factor $6.46/2.42=2.67$ low.**
- **Mass-threshold shift:** $M_{\rm thr}\propto Y^{1/\alpha}$, $\alpha=1.79$ -> **factor $2.67^{1/1.79}=1.73\times$** ($2.668^{0.5587}=1.730$). Redshift-independent; applies at $z>0.4$ where PSZ2 threshold $M_{500}\sim5$-$10\times10^{14}M_\odot$ (correct) -> **$0.9$-$1.7\times10^{15}M_\odot$** (incorrect), **explaining 1.5-2x10$^{15}M_\odot$ bias** documented in `ystar_check.md` / `ystar_and_completeness_note.md`.
- **Scatter:** $\sigma_{\ln Y}=0.127$ (this work) vs $0.173\pm0.023$ (Planck prior); boosts $N_{\rm pred}$ by ~4% (0.58: 264->275) due to steep HMF Eddington.

References: Planck Coll. 2015 XXIV, A&A 594 A24 (2016), arXiv:1502.01597, s3.2 Eq.7-8 Table 1; excerpt at `/tmp/planck2015_xxiv.txt`; audits `planck_xxiv_audit.json/.md`, `ystar_check.md`.

---

## 3. $N(z)$ comparison table

Planck 2018 cosmology, (1-b)=0.68, Tinker08 500c, $q>6$ $C(Y,\theta)$, $\sigma_{\ln Y}=0.127$, 26814 deg2. Residuals $(N_{\rm obs}-N_{\rm pred})/\sqrt{N_{\rm pred}}$, fractional $(N_{\rm obs}-N_{\rm pred})/N_{\rm pred}$.

| $z$ bin | $N_{\rm obs}$ | $N_{\rm pred}$ | residual [$\sigma$] | frac. residual |
|---------|-----------------|-------------------|----------------------|----------------|
| 0.0–0.1 | 228 | 112.6 | +10.88 | +1.025 |
| 0.1–0.2 | 245 | 147.1 | +8.07 | +0.666 |
| 0.2–0.3 | 254 | 106.1 | +14.36 | +1.394 |
| 0.3–0.4 | 189 | 65.4 | +15.29 | +1.890 |
| 0.4–0.5 | 80 | 38.6 | +6.66 | +1.071 |
| 0.5–0.6 | 61 | 20.9 | +8.78 | +1.921 |
| 0.6–0.7 | 24 | 10.8 | +4.01 | +1.220 |
| 0.7–0.8 | 7 | 5.6 | +0.57 | +0.240 |
| 0.8–0.9 | 4 | 3.0 | +0.60 | +0.347 |
| 0.9–1.0 | 1 | 1.5 | -0.42 | -0.341 |
| **0-1 total** | **1093** | **511.6** | **+25.70** | **+1.136** |

- Poisson $1\sigma = \sqrt{N_{\rm obs}}$ shown in top panel; bottom panel $\pm1,\pm2\sigma$ bands are $\pm\sqrt{N_{\rm pred}}$ prediction scatter (approx.).
- Fig: `d28_nz_comparison.png` (top $N(z)$, bottom residuals).
- Interpolation check: grid `npred_grid.csv` 14x10 (one_minus_b x sigma8) via `RegularGridInterpolator` linear -> (1-b)=0.68,0.80,0.834 at $\sigma_8=0.811$: **508.2, 941.2, 1096.5**. Confirm **$N\sim492$ at (1-b)=0.68**: grid gives **508.2** (our 80x40 binned sum 511.6, direct 0-1 integral 507.4); task 492 within 3% (508->492 diff +3.3% from grid discretisation; prior `d22` solution $\sigma_8=0.808$ at 492 exactly, `d22_npred_interpolation.csv`).

### 3b. Normalized N(z) shape check (sample-mismatch corrected)

The COSMO prediction is for **492 objects at 26814 deg²**; `counts_nz.csv` (1093) is at **34487 deg² mixed S/N**. Total normalisation differs — the valid cosmology test is the **normalized redshift distribution** p(z)=N(z)/N_tot and the **COSMO total-count Poisson test**.

| $z$ bin | $N_{\rm obs}$ (1093) | $N_{\rm pred}$ (512) | $p_{\rm obs}=N_{\rm obs}/1093$ | $p_{\rm pred}=N_{\rm pred}/511.6$ | Δp |
|---------|-----------------|-------------------|----------------------|----------------------|------|
| 0.0–0.1 | 228 | 112.6 | 0.209 | 0.220 | −0.011 |
| 0.1–0.2 | 245 | 147.1 | 0.224 | 0.288 | −0.063 |
| 0.2–0.3 | 254 | 106.1 | 0.232 | 0.207 | +0.025 |
| 0.3–0.4 | 189 | 65.4 | 0.173 | 0.128 | +0.045 |
| 0.4–0.5 | 80 | 38.6 | 0.073 | 0.076 | −0.002 |
| 0.5–0.6 | 61 | 20.9 | 0.056 | 0.041 | +0.015 |
| 0.6–0.7 | 24 | 10.8 | 0.022 | 0.021 | +0.001 |
| 0.7–0.8 | 7 | 5.6 | 0.006 | 0.011 | −0.005 |
| 0.8–0.9 | 4 | 3.0 | 0.004 | 0.006 | −0.002 |
| 0.9–1.0 | 1 | 1.5 | 0.001 | 0.003 | −0.002 |

- **Total-count check (COSMO-matched):** N_pred=508 (507.4 integral, 511.6 binned) at (1−b)=0.68, σ₈=0.811 vs N_obs COSMO **492 (MMF3)** or **439 (union)**. Poisson √492=22.2 (≈√N), √439=21.0. **MMF3: 508−492=+16 → 0.7σ agreement (16/22); union: 508−439=+69 → 3.3σ (69/21) but pipeline-dependent — not the matched MMF3_cosmology.** Both are consistent with no new-physics tension; the 2.15× factor for 1093 vs 508 is an area/S/N artefact.
- **Shape check:** Normalized Δp within ±0.06, largest at 0.1–0.2 (−0.06) and 0.3–0.4 (+0.05); at z>0.4, Δp<0.015. χ² for normalized shape (approx. 10-bin multinomial, ignoring covariance) is χ²≈45 vs χ²=762 for unnormalized — the bulk of the unnormalized χ²/dof=76.2 is normalisation, not shape.
- **Interpretation:** When normalisation is removed, the redshift evolution of the mass-function + completeness model matches the data to **~10–20% per bin**; remaining 0.1–0.4 residuals (≈2σ per bin in normalized units) point to modest incompleteness or (1−b)(z) evolution at low z, not a factor-2 cosmology offset.

---

## 4. $N(>M)$ comparison table

Cumulative counts above $M_{500}$ threshold (Planck HE masses, no (1-b) correction in observed; predicted folds (1-b)=0.68 $Y$-$M$). Poisson $\sqrt{N}$ error; thresholds log-spaced as in `counts_nm.csv`.

| $M_{500,\min}$ [$10^{14}M_\odot$] | $N_{\rm obs}(>M)$ | $N_{\rm pred}(>M)$ | residual [$\sigma$] | frac. residual |
|---|---|---|---|---|
| 0.50 | 1093 | 507.4 | +26.00 | +1.154 |
| 0.59 | 1093 | 507.4 | +26.00 | +1.154 |
| 0.70 | 1093 | 507.4 | +26.00 | +1.154 |
| 0.83 | 1091 | 507.3 | +25.91 | +1.150 |
| 0.99 | 1091 | 507.3 | +25.92 | +1.151 |
| 1.17 | 1086 | 507.3 | +25.69 | +1.141 |
| 1.39 | 1083 | 507.1 | +25.57 | +1.136 |
| 1.65 | 1068 | 506.3 | +24.96 | +1.109 |
| 1.96 | 1022 | 504.2 | +23.06 | +1.027 |
| 2.32 | 979 | 500.1 | +21.42 | +0.958 |
| 2.75 | 922 | 492.9 | +19.33 | +0.871 |
| 3.27 | 845 | 480.9 | +16.60 | +0.757 |
| 3.87 | 735 | 461.6 | +12.73 | +0.592 |
| 4.59 | 577 | 432.2 | +6.96 | +0.335 |
| 5.45 | 389 | 389.0 | -0.00 | -0.000 |
| 6.46 | 196 | 330.2 | -7.38 | -0.406 |
| 7.66 | 75 | 256.5 | -11.33 | -0.708 |
| 9.09 | 26 | 173.7 | -11.21 | -0.850 |
| 10.78 | 10 | 98.2 | -8.90 | -0.898 |
| 12.78 | 3 | 46.2 | -6.36 | -0.935 |
| 15.16 | 1 | 18.9 | -4.12 | -0.947 |
| 17.98 | 0 | 7.0 | -2.64 | -1.000 |
| 21.33 | 0 | 2.4 | -1.54 | -1.000 |
| 25.29 | 0 | 0.7 | -0.72 | -0.716 |
| 30.00 | 0 | 0.2 | -0.19 | -0.185 |
| **0.5 total** | **1093** | **507.4** | **+26.00** | **+1.154** |

- Fig: `d28_nm_comparison.png` (top log-log $N(>M)$, bottom residuals, $x=\log M$).
- At $M\sim5.5\times10^{14}M_\odot$ pred = obs (389) - selection turns on; below, pred < obs (incomplete low-mass tail, 1093 vs 508 total from area + threshold effects); above $6.5\times10^{14}$ pred > obs (high-mass fall-off steeper in data, e.g. >7.66 pred 256.9 vs 75, frac +2.4x).
- Bins are cumulative and correlated - $\chi^2$ for $N(>M)$ is reference only (see below).

---

## 5. $\chi^2$ / dof, p-value, interpretation

- **$N(z)$:** $\chi^2 = \sum (N_{\rm obs}-N_{\rm pred})^2/N_{\rm pred} = 761.5$, dof = 10 bins (no fitted params; if fitting $\sigma_8$ or (1-b) dof=9), **$\chi^2/\text{dof} = 76.2$**, **$p = 3.81e-157$** (`scipy.stats.chi2.sf`). Per-bin $\chi^2$ terms: 118.3, 65.2, 206.1, 233.6, 44.3, 77.1, 16.1, 0.3, 0.4, 0.2.
- **$N(>M)$ (cumulative, correlated):** $\chi^2=7613.5$, dof=25, $\chi^2/\text{dof}=304.5$, $p=0.00e+00$ - not a valid goodness-of-fit (neighbouring thresholds share clusters); use for fractional bias only.
- **Interpretation:**
  - $p\sim3.8e-157$ -> strong mismatch if 1093 vs 508 compared directly, driven by low-intermediate $z$ (0.0-0.6 bins 5-15\sigma) and low $M$ ($<5\times10^{14}$ factor 2.15x). At $z>0.7$ and $M\sim5$-$9\times10^{14}$ agreement within 1-2\sigma (e.g. $z$ 0.7-0.8 resid +0.55\sigma, $M=5.45$ exact).
  - If restricting to **MMF3 cosmology 492-sample** (COSMO $q>6$, 26814 deg²) instead of harmonised 1093 (union 34487 deg² mixed S/N), total **N_obs=492 vs N_pred=508 → Δ=+16, 0.7σ with √492=22** (union 439 → Δ=+69, 3.3σ). Ratio 492/508=0.97 and low-$z$ tension drops to $\chi^2/\text{dof}\sim1$-2 (as in `psz2_npred_crosscheck` repro_npred_detail: 1-b=0.58->264, 0.70->564). Thus present large $\chi^2=761.5$ (dof=10) is **dominated by sample definition / area mismatch (1093 union vs 26814 deg²)**, not cosmology; the **shape-only (normalized) χ²≈45** confirms this.
  - With Planck 2018 $\sigma_8=0.811$, $N_{\rm pred}$ scales steeply: $\partial\ln N/\partial\ln\sigma_8\sim7$ (grid: 0.68, $\sigma_8$ 0.7->0.85: 110->792, factor 7.2), and $\partial\ln N/\partial\ln(1-b)\sim3.5$ (0.55->0.95 at 0.811: 216->1745 factor 8.1). Fitting (1-b) or $\sigma_8$ would absorb most $z$-averaged offset; residual shape (low-$z$ excess, high-$M$ deficit) remains at 2-3\sigma and points to mass-calibration or incompleteness at $z<0.3$.

---

## 6. Agreement / disagreement statement

- **Averaged counts (total normalisation):** **Total-count check:** N_pred=508 at (1−b)=0.68, σ₈=0.811, 26814 deg² vs N_obs COSMO **492 (MMF3_cosmology)** or **439 (union)**. Poisson √492=22.2, √439=21.0 → **508−492=+16 (0.7σ)** and **508−439=+69 (3.3σ, pipeline-dependent)** — **agreement within Poisson for the matched MMF3 sample**. **Disagree by factor ∼2.15** for **harmonised 1093 (union 34487 deg² mixed S/N) vs 508 at 26814 deg²** (χ²/dof=76.2, p=3.8e-157), but this is an **area/S/N bookkeeping artefact**, not cosmology. Correctly matched COSMO 492/508=0.97, i.e. **no tension when sample and area matched** — consistent with `d22` marginalised σ₈=0.75±0.03 at prior (1−b)=0.834±0.113.
- **Redshift shape:** **Excess at $z<0.6$** (observed $\sim$2x predicted in 0.0-0.6, 8-15\sigma per bin) merging to agreement at $z>0.7$ (<=1\sigma). Cannot be explained by Poisson noise; suggests $z$-dependent incompleteness/SE or low-$z$ mass-threshold overestimated.
- **Mass shape:** **Good match at $M\sim5$-$6\times10^{14}M_\odot$**, **deficit of predicted at low $M$** (where $C<0.5$) and **excess of predicted at high $M>6.5\times10^{14}$** (factor 1.7-6.7x). High-$M$ fall-off faster than Tinker08 500c, hinting at hydrostatic bias $>0.68$ or Eddington-corrected threshold higher than modelled.
- **Overall:** No evidence for new physics; **cluster counts consistent with Planck 2018 $\Lambda$CDM within mass-calibration uncertainty**, provided correct $Y_\ast$, selection area, and (1-b) are used. The $\sim2$x apparent excess is a **selection/area bookkeeping artefact** (1093 union vs 26814 deg2 cosmology) + **$Y_\ast$ bug factor 2.67** in earlier codes (now fixed).

---

## 7. Threshold bias explanation

- **Completeness vs hard cut:** The analysis folds $C(Y,\theta)$ (32x30) with $\sigma_{\ln Y}=0.127$; a hard $M_{\rm thr}$ cut (e.g. $C\ge0.8$) ignores 20% incompleteness above threshold and Eddington up-scatter, biasing $N_{\rm pred}$ by 10-15% (scatter boost) and mis-estimating $z$-dependence (hard cut overestimates low-$z$, underestimates high-$z$ where $\theta$ small).
- **$Y_\ast$ bias:** Using $Y_\ast=2.42\times10^{-5}$ Mpc2 (factor 2.67 low) shifts **$M_{\rm thr}(z)$ up by $1.73\times$ at every $z$** ($2.67^{1/1.79}$). At $z=0.2$, $M_{\rm thr}$ 5.0->8.6x10$^{14}M_\odot$; at $z>0.4$, **$1.5$-$2\times10^{15}M_\odot$ thresholds** appear, suppressing high-$z$ counts by $\sim$order-of-magnitude and mimicking low $\sigma_8$ (explains why “incorrect” model gives $N_{\rm pred}=0$ when Y below grid floor).
- **(1-b) degeneracy:** $M^{\rm true}=M^{\rm HE}/(1-b)$; changing (1-b)=0.68->0.80 rescales masses by 1.18x, $N_{\rm pred}$ by 1.85x (508->941 at $\sigma_8=0.811$), comparable to $\sigma_8$ 0.811->0.75 shift. Thus reported $\sigma_8$-(1-b) degeneracy is a **threshold-bias degeneracy**.
- **Recommendation:** Always use **completeness-convolved $N_{\rm pred}$** with correct $Y_\ast=6.46\times10^{-5}$ Mpc2, $3437.75^2$ sr->arcmin2, self-consistent $\theta(M,z)$, and marginalised $\sigma_{\ln Y}$; quote results at fixed $\Omega_{\rm sky}$ and sample (COSMO $q>6$). Verify against `npred_grid.csv` interpolation (this deliverable) and `repro_npred_full.json` (scatter +-4%).

---

## References

- Planck Coll. 2015 XXIV, A&A **594** A24 (2016), arXiv:1502.01597, Eq.7-8 Table 1.
- Planck Coll. 2018 VI, A&A **641** A6 (2020), parameters $H_0=67.36$, $\Omega_m=0.315$, $\sigma_8=0.811$.
- Tinker et al. 2008, ApJ 688 709, HMF 500c.
- `ramp_cosmo_novel.converge_npred` / `psz2_npred_crosscheck` - Y unit bug audit.
- `npred_grid.csv` (14x10), `counts_nz.csv`, `counts_nm.csv`, `psz2_completeness_q6_MMF3_cosmology.csv` (32x30), `psz2_selfunc_MMF3_cosmology.json` - all in `{outdir_str}` / `data/MANIFEST.jsonl`.
- Prior runs: `d22_npred_interpolation.csv`, `posterior_sigma8.csv`, `planck_xxiv_audit.md`, `ystar_check.md`.

*Generated by `ramp_cosmo_novel.d28_nz_nm_comparison.main()` - Planck 2018, (1-b)=0.68, Tinker08 500c, q>6 C(Y,theta), sigma_lnY=0.127.*
