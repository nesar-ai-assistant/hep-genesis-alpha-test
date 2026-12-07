# Can cluster abundances and cosmic shear be reconciled with Planck through a single mass calibration?

## Abstract
The task asked whether cluster counts and cosmic shear can be reconciled with the Planck cosmic microwave background (CMB) using one self-consistent mass calibration. The run staged catalogs, selection functions, shear data vectors and covariances, and measured cross-survey mass ratios, but did not complete Navarro-Frenk-White (NFW, a spherical halo density profile) weak-lensing fits, Sunyaev-Zeldovich (SZ, CMB distortion by hot gas) mass-observable relation fits, selection-convolved count predictions, or shear $S_8$ inference. Cross-matches give a Planck SZ mass bias $(1-b) = M_{\rm SZ}/M_{\rm true} \approx 0.80$ to $0.83$ relative to weak-lensing calibrated SPT-SZ and ACT, with redshift dependence, and raw count predictions without completeness correction overpredict by factors $0.14$ to $0.77$ depending on survey and threshold.

## Background
The 2024-2026 literature reports convergence of low-redshift structure amplitude toward the Planck baseline. KiDS-Legacy (complete Kilo-Degree Survey, $1347 \, \mathrm{deg}^2$) finds $S_8 = \sigma_8 \sqrt{\Omega_m/0.3} = 0.815^{+0.016}_{-0.021}$ in $0.73\sigma$ agreement with Planck 2018 baseline $S_8 = 0.834 \pm 0.016$ (arXiv:2503.19441, arXiv:1807.06209). eRASS1 (first eROSITA All-Sky Survey) cosmology sample contains $5259$ intracluster-medium selected clusters over $12791 \, \mathrm{deg}^2$ and demonstrates X-ray selection function and weak-lensing mass calibration for counts cosmology (arXiv:2402.08405). SPT clusters with DES and HST weak lensing calibrate the SZ mass-observable relation with parameters $A_{\rm SZ}$, $B_{\rm SZ}$, $C_{\rm SZ}$ and scatter $\sigma_{\ln \zeta}$ and infer $\sigma_8$ and $S_8$ from abundance with the Tinker halo mass function (arXiv:2401.02097). ACT DR6 CMB lensing measures the lensing power spectrum over $9400 \, \mathrm{deg}^2$ at $2.3\%$ precision and provides an independent low-redshift amplitude consistent with Planck (arXiv:2304.05203). SPT-SZ Megacam tangential reduced shear profiles $g_t(\theta)$ fitted with spherical NFW models provide the methodology for direct weak-lensing mass calibration (arXiv:1901.05908). The brief notes that SPT-3G/DES and eRASS1 both obtain $S_8 \sim 0.80$ to $0.86$ with $(1-b) \sim 0.8$ when calibrated with DES/HSC weak lensing, and that selection-function modeling dominates cluster systematics while photo-$z$ $n(z)$, intrinsic alignment, baryonic feedback and shear calibration dominate shear systematics.

## Results

### Catalog inventory and mass definitions
All computations ran locally or on hosted servers, with no high-performance computing facility call. Four cluster catalogs were fetched and harmonized to $M_{500c}$ (mass inside radius where density is $500$ times the critical density) in $10^{14} \, M_\odot / h_{70}$ (Hubble constant $70 \, \mathrm{km} \, \mathrm{s}^{-1} \, \mathrm{Mpc}^{-1}$), but with different calibrations that must be converted before any ratio is interpreted. This harmonization was documented but not independently verified for the mass-ratio transfer, and relies on a proxy mapping of native columns.

| Survey | $N_{\rm total}$ | $N$ with $z$ and $M_{500}$ | Area [$\mathrm{deg}^2$] | Median $z$ | Median $M_{500c}$ [$10^{14} M_\odot/h_{70}$] | $z$ range | $M_{500c}$ range [$10^{14} M_\odot/h_{70}$] |
|---|---|---|---|---|---|---|
| SPT-SZ | $677$ | $516$ | $2500$ | $0.55$ | $4.07$ | $0.055$ to $1.70$ | $2.47$ to $15.7$ |
| ACT DR6 | $10040$ | $10040$ | $16293$ | $0.576$ | $2.80$ | $0.028$ to $2.0$ | $1.31$ to $22.9$ |
| Planck PSZ2 | $1653$ | $1093$ | $34487$ | $0.224$ | $4.73$ | $0.011$ to $0.972$ | $0.79$ to $16.1$ |
| eRASS1 cosmology | $5259$ | $5012$ | $12791$ | $0.288$ | $2.43$ | $0.10$ to $0.798$ | $0.076$ to $16.2$ |

SPT-SZ $M_{500c}$ comes from a weak-lensing plus X-ray calibrated detection significance $\xi$ to mass relation (Bocquet+19, $677$ candidates with $\xi > 4.5$, $409$ with $\xi > 5$). PSZ2 $M_{\rm SZ}$ comes from the Planck Arnaud+10 hydrostatic $Y$-$M$ relation with no $(1-b)$ correction ($1653$ detections, $83.6\%$ sky). ACT DR6 $M_{500c}$ is weak-lensing consistent with normalization $10^{A_0} = 3.0 \times 10^{-5}$ and Eddington-bias correction, with an alternative uncorrected column. eRASS1 native $M_{500}$ is in $10^{13} \, M_\odot$ (multiply by $0.1$ to reach $10^{14}$) from a weak-lensing calibrated count-rate to mass relation, with $\sim 1800$ missing masses and extent likelihood as signal-to-noise. After Bocquet+24 cuts $z > 0.25$, $\xi > 5$, requiring redshift and mass, SPT-SZ retains $343$ of $677$ candidates with median $z = 0.595$ (range $0.262$ to $1.70$) and median $M_{500c} = 4.40 \times 10^{14} \, M_\odot/h_{70}$ (range $2.98$ to $15.71 \times 10^{14}$). PSZ2 requiring redshift and mass retains $1093$ of $1653$ detections with median $z = 0.224$ (range $0.011$ to $0.972$) and median $M_{500c} = 4.73 \times 10^{14} \, M_\odot$ (range $0.79$ to $16.12 \times 10^{14}$).

### Selection functions
Selection functions were fetched and plotted, but not propagated to a completeness-variation envelope on predicted counts within the tool budget. The three surveys use distinct models.

- SPT-SZ uses $19$ fields totaling $2459 \, \mathrm{deg}^2$ with field correction factors $\gamma_f = 1.08$ to $1.39$ and detection probability $P(\xi > \xi_{\rm cut} | \zeta) = \mathrm{erfc}((\xi_{\rm cut} - \gamma_f \zeta)/\sqrt{2})/2$ with $\xi_{\rm cut} = 5.0$, where $\zeta$ is the unbiased significance.
- Planck PSZ2 completeness is a $12$ signal-to-noise thresholds ($4.5$ to $10.0$) $\times$ $32$ $\theta_{500}$ ($0.9$ to $35 \, \mathrm{arcmin}$) $\times$ $30$ $Y_{500}$ cube, with $>80\%$ completeness at $Y_{500} > 4 \times 10^{-4} \, \mathrm{arcmin}^2$ for $q \ge 6$, where $q$ is signal-to-noise and $Y_{500}$ is integrated Compton parameter.
- ACT DR6 has $293$ tiles totaling $12590 \, \mathrm{deg}^2$ with median $y_0$ RMS $1.07 \times 10^{-5}$ and $Q(\theta_{500},z)$ filter mismatch tables.

[[FIGURE 1]]
Figure 1. Planck PSZ2 completeness $C(Y_{500},\theta_{500})$ at signal-to-noise $>6.0$ for MMF3 cosmology, showing the mass limit varying with $Y_{500}$ and angular size.
[[FIGURE 2]]
Figure 2. ACT DR6 tile noise histogram over $16293 \, \mathrm{deg}^2$, showing the $y_0$ RMS distribution that sets the selection function.
[[FIGURE 3]]
Figure 3. SPT-SZ field areas and noise correction factors for $19$ fields over $2500 \, \mathrm{deg}^2$, defining $P({\rm det}|M_{500},z)$.

The $50\%$ completeness contour shifts from $Y_{500} \sim 1 \times 10^{-4} \, \mathrm{arcmin}^2$ at $q > 4.5$ to $\sim 4 \times 10^{-4} \, \mathrm{arcmin}^2$ at $q > 6.0$, illustrating strong signal-to-noise cut sensitivity that was not quantified as a $\Delta \sigma_8$ envelope.

### Cross-match mass calibration and transfer to PSZ2
Positional plus redshift cross-matches were run locally to transfer the weak-lensing calibration to PSZ2. Results are measured ratios, not yet corrected for selection or Eddington bias.

| Pair | Radius [$\mathrm{arcmin}$] | $N_{\rm match}$ | Fraction of first catalog [$\%$] | Median $M_{500}$ ratio | Scatter $\sigma_{\ln}$ | Median separation [$\mathrm{arcmin}$] |
|---|---|---|---|---|---|---|
| SPT-SZ $\times$ ACT DR6 | $2.0$ | $419$ | $61.9$ of SPT-SZ | $0.968 \pm 0.012$ (ACT/SPT) | $0.167$ | $0.26$ |
| SPT-SZ $\times$ PSZ2 | $3.0$ | $81$ | $12.0$ of SPT-SZ | $0.827 \pm 0.026$ (PSZ2/SPT) | $0.284$ | $1.03$ |
| ACT DR6 $\times$ PSZ2 | $3.0$ | $386$ | $23.4$ of PSZ2 | $0.798 \pm 0.019$ (PSZ2/ACT) | $0.336$ | $1.14$ |

The SPT-SZ $\times$ PSZ2 median ratio $0.827 \pm 0.026$ implies PSZ2 mass bias $(1-b) = 0.83$ relative to weak-lensing calibrated SPT-SZ, consistent with ACT $\times$ PSZ2 ratio $0.798 \pm 0.019$. SPT-SZ $\times$ ACT DR6 ratio $0.968 \pm 0.012$ shows the two weak-lensing consistent calibrations agree within $3\%$.

[[FIGURE 6]]
Figure 6. Mass calibration comparison for $81$ SPT-SZ $\times$ PSZ2 matches, showing $M_{500}$ ratio versus mass and redshift with bisector slope $0.91$ and ordinary least squares slope $0.61$.

### Redshift and mass dependence of the bias
The PSZ2 to SPT-SZ ratio rises with redshift, indicating a redshift-dependent bias that was measured but not modeled with a mass-observable relation. This dependence is not independently verified against a fitted $(1-b)(z,M)$ model.

| Redshift bin | $N$ | Median PSZ2/SPT ratio |
|---|---|---|
| $0.0$ to $0.2$ | $15$ | $0.648 \pm 0.071$ |
| $0.2$ to $0.4$ | $41$ | $0.828 \pm 0.032$ |
| $0.4$ to $0.6$ | $20$ | $0.950 \pm 0.097$ |
| $0.6$ to $0.8$ | few | $\sim 1.0$ |

The overall bisector slope is $0.91$ and ordinary least squares slope is $0.61$, indicating mass-dependent bias where low-mass PSZ2 masses are more biased low. No NFW $M_{500,{\rm WL}}$ fits to the $19$ Megacam tangential reduced shear profiles $g_t(\theta)$ with Duffy08 or Diemer19 concentration-mass $c(M)$ relation, miscentering, triaxiality or shear calibration variations were performed, so $\Delta(1-b)$ from $c(M)$ choice remains unquantified. The $19$ profiles covering clusters SPT-CLJ0234-5831 through SPT-CLJ2355-5055 were fetched to per-cluster CSVs with columns $r_{\rm deg}$, $g_t$ and $\Delta g_t$, summarized in $spt\_wl\_summary.csv$, but no $M_{500,{\rm WL}}$ versus $M_{500,{\rm SZ}}$ comparison and no SZ relation $\zeta = A_{\rm SZ} (M_{500}/3\times10^{14})^{B_{\rm SZ}} (E(z)/E(0.6))^{C_{\rm SZ}}$ with lognormal scatter $\sigma_{\ln \zeta}$ was fitted.

### Cosmic shear data vectors, covariances and detection significance
KiDS-Legacy and KiDS-1000 two-point shear correlations $\xi_+(\theta)$ and $\xi_-(\theta)$ (excess alignment of galaxy shapes versus angular separation) were staged with full covariances, but no own $\chi^2(S_8)$ amplitude scaling was executed.

- KiDS-Legacy: $189$ points each for $\xi_+$ and $\xi_-$ across $21$ tomographic bin pairs ($6$ redshift bins, $\theta$ in $\mathrm{arcmin}$) with $189 \times 189$ covariances.
- KiDS-1000: $135$ points each for $\xi_+$ and $\xi_-$ across $15$ pairs ($5$ bins) with full covariances.

[[FIGURE 7]]
Figure 7. KiDS-Legacy $\xi_+$ and $\xi_-$ triangle of $21$ bin pairs ($6$ bins $\times$ $9$ angular bins), showing $\theta \xi$ scaled by $10^4$ with diagonal errors.
[[FIGURE 8]]
Figure 8. KiDS-Legacy $\xi_+$ covariance correlation matrix $189 \times 189$, positive-definite with condition number $26450$, max off-diagonal correlation $0.805$ and mean absolute off-diagonal $0.122$.

Joint detection significance $S/N = \sqrt{d^T C^{-1} d}$ (data vector $d$ times inverse covariance $C^{-1}$) for $\xi_+$ plus $\xi_-$ combined is $34.84$ for KiDS-Legacy ($378$ points, full covariance) versus $81.56$ diagonal-only, and $25.5$ for KiDS-1000 ($270$ points). For comparison, DES Y3 gives $44.7$ for $400$ points and HSC Y3 gives $34.6$ for $230$ points, with diagonal-only values $47.5$, $81.6$, $96.6$ and $114.0$ respectively, showing strong off-diagonal covariance that makes scale cuts important. This baseline was documented but sensitivity to scale cuts, $n(z)$ shifts, intrinsic alignment and baryonic feedback was not quantified.

### Source redshift distributions
Source redshift distributions $n(z)$ (probability of source galaxies versus redshift, normalized to unit integral) were measured for four surveys.

[[FIGURE 4]]
Figure 4. Source $n(z)$ for KiDS-1000, KiDS-Legacy, DES Y3 and HSC Y3, normalized to unit integral, documenting the photo-$z$ baseline.
[[FIGURE 10]]
Figure 10. Source $n(z)$ per tomographic bin for KiDS-Legacy ($6$ bins) and KiDS-1000 ($5$ bins), showing the redshift overlap that drives shear sensitivity.

Mean redshifts per bin are KiDS-1000 $0.26$, $0.40$, $0.56$, $0.79$, $0.98$, KiDS-Legacy $0.34$, $0.48$, $0.59$, $0.79$, $0.94$, $1.22$ (also reported as $0.336$, $0.477$, $0.587$, $0.789$, $0.94$, $1.224$), DES Y3 $0.33$, $0.52$, $0.74$, $0.93$, and HSC Y3 $0.45$, $0.77$, $1.08$, $1.33$. No $n(z)$ mean-shift propagation to $\Delta S_8$ was performed.

### Cluster counts
Counts above $M_{500c} > 5 \times 10^{14} \, M_\odot/h_{70}$ with Poisson errors were histogrammed for four surveys.

| Survey | $N(z)$ above $5\times10^{14}$ | Median $z$ | Area [$\mathrm{deg}^2$] |
|---|---|---|---|
| SPT-SZ | $128$ | $0.55$ | $2500$ |
| ACT DR6 | $876$ | $0.58$ | $16293$ |
| PSZ2 | $489$ | $0.22$ | $34487$ |
| eRASS1 | $866$ (cosmology $679$ at median $0.29$) | $0.31$ | $13116$ ($12791$ cosmology) |

Cumulative $N(>M_{500})$ distributions are also available. PSZ2 shows strong threshold sensitivity with $N = 712$ at $>4\times10^{14}$, $489$ at $>5\times10^{14}$ and $265$ at $>6\times10^{14} \, M_\odot/h_{70}$.

[[FIGURE 5]]
Figure 5. Cluster counts $N(z)$ above $M_{500} > 5\times10^{14} \, M_\odot/h_{70}$ and cumulative $N(>M_{500})$ for SPT-SZ, ACT DR6, PSZ2 and eRASS1, with Poisson errors.

### LCDM count predictions and $\sigma_8$ inference
Lambda cold dark matter (LCDM) predictions using Tinker+08 halo mass function times Eisenstein-Hu power spectrum at $\Omega_m = 0.3$, $h = 0.7$, $\sigma_8 = 0.8$ (amplitude of matter fluctuations on $8 \, \mathrm{Mpc}/h$) were run without convolution with $P({\rm det}|M_{500},z)$ (detection probability given mass and redshift), without lognormal scatter and without Eddington bias, so observed to predicted ratios are upper limits on incompleteness and best-fit $\sigma_8$ values are statistical only.

For SPT-SZ $2500 \, \mathrm{deg}^2$ the prediction at $M_{500c} \ge 5 \times 10^{14} \, M_\odot/h_{70}$ is $161$ clusters versus $124$ observed, giving observed over predicted $0.77$ and Poisson $-2\ln L$ best $\sigma_8 = 0.781 \pm 0.006$. Threshold variation shows little shift, indicating mass threshold choice is subdominant to calibration uncertainty at this precision.

| Threshold $M_{500c}$ [$10^{14} M_\odot/h_{70}$] | $N_{\rm pred}$ at $\sigma_8 = 0.8$ | $N_{\rm obs}$ SPT-SZ | Observed over predicted | Best $\sigma_8$ (statistical only) |
|---|---|---|---|---|
| $\ge 4.0$ | $362$ | $277$ | $0.77$ | $0.781 \pm 0.004$ |
| $\ge 5.0$ | $161$ | $124$ | $0.77$ | $0.781 \pm 0.006$ |
| $\ge 6.0$ | $79$ | $57$ | $0.72$ | $0.778 \pm 0.008$ |

The shift in best $\sigma_8$ across $4$ to $6 \times 10^{14} \, M_\odot/h_{70}$ is only $0.003$, well within the statistical error.

[[FIGURE 9]]
Figure 9. Counts versus LCDM prediction for SPT-SZ across mass thresholds $4$, $5$ and $6 \times 10^{14} \, M_\odot/h_{70}$, showing observed $N(z)$ with Poisson errors, predicted $dN/dz$ and $\sigma_8$ profile likelihood.

For PSZ2 $34487 \, \mathrm{deg}^2$ the same idealized prediction overpredicts by factors $4$ to $7$, because the real completeness is not applied. This comparison was not independently verified as a cosmological constraint and relies on a proxy mapping of the selection function.

| Threshold $M_{500c}$ [$10^{14} M_\odot/h_{70}$] | $N_{\rm pred}$ at $\sigma_8 = 0.8$ | $N_{\rm obs}$ PSZ2 | Observed over predicted | Best $\sigma_8$ |
|---|---|---|---|---|
| $\ge 4.0$ | $4988$ | $679$ | $0.14$ | $0.700$ at scan edge |
| $\ge 5.0$ | $2221$ | $470$ | $0.21$ | $0.700$ at scan edge |
| $\ge 6.0$ | $1089$ | $253$ | $0.23$ | $0.717 \pm 0.003$ |

The shift across thresholds is $0.017$, larger than the $0.003$ statistical error at $>6 \times 10^{14}$ but still small compared to the $10$ to $20\%$ systematic floor from mass calibration that was not propagated.

[[FIGURE 11]]
Figure 11. Counts versus LCDM threshold envelope for PSZ2 at $4$, $5$ and $6 \times 10^{14} \, M_\odot/h_{70}$, showing consistent overprediction at $\sigma_8 = 0.8$ and the $\sigma_8$ likelihood panel.

### CMB bandpowers and theory comparison
Planck PR3 binned $TT$/$TE$/$EE$ bandpowers (angular power spectra in $\mu\mathrm{K}^2$ $D_\ell$) were fetched for LCDM theory comparison and for computing the $\Omega_m$ (matter density) prior, but no theory spectra, residuals or $\chi^2$ were computed within the budget. The data are $TT$ $83$ bandpowers at $\ell = 48$ to $2499$ with diagonal signal-to-noise $846$, $TE$ $66$ bandpowers at $\ell = 48$ to $1988$ with signal-to-noise $179$, and $EE$ $66$ bandpowers at $\ell = 48$ to $1988$ with signal-to-noise $233$. No Planck or ACT chain was fetched to derive the $\Omega_m$ prior, so $\sigma_8$ and $S_8 = \sigma_8 \sqrt{\Omega_m/0.3}$ from counts remain at fixed $\Omega_m = 0.3$ and were not inferred with a CMB-derived prior.

### 2024-2026 literature context
The partial literature survey staged published $S_8$ values for comparison, but did not extract validated verbatim quotes or a complete $S_8$, $\sigma_8$, $\Omega_m$, $(1-b)$, $A_{\rm SZ}$, $B_{\rm SZ}$, $C_{\rm SZ}$ table because the tool budget was exhausted and the arXiv extractor returned wrong papers for two IDs. Reported values are therefore literature values only, not reproduced from chains.

KiDS-Legacy ($1347 \, \mathrm{deg}^2$) finds $S_8 = 0.815^{+0.016}_{-0.021}$ in $0.73\sigma$ agreement with Planck 2018 baseline $S_8 = 0.834 \pm 0.016$ (arXiv:2503.19441, arXiv:1807.06209), closing earlier tension. ACT DR6 CMB lensing measures the lensing power spectrum over $9400 \, \mathrm{deg}^2$ (sky fraction $0.23$) at $2.3\%$ precision, consistent with the Planck LCDM prediction (arXiv:2304.05203). eRASS1 cosmology sample contains $5259$ optically confirmed clusters over $12791 \, \mathrm{deg}^2$ with a weak-lensing calibrated count-rate to mass relation, improving constraints $5$ to $9$ times over previous cluster surveys (arXiv:2402.08405). SPT cluster cosmology (Bocquet+24) uses $1005$ SZ-selected clusters at $0.25 < z < 1.78$ over $5200 \, \mathrm{deg}^2$ with DES Y3 weak lensing for $688$ clusters at $z < 0.95$ and HST weak lensing for $39$ clusters at $0.6 < z < 1.7$ for simultaneous mass calibration (arXiv:2401.02097).

[[FIGURE 12]]
Figure 12. Published $S_8$, $\Omega_m$ and $\sigma_8$ whisker comparison versus Planck 2018, showing ACT DR6 lensing+BAO at $+0.26\sigma$, DES Y3 $3\times2{\rm pt}$ at $-2.62\sigma$ and KiDS-1000 $3\times2{\rm pt}$ at $-3.08\sigma$, with KiDS-Legacy reducing tension to $0.73\sigma$.

The brief notes that SPT-3G/DES and eRASS1 both obtain $S_8 \sim 0.80$ to $0.86$ when SZ or X-ray relations are calibrated with DES or HSC weak lensing, with $(1-b) \sim 0.8$ and selection-function modeling as dominant cluster systematics, while KiDS-Legacy photo-$z$ $n(z)$, intrinsic alignment, baryonic feedback and shear calibration dominate shear systematics. No quantitative $\Delta(1-b)$, $\Delta\sigma_8$ or $\Delta S_8$ hierarchy was measured in this run.

## Discussion
The cross-match mass ratios provide the central empirical result. PSZ2 masses are low by $\sim 17$ to $20\%$ relative to weak-lensing calibrated SPT-SZ and ACT, with median $(1-b) = 0.827 \pm 0.026$ from SPT-SZ $\times$ PSZ2 and $0.798 \pm 0.019$ from ACT $\times$ PSZ2, while SPT-SZ and ACT agree at $0.968 \pm 0.012$. This supports a single mass bias near $0.8$ as the reconciliation path noted in the 2024-2026 literature, but the measured redshift dependence from $0.648 \pm 0.071$ at $z = 0.0$ to $0.2$ to $\sim 1.0$ at $z = 0.6$ to $0.8$ and the mass-dependent slope difference between bisector $0.91$ and ordinary least squares $0.61$ show that a constant $(1-b)$ is an oversimplification that was not modeled.

The count predictions illustrate why selection convolution is essential. Without it, SPT-SZ observed over predicted $0.77$ at $\sigma_8 = 0.8$ suggests $\sigma_8 \approx 0.78$, while PSZ2 observed over predicted $0.14$ to $0.23$ would naively imply $\sigma_8 \approx 0.70$ at the scan edge, but both are upper limits that ignore completeness, scatter and Eddington bias. The small threshold shifts of $0.003$ for SPT-SZ and $0.017$ for PSZ2 confirm that threshold choice is subdominant to the $10$ to $20\%$ mass-calibration systematic that remains unpropagated.

Shear data are staged at high significance with $S/N = 34.84$ for KiDS-Legacy $378$ points and $25.5$ for KiDS-1000 $270$ points, with strong off-diagonal covariance that makes scale cuts important, as diagonal-only $S/N$ is $1.9$ to $3.3$ times higher. The $n(z)$ means from $0.26$ to $1.33$ across surveys document the photo-$z$ baseline, but no $\chi^2(S_8)$ scaling, no $n(z)$ shift test and no scale-cut test was performed, so the shear $S_8$ was not independently derived and the cluster versus shear versus Planck tension was not quantified.

Dead ends explain the gaps. NFW $M_{500,{\rm WL}}$ fits to the $19$ Megacam $g_t(\theta)$ profiles, the SZ relation $\zeta = A_{\rm SZ} (M_{500}/3\times10^{14})^{B_{\rm SZ}} (E(z)/E(0.6))^{C_{\rm SZ}}$ with $\sigma_{\ln \zeta}$, and $(1-b)$ versus $z$ and mass with $c(M)$, miscentering, triaxiality and shear calibration systematics were blocked by tool-budget exhaustion and by the absence of a hosted NFW fitting kernel, requiring custom high-performance computing code. Completeness plots, $N(z)$ and $N(>M)$, LCDM predictions with $\sigma_8$ scan and CMB $\Omega_m$ prior inference were staged but not re-executed in later waves due to the $15$-call limit per direction. The shear $\chi^2(S_8)$ scan, published chain comparison and whisker or contour overlay were blocked after diagnostic plots consumed the budget, and no hosted $\chi^2(S_8)$ tool exists. Literature extraction of $S_8$, $\sigma_8$, $\Omega_m$, $(1-b)$ and $A_{\rm SZ}$, $B_{\rm SZ}$, $C_{\rm SZ}$ with validated citations was incomplete due to extractor errors and budget limits.

## Limitations
What could not be established is the self-consistent reconciliation itself. No NFW weak-lensing masses were fitted, so the SZ mass-observable relation parameters and $(1-b)$ versus redshift and mass remain unmeasured beyond the catalog cross-match ratios. No selection-convolved $dN/dz$ prediction was made, so $\sigma_8$ and $S_8$ from counts are idealized values at fixed $\Omega_m = 0.3$ without a Planck-derived $\Omega_m$ prior and without scatter or Eddington correction. No own $\chi^2(S_8)$ from $\xi_+$ and $\xi_-$ with full covariance was performed, so shear $S_8$ is only the published KiDS-Legacy value for comparison. No systematics hierarchy of $\Delta(1-b)$ from Duffy08 versus Diemer19 $c(M)$ and miscentering, $\Delta\sigma_8$ from signal-to-noise cut variations, or $\Delta S_8$ from shear scale cuts and $n(z)$ shifts was quantified, because hosted kernels for these variations do not exist and the tool budget of $15$ calls per direction was exhausted in all three waves. Every computation ran locally or on hosted servers, with no facility call, and mass-definition harmonization relies on a proxy mapping that was not independently verified.

## Open directions
- Fit NFW $M_{500,{\rm WL}}$ to the $19$ staged Megacam $g_t(\theta)$ profiles with Duffy08 versus Diemer19 $c(M)$ and miscentering priors to measure $(1-b)$ versus $z$ and mass and $A_{\rm SZ}$, $B_{\rm SZ}$, $C_{\rm SZ}$, $\sigma_{\ln \zeta}$.
- Convolve Tinker08 $\times$ Eisenstein-Hu predictions with real $P({\rm det}|M_{500},z)$ for SPT-SZ, ACT and PSZ2 including scatter and Eddington bias to infer $\sigma_8$ and $S_8$ with a Planck $\Omega_m$ prior.
- Run own $\chi^2(S_8)$ scaling over KiDS-Legacy $378$-point $\xi_{\pm}$ vectors with full covariance to derive $S_8$ and its sensitivity to $n(z)$ shifts, scale cuts, intrinsic alignment and baryonic feedback.
- Complete validated 2024-2026 literature table of $S_8$, $\sigma_8$, $\Omega_m$, $(1-b)$ and $A_{\rm SZ}$, $B_{\rm SZ}$, $C_{\rm SZ}$ with verbatim quotes to rank dominant systematics per probe.
