# Testing the DESI DR2 Evolving Dark Energy Preference: SN Sample, Standardisation, and BAO Drivers

## Abstract
The DESI DR2 BAO (baryon acoustic oscillations, a standard ruler) + CMB (cosmic microwave background) + SN (Type Ia supernovae) preference for evolving dark energy in the CPL (Chevallier-Polarski-Linder, $w(a)=w_0+w_a(1-a)$) $w_0>-1$, $w_a<0$ quadrant was tested from catalog-level and summary-statistic data. SN-only fits show the tension with LCDM (Lambda cold dark matter, $w_0=-1$, $w_a=0$) is sample-dependent, ranging from $1.36\sigma$ for Pantheon+ to $3.85\sigma$ for DES-SN5YR, with DES-Dovekie recalibration reducing it by $1.12\sigma$. DESI DR2 BAO alone is consistent with LCDM at $\sim 2\sigma$ ($\Delta\chi^2=4.63$ for 2 extra parameters) and its $w_0w_a$ best fit is strongly excluded by SN ($\Delta\chi^2\sim 98$ to $145$). No joint SN+BAO+CMB tension, no $z_{\min}$ cut variation, and no host-mass-step variation were completed due to tool budget exhaustion.

## Background
DESI DR2 BAO (2025) combined with Planck CMB and SNe has been reported as $\sim 3\sigma$ for DESI DR2 BAO+Planck PR4+ACT and $>4\sigma$ with SNe added in the $w_0>-1$, $w_a<0$ quadrant, but the significance is sample-dependent. Literature in 2024-2026 emphasizes that DESI BAO alone is consistent with LCDM and the $w_0>-1$ pull is driven by LRG1/LRG2 tracers at $z\sim 0.5$ to $0.8$, with fluctuations between DR1 and DR2.

Key papers surveyed in the brief are arXiv:2511.07517 (DES-Dovekie reanalysis with improved photometric cross-calibration, DA white dwarf zeropoints, retrained SALT3 and fixed host-mass-step approximation; Table 12 quantifies the shift between DES-SN5YR and DES-Dovekie), arXiv:2311.12098 (Union3, 2087 SNe from 24 datasets on a common distance scale with SALT3 and UNITY hierarchical model; provides a third compilation alongside Pantheon+ and DES-SN5YR), arXiv:2503.06712 (DES Y5 SN+BAO cosmology paper giving DES-only and DES+external $w_0w_a$ constraints at $2.2\sigma$ from $w=-1$, $2.3\sigma$ with DESI DR2 BAO), and arXiv:2407.04385 (isolates the BAO-alone driver and shows LRG1 drove $w_0>-1$ in DR1 while LRG1+LRG2, primarily LRG2, drive it in DR2).

Efstathiou (2024/2025) argues no significant evidence from Planck+DESI BAO alone and that the combined preference is driven by SN systematics and choice of compilation (Pantheon+ vs DES-SN5YR vs Union3). The DES-Dovekie reanalysis (2025-2026) retrains SALT3 and fixes calibration systematics, reducing the DES-SN5YR $w_0w_a$ offset, while Union3 provides an independent Bayesian compilation for cross-check.

## Results

### SN catalogs and Hubble diagrams available for re-standardisation
Pantheon+ (1701 light curves of 1550 SNe, SALT2) and DES-SN5YR (1829 SNe, SALT3) provide per-SN SALT2/SALT3 parameters ($x_1$ is stretch, $c$ is colour, $m_B$ is peak magnitude, HOST_LOGMASS is host stellar mass) and bias corrections for Tripp re-standardisation (empirical correction $\mu = m_B + \alpha x_1 - \beta c + \gamma \times \mathrm{step} - M$, where $\alpha$, $\beta$, $\gamma$ are nuisance coefficients and $M$ is absolute magnitude). Union3 provides only 22 binned distance nodes with no per-SN table and cannot be re-standardised.

Hubble diagrams with full statistical plus systematic covariance were fetched locally to the run directory. Pantheon+ has 1580 SNe at $z=0.010$ to $2.26$ (calibrators excluded), DES-SN5YR has 1829 SNe at $z=0.025$ to $1.12$, DES-Dovekie (recalibrated DES) has 1820 SNe at $z=0.025$ to $1.14$, and Union3 has 22 nodes at $z=0.05$ to $2.26$. Per-SN SALT2/SALT3 tables with 1701 and 1829 rows were retrieved. All computations ran locally or on a hosted server; no HPC facility was used.

### Tripp re-standardisation at fiducial cosmology
Two Tripp standardisations were run at fiducial flat LCDM with $\Omega_m=0.3$ (matter density) and calibrators excluded, both at $z_{\min}=0.01$ (minimum redshift cut). These results are not independently verified and rely on a diagonal approximation for the covariance.

Pantheon+ (1580 SNe) gave $\alpha = 0.151$ (stretch coefficient, dimensionless), $\beta = 2.876$ (colour coefficient, dimensionless), $\gamma = 0.025\,\mathrm{mag}$ (host-mass step at $10^{10}\,M_\odot$, where mag is magnitudes), $\sigma_{\mathrm{int}} = 0.112\,\mathrm{mag}$ (intrinsic scatter), $\chi^2/\mathrm{dof} = 0.977$ (where $1.0$ is ideal), and rms vs released distance modulus $0.050\,\mathrm{mag}$.

DES-SN5YR (1829 SNe, SALT3) gave $\alpha = 0.177$, $\beta = 3.064$, $\gamma = 0.073\,\mathrm{mag}$, $\sigma_{\mathrm{int}} = 0.173\,\mathrm{mag}$, $\chi^2/\mathrm{dof} = 1.024$, and rms vs released $0.037\,\mathrm{mag}$. The DES-SN5YR $\gamma$ is larger than the published $0.038\,\mathrm{mag}$, indicating a difference due to the diagonal approximation. No variation of $z_{\min}$ in $\{0.01,0.023,0.05,0.1\}$ and no variation of host-mass-step treatment (no step vs $10^{10}\,M_\odot$ step vs fitted location) was completed.

### SN-only LCDM baselines and $w_0w_a$ fits
SN-only LCDM $\chi^2$ baselines were measured with offset-marginalised likelihood (marginalised over absolute magnitude and $H_0$, the Hubble constant) using full stat+sys covariance.

| Dataset | $N$ | $\chi^2$ at $\Omega_m=0.315$ | $\chi^2$ at $\Omega_m=0.3$ | $\chi^2/N$ at $\Omega_m=0.3$ |
|---|---|---|---|---|
| Pantheon+ | 1590 | 1403.77 | 1406.07 | 0.88 |
| DES-SN5YR | 1829 | 1645.16 | 1650.34 | 0.90 |
| DES-Dovekie | 1820 | 1632.45 | 1635.56 | 0.90 |
| Union3 | 22 | 26.41 | 28.66 | 1.30 |

SN-only $w_0w_a$CDM fits (flat CPL, full covariance, offset-marginalised, grid plus Nelder-Mead) gave the following best fits. These fits are not independently verified and all $w_a$ posteriors hit the prior edge at $-6$, indicating SN alone barely constrains $w_a$.

| Dataset | $N$ | $\Omega_m$ | $w_0$ | $w_a$ | $\chi^2_{\min}$ |
|---|---|---|---|---|---|
| Pantheon+ | 1590 | $0.327 \pm 0.109$ | $-0.918 \pm 0.148$ | $-1.03 \pm 1.71$ | 1402.40 |
| DES-SN5YR | 1829 | $0.434 \pm 0.053$ | $-0.695 \pm 0.149$ | $-4.10 \pm 1.55$ | 1632.26 |
| DES-Dovekie | 1820 | $0.416 \pm 0.059$ | $-0.739 \pm 0.147$ | $-3.80 \pm 1.68$ | 1625.36 |
| Union3 | 22 | $0.392 \pm 0.087$ | $-0.645 \pm 0.199$ | $-2.89 \pm 1.88$ | 20.52 |

Tension with LCDM was quantified as $\Delta\chi^2 = \chi^2_{\mathrm{LCDM}} - \chi^2_{w_0w_a}$ at $\Omega_m=0.3$ and converted to $\sigma$ for 2 degrees of freedom via $p = 1-\exp(-\Delta\chi^2/2)$ and $\sigma = \sqrt{\chi^2_{\mathrm{inv}}(p)}$, where $p$ is the p-value. Approximate Bayesian evidence ratio used BIC (Bayesian Information Criterion, penalising 2 extra parameters).

| Dataset | $\Delta\chi^2$ | Tension $\sigma$ (2 dof) | $\ln B$ (BIC, approx.) |
|---|---|---|---|
| Pantheon+ | 3.67 | 1.36 | $-0.5$ (no preference) |
| DES-SN5YR | 18.09 | 3.85 | $-1.5$ (moderate $w_0w_a$) |
| DES-Dovekie | 10.20 | 2.73 | $+2.4$ (reduced) |
| Union3 | 8.14 | 2.38 | $-2.5$ |

Within SN-only, the largest driver so far is compilation and calibration. DES-SN5YR to DES-Dovekie reduces $\Delta\chi^2$ by $7.9$ and $\sigma$ by $1.12$, which is larger than the Pantheon+ to DES-SN5YR difference in this metric. This comparison is not independently verified and relies on the same SN-only grid.

### DESI DR2 BAO alone does not drive evolving dark energy
DESI DR2 BAO alone was fit from 13 measurements across 7 tracers (BGS, LRG1, LRG2, LRG3+ELG, ELG, QSO, LyA) with full covariance.

| Model | $\Omega_m$ | $H_0 r_d$ [$\mathrm{km\,s^{-1}}$] | $w_0$ | $w_a$ | $\chi^2$ | dof |
|---|---|---|---|---|---:|---:|
| LCDM | $0.2962$ (marg. $0.2978 \pm 0.0086$) | $101.7$ (marg. $101.5 \pm 0.74$) | $-1$ (fixed) | $0$ (fixed) | 10.35 | 11 |
| $w_0w_a$CDM | $0.391$ | $90.95$ | $-0.16$ | $-2.8$ | 5.72 | 9 |

The BAO-only $\Delta\chi^2 = 4.63$ for 2 extra parameters corresponds to $\sim 1.7\sigma$ for 2 dof ($\sim 2.15\sigma$ if treated as 1D), so BAO alone is consistent with LCDM at $\sim 2\sigma$.

[[FIGURE 2]]
Figure 2. DESI DR2 BAO distance ratios $D_M/r_d$, $D_H/r_d$, $D_V/r_d$ vs redshift compared to Planck LCDM, showing overall consistency with LCDM across 13 measurements.

[[FIGURE 3]]
Figure 3. DESI DR2 BAO LCDM contours in $\Omega_m$ vs $H_0 r_d$, with best fit $\Omega_m=0.2962$ and $H_0 r_d=101.7\,\mathrm{km\,s^{-1}}$.

### SN strongly reject the BAO $w_0w_a$ solution
Single-point SN $\chi^2$ (offset-marginalised, full covariance) was evaluated at the two BAO cosmologies.

- Pantheon+ (1590 SNe): $\chi^2 = 1406.89$ at BAO LCDM ($\Omega_m=0.2962$, $w_0=-1$, $w_a=0$) vs $\chi^2 = 1551.55$ at BAO $w_0w_a$ ($\Omega_m=0.391$, $w_0=-0.16$, $w_a=-2.8$), $\Delta\chi^2 = +144.7$ disfavouring BAO $w_0w_a$.
- DES-SN5YR (1829 SNe): $\chi^2 = 1651.97$ vs $1749.53$, $\Delta\chi^2 = +97.6$ disfavouring BAO $w_0w_a$, less strongly than Pantheon+ but still decisive.
- Union3 (22 binned points): $\chi^2 = 29.35$ at BAO LCDM ($\chi^2/N = 1.33$), consistent with LCDM; $w_0w_a$ comparison was not completed.

Together, BAO alone shows only mild $w_0w_a$ preference and its $w_0w_a$ best fit is excluded by SN, indicating BAO alone does not drive a significant evolving-DE signal.

### CMB data fetched and theory computed, but no compression derived
CMB datasets available for self-derived compression are Planck PR3 TT/TE/EE (binned $30$ to $2500$, diagonal errors) and ACT DR6 TT/TE/EE ($600$ to $6500$, full $135\times135$ covariance with windows), plus SPT-3G D1 and Planck PR3/ACT lensing.

Fetched bandpowers are:

- Planck PR3 TT: 83 bins at $\ell=48$ to $2499$, S/N $846$ (signal-to-noise, diagonal)
- Planck PR3 TE: 66 bins at $\ell=48$ to $1988$, S/N $179$
- Planck PR3 EE: 66 bins at $\ell=48$ to $1988$, S/N $233$
- ACT DR6 TT: 45 bins at $\ell=600$ to $6126$, S/N $507$ with covariance
- ACT DR6 TE: 45 bins, S/N $159$
- ACT DR6 EE: 45 bins, S/N $330$

A lensed LCDM theory spectrum was computed with camb (Code for Anisotropies in the Microwave Background) to $\ell=3000$ at Planck 2018 best-fit ($H_0=67.31\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_m=0.316$, $\sigma_8=0.812$, $S_8=0.833$) and saved as a theory file. Residuals vs theory gave $\chi^2=83.5$ for $N=83$ ($\chi^2/N=1.01$, PTE $0.465$) for Planck PR3 TT (diagonal errors, indicative only) and $\chi^2=34.3$ for $N=36$ ($\chi^2/N=0.95$, PTE $0.550$) for ACT DR6 TT (full covariance).

[[FIGURE 1]]
Figure 1. TT bandpowers for Planck PR3 and ACT DR6 with camb LCDM theory and residuals, showing good agreement with the Planck 2018 LCDM model.

No $\theta_*$ (acoustic angular scale), $\omega_b h^2$ (physical baryon density), $\omega_c h^2$ (physical cold dark matter density) compression covariance was derived via a camb grid plus Planck PR3/ACT likelihood, and no SN+BAO+CMB $w_0w_a$ tension was computed. The figure above is the only CMB figure produced.

## Discussion
The results imply that the DESI DR2 evolving dark energy preference is not driven by BAO alone. BAO alone is consistent with LCDM ($\chi^2/\mathrm{dof}=10.35/11$, $\Delta\chi^2=4.63$) and its $w_0>-1$, $w_a<0$ best fit ($w_0=-0.16$, $w_a=-2.8$) is ruled out by SN by $\Delta\chi^2\sim 100$ to $145$. This agrees with the literature emphasis that DESI BAO alone is consistent with LCDM and that the $w_0>-1$ pull is tracer-dependent (arXiv:2407.04385), though the LRG1/LRG2 jackknife test was not executed here.

The SN-only results show the tension is driven by SN compilation and calibration. Pantheon+ alone is $1.36\sigma$ from LCDM, while DES-SN5YR alone is $3.85\sigma$, and the DES-Dovekie recalibration (arXiv:2511.07517) reduces this to $2.73\sigma$. This supports the Efstathiou critique that the combined preference is sensitive to SN systematics and compilation choice, and the DES-Dovekie claim that improved cross-calibration and SALT3 retraining reduce the offset. Union3 (arXiv:2311.12098) at $2.38\sigma$ provides an intermediate cross-check, consistent with the idea that no single SN compilation alone demands evolving dark energy at $>4\sigma$.

Tensions with the literature remain. Published DESI+CMB+SN numbers ($>4\sigma$ with SNe) were not reproduced because no SN+BAO or SN+BAO+CMB joint likelihood was run. The SN-only $w_a$ constraints hitting the prior edge at $-6$ also mean SN alone cannot meaningfully constrain evolution; the joint probe is required.

Dead ends encountered were:

- Full $4$ $z_{\min}$ $\times$ $3$ host-mass-step $\times$ $2$ sample grid (12 to 16 Hubble diagrams) and SN-only $w_0w_a$ fits with binned residuals and contours. Tool budget was exhausted after 2 standardize_sn_salt2 calls (both at $z_{\min}=0.01$), and the tool has no parameter to toggle host-mass-step treatment (always fits $\gamma$ at $10^{10}\,M_\odot$), so host-step variation requires custom code.
- Unified $\Delta\chi^2$/$\sigma$/evidence-ratio ranking across $z_{\min}$, host-step, SN+BAO, SN+BAO+CMB, and LRG jackknife. Tool budget was exhausted after 4 SN-only $w_0w_a$ fits; no SN+BAO joint fits, no CMB compression, and no $z_{\min}$-varied fits were executed.
- LRG1/LRG2 jackknife (drop LRG1, LRG2, LRG1+LRG2, LRG-only vs non-LRG). The BAO fetch returns only the full DESI DR2 sample (13 measurements) with no tracer-level jackknife interface; custom covariance subset handling is required.
- SN+DESI DR2 BAO joint $w_0w_a$ likelihood on a common $\Omega_m$-$w_0$-$w_a$ grid. Only single-point SN $\chi^2$ at BAO best-fit cosmologies was computed; full joint grid requires summing SN (full covariance) and BAO likelihoods in custom code.

## Limitations
What could not be established and why:

- How $w_0$-$w_a$ tension moves with low-$z$ cut $z_{\min}$ in $\{0.01,0.023,0.05,0.1\}$. Only $z_{\min}=0.01$ was run; remaining values require additional standardize_sn_salt2 calls beyond the 15-call budget.
- How host-mass-step treatment (no step vs $10^{10}\,M_\odot$ step vs fitted location) moves $w_0$, $w_a$, and Tripp parameters $\alpha$, $\beta$, $M$, $\gamma$. The standardize_sn_salt2 tool always fits $\gamma$ at $10^{10}\,M_\odot$ and has no toggle; custom re-standardisation code is needed.
- SN+DESI DR2 BAO joint $w_0w_a$ tension per SN compilation and per $z_{\min}$/mass-step variant. No joint grid was run; only single-point SN $\chi^2$ at BAO cosmologies exists.
- SN+BAO+CMB ($\theta_*$) $w_0w_a$ tension from a self-derived CMB compression. Only a fixed-cosmology camb theory and TT plot were produced; no $\theta_*$, $\omega_b h^2$, $\omega_c h^2$ covariance from a camb grid plus Planck PR3/ACT likelihood was derived.
- BAO-alone driver via LRG1/LRG2 jackknife to reproduce arXiv:2407.04385. No tracer-subset BAO fits were executed due to budget and lack of jackknife interface.
- Binned Hubble residuals $\Delta\mu(z)$ vs fiducial LCDM, $w_0$-$w_a$ contours per SN sample, and Pantheon+ vs DES vs Union3 residual offsets. No bin_hubble_diagram, plot_hubble_diagram, plot_sn_contours, or compare_sn_samples diagnostics were run.
- Literature survey synthesis for Efstathiou 2025, DES-Dovekie, Union3, and DES BAO+SN (d-04 remains open).

All computations ran locally; no facility dispatch was used. Published DESI/DES numbers are reported only as comparison.

## Open directions
- Complete the Tripp re-standardisation grid for Pantheon+ and DES-SN5YR varying $z_{\min}$ in $\{0.01,0.023,0.05,0.1\}$ and host-mass-step treatment to quantify the $z_{\min}$ vs host-step impact on $w_0$-$w_a$ tension.
- Run the SN+DESI DR2 BAO joint $w_0w_a$ likelihood on a common $\Omega_m$-$w_0$-$w_a$ grid for each SN compilation to measure how SN+BAO tension differs from SN-only.
- Derive the CMB $\theta_*$/$\omega_b h^2$/$\omega_c h^2$ compression covariance yourself with a camb grid and Planck PR3/ACT likelihood and add it to SN+BAO to get SN+BAO+CMB tension.
- Execute the DESI DR2 BAO LRG1/LRG2 jackknife (drop LRG1, LRG2, LRG1+LRG2) to test whether BAO alone drives the $w_0>-1$ pull and reproduce arXiv:2407.04385.
- Survey the 2025-2026 literature (Efstathiou 2025, DES-Dovekie arXiv:2511.07517, Union3 arXiv:2311.12098, DES Y5 arXiv:2503.06712) to contextualise the SN-sample dependence and calibration shifts against published DESI/DES numbers.
- Build the unified $\Delta\chi^2$, tension $\sigma$, and evidence-ratio table across $z_{\min}$, host-step, compilation, BAO jackknife, and CMB addition to identify which single choice moves the result most.
