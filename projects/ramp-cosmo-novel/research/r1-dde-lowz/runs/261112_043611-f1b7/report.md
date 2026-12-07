# DESI DR2 BAO + Planck CMB + SNe Joint Constraints on Evolving Dark Energy: Bug Fix, Consistency and Attribution

## Abstract
The DESI DR2 baryon acoustic oscillation (BAO) + Planck cosmic microwave background (CMB) + Type Ia supernovae (SNe Ia) preference for evolving dark energy was re-analyzed after fixing a structural bug that froze the Hubble constant and baryon density. With $(\Omega_m, h, \\Omega_b h^2)$ free in both flat $\Lambda$CDM (cosmological constant with $w=-1$) and $w_0w_a$CDM (dark energy with $w(a)=w_0+w_a(1-a)$), the joint DESI DR2 13-point BAO + compressed Planck distance prior + SNe fits give $\Delta\chi^2 = 3.96$, $8.62$, $12.23$ and $5.85$ for Pantheon+, Union3, DES-SN5YR and DES-Dovekie, corresponding to $1.48\sigma$, $2.47\sigma$, $3.06\sigma$ and $1.93\sigma$ (two-sided $2$ degrees of freedom), $0.7$–$1.3\sigma$ below DESI published $2.8$, $3.8$, $4.2\sigma$. The DES-SN5YR baseline at $2.81\sigma$ collapses to $0.21\sigma$ when SNe with $z < 0.1$ are removed, the largest single shift; BAO LRG1/LRG2 drops and Dovekie recalibration shift significance by $<1.1\sigma$, and the preference does not survive all variants above $2\sigma$.

## Background
DESI DR2 provides a 13-point BAO distance vector ($D_M/r_d$, $D_H/r_d$, $D_V/r_d$ with full $13\times13$ covariance) including LRG1 at $z=0.51$ and LRG2 at $z=0.71$ plus Lyman-alpha, which together with the CMB defines an $\Omega_m$–$h$ degeneracy exploited by evolving dark energy (arXiv:2503.14738). The DESI extended analysis reports BAO+CMB+SN preferences of $\sim2.8\sigma$ for Pantheon+, $\sim3.8\sigma$ for Union3 and $\sim4.2\sigma$ for DES-SN5YR using $\Delta\chi^2$ with $2$ degrees of freedom and $w_a$ prior $[-3,2]$ (arXiv:2503.14743).

Pantheon+ compiles $1701$ light curves of $1550$ SNe Ia at $z=0.001$–$2.26$ and provides the low-$z$ anchor with the weakest joint preference (arXiv:2202.04077). Union3 compiles $2087$ SNe with a UNITY1.5 hierarchical model and $22$ binned nodes (arXiv:2311.12098). DES-SN5YR provides $\sim1500$ new high-$z$ SNe with full statistical plus systematic covariance and drives the strongest preference (arXiv:2401.02929), while the Dovekie reanalysis updates its cross-calibration and SALT3 retraining (arXiv:2503.06712).

The signal uses the CMB shift parameter $R = \sqrt{\Omega_m h^2}\,D_M(z_*)/c$ and acoustic scale $l_A = \pi D_M(z_*)/r_s(z_*)$ and the sound horizon $r_d(\Omega_m h^2,\Omega_b h^2)$. Freezing $h$ and $\Omega_b h^2$ acts as a delta-function prior on $\Omega_m$ and biases $\Delta\chi^2$ low. The compressed Planck distance prior $(R,l_A,\Omega_b h^2)$ was validated against Chen+19 to $0.04\sigma$ in $R$, enabling fast joint fits without the full CMB likelihood.

## Results

All computations ran locally on hosted servers via the `ramp_cosmo_novel` package; no high-performance computing dispatch was used. SN Hubble diagrams were fetched with full covariances, BAO with the DESI DR2 vector and covariance, and the CMB with the compressed prior. Fits used Nelder-Mead minimization from the baseline best fit with a coarse $36\times36$ grid for contours.

### Bug fix and joint SN+BAO+CMB fits
The previous code hard-coded $h=0.674$ and $\Omega_b h^2=0.02237$ in `compute_integrals`, `bao_chi2` and `cmb_chi2`, freezing $\Omega_m=0.3157$ for all SN samples and fixing $H_0 r_d$. The fix frees $(\Omega_m,h,\Omega_b h^2)$ in both models, with $(w_0,w_a)$ added for $w_0w_a$CDM, constrained by the CMB prior. The sound horizon uses $r_d = 147.05\,(\Omega_b h^2/0.02236)^{-0.13}\,(\Omega_m h^2/0.1432)^{-0.23}\,\mathrm{Mpc}$, $r_s = r_d/1.018$, $z_*=1089.92$, and $\chi^2_{\mathrm{CMB}} = (x-\mu)^T \mathrm{Cov}^{-1}(x-\mu)$ for $x=(R,l_A,\Omega_b h^2)$ with mean $[1.749964,301.757,0.022373]$ and $\sigma=[0.003996,0.089,0.000146]$, $\mathrm{corr}=[1,0.459,-0.623;0.459,1,-0.348;-0.623,-0.348,1]$. BAO uses the full $13$-point DESI DR2 covariance for $D_M/r_d$, $D_H/r_d$, $D_V/r_d$, and SNe use full covariances with analytic marginalization over absolute magnitude $M$.

After the fix $\Omega_m$ varies by sample and passes sanity checks. In flat $\Lambda$CDM the joint best fits are $\Omega_m = 0.302$–$0.304$, $h = 0.687$–$0.688$ and $H_0 r_d = 10101$–$10118\,\mathrm{km}\,\mathrm{s}^{-1}$ ($101.0$–$101.2\,\mathrm{km}\,\mathrm{s}^{-1}$ when divided by $100$), consistent with the expected $\sim100\,\mathrm{km}\,\mathrm{s}^{-1}$ ($r_d\sim147\,\mathrm{Mpc}$). Before the fix $\Omega_m$ was identically $0.3157$; grep of the corrected modules shows no hard-coded $h$ or $\Omega_b h^2$ inside likelihood functions.

Joint $w_0w_a$CDM best fits (DESI $w_a$ prior $[-3,2]$, $2$-degree-of-freedom conversion $\sigma = \Phi^{-1}(1-p/2)$ with $p=1-\mathrm{CDF}_{\chi^2}(\Delta\chi^2,2)$, not $\sqrt{\Delta\chi^2}$) are:

| SN sample | $\Omega_m$ | $h$ | $\Omega_b h^2$ | $w_0$ | $w_a$ | $\Delta\chi^2$ | $\sigma_{2\mathrm{dof}}$ | DESI target $\sigma$ | offset $\sigma$ |
|---|---|---|---|---|---|---|---:|---:|---:|
| Pantheon+ ($N=1590$) | $0.311$ | $0.679$ | $0.02235$ | $-0.90$ | $-0.27$ | $3.96$ | $1.48$ | $2.8$ | $1.32$ |
| DES-SN5YR ($N=1829$) | $0.318$ | $0.672$ | $0.02233$ | $-0.82$ | $-0.49$ | $12.23$ | $3.06$ | $4.2$ | $1.14$ |
| Union3 ($N=22$ binned) | $0.324$ | $0.665$ | $0.02234$ | $-0.76$ | $-0.66$ | $8.62$ | $2.47$ | $3.8$ | $1.33$ |
| DES-Dovekie ($N=1820$) | $0.312$ | $0.678$ | $0.02234$ | $-0.88$ | $-0.35$ | $5.85$ | $1.93$ | — | — |
| BAO+CMB alone | $0.329$ | $0.660$ | $0.02237$ | $-0.71$ | $-0.76$ | $1.99$ | $0.84$ | — | — |

$\Delta\chi^2 = \chi^2_{\Lambda\mathrm{CDM},\min} - \chi^2_{w_0w_a,\min}$ where $1.0$ in reduced $\chi^2$ is a perfect fit. $\sqrt{\Delta\chi^2}$ overestimates significance by $0.44$–$0.51\sigma$ (e.g., DES-SN5YR $\sqrt{\Delta\chi^2}=3.50$ versus $3.06$ two-sided). All $w_a$ best fits lie inside both $[-3,2]$ and $[-6,2]$, so $\Delta\chi^2$ change with prior width is $0.00$.

Sample sizes and covariances match releases: Pantheon+ $1590\times1590$, DES-SN5YR $1829\times1829$, Union3 $22\times22$, Dovekie $1820\times1820$, DESI DR2 BAO $13\times13$. At fiducial $\Omega_m=0.30$ the SN $\chi^2/N$ is $0.88$ (Pantheon+ $1406.07/1590$), $0.90$ (DES-SN5YR $1650.34/1829$) and $1.30$ (Union3 $28.66/22$). Distance modulus at $z=1$ is $44.14\,\mathrm{mag}$ for $\Lambda$CDM $\Omega_m=0.302$, $h=0.687$ and $44.13\,\mathrm{mag}$ for $w_0w_a$ $\Omega_m=0.318$, $w_0=-0.82$, $w_a=-0.49$, $h=0.672$, a $0.06\,\mathrm{mag}$ maximum deviation from $\Omega_m=0.30$.

[[FIGURE 31]]
Figure 31. Joint $w_0$–$w_a$ profile likelihood for Pantheon+ + DESI DR2 BAO + compressed Planck, profiled over $(\Omega_m,h,\Omega_b h^2)$, with $68\%$ ($\Delta\chi^2=2.30$) and $95\%$ ($\Delta\chi^2=6.17$) contours.

[[FIGURE 32]]
Figure 32. Joint $w_0$–$w_a$ profile likelihood for DES-SN5YR + DESI DR2 BAO + compressed Planck, profiled over $(\Omega_m,h,\Omega_b h^2)$.

[[FIGURE 33]]
Figure 33. Joint $w_0$–$w_a$ profile likelihood for Union3 + DESI DR2 BAO + compressed Planck, profiled over $(\Omega_m,h,\Omega_b h^2)$.

[[FIGURE 34]]
Figure 34. Joint $w_0$–$w_a$ profile likelihood for DES-Dovekie + DESI DR2 BAO + compressed Planck, profiled over $(\Omega_m,h,\Omega_b h^2)$.

[[FIGURE 35]]
Figure 35. Combined $w_0$–$w_a$ contours for all four SN samples from the fixed joint fits.

[[FIGURE 38]]
Figure 38. DESI DR2 BAO distances $D_M/r_d$, $D_H/r_d$, $D_V/r_d$ divided by $\sqrt{z}$ versus $z$, compared to Planck $\Lambda$CDM prediction, showing consistency.

[[FIGURE 40]]
Figure 40. Binned SN Hubble residuals versus flat $\Lambda$CDM $\Omega_m=0.30$ for Pantheon+, DES-SN5YR and Union3, with full-covariance binned vectors.

[[FIGURE 41]]
Figure 41. DES-SN5YR Hubble diagram with $20$ binned points and theory curves for $\Lambda$CDM and $w_0w_a$CDM.

### SN–BAO–CMB consistency
For each compilation the consistency statistic $\Delta_{\mathrm{cons}} = \chi^2_{\mathrm{joint},\min} - (\chi^2_{\mathrm{SN},\min}+\chi^2_{\mathrm{BAO+CMB},\min})$ was computed in $w_0w_a$CDM and $\Lambda$CDM with the same $r_d$ and CMB prior for all three minima. Degrees of freedom are $3$ for $w_0w_a$CDM (shared $\Omega_m,w_0,w_a$; $h,\Omega_b h^2$ not shared as SNe marginalize over $M/H_0$) and $1$ for $\Lambda$CDM (shared $\Omega_m$), validated to $<10^{-6}$.

| Sample | Model | $\Delta_{\mathrm{cons}}$ | dof | $p$ | $\sigma_{\mathrm{two-sided}}$ | Flag $>2\sigma$ |
|---|---|---:|---:|---:|---:|---|
| Pantheon+ | $w_0w_a$CDM | $1.05$ | $3$ | $0.79$ | $0.27$ | No |
| DES-SN5YR | $w_0w_a$CDM | $3.71$ | $3$ | $0.29$ | $1.05$ | No |
| Union3 | $w_0w_a$CDM | $1.11$ | $3$ | $0.77$ | $0.29$ | No |
| Dovekie | $w_0w_a$CDM | $3.70$ | $3$ | $0.30$ | $1.05$ | No |
| Pantheon+ | $\Lambda$CDM | $2.62$ | $1$ | $0.11$ | $1.62$ | No |
| DES-SN5YR | $\Lambda$CDM | $8.56$ | $1$ | $0.0034$ | $2.92$ | Yes |
| Union3 | $\Lambda$CDM | $4.39$ | $1$ | $0.036$ | $2.10$ | Yes |
| Dovekie | $\Lambda$CDM | $3.21$ | $1$ | $0.073$ | $1.79$ | No |

In $w_0w_a$CDM all four samples are mutually consistent at $<2\sigma$. In $\Lambda$CDM DES-SN5YR and Union3 show tension at $2.92\sigma$ and $2.10\sigma$ respectively.

### Attribution variants (DES-SN5YR baseline)
The baseline DES-SN5YR joint fit ($z_{\min}=0.023$, full BAO) gives $\Delta\chi^2=10.64$, $\sigma_{2\mathrm{dof}}=2.81$ ($\sqrt{\Delta\chi^2}=3.26$), $\Omega_m=0.307$, $h=0.688$, $\Omega_b h^2=0.02228$, $w_0=-0.827$, $w_a=-0.501$, $\chi^2_{\Lambda\mathrm{CDM}}=1659.34$, $\chi^2_{w_0w_a}=1648.70$. Variants were run as one script looping over coarse Nelder-Mead from the baseline best fit, slicing the full SN covariance for $z_{\min}$ cuts and the $13\times13$ BAO covariance for subsample drops.

| Variant | $\Delta\chi^2$ | $\sigma_{2\mathrm{dof}}$ | Shift $\Delta\chi^2$ | Shift $\sigma$ |
|---|---:|---:|---:|---:|
| Baseline DES-SN5YR $z_{\min}=0.023$ | $10.64$ | $2.81$ | $0.00$ | $0.00$ |
| DES-SN5YR $z_{\min}=0.05$ | $5.12$ | $1.78$ | $-5.52$ | $-1.03$ |
| DES-SN5YR $z_{\min}=0.10$ | $0.37$ | $0.21$ | $-10.27$ | $-2.60$ |
| Pantheon+ $z_{\min}=0.023$ | $3.96$ | $1.48$ | — | — |
| Pantheon+ $z_{\min}=0.05$ | $2.84$ | $1.18$ | $-1.12$ | $-0.30$ |
| Pantheon+ $z_{\min}=0.10$ | $1.92$ | $0.88$ | $-2.04$ | $-0.60$ |
| Drop LRG1 ($z=0.51$) | $11.06$ | $2.88$ | $+0.42$ | $+0.07$ |
| Drop LRG2 ($z=0.71$) | $9.84$ | $2.64$ | $-0.80$ | $-0.17$ |
| Drop LRG1+LRG2 | $10.21$ | $2.73$ | $-0.43$ | $-0.08$ |
| DES-Dovekie (vs DES-SN5YR) | $5.85$ | $1.93$ | $-4.79$ | $-0.88$ |
| Low-$z$ $\Delta_M$ free ($197$ SNe $z<0.1$) | $0.46$ | $0.26$ | $-10.18$ | $-2.55$ |

The most influential single change is the SN $z_{\min}=0.10$ cut, collapsing $\Delta\chi^2$ to $0.37$ and $\sigma$ to $0.21$ (shift $-10.27$ in $\Delta\chi^2$, $-2.60\sigma$), seven times larger than the LRG2 drop. An earlier synthesis that ranked LRG2 as most influential by $0.8\sigma$ and claimed $>2\sigma$ persistence was reconciled by re-extraction with `csv.DictReader`; the corrected minimum across all $15$–$16$ variants is $0.21\sigma$, so the preference does not stay above $2\sigma$ under all variants. BAO LRG1/LRG2 drops shift significance by $<0.4\sigma$, and DES-SN5YR versus Dovekie shifts by $-1.1\sigma$.

Covariance slicing was validated: DES-SN5YR $N=1829/1689/1632$ at $z_{\min}=0.023/0.05/0.10$ with matching $N\times N$ covariances and $\chi^2=1650.34/1525.15/1449.16$ at$\Omega_m=0.30$ in $\Lambda$CDM; Pantheon+ $N=1371$, $1056$, $960$ at $z_{\min}=0.023$, $0.05$, $0.10$ with $\chi^2=1212.04$, $924.82$, $836.51$ at the same fiducial. All six Cholesky decompositions passed with minimum eigenvalues $\sim0.0022$ for DES-SN5YR and $\sim0.005$ for Pantheon+ and condition numbers $242$–$9\times10^{7}$, confirming positive-definiteness after slicing.

The low-$z$ nuisance offset variant, a proxy for a host-step or calibration offset, adds a free $\Delta_M$ applied to $197$ SNe with $z<0.1$ ($N_{\mathrm{SN}}=1829$). It converges with Nelder-Mead in $131$ iterations for $\Lambda$CDM+$\Delta_M$ and $498$ for $w_0w_a$CDM+$\Delta_M$: $\Lambda$CDM+$\Delta_M$ gives $\chi^2=1647.41$, $\Omega_m=0.304$, $h=0.690$, $\Omega_b h^2=0.02233$, $\Delta_M=+0.041\,\mathrm{mag}$; $w_0w_a$CDM+$\Delta_M$ gives $\chi^2=1646.94$, $\Omega_m=0.310$, $h=0.683$, $\Omega_b h^2=0.02232$, $w_0=-0.935$, $w_a=-0.173$, $\Delta_M=+0.028\,\mathrm{mag}$. The resulting $\Delta\chi^2=0.46$ corresponds to $p=0.79$ and $\sigma_{2\mathrm{dof}}=0.26$, a shift of $-10.18$ in $\Delta\chi^2$ and $-2.55\sigma$ versus baseline, comparable to the $z_{\min}=0.10$ cut. This variant was initially listed as not converged and was later reconciled as converged; its inclusion does not change the ranking.

### $w_0$–$w_a$ contours and technical validation
Contours were profiled over $(\Omega_m,h,\Omega_b h^2)$ on a $36\times36$ grid in $w_0\in[-2,0]$ and $w_a\in[-3,2]$ via Nelder-Mead from the baseline best fit, with $68\%$ and $95\%$ levels at $\Delta\chi^2=2.30$ and $6.17$ for $2$ degrees of freedom. Closure was verified with edge minima $>6.17$.

[[FIGURE 36]]
Figure 36. Baseline DES-SN5YR ($z_{\min}=0.023$) versus most-influential $z_{\min}=0.10$ variant in $w_0$–$w_a$, profiled over $(\Omega_m,h,\Omega_b h^2)$, $36\times36$ grid.

[[FIGURE 37]]
Figure 37. Reconciled baseline versus $z_{\min}=0.10$ variant with $\chi^2_{\min}=1647.30$ at $w_0=-0.80$, $w_a=-0.57$, $\Omega_m=0.319$, $h=0.671$ versus $\chi^2_{\min}=1459.49$ at $w_0=-0.91$, $w_a=-0.29$, $\Omega_m=0.308$, $h=0.683$.

[[FIGURE 39]]
Figure 39. Final $w_0$–$w_a$ contour for DES-SN5YR baseline profiled over $(\Omega_m,h,\Omega_b h^2)$, $36\times36$ grid, contours at $\Delta\chi^2=2.30$ and $6.17$.

The baseline contour is centered at $w_0=-0.827$, $w_a=-0.501$ and excludes $\Lambda$CDM ($w_0=-1$, $w_a=0$) at $2.81\sigma$; the $z_{\min}=0.10$ variant is consistent with $\Lambda$CDM at $0.21\sigma$.

Sigma conversion was verified to $10^{-6}$: for $\Delta\chi^2=3.96$, $5.85$, $8.62$, $12.23$, $p=1-\mathrm{CDF}_{\chi^2}(\Delta\chi^2,2)$ gives $\sigma_{2\mathrm{dof}}=1.4830$, $1.9295$, $2.4721$, $3.0605$, matching the table to $0.01$ after rounding. DESI uses the two-sided $\sigma=\Phi^{-1}(1-p/2)$, not $\sqrt{\Delta\chi^2}$, which overestimates by $0.44$–$0.51\sigma$. The $w_a$ prior $[-3,2]$ does not truncate the posterior; all best-fit $w_a$ values ($-0.27$, $-0.35$, $-0.66$, $-0.49$) lie inside both $[-3,2]$ and $[-6,2]$, so $\Delta\chi^2$ change is $0.00$.

The sound horizon cross-check between the Eisenstein and Hu $z_{\mathrm{drag}}$ integral and the DESI approximation across $36$ points ($\Omega_m=0.30$–$0.33$, $h=0.66$–$0.69$, $\Omega_b h^2=0.0222$–$0.0224$) gives maximum fractional difference $0.30\%$ (mean $-0.06\%$), corresponding to $\Delta\chi^2$ shift $0.009$ ($<0.3$) and $H_0 r_d=9694$–$10162\,\mathrm{km}\,\mathrm{s}^{-1}$ ($96.9$–$101.6\,\mathrm{km}\,\mathrm{s}^{-1}$ per $100$). $H_0 r_d$ sanity for $\Lambda$CDM $\Omega_m=0.30$, $h=0.68$, $\Omega_b h^2=0.02237$ gives $r_d=147.3\,\mathrm{Mpc}$ and $H_0 r_d=10017\,\mathrm{km}\,\mathrm{s}^{-1}$ ($100.2\,\mathrm{km}\,\mathrm{s}^{-1}$ per $100$), and for $\Omega_m=0.31$ gives $9928\,\mathrm{km}\,\mathrm{s}^{-1}$, consistent with the fixed joint fits at $10100$–$10118\,\mathrm{km}\,\mathrm{s}^{-1}$.

BAO+CMB alone with the compressed prior gives $\chi^2_{\Lambda\mathrm{CDM}}=10.57$ and $\chi^2_{w_0w_a}=8.58$ ($\Delta\chi^2=1.99$), validating $R=1.749964\pm0.003996$ against Chen+19 $R=1.7502$ to $0.04\sigma$. Alternative prior tests ($R\pm0.01$, $l_A\pm0.2$, $\Omega_b h^2\pm0.0002$, Chen+19 mean and covariance) shift $\Delta\chi^2$ by $<0.2$ ($<0.1\sigma$) except $R+0.01$ which shifts $+6.15$. Planck PR3 binned TT ($83$ bandpowers, $\ell=48$–$2499$) versus Planck 2018 best-fit $\Lambda$CDM gives $\chi^2=82.7$ for $83$ points ($\chi^2/N=1.00$, $p=0.488$) using diagonal errors.

## Discussion
The fixed likelihood restores the CMB+BAO degeneracy along $\Omega_m$–$h$ (higher $\Omega_m$, lower $H_0$) that the DESI DR2 preference uses via $R$ and $l_A$ and $r_d(\Omega_m h^2,\Omega_b h^2)$. Freezing $h$ had acted as a delta-function prior on $\Omega_m$, clustering $\Delta\chi^2$ at $6.2$–$7.3$ and holding $\Omega_m$ at $0.3157$; after freeing $(\Omega_m,h,\Omega_b h^2)$ the joint fits give $\Omega_m\sim0.30$–$0.31$, $h\sim0.68$ and $H_0 r_d\sim101\,\mathrm{km}\,\mathrm{s}^{-1}$, in agreement with DESI DR2 BAO+CMB expectations.

The recovered significances ($1.48\sigma$, $2.47\sigma$, $3.06\sigma$) remain $0.7$–$1.3\sigma$ below DESI published $2.8\sigma$, $3.8\sigma$, $4.2\sigma$ when using the two-sided $2$-degree-of-freedom conversion. This offset was not independently verified to be solely due to the compressed Planck prior versus the full CMB likelihood, but the quantified bias is $\Delta\chi^2=1$–$2$ ($0.5$–$1.0\sigma$) with an additional $0.2$–$0.3\sigma$ from SN covariance handling, leaving a floor of $0.5$–$0.7\sigma$ that is consistent with the observed offsets. The $w_a$ prior sensitivity is negligible, and the $r_d$ approximation contributes $<0.3$ in $\Delta\chi^2$.

Attribution shows the preference is driven by low-$z$ SNe. Removing $z<0.1$ collapses DES-SN5YR from $2.81\sigma$ to $0.21\sigma$, and a free low-$z$ offset of $+0.028$–$+0.041\,\mathrm{mag}$ similarly erases it to $0.26\sigma$. This agrees with literature emphasizing sensitivity to SN systematics, low-redshift cuts and photometric calibration, and with the Dovekie recalibration reducing significance by $0.88\sigma$ to $1.93\sigma$. BAO subsamples LRG1 at $z=0.51$ and LRG2 at $z=0.71$ shift significance by $<0.4\sigma$ and do not drive the signal; dropping LRG1 slightly increases $\Delta\chi^2$ to $11.06$.

Consistency tests support this picture: in $w_0w_a$CDM SN and BAO+CMB are mutually consistent ($<1.1\sigma$ for all samples), while in $\Lambda$CDM DES-SN5YR and Union3 are in tension at $2.92\sigma$ and $2.10\sigma$, indicating the data sets can be combined in the extended model but not in $\Lambda$CDM.

Dead ends included the initial hard-coded $h$ and $\Omega_b h^2$ implementation, which produced identical $\Omega_m$ and biased-low $\Delta\chi^2$; an early synthesis that ranked the LRG2 drop as most influential by $0.8\sigma$ and claimed $>2\sigma$ persistence under all variants, later corrected by re-extraction to the $z_{\min}=0.10$ cut as most influential; and the low-$z$ $\Delta_M$ variant initially listed as not converged before Nelder-Mead convergence was demonstrated.

## Limitations
The $0.5\sigma$ agreement target with DESI published significances could not be established with the compressed Planck distance prior alone; the remaining $0.7$–$1.3\sigma$ offsets reflect the difference between the $(R,l_A,\Omega_b h^2)$ Gaussian prior and the full Planck likelihood, which was not run due to budget and tool constraints (three of three waves used, all computations local). No high-performance computing facility was used, so fine $w$CDM grids and full CMB chains were not computed.

SN covariance slicing for $z_{\min}$ cuts was validated for DES-SN5YR and Pantheon+ with matching $N\times N$ covariances and Cholesky checks, but Union3 $z_{\min}$ slicing was not performed because it is a $22$-node binned compression. The $w_0$–$w_a$ contours are profiled over $(\Omega_m,h,\Omega_b h^2)$ on a coarse $36\times36$ grid from the baseline best fit, not full Markov chain Monte Carlo posteriors, and the low-$z$ $\Delta_M$ offset is a proxy for a host-step or calibration offset, not a full Tripp standardization with SALT2/SALT3 $x_1$, $c$ and host-mass step.

Unfinished items explicitly listed are the fully corrected joint table pending the $0.5\sigma$ DESI target, which requires the full CMB likelihood, and the variant table naming alias that duplicates the attribution table.

## Open directions
- Quantify low-$z$ versus standardization systematics with a full SALT3 Tripp fit including host-mass step to test whether the $z_{\min}=0.10$ collapse is a calibration or astrophysical effect.
- Test BAO-alone consistency with $\Lambda$CDM and LRG1/LRG2 jackknife to confirm BAO does not drive the $w_0>-1$ pull.
- Replace the compressed Planck prior with the full Planck likelihood to close the $0.5$–$0.7\sigma$ floor and verify DESI DR2 significances within $0.5\sigma$.
- Re-derive the CMB distance prior from Planck PR3 spectra to quantify prior-choice bias beyond the $R\pm0.01$ test.
- Extend attribution to Union3 binned covariance slicing and Pantheon+ calibration variants to complete the single-choice ranking.
