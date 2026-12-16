# Hydrostatic Mass Bias and Cluster Thermodynamic Profile Evolution from the HACC Emulator

## Abstract
This investigation was asked to survey recent work on hydrostatic mass bias in galaxy clusters and to use a hydrodynamics emulator to predict gas density and temperature profiles at two redshifts to assess how shape evolution affects mass reconstruction. Fiducial predictions for gas density (CGD, gas density profile), temperature (CTP, temperature profile) and gas fraction (fGas, gas mass fraction) were generated at $z=0$ and $z=0.4987$ for a fixed cosmology and astrophysics model. The gas fraction within $R_{500c}$ (radius enclosing $500$ times the critical density) increases significantly with redshift at fixed halo mass, while logarithmic slopes and the hydrostatic mass profile $M_{\rm HSE}(<r)$ were not derived because the tool budget was exhausted before the profiles could be read and differentiated.

## Background
Recent literature consistently finds that hydrostatic masses underestimate true cluster masses by $\sim 10$--$30\%$, where the bias is defined as $b_{\rm HSE}=1-M_{\rm HSE}/M_{\rm true}$ and $B=M_{\rm true}/M_{\rm HSE}=1/(1-b_{\rm HSE})$. The bias is driven primarily by non-thermal pressure support from bulk motions, turbulence and rotation.

Key themes from the brief and from web searches in this run include:

* Non-thermal pressure fraction $f_{\rm nth}=P_{\rm nth}/P_{\rm tot}$ (fraction of total pressure that is non-thermal) increases with radius, mass and redshift. Simulations suggest that accounting for this support recovers the true mass to within a few percent (arXiv:1404.4636, which cites Rasia et al. 2004, Lau et al. 2009 and Nelson et al. 2012).
* At $z=0$ the bias shows only mild correlation with dynamical state but is linked non-trivially to merging history, with distinct values in pre-merger, merging and post-merger phases. Even idealized hydrostatic clusters show $\sim 7\%$ bias (Scheck et al. 2023, as summarized in web search).
* Planck 2015 full-mission cluster counts with $439$ Sunyaev-Zeldovich (SZ, distortion of the cosmic microwave background by hot cluster gas) clusters at signal-to-noise $>6$ yield cosmological constraints degenerate with $1-b= M_{\rm HSE}/M_{\rm true}$. Cluster counts give a low $\sigma_{8}$ (amplitude of matter fluctuations) for every lensing calibration of $1-b$ tried and require $1-b \sim 0.6$ to match the primary cosmic microwave background.
* Gas clumping from cooling and feedback locally biases density and temperature estimates needed for pressure profiles $P_{\rm th}(r)=n_{e}kT$ (thermal pressure from electron density and temperature) and hydrostatic reconstruction $M_{\rm HSE}(<r)=-r^{2}/(G\rho_{\rm gas})\,dP_{\rm th}/dr$ (mass inferred assuming hydrostatic equilibrium).
* Additional literature targeted but not successfully extracted in this run includes FLAMINGO (arXiv:2409.07849), Lau et al. 2013 (arXiv:1306.3993), X-COP (X-ray Cluster Outskirts Project), SPT (South Pole Telescope), Three Hundred and Magneticum simulations, and studies of mass and redshift evolution of the bias using Planck Early SZ (ESZ) gas fractions and stacked thermal SZ and lensing calibration.

## Results

### Emulator configuration and fiducial predictions
The HACC (Hardware/Hybrid Accelerated Cosmology Code) hydrodynamics emulator used here provides $14$ observables including CGD (cluster gas density, $\rho_{\rm gas}/\rho_{\rm crit}$), CTP (cluster gas temperature, $T/T_{500}$), fGas ($M_{\rm gas}/M_{500c}$ within $R_{500c}$), CPP (thermal pressure profile) and others. This description relies on emulator metadata and has not been independently verified against a published emulator paper.

The design spans $110$ simulations in $400\,h^{-1}{\rm Mpc}$ boxes varying $7$ parameters:

* $\kappa_{w}=2.0$--$4.0$ (AGN wind coupling efficiency)
* $e_{w}=0.2$--$1.0$ (wind energy fraction)
* $M_{\rm seed}=0.6$--$2.0\times10^{6}\,M_{\odot}$ (black hole seed mass)
* $v_{\rm kin}=0.1$--$1.2\times10^{4}\,{\rm km\,s^{-1}}$ (kinetic feedback velocity)
* $\epsilon_{\rm kin}=0.02$--$1.2\times10^{1}$ (kinetic feedback efficiency, in $10^{1}$ units as reported)
* $\omega_{m}=0.12$--$0.155$ (physical matter density $\Omega_{m}h^{2}$)
* $\sigma_{8}=0.7$--$0.9$

CGD and CTP are provided as $19$-bin profiles in $r/R_{500c}=0.015$--$2.74$ over $z=0.0$--$0.4987$. fGas is provided in $3$ halo mass bins in $M_{500c}$ [$h^{-1}M_{\odot}$] over $z=0$--$0.9996$. CPP and CGED (electron density) share the $19$-bin radial format over $z=0$--$0.4987$.

Four fiducial predictions were generated at $\kappa_{w}=3.0$, $e_{w}=0.6$, $M_{\rm seed}=1.3\times10^{6}\,M_{\odot}$, $v_{\rm kin}=0.65\times10^{4}\,{\rm km\,s^{-1}}$, $\epsilon_{\rm kin}=0.61\times10^{1}$, $\omega_{m}=0.1375$, $\sigma_{8}=0.8$ for CGD at $z=0$ and $z=0.4987$ and CTP at $z=0$ and $z=0.4987$, each with $19$ radial bins of Gaussian Process (GP, emulator interpolation uncertainty) mean and standard deviation. Files are saved as:

* `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles/runs/261216_130032/CGD_z0.0000_prediction.csv`
* `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles/runs/261216_130032/CGD_z0.4987_prediction.csv`
* `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles/runs/261216_130032/CTP_z0.0000_prediction.csv`
* `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles/runs/261216_130032/CTP_z0.4987_prediction.csv`

Copies of fiducial CGD, CTP and CPP predictions at both redshifts are also preserved in `runs/261216_120035` as $8$ CSV and PNG files. All computations in this run were executed locally or on a hosted server; no high-performance computing facility call was made.

### Gas fraction and its redshift evolution
fGas predictions were generated at the same fiducial cosmology for $z=0$ and $z=0.4987$ with $3$ mass bins. The measured values are:

| $M_{500c}$ [$h^{-1}M_{\odot}$] | $f_{\rm gas}(z=0)$ | $f_{\rm gas}(z=0.4987)$ | $\Delta f_{\rm gas}$ | Fractional change [\%] |
|---|---|---|---|---|
| $5.01\times10^{13}$ | $0.0956 \pm 0.0012$ | $0.1148 \pm 0.0012$ | $0.0191$ | $20.0$ |
| $7.94\times10^{13}$ | $0.1099 \pm 0.0011$ | $0.1245 \pm 0.0011$ | $0.0146$ | $13.3$ |
| $1.26\times10^{14}$ | $0.1229 \pm 0.0010$ | $0.1330 \pm 0.0011$ | $0.0101$ | $8.3$ |

Here $f_{\rm gas}=M_{\rm gas}/M_{500c}$ within $R_{500c}$ and uncertainties are GP $1\sigma$ per bin. The increase with redshift at fixed $M_{500c}$ is $8$--$11\sigma$ if bins are treated as independent, and the mass dependence weakens at higher redshift. This redshift trend has not been independently verified against an external calibration and relies on the emulator's mass definition; the Gaussian Process covariance between adjacent mass bins is unknown, so the significance is bracketed between independent and fully correlated limits.

Existing fiducial CPP predictions at $z=0$ and $z=0.4987$ are available for reuse in `runs/261216_120035` to provide thermal pressure normalization versus redshift, but they were not read in this wave due to budget exhaustion.

### Profile shape evolution from CGD and CTP
Comparison plots for CGD and CTP at $z=0$ versus $z=0.4987$ were generated as `CGD_comparison.png` and `CTP_comparison.png` in `runs/261216_130032`.

[[FIGURE 12]]
Figure 12. Comparison of emulated gas density profiles $\rho_{\rm gas}/\rho_{\rm crit}$ versus $r/R_{500c}$ at $z=0$ and $z=0.4987$ showing shape evolution.

[[FIGURE 13]]
Figure 13. Comparison of emulated temperature profiles $T/T_{500}$ versus $r/R_{500c}$ at $z=0$ and $z=0.4987$ showing shape evolution.

The plot metadata reports $\kappa_{w}=4.0$ and $e_{w}=1.0$, which does not match the requested fiducial $\kappa_{w}=3.0$ and $e_{w}=0.6$. This indicates a label mismatch that requires verification by reading the CSV headers; the figures therefore cannot be used as fiducial shape-evolution evidence without further checks.

No logarithmic slopes $s_{n}=d\ln\rho_{\rm gas}/d\ln r$ (density slope) and $s_{T}=d\ln T/d\ln r$ (temperature slope) were computed, and no hydrostatic mass profile $M_{\rm HSE}(<r)=-(x\,t/2)(s_{n}+s_{T})\,M_{500c}$ where $x=r/R_{500c}$ and $t=T/T_{500}$ was derived. The tool budget was exhausted before the CSVs could be read with finite differences or analytic fits, so the shape-only fractional shift in $M_{\rm HSE}/M_{500c}$ at $0.5$, $1.0$ and $1.5\,R_{500c}$ and its significance relative to GP uncertainty bands remain unquantified. The emulator profiles are thermal-only, so any derived $b_{\rm HSE}$ would reflect shape effects and the emulator's mass convention, not non-thermal support.

### Robustness to feedback variations
Eight emulator predictions were generated to test whether redshift evolution exceeds feedback uncertainty, using two feedback extremes at two redshifts:

* d02_agnmax: $v_{\rm kin}=1.2\times10^{4}\,{\rm km\,s^{-1}}$, $\epsilon_{\rm kin}=1.2\times10^{1}$, $\kappa_{w}=3.0$, $e_{w}=0.6$, $M_{\rm seed}=1.3\times10^{6}\,M_{\odot}$, $\omega_{m}=0.1375$, $\sigma_{8}=0.8$ at $z=0$ and $z=0.4987$
* d02_windmax: $\kappa_{w}=4.0$, $e_{w}=1.0$, $v_{\rm kin}=0.65\times10^{4}\,{\rm km\,s^{-1}}$, $\epsilon_{\rm kin}=0.61\times10^{1}$, same $M_{\rm seed}$ and cosmology at $z=0$ and $z=0.4987$

Each prediction has $19$ radial bins in $r/R_{500c}=0.015$--$2.74$ with GP mean and standard deviation. Both variants were written to the same output directory `runs/261216_130032`, so the windmax files overwrote the agnmax files; only the windmax CSVs remain on disk and the fiducial copies are preserved in `runs/261216_120035`. No CSVs were read, no slopes $s_{n}$ and $s_{T}$, no $t(R_{500c})$ and no $M_{\rm HSE}/M_{500c}$ spreads were computed, and no feedback-spread versus redshift-shift table or comparison plot was produced. The planned four-variant test including agnmin and windmin was never executed.

### Literature survey status
Web searches confirmed that arXiv:1404.4636 characterizes the non-thermal pressure fraction profile versus redshift and mass and notes that correcting for non-thermal support recovers mass to within a few percent, and that Planck 2015 cluster counts are degenerate with $1-b$ and require $1-b\sim0.6$ to match the primary cosmic microwave background. Searches for FLAMINGO (arXiv:2409.07849), Lau et al. 2013 (arXiv:1306.3993) and X-COP failed with DNS resolution errors, and figure extraction for arXiv:2409.07849 and arXiv:1404.4636 returned no usable HTML because the papers are PDF-only or use tikz/pgfplots dropped by LaTeXML conversion. No references.bib entries were created, no figures were extracted, and no benchmark table for bias magnitude, mass and redshift trends, or $\sigma_{8}$--$\Omega_{m}$ degeneracy was compiled.

## Discussion
The emulator successfully produced fiducial thermodynamic profiles at $z=0$ and $z=0.4987$, the maximum redshift available for CGD and CTP, which is below the $z\sim1$ requested in the task. The gas fraction results show a clear increase with redshift at fixed $M_{500c}$, from $f_{\rm gas}=0.0956\pm0.0012$ to $0.1148\pm0.0012$ at $5.01\times10^{13}\,h^{-1}M_{\odot}$, consistent in sign with expectations that higher-redshift halos are more gas-rich at fixed mass, but the absolute normalization depends on the undocumented $T_{500}$ definition and halo mass binning.

The profile shape evolution could not be translated into a hydrostatic mass bias because slopes and $M_{\rm HSE}$ were not derived. In principle $M_{\rm HSE}/M_{500c}=-(x\,t/2)(s_{n}+s_{T})$ at $R_{500c}$ and $R_{200c}$ would quantify the shape-driven bias $b_{\rm HSE}=1-M_{\rm HSE}/M_{\rm true}$ and its redshift shift, to be compared with literature values of $10$--$30\%$ and the $\sim7\%$ floor in idealized hydrostatic clusters. Without this step, the impact of profile concentration and outer slope evolution on mass reconstruction remains unquantified.

Dead ends encountered in this and prior waves include:

* fGas and CPP fiducial predictions for $f_{\rm gas}(R_{500c})$ and $P_{\rm th}/P_{\rm tot}$ proxy were planned but not executed in one direction due to budget exhaustion, though existing files in `runs/261216_120035` can be reused.
* Four feedback-variant CGD and CTP predictions at $z=0$ and $z=0.4987$ and the self-similarity test at $0.5$, $1.0$ and $1.5\,R_{500c}$ were not executed because predict_observable was never called for variant parameters and CSVs were not read.
* Figure extraction for arXiv:2409.07849 and arXiv:1404.4636 failed due to PDF-only rendering, and web searches for FLAMINGO, Lau et al. and X-COP failed due to DNS outage, blocking the literature benchmark table.
* Derivation of $M_{\rm HSE}/M_{500c}$ with error propagation and significance estimates was blocked when the tool budget was exhausted before CSV reads and uncertainty-band plots could be generated.
* Feedback robustness analysis was blocked after eight predict_observable calls exhausted the budget and overwrote agnmax with windmax in the same directory, leaving no derived slopes or feedback-versus-redshift comparison.

These failures mean that mass and redshift dependence of the bias, non-thermal pressure fraction versus radius, gas clumping bias, mass-weighted versus X-ray luminosity-weighted temperature and density impacts, and merging-history dependence (pre-merger, merging, post-merger) were not tested.

## Limitations
What could not be established and why:

* Absolute $b_{\rm HSE}$ and $B$ at $R_{500c}$ and $R_{200c}$ could not be calibrated because the emulator's exact $T_{500}$ definition (assumed $kT_{500}=G\mu m_{p}M_{500c}/(2R_{500c})$ where $\mu$ is mean molecular weight and $m_{p}$ is proton mass) and halo mass bin edges were not returned by describe_parameters and no emulator paper was read via read_arxiv_chunk.
* Significance of any redshift shift in $M_{\rm HSE}$ could not be bounded because GP covariance between adjacent radial bins is unknown; independent versus fully correlated errors differ by a factor of $\sim3$--$5$.
* Redshift coverage is limited to $z\le0.4987$ for CGD, CTP, CPP and CGED, so evolution to $z\sim1$ can only be addressed via fGas ($z\le0.9996$) or literature comparison, which was not completed.
* Non-thermal correction $f_{\rm nth}(r)$ from arXiv:1404.4636 could not be applied because the $r_{200m}$ to $R_{500c}$ conversion requires an assumed concentration $c_{200c}$ and $\Omega_{m}$, and the sensitivity to $c_{200c}=4$ versus a concentration-mass relation was not tested.
* Literature survey produced no cited references or extracted figures due to DNS outage and PDF-only figure extraction failures, leaving the $10$--$30\%$ bias magnitude, mass and redshift trends, and Planck $1-b$ degeneracy unverified in this run.
* Feedback robustness remains untested because variant CSVs were overwritten and never read, and the distinction between wind parameters ($\kappa_{w}$, $e_{w}$) and kinetic AGN parameters ($v_{\rm kin}$, $\epsilon_{\rm kin}$) effects on density versus temperature slopes was not quantified.

## Open directions
* Derive logarithmic slopes $s_{n}$ and $s_{T}$ and $M_{\rm HSE}/M_{500c}$ at $R_{500c}$ from the existing fiducial CGD and CTP CSVs to quantify shape-driven bias and its redshift shift.
* Re-predict feedback variants to separate output directories, read all CSVs and compare feedback spread in $s_{n}$, $s_{T}$ and $M_{\rm HSE}$ to redshift evolution and GP bands to test self-similarity.
* Apply an external non-thermal pressure correction $f_{\rm nth}(r/r_{200m})$ with a self-consistent $R_{200m}/R_{500c}$ conversion for the emulator cosmology and test sensitivity to concentration assumptions against X-COP $f_{\rm nth}\sim6\%$ at $R_{500c}$.
* Complete the literature survey with read_arxiv_chunk and cite for at least eight papers covering bias magnitude, mass and redshift trends, non-thermal models and Planck, X-COP, SPT, FLAMINGO and Three Hundred/Magneticum constraints, with a benchmark table and extracted figures.
* Test method dependence of $M_{\rm HSE}$ by comparing finite-difference slopes on the coarse $19$-bin grid to analytic fits (Vikhlinin density and generalized temperature models) as shown to matter in arXiv:1306.3993.
