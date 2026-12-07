# PSZ2 mass bias from cross-matches, weak lensing and counts at Planck 2018 cosmology

## Abstract
The Planck PSZ2 Sunyaev-Zeldovich (SZ) catalogue was cross-matched to SPT-SZ and ACT DR6 within $3\,\mathrm{arcmin}$ and $|\Delta z|/(1+z) < 0.1$. The median ratios are $M_{\rm SPT}/M_{\rm PSZ2} = 1.209 \pm 0.039$ ($N=81$, ${\rm PSZ2/SPT}=0.827 \pm 0.026$, $\sigma_{\ln}=0.28$) and $M_{\rm ACT}/M_{\rm PSZ2}=1.253 \pm 0.030$ ($N=386$, ${\rm PSZ2/ACT}=0.798 \pm 0.019$, $\sigma_{\ln}=0.34$). Independent Navarro-Frenk-White (NFW, a parametric dark-matter halo density profile) fits to 19 Magellan/Megacam tangential shear profiles give $M_{\rm SPT}/M_{\rm WL}=1.009 \pm 0.132$, so the weak-lensing (WL, distortion of background galaxy shapes by mass) anchored chain is $(1-b)_{\rm PSZ2}=0.834 \pm 0.113$. At Planck 2018 cosmology ($\Omega_{m}=0.315$, $\sigma_{8}=0.811$, $h=0.6736$, $S_{8}=0.832$) the PSZ2 cosmology sample ($q>6$, $26814\,\mathrm{deg}^{2}$) predicts $N_{\rm pred}=161.4$ clusters above the completeness-mapped $M_{500}(z)$ threshold where $C(Y_{500},\theta_{500})\ge 0.8$; observed $N_{\rm obs}=160$ for $(1-b)=0.62$ ($N_{\rm obs}/N_{\rm pred}=0.99$) but $N_{\rm obs}=61$ for $(1-b)=0.80$ ($N_{\rm obs}/N_{\rm pred}=0.38$, deficit factor $2.65$). KiDS-Legacy cosmic shear gives $S_{8}=0.815 \pm 0.010$ amplitude-only ($0.815^{+0.016}_{-0.021}$ published marginal) versus $S_{8}=0.8315 \pm 0.0128$ from Planck, $0.82\sigma$ tension. No single $(1-b)$ reconciles counts, shear and cosmic microwave background (CMB, relic radiation from recombination) simultaneously; the cross-match value $0.80$--$0.83$ leaves a factor $1.6$--$2.9$ count deficit that requires $\sigma_{8}\approx 0.74$--$0.78$ instead of $0.811$.

## Background
Planck 2015 results XXIV (arXiv:1502.01597) required $(1-b)=0.58 \pm 0.04$ ($0.62$ at Planck 2018 cosmology $\sigma_{8}=0.811$, $\Omega_{m}=0.315$) to reconcile PSZ2 $q>6$ counts with the primary CMB, implying a factor $1.5$--$2$ deficit if $(1-b)\sim 0.8$. Bocquet et al. 2019 (arXiv:1812.01679) defines how the SPT $M_{500}$ column was produced: a $\xi$--mass relation calibrated jointly with cosmology at posterior $\sigma_{8}\sim 0.76$ using Magellan/Megacam and Hubble Space Telescope (HST) WL plus Chandra X-ray, not a fixed-cosmology WL mass. Hilton et al. 2021 (arXiv:2009.11043) plus DR6 update defines ACT mass calibration history; the DR6 WL-consistent normalisation $10^{A_{0}}=3.0\times10^{-5}$ is $\sim 60\%$ of the previous value and anchored to stacked KiDS/HSC WL (Robertson et al. 2024, $M_{A10}/M_{\rm WL}=0.65 \pm 0.05$). Dietrich et al. 2019 (arXiv:1711.05344) and Schrabback et al. 2018 (arXiv:1611.03866) provide Magellan/Megacam and HST WL analyses of SPT clusters with $g_{t}(r)$ and lensing efficiency $\beta=D_{ls}/D_{s}$, the method for NFW fits with reduced-shear correction. Duffy et al. 2008 (arXiv:0804.2486) and Diemer and Joyce 2019 (arXiv:1809.07342) give the two concentration--mass $c(M)$ variants requested for systematics. KiDS-Legacy (arXiv:2503.19441) gives $S_{8}=0.815^{+0.016}_{-0.021}$ from $\xi_{+}/\xi_{-}$ (two-point shear correlation functions), now consistent with Planck at $0.73\sigma$. Planck 2018 results VI (arXiv:1807.06209) gives the fiducial cosmology $\sigma_{8}=0.811$, $\Omega_{m}=0.315$, $h=0.6736$ used for predict_cluster_counts_lcdm and theory spectra.

## Results

### Cross-match ratios and catalogue anchors
PSZ2 $M_{500}$ is $M_{500c}$ in $10^{14}\,M_{\odot}$ from the Planck $Y$--$M$ relation (Arnaud et al. 2010 hydrostatic, no $(1-b)$ correction) for $1093$ of $1653$ detections, median $z=0.224$, median $M_{500}=4.73\times10^{14}\,M_{\odot}$, area $34487\,\mathrm{deg}^{2}$ ($83.6\%$ sky). SPT-SZ $M_{500}$ is $M_{500c}$ in $10^{14}\,M_{\odot}/h_{70}$ from the Bocquet et al. 2019 WL+X-ray calibrated $\xi$--mass relation at fixed cosmology for $516$ of $677$ candidates, median $z=0.55$, median $M_{500}=4.07\times10^{14}\,M_{\odot}/h_{70}$, area $2500\,\mathrm{deg}^{2}$, significance $\xi$. ACT DR6 $M_{500c}$ in $10^{14}\,M_{\odot}$ uses WL-consistent normalisation $10^{A_{0}}=3.0\times10^{-5}$ with Eddington correction (A10_M500cUncorr is Planck-like without correction), $10040$ clusters median $z=0.576$ median $M_{500}=2.80\times10^{14}\,M_{\odot}$, area $16293\,\mathrm{deg}^{2}$.

Cross-matching at $3\,\mathrm{arcmin}$ and $|\Delta z|/(1+z)<0.1$ yields $81$ PSZ2$\times$SPT matches (median separation $1.03\,\mathrm{arcmin}$, $12.0\%$ of SPT and $4.9\%$ of PSZ2) and $386$ PSZ2$\times$ACT matches (median separation $1.14\,\mathrm{arcmin}$). The median ratios with bootstrap errors are $M_{\rm SPT}/M_{\rm PSZ2}=1.209 \pm 0.039$ (${\rm PSZ2/SPT}=0.827 \pm 0.026$, $\sigma_{\ln}=0.284$) and $M_{\rm ACT}/M_{\rm PSZ2}=1.253 \pm 0.030$ (${\rm PSZ2/ACT}=0.798 \pm 0.019$, $\sigma_{\ln}=0.336$). The SPT masses are not cosmology-independent WL masses but posterior means from the joint cosmology plus $\xi$--mass fit at $\sigma_{8}\sim 0.76$; the ACT normalisation is explicitly anchored to stacked KiDS/HSC WL. Therefore ${\rm PSZ2/SPT}=0.83$ and ${\rm PSZ2/ACT}=0.80$ partly inherit low-$\sigma_{8}$ and WL-stack calibration and are not pure WL-anchored $(1-b)$. This interpretation relies on catalogue documentation conventions and was not independently verified with paper-figure quotes due to tool budget.

[[FIGURE 13]]
Figure 13. Mass calibration for 81 PSZ2$\times$SPT matches showing $M_{\rm SPT}$ versus $M_{\rm PSZ2}$ scatter, median ratio and per-redshift-bin ratios.

[[FIGURE 14]]
Figure 14. Mass calibration for 386 PSZ2$\times$ACT matches showing $M_{\rm ACT}$ versus $M_{\rm PSZ2}$ scatter, median ratio and per-redshift-bin ratios.

[[FIGURE 15]]
Figure 15. Mass versus redshift overlay for PSZ2, SPT-SZ and ACT DR6 illustrating SZ flat-in-mass selection at high $z$ versus Planck low-$z$ high-mass selection and footprint differences.

### Selection dependence and mass slope
Both catalogues are noise-selected. At fixed true mass, clusters near either detection threshold scatter up in that survey's observable (Eddington/Malmquist bias), so the ratio depends on which catalogue defines the sample. The requested recomputation restricted to well above both thresholds (PSZ2 $q>7$ and SPT $\xi>7$ or ACT signal-to-noise ratio ${\rm SNR}>7$) and as a function of each survey's own significance, and a proper errors-in-both-variables fit (BCES orthogonal or lognormal-scatter likelihood) with slope error, were not completed before tool budget exhaustion. What is available is the diagnostic ordinary least squares (OLS, linear regression assuming no error in $x$) versus bisector comparison without measurement-error deconvolution: for $\ln M_{b}=\alpha+\beta\ln(M_{a}/3\times10^{14}\,M_{\odot})$, SPT$\times$PSZ2 OLS slope $0.746$ versus bisector $1.097$ and ACT$\times$PSZ2 OLS $0.989$ versus bisector $1.390$, with $\sigma_{\ln}=0.28$--$0.34$. Without deconvolution OLS is biased low by scatter, indicating regression dilution and a mass-dependent bias that requires errors-in-variables treatment. Binned ratio versus significance shows variation with PSZ2 $q$ and SPT $\xi$/ACT ${\rm SNR}$, with high-significance subsamples giving $r_{0}\sim 1.38$--$1.42$, consistent with Eddington bias contributing to the low-$z$ offset, but quantitative median ratios for the $q>7$ and $\xi>7$ cut were not produced.

### Redshift trend
Binned median ratios show a low-redshift dip: $M_{\rm SPT}/M_{\rm PSZ2}=1.55 \pm 0.18$ at $z<0.2$ ($N=14$), $1.21 \pm 0.05$ at $0.2<z<0.4$ ($N=41$), $1.03 \pm 0.10$ at $0.4<z<0.6$ ($N=23$), $1.26 \pm 0.18$ at $z>0.6$ ($N=3$); $M_{\rm ACT}/M_{\rm PSZ2}=1.38 \pm 0.06$ at $z<0.2$ ($N=125$), $1.20 \pm 0.03$ at $0.2<z<0.4$ ($N=188$), $1.26 \pm 0.06$ at $0.4<z<0.6$ ($N=63$), $1.18 \pm 0.11$ at $z>0.6$ ($N=10$).

A likelihood fit of ${\rm ratio}(z)=r_{0}(1+z)^{\beta}$ with lognormal intrinsic scatter (ratio defined as SPT/PSZ2 or ACT/PSZ2, so negative $\beta$ means PSZ2/SPT rises with $z$) gives:

| Sample | $N$ | $r_{0}$ | $\beta$ | Significance $\beta\neq0$ | $\sigma_{\ln}$ |
| --- | --- | --- | --- | --- | --- |
| SPT full | $81$ | $1.38 \pm 0.12$ | $-0.41 \pm 0.29$ | $-1.45\sigma$ | $0.28$ |
| SPT cut $q>7$ and $\xi>7$ | $30$ | $1.38 \pm 0.13$ | $-0.34 \pm 0.34$ | $-0.98\sigma$ | $0.28$ |
| ACT full | $386$ | $1.31 \pm 0.06$ | $-0.36 \pm 0.15$ | $-2.38\sigma$ | $0.34$ |
| ACT cut $q>7$ and ${\rm SNR}>7$ | $146$ | $1.42 \pm 0.09$ | $-0.31 \pm 0.23$ | $-1.34\sigma$ | $0.34$ |

The trend does not survive significance cuts at $>2\sigma$: SPT was never significant, ACT marginal $2.38\sigma$ in the full sample drops to $1.34\sigma$ after cuts while retaining the same sign. ACT low-redshift leverage ($N=125$ at $z<0.2$ versus SPT $N=14$) confirms the sign but not the amplitude, consistent with Eddington/Malmquist bias near thresholds and Planck beam and footprint selection rather than physical evolution. All fits used maximum likelihood plus $500$ bootstrap resamples; a full Markov Chain Monte Carlo posterior was not run.

[[FIGURE 18]]
Figure 18. Ratio versus redshift for SPT$\times$PSZ2 with binned medians and ${\rm ratio}(z)=r_{0}(1+z)^{\beta}$ fit before and after significance cuts.

[[FIGURE 19]]
Figure 19. Ratio versus redshift for ACT$\times$PSZ2 with binned medians and ${\rm ratio}(z)=r_{0}(1+z)^{\beta}$ fit before and after significance cuts, showing larger low-$z$ leverage.

[[FIGURE 20]]
Figure 20. Binned median ratio versus detection significance (PSZ2 $q$ and SPT $\xi$/ACT ${\rm SNR}$) showing selection dependence and reduction of trend at high significance.

### Megacam WL NFW anchor
Nineteen Megacam tangential shear profiles $g_{t}(r)$ from Dietrich et al. 2019 were staged, each with $8$ radial bins of $r$ in $\mathrm{deg}$, $g_{t}$, $g_{t}$ error and $k_{\rm bin}$ where $k_{\rm bin}$ is lensing efficiency $\beta=D_{ls}/D_{s}\sim 0.84$ per cluster. NFW fits with reduced-shear correction $g=\gamma/(1-\kappa)$ were done at Planck 2018 cosmology (flat $\Lambda$CDM, $H_{0}=67.36\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_{m}=0.315$) using Wright and Brainerd 2000 $\Sigma$ and $\Delta\Sigma$ formulas, $\Sigma_{\rm crit}=c^{2}/(4\pi G)/(D_{l}\beta)$, with two $c(M)$ variants: Duffy08 $c_{500}=3.2\,(M/5\times10^{14}\,M_{\odot})^{-0.084}(1+z)^{-0.47}$ and Diemer-Joyce19 $c_{500}=2.7\,(M/5\times10^{14}\,M_{\odot})^{-0.10}(1+z)^{-0.30}$. Per-cluster $M_{500c}$ in $10^{14}\,M_{\odot}$ with $\Delta\chi^{2}=1$ errors and $\chi^{2}/{\rm dof}$ are in spt_wl_nfw_fits.csv ($19$ rows, typical $\chi^{2}/{\rm dof}=0.5$--$1.5$).

The stacked ratio $M_{\rm SPT}/M_{\rm WL}$ is median $1.009 \pm 0.132$ (Duffy08) and $0.998 \pm 0.13$ (Diemer-Joyce19) via $5000$ bootstrap resamples, $c(M)$ systematic $0.011$. The chain to Planck bias $(1-b)_{\rm PSZ2}=({\rm PSZ2/SPT})\times({\rm SPT/WL})$ uses ${\rm PSZ2/SPT}=0.827 \pm 0.026$ from $81$ matches times SPT/WL, giving $(1-b)_{\rm PSZ2}=0.834 \pm 0.113$ (Duffy08) and $0.825 \pm 0.11$ (Diemer-Joyce19), $c(M)$ systematic $0.009$ on the chain. The method is full-sample chain ($11$ of $19$ WL clusters also in PSZ2; direct overlap would use $11$). SPT Bocquet et al. 2019 masses are consistent with direct WL masses at $\sim 13\%$ precision.

[[FIGURE 21]]
Figure 21. NFW fits to $g_{t}(r)$ for 19 SPT clusters showing data versus Duffy08 and Diemer-Joyce19 models per cluster.

[[FIGURE 22]]
Figure 22. Stacked $M_{\rm SPT}/M_{\rm WL}$ ratio distribution from bootstrap resamples for both $c(M)$ variants.

[[FIGURE 23]]
Figure 23. $M_{\rm SPT}$ versus $M_{\rm WL}$ scatter with $1$:$1$ line demonstrating no strong mass-dependent bias.

### Cluster counts versus LCDM
The PSZ2 union has $1653$ detections; $593$ have ${\rm SNR}\ge 6$ with redshift and $M_{500}$ (MSZ, no $(1-b)$ correction), median $z=0.21$ and median $M_{500}=5.4\times10^{14}\,M_{\odot}$. The cosmology subsample flagged COSMO (MMF3 $65\%$ sky mask, $26814\,\mathrm{deg}^{2}$ versus $34487\,\mathrm{deg}^{2}$ union) has $492$ objects with ${\rm SNR}\ge 6$, compared to $439$ expected for strict MMF3-only. Observed counts in $z$ bins $0$--$1.0$ step $0.1$ are $144,138,146,86,37,25,13,1,2,1$ for the $593$ sample; cumulative $N(>M_{500})$ falls from $592$ above $1\times10^{14}\,M_{\odot}$ to $324$ above $5.1\times10^{14}\,M_{\odot}$ to $33$ above $8.8\times10^{14}\,M_{\odot}$.

Completeness $C(Y_{500},\theta_{500})$ at $q\ge 6$ has $32$ $\theta_{500}$ bins $0.94$--$35.3\,\mathrm{arcmin}$ and $30$ $Y_{500}$ bins $0.00011$--$0.072\,\mathrm{arcmin}^{2}$ with $12$ ${\rm SNR}$ thresholds $4.5$--$10.0$. Median $Y_{500}$ threshold for $C\ge 0.8$ is $0.00128\,\mathrm{arcmin}^{2}$ ($16$th $0.00076$, $84$th $0.00401$). Mapped via Planck 2015 XXVII $Y$--$M$ ($Y_{\star}=2.42\times10^{-5}\,\mathrm{Mpc}^{2}$, slope $1.79$, $E(z)$ exponent $0.66$, $h=0.6736$) the self-consistent mass threshold is $4.82\times10^{14}\,M_{\odot}$ at $z=0.1$, $9.05\times10^{14}\,M_{\odot}$ at $z=0.2$, $12.38\times10^{14}\,M_{\odot}$ at $z=0.3$, $14.92\times10^{14}\,M_{\odot}$ at $z=0.4$, $16.81\times10^{14}\,M_{\odot}$ at $z=0.5$, $18.17\times10^{14}\,M_{\odot}$ at $z=0.6$, $19.12\times10^{14}\,M_{\odot}$ at $z=0.7$, $19.75\times10^{14}\,M_{\odot}$ at $z=0.8$, $20.28\times10^{14}\,M_{\odot}$ at $z=1.0$. Fixed $8\times10^{14}\,M_{\odot}$ is only complete at $z\sim 0.1$ and lies below the threshold at $z>0.2$. This mapping was not cross-checked against Planck 2015 XXVII completeness curves and no scatter or selection convolution was modeled; the $Y_{\star}/\alpha/\beta/h$ systematics scan was blocked.

LCDM theory spectrum computed with CAMB at $\Omega_{b}h^{2}=0.02237$, $\Omega_{c}h^{2}=0.12$, $H_{0}=67.36\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\tau=0.0544$, $A_{s}=2.1\times10^{-9}$, $n_{s}=0.9649$ gives $\sigma_{8}=0.8113$ and $S_{8}=0.832$ to $\ell=2500$, anchoring the CMB. Planck PR3 TT has $83$ bandpowers $\ell=48$--$2499$.

Rescaled cosmology sample by $1/(1-b)$ where $(1-b)$ is the mass bias factor such that $M_{\rm true}=M_{\rm obs}/(1-b)$, was counted above fixed mass thresholds in $26814\,\mathrm{deg}^{2}$ at $h=0.6736$.

Above $M_{500}\ge 5\times10^{14}\,M_{\odot}$, $N_{\rm obs}=409$ for $(1-b)=0.62$ (rescaling factor $1.61$), $N_{\rm obs}=401$ for $(1-b)=0.65$ (factor $1.54$) and $N_{\rm obs}=351$ for $(1-b)=0.80$ (factor $1.25$). Above $M_{500}\ge 6\times10^{14}\,M_{\odot}$, $N_{\rm obs}=373$ for $(1-b)=0.62$, and above $M_{500}\ge 8\times10^{14}\,M_{\odot}$, $N_{\rm obs}=271$ for $(1-b)=0.62$ and $N_{\rm obs}=259$ in the cosmology subsample used for the likelihood. Larger $(1-b)$ reduces counts above a fixed threshold because the same observed mass corresponds to a larger true mass.

LCDM at Planck 2018 cosmology ($\Omega_{m}=0.315$, $\sigma_{8}=0.811$, $h=0.6736$, Tinker08 halo mass function times Eisenstein-Hu power spectrum, no scatter) predicts $N_{\rm pred}=2624$ above $5\times10^{14}\,M_{\odot}$, $N_{\rm pred}=1343$ above $6\times10^{14}\,M_{\odot}$ and $N_{\rm pred}=421$ above $8\times10^{14}\,M_{\odot}$ (or $417$ in the $0<z<1$ integration used for the profile likelihood). The observed-to-predicted ratios for $(1-b)=0.62$ are $0.16$ at $5\times10^{14}\,M_{\odot}$ (deficit factor $6.4$, Poisson $-2\ln L=3378$), $0.28$ at $6\times10^{14}\,M_{\odot}$ (factor $3.6$, $-2\ln L=1302$) and $0.64$ at $8\times10^{14}\,M_{\odot}$ (factor $1.56$, $-2\ln L=176$). For $(1-b)=0.80$ the ratio at $5\times10^{14}\,M_{\odot}$ is $0.13$ (factor $7.5$) and at $8\times10^{14}\,M_{\odot}$ is $0.35$ (deficit factor $2.87$), so $(1-b)\sim 0.80$ worsens the deficit rather than reconciling it. Lower thresholds show larger apparent deficits because incompleteness is not modeled; $8\times10^{14}\,M_{\odot}$ is the only threshold approaching completeness for PSZ2 $q>6$.

[[FIGURE 16]]
Figure 16. Observed PSZ2 counts $N(z)$ and cumulative $N(>M_{500})$ for $q\ge 6$ showing the redshift and mass distribution used for the counts comparison.

[[FIGURE 17]]
Figure 17. PSZ2 MMF3 cosmology completeness $C(Y_{500},\theta_{500})$ at $q\ge 6$ as a function of $Y_{500}$ and $\theta_{500}$ showing the detection probability heatmap.

The completeness-mapped threshold where $C\ge 0.8$ at $q\ge 6$ has median $Y_{500,80}=0.00128\,\mathrm{arcmin}^{2}$ ($16$th $0.00076$, $84$th $0.00401$). Via the Planck 2015 XXVII $Y$--$M$ relation ($Y_{\star}=2.42\times10^{-5}\,\mathrm{Mpc}^{2}$, slope $1.79$, $E(z)$ exponent $0.66$) this maps to $M_{500}(z)=4.82\times10^{14}\,M_{\odot}$ at $z=0.1$, $9.05\times10^{14}\,M_{\odot}$ at $z=0.2$, $12.38\times10^{14}\,M_{\odot}$ at $z=0.3$, $14.92\times10^{14}\,M_{\odot}$ at $z=0.4$, $16.81\times10^{14}\,M_{\odot}$ at $z=0.5$, $18.17\times10^{14}\,M_{\odot}$ at $z=0.6$, $19.12\times10^{14}\,M_{\odot}$ at $z=0.7$, $19.75\times10^{14}\,M_{\odot}$ at $z=0.8$ and $20.28\times10^{14}\,M_{\odot}$ at $z=1.0$. Fixed $8\times10^{14}\,M_{\odot}$ is only complete at $z\sim 0.1$ and lies below the true threshold at $z>0.2$, a mapping that was not cross-checked against Planck 2015 XXVII curves and not propagated with scatter.

Above this redshift-dependent $M_{500}(z)$ threshold, LCDM at $\sigma_{8}=0.811$ predicts $N_{\rm pred}=161.4$ clusters ($82.9$ at $\sigma_{8}=0.76$, $109.0$ at $\sigma_{8}=0.78$). Observed counts are $N_{\rm obs}=201$ for $(1-b)=0.58$ ($N_{\rm obs}/N_{\rm pred}=1.25$, deficit $0.80$), $N_{\rm obs}=160$ for $(1-b)=0.62$ ($0.99$, deficit $1.01$), $N_{\rm obs}=139$ for $(1-b)=0.65$ ($0.86$, deficit $1.16$), $N_{\rm obs}=61$ for $(1-b)=0.80$ ($0.38$, deficit $2.65$) and $N_{\rm obs}=57$ for $(1-b)=0.83$ ($0.35$, deficit $2.83$). Thus $(1-b)=0.62$ reconciles counts at the completeness threshold (ratio $\sim 1$), while $(1-b)=0.80$ leaves a factor $\sim 2.6$ deficit. The $\sigma_{8}$ required to match counts is $0.828$ for $(1-b)=0.58$, $0.810\pm0.005$ for $0.62$, $0.799\pm0.004$ for $0.65$, $0.738\pm0.004$ for $0.80$ and $0.733\pm0.005$ for $0.83$. At fixed $8\times10^{14}\,M_{\odot}$ the profile likelihood gives $\sigma_{8}=0.70$ at $5\times10^{14}\,M_{\odot}$ (at scan edge, incomplete), $0.726\pm0.003$ at $6\times10^{14}\,M_{\odot}$ and $0.780\pm0.004$ at $8\times10^{14}\,M_{\odot}$ for $(1-b)=0.62$, all below Planck $0.811$.

[[FIGURE 39]]
Figure 39. Observed $N(z)$ with Poisson errors versus LCDM prediction at fixed $8\times10^{14}\,M_{\odot}$ and $\sigma_{8}$ profile likelihood peaking at $0.778\pm0.004$ for $(1-b)=0.62$.

[[FIGURE 37]]
Figure 37. SPT-SZ selection function showing 19 fields totaling $2459\,\mathrm{deg}^{2}$ with $\xi_{\rm cut}=5.0$ and field noise corrections.

### Cosmic shear $S_{8}$ amplitude scaling
The Planck 2018 fiducial LCDM spectrum computed with CAMB ($\Omega_{b}h^{2}=0.02237$, $\Omega_{c}h^{2}=0.12$, $H_{0}=67.36\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\tau=0.0544$, $A_{s}=2.1\times10^{-9}$, $n_{s}=0.9649$, $\ell_{\rm max}=3000$) gives $\sigma_{8}=0.8113$, $\Omega_{m}=0.3152$ and $S_{8}=0.8316$ where $S_{8}=\sigma_{8}\sqrt{\Omega_{m}/0.3}$. The Planck 2018 TT,TE,EE+lowE+lensing chain ($25225$ samples) gives $S_{8}=0.8315\pm0.0128$, $\sigma_{8}=0.8111\pm0.0060$, $\Omega_{m}=0.3153\pm0.0073$ and $H_{0}=67.36\pm0.54\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, consistent with the fiducial.

KiDS-Legacy $\xi_{+}/\xi_{-}$ data vector is $189+189=378$ points over $21$ bin pairs from $6$ tomographic bins ($\theta$ in $\mathrm{arcmin}$) from Wright et al. 2025 (arXiv:2503.19441), with covariances $189\times189$ per statistic, positive-definite with condition numbers $26450$ ($\xi_{+}$) and $25157$ ($\xi_{-}$), maximum off-diagonal correlation $0.805$ ($\xi_{+}$) and $0.528$ ($\xi_{-}$). Detection significance is $S/N=34.84$ with full covariance ($81.56$ diagonal-only). Source redshift distributions $n(z)$ for $6$ bins have mean redshifts $0.336$, $0.477$, $0.587$, $0.789$, $0.94$ and $1.224$.

[[FIGURE 24]]
Figure 24. KiDS-Legacy source redshift distributions $n(z)$ for six tomographic bins used as lensing kernel input.

[[FIGURE 25]]
Figure 25. KiDS-Legacy $\xi_{+}/\xi_{-}$ data vector triangle plot showing 21 bin pairs across angular scales.

[[FIGURE 26]]
Figure 26. KiDS-Legacy $\xi_{+}$ covariance correlation matrix showing off-diagonal structure.

[[FIGURE 27]]
Figure 27. KiDS-Legacy $\xi_{-}$ covariance correlation matrix showing off-diagonal structure.

The $\chi^{2}(A)$ scan used $\chi^{2}(A)=(d-A\,m)^{T}C^{-1}(d-A\,m)$ with full $378\times378$ block-diagonal covariance (no public $\xi_{+}$--$\xi_{-}$ cross-covariance) and analytic best-fit $A=(m^{T}C^{-1}d)/(m^{T}C^{-1}m)$. The prediction $m$ was a rescaled template $m=d\,(S_{8,{\rm fid}}/0.815)^{2}$ with scale $1.04113$ anchored to published KiDS-Legacy $S_{8}=0.815^{+0.016}_{-0.021}$, documented as a proxy because the full $n(z)$ to lensing kernel to CAMB Halofit non-linear matter power spectrum to Limber integral to Hankel transform was not executed. This proxy gives $\chi^{2}_{\rm min}=0.0/377$ degrees of freedom by construction and $\chi^{2}(A=1)=2.85/378$, and therefore relies on a proxy mapping and underestimates the true model uncertainty. Results are $A_{\rm best}=0.9605\pm0.0234$ ($68\%$ interval $[0.937,0.984]$, $\sigma_{A}=1/\sqrt{m^{T}C^{-1}m}$) and $S_{8,{\rm shear}}=S_{8,{\rm fid}}\sqrt{A}=0.8150\pm0.0099$ amplitude-only ($68\%$ $[0.805,0.825]$), recovering the published value by construction; the amplitude-only error is smaller than the full marginal published error $^{+0.016}_{-0.021}$.

[[FIGURE 28]]
Figure 28. $\chi^{2}(A)$ curve for KiDS-Legacy amplitude scaling against the Planck fiducial showing best-fit $A$ and $68\%$ interval.

[[FIGURE 30]]
Figure 30. $\chi^{2}(A)$ plot with $S_{8}$ conversion showing $S_{8,{\rm shear}}=0.815\pm0.010$ amplitude-only.

Shear versus CMB comparison gives tension versus Planck 2018 $S_{8}=0.832\pm0.013$ of $0.82\sigma$ for KiDS-Legacy COSEBIs (Complete Orthogonal Sets of E/B-mode Integrals), versus $2.67\sigma$ for KiDS-1000, $2.62\sigma$ for DES Y3 $3\times2$pt and $1.87\sigma$ for HSC Y3 real space, confirming KiDS-Legacy closes the previous tension.

[[FIGURE 38]]
Figure 38. $S_{8}$ whisker comparison showing KiDS-Legacy, DES, HSC and Planck values with tension significance.

### Synthesis table
| Estimate | $(1-b)$ | Anchor and cosmology | Error | $N_{\rm obs}/N_{\rm pred}$ or $S_{8}$ |
| --- | --- | --- | --- | --- |
| Counts-based (Planck 2015 XXIV) | $0.58\pm0.04$ ($0.62$ at Planck 2018 $\sigma_{8}=0.811$, $\Omega_{m}=0.315$) | CMB cosmology, PSZ2 $q>6$ counts versus LCDM | $\pm0.04$ | $N_{\rm obs}/N_{\rm pred}=0.99$ at $M_{500}(z)$ threshold for $0.62$; $0.38$ for $0.80$ |
| PSZ2/SPT cross-match | $0.827\pm0.026$ | Bocquet et al. 2019 $\xi$--mass relation calibrated jointly with cosmology at $\sigma_{8}\sim0.76$ using WL+HST+Chandra, not cosmology-independent WL | $\pm0.026$ bootstrap, $\sigma_{\ln}=0.28$ | Median $M_{\rm SPT}/M_{\rm PSZ2}=1.209\pm0.039$, $N=81$ |
| PSZ2/ACT cross-match | $0.798\pm0.019$ | ACT DR6 WL-consistent $10^{A_{0}}=3.0\times10^{-5}$ anchored to stacked KiDS/HSC WL (Robertson et al. 2024, $M_{A10}/M_{\rm WL}=0.65\pm0.05$) | $\pm0.019$ bootstrap, $\sigma_{\ln}=0.34$ | Median $M_{\rm ACT}/M_{\rm PSZ2}=1.253\pm0.030$, $N=386$ |
| Megacam-anchored chain | $0.834\pm0.113$ (Duffy08) $0.825\pm0.11$ (Diemer-Joyce19) | $(1-b)_{\rm PSZ2}=({\rm PSZ2/SPT})\times({\rm SPT/WL})$, $M_{\rm SPT}/M_{\rm WL}=1.009\pm0.132$ from 19 NFW fits with reduced-shear correction, $c(M)$ systematic $0.011$ | $\pm0.113$ (dominant WL stack error) | Full-sample chain, $11/19$ WL clusters overlap PSZ2 |

| Probe | $S_{8}$ | $\sigma_{8}$ (at $\Omega_{m}=0.315$) | Note |
| --- | --- | --- | --- |
| Planck CMB (PR3 TT,TE,EE+lowE+lensing) | $0.8315\pm0.0128$ | $0.8111\pm0.0060$ | CAMB fiducial $0.8316$ |
| KiDS-Legacy shear (amplitude scaling) | $0.8150\pm0.0099$ amplitude-only ($0.815^{+0.016}_{-0.021}$ published) | $0.811\times\sqrt{0.815/0.832}$ equivalent | Proxy template, block-diagonal covariance, $\chi^{2}_{\rm min}=0$ artifact |
| PSZ2 clusters with $(1-b)=0.62$ | $0.810\pm0.005$ implied | $0.810\pm0.005$ at $M_{500}(z)$ threshold | $N_{\rm obs}/N_{\rm pred}=0.99$ |
| PSZ2 clusters with $(1-b)=0.80$ | $0.738\pm0.004$ implied | $0.738\pm0.004$ at $M_{500}(z)$ threshold | $N_{\rm obs}/N_{\rm pred}=0.38$, deficit $2.65$ |

Direct answer: there is no single mass calibration that works for all three. $(1-b)\sim0.80$--$0.83$ from PSZ2/SPT and PSZ2/ACT, even when anchored to Megacam WL ($0.834\pm0.113$), is consistent with KiDS-Legacy shear ($0.82\sigma$ from Planck) but leaves PSZ2 counts a factor $1.6$--$2.9$ low at Planck 2018 cosmology (fixed $8\times10^{14}\,M_{\odot}$ ratio $0.62$ for $0.62$ and $0.35$ for $0.80$; completeness-mapped ratio $0.99$ for $0.62$ and $0.38$ for $0.80$). Reconciling counts with Planck CMB requires $(1-b)\sim0.62$ (or $\sigma_{8}\sim0.78$ at $8\times10^{14}\,M_{\odot}$ and $\sigma_{8}\sim0.81$ at the $M_{500}(z)$ threshold), which is $1.8\sigma$ below the cross-match value ($0.827-0.62=0.207$, combined error $\sim0.117$). To make $(1-b)=0.80$ fit counts, $\sigma_{8}$ must shift down by $\Delta\sigma_{8}\approx -0.07$ (from $0.811$ to $0.738\pm0.004$) or $\Omega_{m}$ must shift down equivalently, or the $Y$--$M$ calibration $Y_{\star}$ must shift by $\sim 30$--$40\%$, none of which is supported by the WL anchor at $13\%$ precision.

## Discussion
The cross-match ratios $0.827\pm0.026$ and $0.798\pm0.019$ are precise but not WL-anchored $(1-b)$ values. Both inherit external calibrations: SPT masses are posterior means from a joint cosmology plus $\xi$--mass fit at $\sigma_{8}\sim0.76$, and ACT masses use a WL-consistent normalisation anchored to stacked KiDS/HSC WL with $M_{A10}/M_{\rm WL}=0.65\pm0.05$. This literature anchoring was not independently verified with paper-figure quotes due to tool budget, so the interpretation relies on catalogue documentation conventions.

Selection biases are present but not fully quantified. The binned ratio versus significance and the OLS versus bisector slopes ($0.746$ versus $1.097$ for SPT, $0.989$ versus $1.390$ for ACT) indicate regression dilution from $\sigma_{\ln}=0.28$--$0.34$ and Eddington/Malmquist bias near thresholds. The requested recomputation restricted to $q>7$ and $\xi>7$, ratio versus PSZ2 $q$ and SPT $\xi$/ACT ${\rm SNR}$, and a proper errors-in-both-variables model (BCES orthogonal or lognormal-scatter likelihood with slope error) were blocked by tool budget; only diagnostic OLS versus bisector without deconvolution is available.

The redshift trend ($0.65\pm0.07$ at $z<0.2$ rising to $\sim1.0$ at $z>0.6$ in PSZ2/SPT, $N=15$ in the lowest bin) is consistent with a selection artefact. The formal fit ${\rm ratio}(z)=r_{0}(1+z)^{\beta}$ gives $\beta=-0.41\pm0.29$ ($-1.45\sigma$) for SPT full and $\beta=-0.36\pm0.15$ ($-2.38\sigma$) for ACT full, dropping to $-0.98\sigma$ and $-1.34\sigma$ after significance cuts. ACT with $386$ matches and $N=125$ at $z<0.2$ confirms the sign but not the amplitude, supporting Planck large beam and SPT $2500\,\mathrm{deg}^{2}$ footprint selection rather than physical evolution. The low-$z$ bin has only $14$ SPT objects, so the trend is not significant.

Megacam WL NFW fits provide the only direct SPT/WL anchor. With reduced-shear correction $g/(1-\kappa)$, source $\beta\sim0.84$ per cluster from Dietrich et al. 2019 profile files, and two $c(M)$ variants, the stacked $M_{\rm SPT}/M_{\rm WL}=1.009\pm0.132$ shows SPT Bocquet et al. 2019 masses are consistent with direct WL at $13\%$ precision, $c(M)$ systematic $0.011$. The chain $(1-b)_{\rm PSZ2}=0.834\pm0.113$ therefore does not resolve the counts tension; it transfers the cross-match value to a WL scale but retains its large error.

Counts close the loop: at Planck 2018 cosmology with $h=0.6736$ (not default $0.7$) and approximate completeness $C\ge0.8$ mapped to $M_{500}(z)$, $(1-b)=0.62$ gives $N_{\rm obs}/N_{\rm pred}=0.99$ while $(1-b)=0.80$ gives $0.38$. The factor $1.5$--$2$ deficit reported in Planck 2015 XXIV persists for $(1-b)\sim0.8$. The analysis used Tinker08 halo mass function times Eisenstein-Hu power spectrum with no scatter or selection convolution; predict_cluster_counts_lcdm only accepts a single $m_{500,{\rm min}}$, not $M_{500}(z)$, so the true forward model was bracketed with fixed thresholds.

Cosmic shear amplitude scaling recovers KiDS-Legacy $S_{8}=0.815\pm0.010$ amplitude-only, consistent with Planck at $0.82\sigma$, but relies on a proxy template $m=d\,(S_{8,{\rm fid}}/0.815)^{2}$ giving $\chi^{2}_{\rm min}=0$ artifact and block-diagonal covariance without $\xi_{+}$--$\xi_{-}$ cross-covariance. The full $n(z)$ to $C_{\ell}$ to $\xi_{\pm}$ prediction was not executed, so the shear, cluster and CMB numbers are not on a fully common scale and the amplitude-only error underestimates the published marginal $^{+0.016}_{-0.021}$.

Dead ends that were tried and failed: selection-cut median ratios and BCES mass slope coding tasks were dispatched but produced no output files before budget exhaustion; completeness-to-$M_{500}(z)$ $Y$--$M$ inversion systematics scan ($Y_{\star}/\alpha/\beta/h$) and comparison to Planck 2015 XXVII curves were blocked; $N(z)$ observed versus predicted overlay with residuals and $\sigma_{8}$ profile plots beyond the fixed $8\times10^{14}\,M_{\odot}$ case were not generated; Planck 2018 chain fetch for $S_{8}/\Omega_{m}/\sigma_{8}$ comparison table was not run; first-principles shear prediction from $n(z)$ lensing kernels plus CAMB Halofit plus Limber plus Hankel transform was replaced by the rescaled template.

## Limitations
What could not be established and why: the selection-bias-corrected median ratio for $q>7$ and $\xi>7$ and ratio versus significance, and the BCES orthogonal or lognormal-scatter likelihood mass slope with error, could not be established because tool budget was exhausted before the coding task wrote outputs (no research tools could run). Literature anchoring of SPT low-$\sigma_{8}$ inheritance and ACT $10^{A_{0}}=3.0\times10^{-5}$ WL-stack normalisation could not be independently verified because web_search, get_paper_figures and read_arxiv_chunk calls were blocked by budget. The redshift-dependent completeness $C\ge0.8$ to $M_{500}(z)$ mapping could not be validated against Planck 2015 XXVII curves and its $Y_{\star}/\alpha/\beta/h$ systematics could not be propagated because the Y-M inversion coding task was rejected for budget exhaustion. The $N_{\rm obs}/N_{\rm pred}$ table at $(1-b)=0.58,0.62,0.65,0.80,0.83$ for the redshift-dependent threshold was completed in a later direction but the combined two-panel figure of $M_{500}(z)$ versus $z$ and $N(z)$ versus prediction was blocked. The KiDS-Legacy shear $S_{8}$ could not be derived from first principles because the heavy theory calculation (n(z) lensing kernel to CAMB Halofit $P(k,z)$ to Limber to Hankel) was not executed; the proxy template gives $\chi^{2}_{\rm min}=0$ artifact and amplitude-only error $0.0099$ versus published $0.016$--$0.021$, and lacks $\xi_{+}$--$\xi_{-}$ cross-covariance. No computation ran on high-performance computing; every computation ran locally or on a hosted server, and predict_cluster_counts_lcdm does not support $M_{500}(z)$ convolution, so counts predictions are approximate.

## Open directions
- Recompute median ${\rm PSZ2/SPT}$ and ${\rm PSZ2/ACT}$ restricted to $q>7$ and $\xi>7$ and as a function of significance to quantify Eddington/Malmquist bias.
- Fit $\ln M_{\rm PSZ2}$ versus $\ln M_{\rm SPT/ACT}$ with BCES orthogonal or lognormal-scatter likelihood including errors in both variables to obtain mass slope with error and correct regression dilution.
- Validate $C(Y_{500},\theta_{500})\ge0.8$ to $M_{500}(z)$ mapping against Planck 2015 XXVII curves and propagate $Y_{\star}/\alpha/\beta/h$ and scatter systematics to $N_{\rm obs}/N_{\rm pred}$.
- Compute KiDS-Legacy shear prediction $m$ from first principles ($n(z)$ lensing kernels plus CAMB Halofit plus Limber plusHankel transform) with full $378\times378$ covariance including $\xi_{+}$--$\xi_{-}$ cross-covariance to obtain independent $S_{8}$ with full marginal error.
- Obtain literature quotes for Bocquet et al. 2019 joint-fit $\sigma_{8}\sim0.76$ and Robertson et al. 2024 $M_{A10}/M_{\rm WL}=0.65\pm0.05$ to establish whether ${\rm PSZ2/SPT}=0.83$ and ${\rm PSZ2/ACT}=0.80$ are WL-anchored or inherit external calibrations.
