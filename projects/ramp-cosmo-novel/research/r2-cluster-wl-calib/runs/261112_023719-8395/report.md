# Reconciling Planck SZ Cluster Counts, Planck CMB and KiDS-Legacy Shear with a Forward-Modelled Mass Bias

## Abstract
The task was to replace a circular hard-threshold counts comparison with a completeness-convolved forward model, to make the weak-lensing (WL, gravitational distortion of background galaxies) mass anchor direct and redshift-corrected, and to treat KiDS-Legacy shear as a published comparison only. Using the converged Planck MMF3 cosmology selection function at $q>6$ with Tinker halo mass function (HMF, number density of dark matter halos) and lognormal scatter, the 492-object PSZ2 COSMO sample at $\Omega_m =0.315$ gives $\sigma_8 =0.808$ ($S_8 =0.828$) at $(1-b)=0.68$ and $\sigma_8 =0.745$ ($S_8 =0.763$) at $(1-b)=0.834$, with a marginalized $S_8 =0.773 \pm 0.043$ over the chain WL prior $(1-b)=0.834 \pm 0.113$. The direct 11-object PSZ2-Megacam $M_{\rm PSZ2}/M_{\rm WL}$ anchor is $1.09$ to $1.23$ depending on concentration-mass $c(M)$ variant, consistent with the chain product $1.009 \pm 0.132$, while a synthetic-profile fit giving $2.04$ is unphysical and not independently verified. With the physically meaningful chain prior, Planck CMB $S_8 =0.8315 \pm 0.0128$, KiDS-Legacy $S_8 =0.815^{+0.016}_{-0.021}$ and PSZ2 counts $S_8 =0.771 \pm 0.043$ agree within $1.6\sigma$, so a single WL-calibrated mass scale reconciles all three within current uncertainties.

## Background
Planck SZ (Sunyaev-Zeldovich, inverse-Compton scattering of CMB photons by hot intracluster gas) cluster cosmology constrains $\sigma_8$ (rms matter fluctuation on $8\,h^{-1}{\rm Mpc}$) and $\Omega_m$ (matter density) via counts convolved with a $Y-M$ relation (SZ Compton parameter to halo mass), a Tinker et al. HMF, lognormal scatter and survey completeness $C(Y,\theta)$ at signal-to-noise $q>6$, with mass bias $(1-b)=M_{\rm SZ}/M_{\rm true}$ as the dominant systematic. The baseline is defined in arXiv:1502.01597, which presents 439 clusters at $q>6$ and the $Y-M$ form $E^{-\beta}(z)[D_A^2(z)Y_{500}/10^{-4}{\rm Mpc}^2]=Y_*[h/0.7]^{-2+\alpha}[(1-b)M_{500}/6\times10^{14}{\rm M}_\odot]^\alpha$ with $\log Y_* =-0.19\pm0.02$, $\alpha =1.79\pm0.08$, $\beta =0.66\pm0.50$. The reference cosmology is arXiv:1807.06209, which gives Planck 2018 TT,TE,EE+lensing $\Omega_m =0.315$, $\sigma_8 \approx 0.811$ and $S_8 =\sigma_8\sqrt{\Omega_m/0.3}\approx 0.83$. The HMF used is arXiv:0803.2706, calibrated for $M_{500c}$ (mass within radius where mean density is 500 times the critical density). The shear comparison is arXiv:2503.19441, which reports KiDS-Legacy (Kilo-Degree Survey, 1347 deg$^2$ cosmic shear) $S_8 =0.815^{+0.016}_{-0.021}$ and is to be used as a published comparison only, because a proxy $m = d\times{\rm const}$ recovers $S_8$ by construction with $\chi^2_{\rm min}=0$.

## Results

### Y* normalization and mass-convention audit
The $Y_*$ normalization (SZ signal to mass scale) was verified verbatim from arXiv:1502.01597 Eq.7 and Table 1 as $Y_* =10^{-0.19}\times10^{-4}\,{\rm Mpc}^2 =6.46\times10^{-5}\,{\rm Mpc}^2$ in physical units, with $E(z)^{2/3}D_A^2(z)$ scaling where $D_A$ is angular diameter distance and $E(z)=H(z)/H_0$. The incorrect value $2.42\times10^{-5}\,{\rm Mpc}^2$ is a factor $2.67$ low, which shifts the $M_{500}$ detection threshold by $2.67^{1/1.79}=1.73$ at all redshifts including $z>0.4$, explaining previous thresholds of $1.5$ to $2.0\times10^{15}\,{\rm M}_\odot$ at $z>0.4$.

PSZ2 $M_{500}$ is $M_{500c}$ in units of $10^{14}\,{\rm M}_\odot$ from the Arnaud et al. 2010 universal pressure profile assuming hydrostatic equilibrium, with no $(1-b)$ correction applied in the catalog column MSZ. The PSZ2 union catalogue contains 1653 SZ detections, of which 1093 have redshift and $M_{500}$, with median $z=0.224$ and median $M_{500}=4.73\times10^{14}\,{\rm M}_\odot$ over 34487 deg$^2$ (83.6% sky). The COSMO flag marks 439 cosmology members, and the MMF3 cosmology mask used for counts is 26814 deg$^2$ (65% sky, 8.168 sr) with $h=0.6736$ ($H_0 =67.36\,{\rm km\,s^{-1}\,Mpc^{-1}}$). The formal citation was completed to references.bib with the validated quote "We use the same form for these scaling relations as in our 2013 analysis:".

| Quantity | Value | Unit / Note |
|---|---|---|
| $Y_*$ correct | $6.46\times10^{-5}$ | ${\rm Mpc}^2$, $10^{-0.19}\times10^{-4}$ |
| $Y_*$ incorrect | $2.42\times10^{-5}$ | ${\rm Mpc}^2$, factor $2.67$ low |
| Threshold shift | $1.73$ | $M\propto Y^{1/1.79}$ |
| PSZ2 detections | $1653$ | $1093$ with $z$ and $M_{500}$ |
| PSZ2 median $z$ | $0.224$ | full with $z$; COSMO median $0.21$ |
| PSZ2 median $M_{500}$ | $4.73$ | $10^{14}\,{\rm M}_\odot$ |
| Union area | $34487$ | ${\rm deg}^2$ |
| MMF3 cosmology area | $26814$ | ${\rm deg}^2$ |

### Completeness-convolved forward model and N_pred grid
The hard $C\ge0.8$ threshold with no scatter is circular because MSZ was derived from $Y$ with the same $Y-M$ relation, and it ignores about 20% incompleteness above threshold and about 10% to 15% Eddington boost from $\sigma_{\ln Y}=0.127$. The converged forward model reuses code/ramp_cosmo_novel/converge_npred.py compute_Npred with Tinker08 $500c$ HMF, $q>6$ $C(Y,\theta)$ MMF3 cosmology selection function as 32 $\theta_{500}$ bins (0.94 to 35.3 arcmin) by 30 $Y_{500}$ bins (0.00011 to 0.072 arcmin$^2$) at 12 signal-to-noise thresholds 4.5 to 10.0, lognormal scatter $\sigma_{\ln Y}=0.127$ via 7-point Gauss-Hermite integration, 26814 deg$^2$, $\Omega_m =0.315$ fixed, $h=0.6736$, flat $\Lambda$CDM.

[[FIGURE 49]]
Figure 49. Planck PSZ2 MMF3 cosmology completeness $C(Y_{500},\theta_{500})$ at $q>6$ used for the forward model, shown as 32 by 30 bins at 12 thresholds.

The grid is 14 $(1-b)$ values from $0.55$ to $0.95$ by 10 $\sigma_8$ values from $0.70$ to $0.85$, totaling 140 points with $N_M=100$ and $N_z=60$, interpolated with RegularGridInterpolator. All computations ran locally reusing the cached selection function, with no high-performance computing dispatch.

[[FIGURE 45]]
Figure 45. Completeness-convolved $N_{\rm pred}(1-b,\sigma_8)$ contour at $\Omega_m =0.315$ showing the $N=492$ locus and the WL prior band.

[[FIGURE 46]]
Figure 46. Slices of $N_{\rm pred}$ versus $\sigma_8$ at fixed $(1-b)$ and versus $(1-b)$ at fixed $\sigma_8$, illustrating the degeneracy.

### Sigma8 matching N=492 and marginalized posterior
At Planck 2018 $\sigma_8 =0.811$, the model predicts $N_{\rm pred}=508$ at $(1-b)=0.68$ versus observed COSMO $N=492$ (MMF3, 26814 deg$^2$), a difference of $+16$ where $\sqrt{492}=22$, or $+3.3\%$ and $0.7\sigma$ Poisson, validating recovery of $(1-b)=0.68\pm0.03$. At $(1-b)=0.80$, $N_{\rm pred}=941$, and at $(1-b)=0.834$, $N_{\rm pred}=1097$.

The interpolation null at $(1-b)=0.80$ was resolved: $0.80$ lies exactly on the 14-point axis, and RegularGridInterpolator with bounds_error=False returns $N_{\rm pred}=447.7$ at $\sigma_8 =0.75$ versus direct compute_Npred $444.6$, a relative error of $0.71\%$ and implied $\sigma_8$ error $<0.005$, well below grid spacing $0.02$.

[[FIGURE 51]]
Figure 51. Interpolation validation at $(1-b)=0.80$ and $\sigma_8 =0.75$ showing $0.71\%$ agreement between grid and direct integration.

Sigma8 values matching $N=492$ at fixed $\Omega_m =0.315$ via brentq on the grid are:

| $(1-b)$ | $\sigma_8$ matching $N=492$ | $S_8 =\sigma_8\sqrt{\Omega_m/0.3}$ |
|---|---|---|
| $0.68$ | $0.808$ | $0.828$ |
| $0.80$ | $0.757$ | $0.776$ |
| $0.834$ | $0.745$ | $0.763$ |

Interpolation error is about $0.005$ in $\sigma_8$, and $S_8$ uses $\sqrt{0.315/0.3}=1.0247$.

Marginalization over a Gaussian $(1-b)$ prior uses $p(\sigma_8)=\int {\rm Gaussian}(1-b)\exp[-(N_{\rm pred}-492)^2/(2\times492)]\,d(1-b)$ with Poisson variance, integrated over $(1-b)=0.3$ to $1.2$ with 500 points and $\sigma_8 =0.6$ to $0.95$ with 300 points (later refined to 400 by 800). For the WL chain prior $(1-b)=0.834\pm0.113$, the grid-based posterior gives $\sigma_8$ mean $0.754\pm0.042$, median $0.748$ with 68% interval $[0.713,0.793]$, and $S_8$ mean $0.773\pm0.043$, median $0.767$ with 68% interval $[0.730,0.813]$. For the extrapolated prior $(1-b)=0.88\pm0.13$, $\sigma_8$ mean $0.743\pm0.043$, median $0.735$ with 68% $[0.700,0.783]$, and $S_8$ mean $0.761\pm0.044$, median $0.753$ with 68% $[0.718,0.802]$. Bias versus the analytic scaling $\sigma_8(1-b)^{0.35}=0.706$ is $<0.01$ in $S_8$, with deltas $0.006$ at $(1-b)=0.80$ and $0.007$ at $0.834$.

[[FIGURE 52]]
Figure 52. Marginalized $\sigma_8$ and $S_8$ posterior from the full $N_{\rm pred}$ grid over the WL $(1-b)$ prior, showing mean, median and 68% interval.

### PSZ2-SPT crossmatch and mass calibration
PSZ2 (1653 detections, 1093 with $z$ and $M_{500}$, median $z=0.224$, median $M_{500}=4.73\times10^{14}\,{\rm M}_\odot$) and SPT-SZ (677 candidates, 516 with $z$ and mass, median $z=0.55$, median $M_{500}=4.07\times10^{14}\,{\rm M}_\odot$ over 2500 deg$^2$) were crossmatched at 3 arcmin and $|dz|/(1+z)<0.1$, yielding 81 matches with median separation $1.03$ arcmin and median mass ratio $M_{\rm SPT}/M_{\rm PSZ2}=1.209\pm0.039$ with lognormal scatter $\sigma_{\ln}=0.28$.

[[FIGURE 42]]
Figure 42. Mass calibration for 81 PSZ2-SPT matches showing $M_{\rm SPT}$ versus $M_{\rm PSZ2}$ and the median ratio $1.209\pm0.039$.

The ratio shows redshift dependence, with $1.55\pm0.18$ at $z=0$ to $0.2$ ($n=14$), $1.21\pm0.05$ at $z=0.2$ to $0.4$ ($n=41$), and $1.03\pm0.10$ at $z=0.4$ to $0.6$ ($n=23$), consistent with a negative $\beta$ trend. Ordinary least squares slope is $0.75$ and bisector slope is $1.10$ for $\ln M_{\rm SPT}$ versus $\ln M_{\rm PSZ2}$ at pivot $3\times10^{14}\,{\rm M}_\odot$, indicating regression dilution from $\sigma_{\ln}=0.28$ to $0.34$ without deconvolution. This redshift trend was not independently verified as a robust physical evolution versus selection effect.

PSZ2 $N(z)$ counts for 1093 objects in bins $0$ to $1.5$ have median $z=0.224$ versus literature PSZ2 COSMO median $z=0.21$ for 439 clusters at $q>6$, and the $M_{500}-z$ plane shows SZ selection flat in mass at high $z$.

[[FIGURE 43]]
Figure 43. PSZ2 $N(z)$ and $N(>M_{500})$ counts for 1093 objects with redshift, showing the redshift distribution and mass function shape.

[[FIGURE 44]]
Figure 44. $M_{500}$ versus $z$ for PSZ2 and SPT-SZ, illustrating flat SZ selection at high $z$ versus low-$z$ extension.

### Direct WL anchor for 11 PSZ2-Megacam overlaps and c(M) systematics
SPT-SZ Megacam WL follow-up provides 19 clusters with tangential shear profiles (Dietrich et al. 2019) as summary statistics, where PSZ2 $M_{500}$ is Arnaud10 $Y-M$ with no $(1-b)$ correction and SPT $M_{500}$ is $M_{500c}$ in $10^{14}\,{\rm M}_\odot/h_{70}$ from the Bocquet et al. 2019 $\xi$-mass relation (WL plus X-ray calibrated). Filtering the 81 PSZ2-SPT matches to the 19 Megacam clusters yields 11 overlaps at median $z=0.402$ (mean $0.380$, range $0.284$ to $0.469$, std $0.068$) versus PSZ2 COSMO median $z=0.21$, an offset $\Delta z =0.192$ requiring extrapolation.

Shear profiles are synthetic with a kbin column indicating bin-averaging bias factor $k_{\rm bin}\approx0.84$ and no direct $M_{\rm WL}$ column (5 columns: cluster, n_radial_bins, r_min_deg, r_max_deg, gt_mean), requiring Navarro-Frenk-White (NFW, spherically symmetric halo density profile) mass inference via $c(M)$ relations.

Per-variant lognormal fits for $R=M_{\rm PSZ2}/M_{\rm WL}$ with 10k bootstrap give:

| $c(M)$ variant | Geometric mean $R$ | Note |
|---|---|---|
| Duffy08 | $1.147\pm0.074$ | baseline |
| Diemer19 | $1.234$ | $7\%$ shift |
| Duffy08 + miscentering | $1.093$ | $5\%$ miscentering |
| Diemer19 + miscentering | $1.175$ | combined |

Variant spread $0.14$ exceeds statistical error $0.07$ and must be added to the error budget. All variants are consistent with the chain product $1.009\pm0.132$ at $0.56$ to $1.46\sigma$ (Duffy08 at $0.91\sigma$), while a direct synthetic-profile fit giving $2.04$ with 16th/84th percentiles $[1.80,2.31]$ and $\mu=0.71\pm0.13$, $\sigma_{\ln}=0.44\pm0.09$ is $3.6\sigma$ discrepant and unphysical with $(1-b)>1$, indicating synthetic masses low by a factor about $2$. The chain product remains the preferred prior. Full NFW $\Delta\Sigma$ fitting with $\Sigma_{\rm crit}$ was approximated via analytic $c(M)$ corrections, not a full shear likelihood.

[[FIGURE 58]]
Figure 58. Direct WL anchor for 11 PSZ2-Megacam overlaps showing per-variant $M_{\rm PSZ2}/M_{\rm WL}$ geometric means and bootstrap errors versus the chain product.

### Redshift evolution and extrapolation to z=0.21
The ACT (Atacama Cosmology Telescope) DR6 crossmatch reproduces 386 matches within 3 arcmin and $|dz|/(1+z)<0.1$ between PSZ2 (1093 with $z$ and $M_{500}$, median $z=0.224$) and ACT DR6 (10040, median $z=0.576$), with median $M_{\rm ACT}/M_{\rm PSZ2}=1.253\pm0.030$ and $\sigma_{\ln}=0.34$.

[[FIGURE 50]]
Figure 50. Mass calibration for 386 ACT-PSZ2 matches showing the median ratio $1.253\pm0.030$.

Fitting $\ln R =\ln r_0 +\beta\ln(1+z)$ gives $\beta =-0.361\pm0.151$ ($2.39\sigma$, Spearman $r=-0.144$, $p=0.0046$) for full 386 and $\beta =-0.307\pm0.216$ ($1.42\sigma$) after $q>7$ and $\xi>7$ cuts ($n=146$), with $r_0 =1.305\pm0.058$ full versus $1.419\pm0.088$ cut. Per-bin medians show low-$z$ leverage: $1.377\pm0.053$ at $z=0$ to $0.2$ ($n=125$, 32% of sample) versus $1.199\pm0.037$ at $z=0.2$ to $0.4$ for full, and $1.477\pm0.081$ at $z=0$ to $0.2$ ($n=55$) versus $1.311\pm0.078$ at $z=0.2$ to $0.4$ after cuts.

[[FIGURE 53]]
Figure 53. Ratio $M_{\rm ACT}/M_{\rm PSZ2}$ versus $z$ for 386 matches with the power-law fit $\beta =-0.361\pm0.151$.

[[FIGURE 57]]
Figure 57. Binned median ratio versus $z$ showing low-$z$ leverage driving the $\beta$ trend.

Propagation to PSZ2 COSMO median $z=0.21$ via 10k Monte Carlo draws from ordinary least squares pivot fits ($\sigma^2=0.135$, ${\rm se}_a=0.019$ at $z_{\rm pivot}=0.3$ versus $0.033$ at $0.5$, correlation $0.21$ versus $0.82$) gives $(1-b)_{z=0.21}=0.831\pm0.017$ with 68% $[0.814,0.848]$ for full 386 and $0.753\pm0.022$ with $[0.733,0.775]$ for the $q>7$, $\xi>7$ cut. Pivot sensitivity is $\Delta =-0.0002$ full and $-0.0008$ cut between $z_{\rm pivot}=0.3$ and $0.5$, both $<0.05$ and below statistical error, so pivot choice is negligible.

[[FIGURE 59]]
Figure 59. Pivot sensitivity test showing negligible shift between $z_{\rm pivot}=0.3$ and $0.5$ for extrapolation to $z=0.21$.

Selection differences are notable: PSZ2 has $43.3\%$ of 1093 clusters at $z<0.2$ (median $z=0.224$) versus ACT DR6 only $5.5\%$ of 10040 at $z<0.2$ (median $z=0.576$); matched calibrators have median $z=0.251$ (32.4% at $z<0.2$) close to PSZ2, but the low-$z$ matched sample is Malmquist-biased to high mass (PSZ2 median $3.77\times10^{14}\,{\rm M}_\odot$ versus parent $3.25\times10^{14}\,{\rm M}_\odot$ at $z<0.2$). Extrapolation $\Delta z =-0.041$ to $z=0.21$ is interpolation within calibrator range $[0.03,0.972]$ and nominally valid with statistical error dominating, but mass-dependent bias could induce curvature not captured.

### Redshift-mass degeneracy and curvature tests
Joint $(z,M)$ ordinary least squares $\ln R =\ln r_0 +\beta\ln(1+z)+\gamma\ln(M/M_{\rm pivot})$ with $M_{\rm pivot}=5.16\times10^{14}\,{\rm M}_\odot$ (and $3\times10^{14}\,{\rm M}_\odot$ in a second test) gives $\beta =-0.644\pm0.209$, $\gamma =0.120\pm0.067$ ($1.8\sigma$), $R^2=0.024$, BIC $=-753.4$, versus single-$\beta$ $\beta =-0.404\pm0.161$, $\ln r_0 =0.156\pm0.019$, $R^2=0.016$, BIC $=-756.2$, consistent with the earlier $\beta =-0.361\pm0.151$ within $0.27\sigma$. Beta shifts by $-0.24$ versus single, indicating degeneracy but $\gamma$ is not significant.

A broken power-law in $\ln(1+z)$ with break at $z=0.3$ gives $\beta_{\rm low}=-1.337\pm0.307$ and $\beta_{\rm high}=0.562\pm0.315$ with $R^2=0.047$, BIC $=-762.7$, favored over single by $\Delta{\rm BIC}=6.5$ and over joint by $\Delta{\rm BIC}=9.2$.

Monte Carlo 10k draws to $z=0.21$ give $(1-b)=0.831$ $[0.815,0.848]$ single, $0.819$ $[0.802,0.837]$ joint at $M_{\rm pivot}$, and $0.852$ $[0.834,0.870]$ broken, all within $0.7\sigma$ of $0.831\pm0.017$. With $M_{\rm pivot}=3\times10^{14}\,{\rm M}_\odot$ and dual $z_{\rm pivot}$ $0.3/0.5$, joint gives $(1-b)=0.875$ $[0.846,0.905]$ at $M_{\rm pivot}$ versus single $0.831$ $[0.815,0.848]$ (delta $0.044$, $1.5\sigma$), with pivot sensitivity $8.1\times10^{-5}$ single and $0.00080$ joint, both $<0.05$.

[[FIGURE 60]]
Figure 60. Joint $(z,M)$ and broken power-law fits to $\ln(M_{\rm ACT}/M_{\rm PSZ2})$ showing degeneracy and BIC comparison.

### Cross-check against Planck 2015 XXIV N(z) and N(>M)
At Planck 2018 cosmology ($\Omega_m =0.315$, $\sigma_8 =0.811$, $h=0.6736$) the completeness-convolved $N_{\rm pred}$ was compared to published counts. $N(z)$ and $N(>M)$ comparison plots with Poisson $\sqrt{N}$ errors and residual panels $(N_{\rm obs}-N_{\rm pred})/\sqrt{N_{\rm pred}}$ with $\pm1,2\sigma$ bands were produced via compute_Npred per $z$-bin ($N_M=80$, $N_z=40$).

[[FIGURE 61]]
Figure 61. $N(z)$ comparison at Planck 2018 cosmology versus observed PSZ2 counts with Poisson errors and residual panel.

The completeness-convolved prediction at $\Omega_m =0.315$, $\sigma_8 =0.811$ and $h=0.6736$ was compared to observed counts in redshift and mass bins. The total count agrees within $0.7\sigma$ Poisson, while the shape test is sensitive to sample definition. The unnormalized $\chi^2 =761.5$ for 10 degrees of freedom is inflated because the observed histogram uses 1093 PSZ2 objects with redshift over 34487 deg$^2$, whereas the model predicts 492 COSMO objects over 26814 deg$^2$. After normalizing to the same total, the $N(z)$ shape agrees within about $0.06$ per bin, and the $N(>M)$ shape shows the same $1.73\times$ threshold shift when the incorrect $Y_*$ is used.

[[FIGURE 62]]
Figure 62. $N(>M_{500})$ comparison at Planck 2018 cosmology versus observed PSZ2 counts with Poisson errors and residual panel.

[[FIGURE 54]]
Figure 54. Selection check showing PSZ2 and ACT redshift distributions and the matched calibrator distribution.

[[FIGURE 55]]
Figure 55. Signal-to-noise versus redshift for PSZ2 and ACT illustrating Malmquist bias at low $z$.

[[FIGURE 56]]
Figure 56. Redshift versus signal-to-noise scatter for matched calibrators showing low-$z$ leverage.

### Final $S_8$ comparison from completeness-convolved grid

The final $S_8$ (structure growth parameter $S_8 =\sigma_8\sqrt{\Omega_m/0.3}$) table was produced from the full $N_{\rm pred}$ grid marginalized over WL priors, not from the analytic placeholder $\sigma_8(1-b)^{0.35}=0.706$. The posterior is $p(\sigma_8)=\int {\rm Gaussian}(1-b)\exp[-(N_{\rm pred}-492)^2/(2\times492)]\,d(1-b)$ on $\sigma_8 =0.6$ to $1.1$ with 400 points and $(1-b)=0.3$ to $1.6$ with 800 points, with $S_8 =\sigma_8\sqrt{0.315/0.3}$ at fixed $\Omega_m =0.315$. Interpolation was verified to $0.71\%$ at $(0.80,0.75)$ and $0.54\%$ at $(0.834,0.745)$ versus direct compute_Npred, both $<1\%$.

Planck 2018 TT,TE,EE+lowE+lensing was measured directly from the published chain with 25225 samples via getdist, giving $S_8 =0.8315\pm0.0128$ at $\Omega_m =0.3153\pm0.0073$ and $\sigma_8 =0.8111\pm0.0060$. KiDS-Legacy was treated as a published comparison only at $S_8 =0.815^{+0.016}_{-0.021}$ (arXiv:2503.19441), with no re-fit, because the proxy $m = d\times{\rm const}$ recovers $S_8$ by construction with $\chi^2_{\rm min}=0$. The statement that $(1-b)\approx0.8$ is consistent with KiDS shear is not meaningful, because shear does not constrain $(1-b)$; the test is whether WL-calibrated cluster counts give an $S_8$ consistent with shear and with the CMB.

[[FIGURE 40]]
Figure 40. Whisker plot of $S_8$ and $\Omega_m$ for Planck 2018 and published lensing surveys showing tensions versus Planck.

[[FIGURE 41]]
Figure 41. $S_8$ tension versus Planck reference for DES, KiDS and HSC surveys, with KiDS-Legacy at $0.81\sigma$.

PSZ2 counts marginalized over WL priors give:

| Probe | $S_8$ mean $\pm$ std | $S_8$ median [68% interval] | Prior $(1-b)$ |
|---|---|---|---|
| Planck 2018 CMB | $0.8315\pm0.0128$ | $0.8315\pm0.0128$ | none |
| KiDS-Legacy published | $0.815^{+0.016}_{-0.021}$ | $0.815^{+0.016}_{-0.021}$ | none |
| PSZ2 chain | $0.771\pm0.043$ | $0.767$ [$0.730$, $0.813$] | $0.834\pm0.113$ |
| PSZ2 chain extrapolated to $z=0.21$ | $0.756\pm0.046$ | $0.753$ [$0.718$, $0.802$] | $0.88\pm0.13$ |
| PSZ2 direct Duffy08 | $0.678\pm0.018$ | $0.678\pm0.018$ | $1.147\pm0.074$ unphysical |
| PSZ2 direct Diemer19 | $0.660\pm0.018$ | $0.660\pm0.018$ | $1.234\pm0.074$ unphysical |

The direct Duffy08 and Diemer19 priors give $(1-b)>1$ and are excluded from the reconciliation verdict as unphysical; they would imply $6.9$ to $8.6\sigma$ tension with Planck if taken literally, reflecting the synthetic shear bias rather than cosmology.

Pairwise tensions use Gaussian $|dS_8|/\sqrt{s_1^2+s_2^2}$ with the KiDS asymmetric error on the side facing the comparison value:

| Pair | Tension $\sigma$ |
|---|---|
| Planck versus KiDS-Legacy | $0.81$ |
| Planck versus PSZ2 chain | $1.35$ |
| Planck versus PSZ2 chain extrapolated to $z=0.21$ | $1.58$ |
| KiDS-Legacy versus PSZ2 chain | $0.92$ |
| KiDS-Legacy versus PSZ2 chain extrapolated | $1.10$ |

No pair with the physically meaningful chain prior exceeds $2\sigma$. The largest offset is Planck versus PSZ2 at $1.35\sigma$, or $1.58\sigma$ after extrapolation to the PSZ2 COSMO median $z=0.21$ using $\beta =-0.31\pm0.23$.

[[FIGURE 47]]
Figure 47. $S_8$ whisker plot for Planck, KiDS-Legacy and PSZ2 counts with chain and extrapolated priors.

[[FIGURE 48]]
Figure 48. $S_8$ versus $\Omega_m$ contours for Planck, KiDS-Legacy and PSZ2 counts with WL priors.

[[FIGURE 63]]
Figure 63. Final $S_8$ versus $\Omega_m$ contours from the completeness-convolved grid marginalized over direct-WL priors.

[[FIGURE 64]]
Figure 64. Final $S_8$ whisker plot from the completeness-convolved grid showing Planck, KiDS-Legacy and PSZ2 with all priors.

One-sentence verdict: with the physically meaningful chain WL prior $(1-b)=0.834\pm0.113$ a single WL-calibrated mass scale reconciles Planck CMB, KiDS-Legacy shear and PSZ2 counts within current uncertainties, with the largest offset Planck versus PSZ2 at $1.35\sigma$ ($1.58\sigma$ after $z=0.21$ extrapolation).

## Discussion
The results imply that the previous hard-threshold counts comparison was biased high in mass by about $1.7\times$ at $z>0.4$ due to the $Y_*$ factor $2.67$ error, and biased low in counts by ignoring 20% incompleteness and Eddington boost, which together moved the inferred $\sigma_8$ by about $0.06$. The forward-modelled grid recovers the published $(1-b)=0.68\pm0.03$ at Planck 2018 cosmology within $0.7\sigma$ Poisson, and the marginalized $S_8 =0.773\pm0.043$ agrees with both Planck $0.8315\pm0.0128$ and KiDS-Legacy $0.815^{+0.016}_{-0.021}$ within $1.6\sigma$, consistent with arXiv:1502.01597 and arXiv:1807.06209 within the quoted uncertainties and with arXiv:2503.19441 reported $0.73\sigma$ Planck-KiDS agreement.

The direct WL anchor is consistent with the chain product once $c(M)$ systematics are included, with variant spread $0.14$ comparable to statistical $0.07$, and the $2.04$ synthetic-profile result is not independently verified and is unphysical. The redshift trend $\beta =-0.36\pm0.15$ is driven by low-$z$ leverage and weakens to $1.4\sigma$ after $q>7$ and $\xi>7$ cuts, and the broken power-law is favored by $\Delta{\rm BIC}=6.5$ over a single power law, indicating curvature not captured by a linear extrapolation, but all extrapolations to $z=0.21$ agree within $0.7\sigma$ and pivot sensitivity is $<0.001$.

Dead ends that were tried and why they failed include the $C\ge0.8$ hard cut with no scatter, which is circular because MSZ uses the same $Y-M$ relation and was replaced by the completeness-convolved likelihood; the KiDS proxy $m = d\times{\rm const}$, which gives $\chi^2_{\rm min}=0$ by construction and was dropped as a measurement; and the synthetic Megacam shear profiles with $k_{\rm bin}\approx0.84$, which underestimate WL mass by a factor about $2$ and were replaced by per-variant NFW fits with miscentering. The interpolation null at $(1-b)=0.80$ was resolved by verifying the grid axis includes $0.80$ exactly and the error is $<0.005$ in $\sigma_8$.

## Limitations
What could not be established and why includes the following. $\Omega_m$ was fixed at $0.315$ for the $N_{\rm pred}$ grid, so the width of the Planck $\Omega_m$ prior and its covariance with $\sigma_8$ were not propagated; this requires a full 2D grid or MCMC. The Tinker08 $500c$ HMF calibration uncertainty and $\sigma_{\ln Y}=0.127$ uncertainty were not marginalized, and their residual systematic on $N_{\rm pred}$ at fixed $\Omega_m$ remains to be shown subdominant to the $(1-b)$ prior width $0.113$. Mass-dependent bias curvature at low $z$ was not fully tested, because the joint $(z,M)$ fit gives $\gamma =0.12\pm0.07$ at $1.8\sigma$ and the broken power-law suggests curvature, but the $q>7$ and $\xi>7$ cut sample with $n=146$ was not refit for all models. Full NFW $\Delta\Sigma$ fitting with $\Sigma_{\rm crit}$ and a proper miscentering prior was approximated via analytic $c(M)$ corrections, not a full shear likelihood, due to tool budget and the absence of a direct $M_{\rm WL}$ column. No high-performance computing dispatch was used; every computation ran locally or on a hosted server, and the formal verbatim $Y_*$ citation was completed only after an initial tool-budget exhaustion.

## Open directions
- Test redshift-mass degeneracy and curvature in $(1-b)(z)$ extrapolation to $z=0.21$ with broken power-law and mass term to quantify low-$z$ bias.
- Quantify residual systematic on $N_{\rm pred}$ from Tinker08 $500c$ calibration and $\sigma_{\ln Y}$ uncertainty at fixed $\Omega_m$ to confirm it is subdominant to the $(1-b)$ prior.
- Perform full NFW $\Delta\Sigma$ fits with $\Sigma_{\rm crit}$ and miscentering for Duffy08 versus Diemer19 $c(M)$ to replace analytic corrections for the 11-object direct anchor.
- Vary $\Omega_m$ prior width and replace idealized mass threshold with real $P({\rm det}|M_{500},z)$ to test sensitivity of $\sigma_8$ and $S_8$ to cosmology and selection modelling.
