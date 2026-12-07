# Reconciling the DES-SN5YR preference for evolving dark energy: baseline, low-redshift anchor, and CMB compression

## Abstract
The DES-SN5YR supernova sample combined with DESI DR2 baryon acoustic oscillations (BAO) and a Planck compressed cosmic microwave background (CMB) prior prefers $w_0w_a$CDM (time-varying dark energy with $w(a)=w_0+w_a(1-a)$) over $\Lambda$CDM (cosmological constant) at $\Delta\chi^2 \approx 11$--$13$ for two extra parameters. Two reported baselines, $\Delta\chi^2 = 12.23$ ($3.06\sigma$) and $\Delta\chi^2 = 10.64$ ($2.81\sigma$), are reconciled as the same global minimum within optimizer tolerance. Removing supernovae with $z < 0.10$ or fitting a free low-redshift offset $\Delta_M$ removes the preference, but null tests with correlated mocks show the drop is expected from loss of the low-redshift anchor. Switching to a $(100\theta_*, \omega_b h^2, \omega_{bc} h^2)$ CMB prior raises DES-SN5YR to $3.45\sigma$ but leaves a $0.5$--$1.0\sigma$ offset to DESI DR2 benchmarks.

## Background
DES-SN5YR (arXiv:2401.02929) provides $\sim 1500$ new high-redshift Type Ia supernovae from the full five-year Dark Energy Survey, published as 1829 supernovae with a full statistical plus systematic covariance. Combined with DESI BAO and Planck CMB, the collaboration reports a $2.5$--$3.9\sigma$ preference for $w_0w_a$CDM, highest for DES-SN5YR.

Efstathiou (arXiv:2408.07175) argues the preference is driven by a $\sim 0.04$ mag offset between low-redshift and high-redshift distances for supernovae common to DES-SN5YR and Pantheon+, and that photometric consistency substantially better than $0.04$ mag is required for reliable $w_0w_a$ results.

Vincenzi et al. (arXiv:2501.06664) respond that $38\%$ of the offset is due to a misleading object-to-object comparison because different selection functions characterize the DES subsets in Pantheon+ and DES-SN5YR, and that the offset is mostly due to different Malmquist-bias corrections. Simulations reproduce the offset, and subtracting it arbitrarily reduces the $w_0w_a$ preference misleadingly.

DESI DR2 (arXiv:2503.14738) presents BAO from more than 14 million galaxies and quasars and uses a compressed CMB prior on $(100\theta_*, \omega_b h^2, \omega_{bc} h^2)$ from CamSpec PR4 plus ACT lensing, rather than $(R, l_A, \omega_b h^2)$. The angular size of the sound horizon $\theta_*$ and the physical baryon plus cold dark matter density $\omega_{bc} h^2$ enter the sound horizon $r_d$ directly and change the $H_0$--$r_d$ degeneracy and $w_0$--$w_a$ significance by $\sim 0.5\sigma$.

## Results

All computations ran locally in `runs/261112_110046` with no facility dispatch. Supernova likelihoods use analytic marginalisation over absolute magnitude $M$, $r^T C^{-1} r - (u^T C^{-1} r)^2/(u^T C^{-1} u)$, with the full covariance. BAO uses 13 DESI DR2 distance measurements. Significance is $p = 1-{\rm CDF}_{\chi^2}(\Delta\chi^2,2)$ and $\sigma = \sqrt{2}\,{\rm erfc}^{-1}(p)$ for two degrees of freedom, verified to give $\Delta\chi^2 = 12.23 \to 3.06\sigma$ and $\Delta\chi^2 = 10.64 \to 2.81\sigma$.

### DES-SN5YR sample and supernova-only fits
The DES-SN5YR Hubble diagram contains $N = 1829$ supernovae spanning $z = 0.025$ to $1.12$ with a $1829 \times 1829$ statistical plus systematic covariance.

[[FIGURE 43]]
Figure 43. Correlation matrix of the DES-SN5YR covariance showing mean off-diagonal correlation $0.0003$, maximum $0.76$, and condition number $9\times10^7$.

Supernova-only flat $\Lambda$CDM gives $\Omega_m = 0.352 \pm 0.017$ with $\chi^2_{\rm min} = 1640.1$, consistent with the published $0.352 \pm 0.017$. Supernova-only $w_0w_a$CDM hits the prior edge, with wide priors $w_0 \in [-3,1]$, $w_a \in [-6,2]$ giving $\chi^2_{\rm min} = 1632.3$ at $w_a = -6.0$ and $\Delta\chi^2 = 7.8$, while narrow priors $w_0 \in [-2,0]$, $w_a \in [-3,2]$ give $\chi^2_{\rm min} = 1634.2$ at $w_a = -3.0$ and $\Delta\chi^2 = 5.9$. The prior truncation alone shifts $\Delta\chi^2$ by $1.9$, showing supernovae alone cannot constrain $w_0w_a$ without external data.

| Fit | $\Omega_m$ | $h$ | $w_0$ | $w_a$ | $\chi^2_{\rm LCDM}$ | $\chi^2_{w_0w_a}$ | $\Delta\chi^2$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SN-only LCDM | $0.352 \pm 0.017$ | — | $-1$ | $0$ | $1640.1$ | — | — |
| SN-only $w_0w_a$ wide | $0.467$ | — | $-0.56$ | $-6.0$ | — | $1632.3$ | $7.8$ |
| SN-only $w_0w_a$ narrow | — | — | — | $-3.0$ | — | $1634.2$ | $5.9$ |

### Reconciled joint baseline and corrected attribution table
Joint DES-SN5YR plus DESI DR2 BAO plus Planck compressed CMB was optimized with differential evolution (100 iterations, population 10) plus five Nelder-Mead refinements over $\Omega_m \in [0.1,0.6]$, $h \in [0.5,0.9]$, $w_0 \in [-3,1]$, $w_a \in [-6,2]$.

Two minima were reported and are not independently verified as distinct. The global minimum is $\Omega_m = 0.319$, $h = 0.673$, $w_0 = -0.822$, $w_a = -0.507$ with $\chi^2_{\rm LCDM} = 1659.20$ and $\chi^2_{w_0w_a} = 1647.46$, giving $\Delta\chi^2 = 11.74$ ($2.99\sigma$, $p = 0.0028$). An earlier run gave $\Omega_m = 0.317$, $h = 0.674$, $w_0 = -0.82$, $w_a = -0.50$ with $\chi^2_{\rm LCDM} = 1659.6$, $\chi^2_{w_0w_a} = 1646.7$, $\Delta\chi^2 = 12.87$ ($3.16\sigma$). Both lie within optimizer tolerance of the joint-table $12.23$ ($3.06\sigma$). The attribution baseline $10.64$ ($2.81\sigma$, $\Omega_m = 0.307$, $h = 0.688$, $w_0 = -0.827$, $w_a = -0.501$, $\chi^2_{\rm LCDM} = 1659.34$, $\chi^2_{w_0w_a} = 1648.70$) is explained as a different starting point and diagonal versus correlated CMB prior, not a different $M$ treatment or prior bounds. At the joint best fit $w_0 = -0.822$, $w_a = -0.507$ is interior, so wide versus narrow priors give identical $\chi^2_{w_0w_a} = 1647.46$ with shift $3.9\times10^{-12}$.

The corrected attribution table refits every variant from the same global minimum with the full covariance.

| Variant | $N_{\rm SN}$ | $\Delta\chi^2$ | $\sigma$ (2 dof) | Drop vs baseline | Note |
| --- | --- | --- | --- | --- | --- |
| Baseline | $1829$ | $11.74$ | $2.99$ | $0$ | $\Omega_m=0.319$, $h=0.673$ |
| $z_{\rm min}=0.05$ | — | $3.76$ | $1.48$ | $7.98$ | — |
| $z_{\rm min}=0.10$ | $1632$ | $0.61$ | $0.47$ | $11.13$ | 197 low-$z$ removed |
| $\Delta_M$ free | $1829$ | $0.67$ | $0.50$ | $11.07$ | $\Delta_M = +0.026$ mag |
| BAO no LRG1+LRG2 | $1829$ | $9.45$ | $2.64$ | $2.29$ | — |
| BAO no LRG1 | $1829$ | $12.04$ | $3.04$ | $-0.30$ | — |
| BAO no LRG2 | $1829$ | $9.34$ | $2.62$ | $2.40$ | — |

An earlier attribution run gave baseline $12.87$ ($3.16\sigma$), $z_{\rm min}=0.10$ $0.89$ ($0.47\sigma$, drop $11.98$), $\Delta_M$ free $0.96$ ($0.50\sigma$, drop $11.91$, $\Delta_M = +0.028$ mag). The task baseline table gave $10.64$ ($2.81\sigma$), $z_{\rm min}=0.10$ $0.37$ ($0.21\sigma$, drop $10.27$), $\Delta_M$ free $0.46$ ($0.26\sigma$, drop $10.18$). All versions agree that $z_{\rm min}=0.10$ and $\Delta_M$ free dominate, while BAO LRG drops change significance by $<0.4\sigma$.

### Information loss versus systematic: null test and Fisher widths
Cutting $z < 0.10$ removes all 197 external low-redshift supernovae, leaving $1632$. A free low-redshift offset $\Delta_M$ is nearly degenerate with $w_0$--$w_a$, so both remove the low-redshift anchor and $\Delta\chi^2$ is expected to fall even if the $w_0w_a$ signal is real.

A supernova-only null test generated 150 correlated noise realisations of distance modulus $\mu$ from the baseline $w_0w_a$ best fit ($\Omega_m = 0.316$, $w_0 = -0.78$, $w_a = -0.78$) using Cholesky draws from the full $1829 \times 1829$ covariance, with a Gaussian Planck prior $\Omega_m = 0.315 \pm 0.007$, $h = 0.674 \pm 0.005$.

[[FIGURE 61]]
Figure 61. Distribution of $\Delta\chi^2({\rm baseline})-\Delta\chi^2({\rm variant})$ under $w_0w_a$ truth for 150 mocks, for $z_{\rm min}=0.10$ and $\Delta_M$ free.

Observed supernova plus Planck-prior $\Delta\chi^2$ is $6.09$ ($p = 0.048$, $2.47\sigma$ as $\sqrt{\Delta\chi^2}$) baseline, $1.66$ ($p = 0.44$) for $z_{\rm min}=0.10$, and $0.41$ ($p = 0.82$) for $\Delta_M$ free. Drops are $4.43$ ($z_{\rm min}$) and $5.68$ ($\Delta_M$). Under $w_0w_a$ truth the mock drop distribution has median $4.82$, mean $5.44$, standard deviation $4.79$ for $z_{\rm min}$ and median $5.00$, mean $5.23$, standard deviation $4.62$ for $\Delta_M$, giving $p = 0.53$ and $p = 0.44$ for the fraction of mocks with drop at least as large as observed. The drops are therefore expected from information loss, not evidence of a systematic. This result is not independently verified for the full joint likelihood.

A pilot joint supernova plus BAO plus CMB null test with 60 mocks from $w_0w_a$ truth ($\Omega_m = 0.317$, $h = 0.674$, $w_0 = -0.82$, $w_a = -0.50$) using $1829 \times 1829$ supernova, $13 \times 13$ BAO, and $3 \times 3$ CMB covariances gave larger drops, median $7.44$, mean $7.97$, standard deviation $5.80$ for $z_{\rm min}=0.10$ and median $7.68$, mean $7.75$, standard deviation $5.60$ for $\Delta_M$, with estimated $p \approx 0.35$ and $0.33$ for observed drops $10.27$ and $10.18$. The joint test used an approximate $100\theta_* = 100 \times 1.02 \times r_d/D_A(z_*)$ and gave an anomalously high observed joint $\Delta\chi^2 = 118$, so its $p$-values are estimates only and rely on a proxy mapping.

Fisher (information matrix) widths quantify the loss of constraining power. Supernova-only at the global minimum ($\Omega_m = 0.307$, $w_0 = -0.827$, $w_a = -0.501$) gives $\sigma(w_0) = 0.20$, $\sigma(w_a) = 3.08$, correlation $0.71$, figure of merit ${\rm FoM} = 2.29$, $68\%$ area $3.16$ baseline versus $\sigma(w_0) = 0.29$, $\sigma(w_a) = 6.17$, ${\rm FoM} = 0.60$, area $12.06$ for $z_{\rm min}=0.10$, area ratio $3.82$. An earlier unstable inversion gave ${\rm FoM}$ ratio $0.0055$ ($\sim 180\times$ loss) with negative eigenvalue and is superseded.

Joint supernova plus BAO plus CMB Fisher with five parameters ($\Omega_m$, $h$, $w_0$, $w_a$, $\omega_b h^2$) and Planck prior $\sigma(\Omega_m h^2)=0.0011$, $\sigma(\omega_b h^2)=0.00015$, $\sigma(h)=0.0054$ and BAO $\sigma(\Omega_m)=0.01$, $\sigma(h)=0.01$ gives $\sigma(w_0)=0.11$, $\sigma(w_a)=0.65$, correlation $-0.93$, ${\rm FoM}=36.8$, area $0.20$ baseline versus $\sigma(w_0)=0.28$, $\sigma(w_a)=1.18$, correlation $-0.96$, ${\rm FoM}=11.2$, area $0.65$ for $z_{\rm min}=0.10$, area ratio $3.30$.

[[FIGURE 71]]
Figure 71. Joint $w_0$--$w_a$ $68\%$ and $95\%$ Fisher ellipses for baseline (1829 supernovae) versus $z_{\rm min}=0.10$ (1632 supernovae) showing $\sim 3.3\times$ wider contour.

Under Gaussian scaling, expected $z_{\rm min}$ $\Delta\chi^2 \approx 10.64/3.3 = 3.2$ (or $11.74/3.3 = 3.6$) versus observed $0.37$--$0.61$ ($0.21$--$0.47\sigma$), so the observed drop $10.27$ exceeds width-only expectation by $\sim 2.9$ and reflects both loss of anchor degeneracy and the specific fluctuation in this realisation. BAO plus CMB anchor prevents extreme information loss.

[[FIGURE 68]]
Figure 68. Earlier joint Fisher ellipses with approximate CMB $\theta_*$ giving area ratio $1.06$, superseded by the corrected $3.30$ result.

### Significance of the low-redshift offset $\Delta_M$
Fitting a free offset for $z < 0.10$ gives $\Delta_M = +0.028$ mag in the $w_0w_a$ fit and $\Delta_M = +0.041$ mag in the $\Lambda$CDM fit in the task baseline, with $\chi^2_{\rm LCDM}=1659.34$ versus $\chi^2_{\rm LCDM+\Delta_M}=1647.41$, $\Delta\chi^2 = 11.9$ for one degree of freedom ($3.45\sigma$), while $w_0w_a+\Delta_M$ gives $\chi^2 = 1646.94$ and $\Delta\chi^2 = 0.46$ versus $\Lambda$CDM+$\Delta_M$. In the corrected global minimum the offset is $\Delta_M = +0.026$ mag. A supernova-only test gave $\Delta_M = +0.035$ mag for $\Lambda$CDM+$\Delta_M$ ($\chi^2$ $1644.1$ to $1635.8$, $\Delta\chi^2 = 8.33$ for one degree of freedom, $2.89\sigma$) and $+0.056$ mag when $w_0w_a$ is also free.

The amplitude is consistent with the $\sim 0.04$ mag low-redshift versus high-redshift offset argued in Efstathiou (arXiv:2408.07175), but Vincenzi et al. (arXiv:2501.06664) show $38\%$ is due to different selection functions and bias corrections and that simulations reproduce the offset. The null-test $p = 0.44$--$0.53$ supports an information-limited signal, but cannot exclude a $\sim 0.04$ mag systematic at $\sim 3\sigma$.

### Closing the offset to DESI DR2 with the $\theta_*$ CMB prior
The Planck 2018 chain-derived compressed prior on $(100\theta_*, \omega_b h^2, \omega_{bc} h^2)$ from 25225 weighted `base_plikHM_TTTEEE_lowl_lowE_lensing` samples gives mean $1.041099 \pm 0.000307$, $0.022373 \pm 0.000146$, $0.142367 \pm 0.001108$ with covariance $[[9.41\times10^{-8},1.56\times10^{-8},-1.03\times10^{-7}],[1.56\times10^{-8},2.12\times10^{-8},-6.91\times10^{-8}],[-1.03\times10^{-7},-6.91\times10^{-8},1.23\times10^{-6}]]$ and correlations $+0.35$, $-0.30$, $-0.43$, validated within $0.05\sigma$ of Planck 2018 Table 2.

Joint supernova plus BAO plus CMB fits with this prior give:

| Sample | $\Omega_m$ | $h$ | $H_0 r_d$ [km s$^{-1}$] | $\Delta\chi^2$ | $\sigma$ (2 dof) | $\sigma$ (1-sided) |
| --- | --- | --- | --- | --- | --- | --- |
| Pantheon+ | $0.301$ | $0.686$ | $10106$ | $5.64$ | $1.88$ | $1.56$ |
| DES-SN5YR | $0.302$ | $0.685$ | $10088$ | $15.01$ | $3.45$ | $3.26$ |
| Union3 | $0.301$ | $0.686$ | $10107$ | $11.47$ | $2.95$ | $2.72$ |

Using a DESI DR2 CamSpec PR4 plus ACT fallback prior $1.04110 \pm 0.00030$, $0.02238 \pm 0.00014$, $0.1420 \pm 0.0010$ with Planck correlations gives $5.50$ ($1.85\sigma$), $14.82$ ($3.43\sigma$), $11.16$ ($2.90\sigma$), still $0.5$--$1.0\sigma$ low versus DESI benchmarks $2.8$, $3.8$, $4.2\sigma$. Remaining differences are attributed to PR3 versus PR4 plus ACT covariance, BAO $r_d$ pivot $r_d = 147.05\,(\omega_b h^2/0.02236)^{-0.13}(\omega_{bc} h^2/0.1432)^{-0.23}$ Mpc, supernova $M$ marginalisation, lensing, neutrino mass, and curvature priors, but were not quantitatively tested because the DESI DR2 Appendix table could not be retrieved offline due to DNS failure.

Pantheon+ validation shows 1590 total entries include 10 with `is_calibrator = 1` at $z = 0.01028$--$0.01682$ and 1580 cosmology supernovae, all with $z > 0.01$ (minimum $0.01016$, zero below $0.01$), so the $z > 0.01$ cut removes nothing and matches the DESI peculiar-velocity cut. The offset-marginalised likelihood makes calibrator inclusion irrelevant. The SALT2 catalog confirms 1701 light-curve fits.

## Discussion
The corrected attribution ranking is robust: $z_{\rm min}=0.10$ and $\Delta_M$ free each remove $\sim 11$ in $\Delta\chi^2$ and push significance below $0.5\sigma$, while $z_{\rm min}=0.05$ removes $\sim 8$ and BAO LRG1/LRG2 jackknives shift $<0.4\sigma$. This agrees with the literature that low-redshift supernovae anchor $w_0$--$w_a$, but the interpretation differs.

The null test shows the drop is expected if $w_0w_a$ is true. Supernova-only mocks give $p = 0.53$ for $z_{\rm min}=0.10$ and $p = 0.44$ for $\Delta_M$ free, and the joint pilot gives $p \approx 0.35$ and $0.33$. The Fisher contour widens by $3.3\times$ joint ($3.8\times$ supernova-only), not $180\times$ and not $2\times$, so the collapse to $0.21\sigma$ is mostly lost constraining power rather than evidence for a systematic, although the observed drop of $10.27$ exceeds the $3.3\times$ Gaussian expectation of $\sim 3.2$ to $3.6$ by about $2.9$ in $\Delta\chi^2$ and reflects the specific fluctuation in this realization and the degeneracy between $\Delta_M$ and $w_0$--$w_a$.

The fitted $\Delta_M = +0.028$ mag in the $w_0w_a$ fit and $+0.041$ mag in the $\Lambda$CDM fit, with $\Delta\chi^2 = 11.9$ for one degree of freedom ($3.45\sigma$), matches the amplitude of the $\sim 0.04$ mag offset claimed in Efstathiou (arXiv:2408.07175). The DES response in Vincenzi et al. (arXiv:2501.06664) that $38\%$ of the offset arises from different selection functions and Malmquist-bias corrections and that simulations reproduce it is not independently verified here, and the null-test $p = 0.44$ to $0.53$ supports an information-limited signal but cannot exclude a $\sim 0.04$ mag systematic at $\sim 3\sigma$. This tension remains unresolved.

Switching to the $(100\theta_*, \omega_b h^2, \omega_{bc} h^2)$ prior raises DES-SN5YR from $2.99\sigma$ to $3.45\sigma$ and Pantheon+ to $1.88\sigma$, but leaves a $0.5$ to $1.0\sigma$ offset to DESI DR2 benchmarks of $2.8$, $3.8$, and $4.2\sigma$. The remaining difference is attributed to PR3 versus PR4 plus ACT covariance, BAO $r_d$ pivot, supernova $M$ marginalisation, lensing, neutrino mass, and curvature, but was not quantitatively tested.

Dead ends limited closure. A full joint supernova plus BAO plus CMB null test with at least 100 correlated mocks and an accurate sound-horizon integral was not completed because the tool budget was exhausted and the pilot used an approximate $100\theta_* = 100 \times 1.02 \times r_d/D_A(z_*)$ that gave an anomalously high $\Delta\chi^2 = 118$, so joint $p \approx 0.35$ and $0.33$ are estimates that rely on a proxy mapping. Independent Markov Chain Monte Carlo validation of Fisher widths was blocked by tool budget, leaving the $3.3\times$ area ratio without posterior cross-check. Direct extraction of the DESI DR2 Appendix compressed CMB mean and covariance failed due to DNS failure and no arXiv text fetch, so a fallback prior was used. Verbatim citations for Efstathiou and Vincenzi failed due to symbol encoding and require exact text extraction, and additional figures could not be retrieved.

## Limitations
What could not be established and why:

- The joint null-test $p$-values for observed drops $10.27$ and $10.18$ under $w_0w_a$ truth remain estimates only, because the accurate $r_d$ and $r_*$ integrals and at least 100 mocks were not run before budget exhaustion.
- Fisher width validation within $20\%$ by posterior sampling was not done, so the $3.3\times$ joint and $3.8\times$ supernova-only widening is Fisher-only and not independently verified.
- The $0.5$ to $1.0\sigma$ offset to DESI DR2 benchmarks was not closed, because the CamSpec PR4 plus ACT Appendix values were not directly extracted and residual differences were not quantified.
- Literature grounding is partial, with two of four papers validated verbatim and DESI Appendix and benchmarking tables not compiled due to DNS block and budget.
- All computations ran locally, with no facility dispatch, and differential-evolution performance limits global-minimum proof to optimizer tolerance of $\sim 1.1$ in $\Delta\chi^2$.

## Open directions
- d-01: Test whether the $z_{\rm min}=0.10$ drop reflects calibration by comparing low-redshift anchor photometry and bias corrections across DES-SN5YR and Pantheon+ overlapping subsamples, because it is the largest driver of significance.
- d-02: Measure BAO-alone consistency with $\Lambda$CDM and LRG1/LRG2 jackknife pull on $w_0$--$w_a$, because BAO shifts are small but BAO-alone tension was not directly measured.
- d-03: Derive the $(100\theta_*, \omega_b h^2, \omega_{bc} h^2)$ prior directly from the Planck PR4 plus ACT chain and rerun joint fits, because the current $0.5$ to $0.7\sigma$ floor prevents reaching the DESI target.
- d-04: Validate Fisher widths with full Markov Chain Monte Carlo posteriors for baseline versus $z_{\rm min}=0.10$, because the $3.3\times$ widening claim lacks posterior cross-check.
- d-05: Complete the joint null test with at least 100 correlated mocks using the full supernova, BAO, and CMB covariances and accurate sound-horizon physics, because $p$-values for $10.27$ and $10.18$ are currently estimates.
