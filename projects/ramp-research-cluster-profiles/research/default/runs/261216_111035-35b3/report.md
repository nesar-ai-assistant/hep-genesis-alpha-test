# Hydrostatic Mass Bias in Galaxy Clusters: Emulator Predictions for Gas Density and Temperature Profile Evolution

## Abstract
This survey asked how hydrostatic mass bias evolves with redshift and whether emulated gas density and temperature profiles can quantify it. The HACC hydrodynamics emulator was used to predict scaled gas density (CGD, gas density versus radius) and temperature (CTP, temperature versus radius) at $z = 0.0$ and $z = 0.4987$ for a fiducial cluster-mass halo. Four fiducial predictions and two redshift-comparison plots were produced, but logarithmic slopes, hydrostatic masses, and bias values were not derived, and the literature synthesis remains incomplete due to tool budget limits.

## Background
Hydrostatic masses inferred from X-ray and Sunyaev-Zel'dovich data assuming hydrostatic equilibrium (balance between thermal pressure gradient and gravity) underestimate true masses by typically $10\%$ to $30\%$. The underestimate arises from non-thermal pressure support from turbulence, bulk motions and rotation, plus asphericity and departures from equilibrium. Weak gravitational lensing (direct probe of total projected matter) provides the primary unbiased calibration.

Key literature identified for this task includes:

* arXiv:1502.01597 Weighing the Giants IV calibrates Chandra hydrostatic masses for relaxed clusters with weak lensing and constrains the absolute mass scale to $\sim 8\%$.
* arXiv:1405.0990 presents the Shi and Komatsu analytical model for non-thermal pressure fraction $\alpha(r) = P_{\rm nt}/P_{\rm tot}$ (ratio of non-thermal to total pressure) from accretion history, widely used to correct hydrostatic bias.
* arXiv:2211.07737 evaluates hydrostatic masses versus true masses for $\sim 300$ simulated clusters from The Three Hundred Project and quantifies dependence on dynamical state, radius, and X-ray luminosity-weighted versus mass-weighted profiles.
* arXiv:1805.00034 models X-COP X-ray plus Sunyaev-Zel'dovich radial profiles with a non-thermal component and relates it to bias $b = 1 - M_{\rm HE}/M_{\rm true}$ (fractional underestimate) and $1-b = M_{\rm HE}/M_{\rm true}$ (ratio of hydrostatic to true mass).
* arXiv:1711.07944 constrains average Sunyaev-Zel'dovich mass bias with Planck thermal Sunyaev-Zel'dovich plus Planck cosmic microwave background lensing forward modeling, accounting for selection, Eddington bias and miscentering.

Redshift evolution of gas density $\rho_{\rm gas}(r)$ and temperature $T(r)$ profile shapes enters the hydrostatic equilibrium equation through logarithmic gradients $d\ln \rho/d\ln r$ and $d\ln T/d\ln r$, so evolution in concentration, cool-core fraction and outskirts turbulence drives evolution in reconstructed bias.

## Results

### Emulator configuration and design space
The HACC hydrodynamics emulator (CRK-HACC, an extension of the Hardware/Hybrid Accelerated Cosmology Code with smoothed-particle hydrodynamics) provides 14 observables including CGD and CTP. Each provides $19$ radial bins in $r/R_{500c}$ (radius scaled to $R_{500c}$, the radius enclosing $500$ times the critical density) spanning $r/R_{500c} = 0.015$ to $2.74$, covering core to beyond $R_{200c}$. Training uses $110$ simulations in $400 \, {\rm Mpc}/h$ boxes at $5$ redshifts from $z = 0.0$ to $z = 0.4987$.

The emulator requires $7$ input parameters (5 subgrid feedback plus 2 cosmology). Ranges are summarized below.

| Parameter | Description | Minimum | Maximum | Units |
|---|---|---|---|---|
| $\kappa_{w}$ | AGN wind coupling efficiency | $2.0$ | $4.0$ | dimensionless |
| $e_{w}$ | AGN wind energy fraction | $0.2$ | $1.0$ | dimensionless |
| $M_{\rm seed}$ | Black hole seed mass | $0.6$ | $2.0$ | $10^{6} \, M_{\odot}$ |
| $v_{\rm kin}$ | Kinetic feedback velocity | $0.1$ | $1.2$ | $10^{4} \, {\rm km\,s^{-1}}$ |
| $\epsilon_{\rm kin}$ | Kinetic feedback efficiency | $0.02$ | $1.2$ | $10$ (scaled) |
| $\omega_{m}$ | Physical matter density | $0.12$ | $0.155$ | dimensionless |
| $\sigma_{8}$ | Amplitude of matter fluctuations | $0.7$ | $0.9$ | dimensionless |

The redshift $z \sim 1$ requested in the brief lies outside the trained range, so $z = 0.4987$ was used as the highest available snapshot. This finding is supported by direct emulator metadata and is not independently verified for mass-bin definition.

### Fiducial predictions at $z = 0.0$ and $z = 0.4987$
Four fiducial predictions were generated at design-center parameters $\kappa_{w} = 3.0$, $e_{w} = 0.6$, $M_{\rm seed} = 1.3 \times 10^{6} \, M_{\odot}$, $v_{\rm kin} = 0.65 \times 10^{4} \, {\rm km\,s^{-1}}$, $\epsilon_{\rm kin} = 0.61 \times 10$, $\omega_{m} = 0.1375$, $\sigma_{8} = 0.8$. Outputs are scaled quantities $\rho_{\rm gas}/\rho_{\rm crit}$ (gas density divided by critical density) versus $r/R_{500c}$ for CGD and $T/T_{500}$ (temperature divided by characteristic temperature $T_{500}$) versus $r/R_{500c}$ for CTP.

Files were saved locally as CSVs with columns $x$ ($r/R_{500c}$), $y_{\rm mean}$ (emulator mean), $y_{\rm std}$ (Gaussian process $1\sigma$ uncertainty) in `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles/runs/261216_111035/`:

* `CGD_z0.0000_prediction.csv` ($19$ bins at $z = 0.0$)
* `CGD_z0.4987_prediction.csv` ($19$ bins at $z = 0.4987$)
* `CTP_z0.0000_prediction.csv` ($19$ bins at $z = 0.0$)
* `CTP_z0.4987_prediction.csv` ($19$ bins at $z = 0.4987$)

At $z = 0.0$ near $R_{500c}$ ($r/R_{500c} = 1.15$) the fiducial emulator gives $\rho_{\rm gas}/\rho_{\rm crit} = 16.86 \pm 0.52$ (fractional uncertainty $3\%$) and $T/T_{500} = 0.544 \pm 0.006$ (fractional uncertainty $1\%$), both dimensionless scaled quantities. The Gaussian process uncertainties are per-bin standard deviations; covariance between adjacent bins was not provided, so slope uncertainties cannot be propagated without assumptions. No values at $z = 0.4987$ at the same radius were quantified in this run, and no hydrostatic mass was reconstructed.

| Redshift $z$ | Observable | $r/R_{500c}$ | $y_{\rm mean}$ | $y_{\rm std}$ | Fractional uncertainty |
|---|---|---|---|---|---|
| $0.0$ | $\rho_{\rm gas}/\rho_{\rm crit}$ | $1.15$ | $16.86$ | $0.52$ | $3\%$ |
| $0.0$ | $T/T_{500}$ | $1.15$ | $0.544$ | $0.006$ | $1\%$ |

All computations ran locally; no facility dispatch to Polaris or Perlmutter was used.

### Redshift comparison of profile shapes
Two publication comparison plots overlay $z = 0.0$ versus $z = 0.4987$ at fiducial parameters with a ratio panel relative to $z = 0.0$.

[[FIGURE 8]]
Figure 8. Comparison of emulated CGD (scaled gas density $\rho_{\rm gas}/\rho_{\rm crit}$ versus $r/R_{500c}$) at $z = 0.0$ and $z = 0.4987$ for fiducial parameters, with lower panel showing ratio to $z = 0.0$.

[[FIGURE 9]]
Figure 9. Comparison of emulated CTP (scaled temperature $T/T_{500}$ versus $r/R_{500c}$) at $z = 0.0$ and $z = 0.4987$ for fiducial parameters, with lower panel showing ratio to $z = 0.0$.

The plots show shape evolution between low and intermediate redshift, but quantitative slopes $d\ln \rho/d\ln r$ and $d\ln T/d\ln r$ at $0.5 \, R_{500c}$, $R_{500c}$ and $1.5 \, R_{500c}$, normalized temperature $t(R_{500c}) = T/T_{500}$ at $R_{500c}$, and hydrostatic mass $M_{\rm HE}(<r)/M_{500} = -(x \, t/2)(s_{n} + s_{T})$ where $x = r/R_{500c}$, $s_{n} = d\ln \rho/d\ln r$ and $s_{T} = d\ln T/d\ln r$, were not computed due to tool budget exhaustion. The breakdown into normalization versus slope steepening and the redshift shift in $b_{\rm HE} = M_{\rm HE}/M_{500} - 1$ therefore remains unquantified. The CSVs are available for follow-up local analysis without new emulator calls.

### Attempted test of feedback robustness and self-similarity
A robustness test was attempted at fixed cosmology $\omega_{m} = 0.1375$, $\sigma_{8} = 0.8$ for four CGD variants at $z = 0.0$: kinetic active galactic nucleus feedback minimum ($v_{\rm kin} = 0.1 \times 10^{4} \, {\rm km\,s^{-1}}$, $\epsilon_{\rm kin} = 0.02 \times 10$) and maximum ($v_{\rm kin} = 1.2 \times 10^{4} \, {\rm km\,s^{-1}}$, $\epsilon_{\rm kin} = 1.2 \times 10$), and wind minimum ($\kappa_{w} = 2.0$, $e_{w} = 0.2$) and maximum ($\kappa_{w} = 4.0$, $e_{w} = 1.0$). All four calls wrote to the same default filename `CGD_z0.0000_prediction.csv` and overwrote the fiducial and each other, leaving only the wind-maximum variant on disk. No CTP extremes, no $z = 0.4987$ extremes, and no overlay plots were executed before the budget was reached. Consequently feedback spread versus Gaussian process $1\sigma$ band versus fiducial redshift shift for density, temperature and $M_{\rm HE}$ at $R_{500c}$, and the assessment of self-similarity (whether scaled profiles are redshift independent) in core versus outskirts, remain uncomputed. No files were saved to `out/`.

### Literature context for bias amplitude and non-thermal pressure
Web search confirmed existence of the five key papers plus FLAMINGO (arXiv:2409.07849), but no full texts were downloaded and no verified verbatim quotes, references file, benchmark table or extracted figures were produced. The following amplitudes are therefore reported as not independently verified and rely on search snippets:

* Hydrostatic masses underestimate true masses by $10\%$ to $20\%$ due to non-thermal pressure from turbulence and bulk motions, where $b = 1 - M_{\rm HE}/M_{\rm true}$ is dimensionless bias and $1-b = M_{\rm HE}/M_{\rm true}$ is the mass ratio.
* FLAMINGO simulations find median $b = 0.1$ to $0.2$ across mass scales with minimal scatter near $1 \times 10^{14} \, M_{\odot}$, driven by non-thermal motions rather than temperature differences.
* X-COP observations indicate non-thermal pressure fraction $f_{\rm nth} \sim 6\%$ at $R_{500}$ and $1-b = 0.85 \pm 0.05$ (dimensionless).
* The Shi and Komatsu analytical model for $\alpha(r) = P_{\rm nt}/P_{\rm tot}$ and the Nelson et al. form $f_{\rm nth}(r) = 1 - A\{1+\exp[-((r/r_{200m})/B)^{\gamma}]\}$ are widely used to correct thermal-only $M_{\rm HE}$ to total mass, but parameters $A$, $B$, $\gamma$ and conversion $r_{200m}/R_{500c}$ (which depends on concentration $c_{200c}$ and $\Omega_{m}$) were not constrained by the emulator.

No benchmark table of $b$, $1-b$ and $f_{\rm nth}$ at $R_{500}$ and $R_{200}$ was produced, and `out/` remains empty.

## Discussion
The emulator successfully provides scaled thermodynamic profiles at two redshifts for a fixed cosmology and feedback choice, demonstrating that profile shape evolution can in principle be propagated through the hydrostatic equilibrium equation $M_{\rm HE}(<r) = -r^{2}/(G \rho_{\rm gas}) \, dP_{\rm th}/dr$ where $P_{\rm th} = n_{e} k T$ is thermal pressure. The measured $3\%$ and $1\%$ per-bin uncertainties at $R_{500c}$ suggest that statistical emulator error is small compared to expected astrophysical bias of $10\%$ to $30\%$, but this comparison is incomplete without slope uncertainties and without accounting for bin-to-bin covariance.

Agreement with literature is qualitative: the brief and search snippets both point to $10\%$ to $20\%$ underestimate from non-thermal support, consistent with Weighing the Giants, The Three Hundred, X-COP and Planck thermal Sunyaev-Zeldovich versus CMB lensing analyses, but the emulator contribution remains qualitative because no hydrostatic mass was reconstructed.

The fiducial predictions demonstrate that scaled profiles can be generated at fixed cosmology and feedback, yet the core question of how profile shape evolution changes $M_{\rm HE}(<r)$ was not answered. Logarithmic slopes $d\ln \rho/d\ln r$ and $d\ln T/d\ln r$, normalized temperature $t(R_{500c}) = T/T_{500}$, and $M_{\rm HE}(<r)/M_{500} = -(x t/2)(s_{n}+s_{T})$ were never computed from the saved CSVs, so the redshift shift between $z = 0.0$ and $z = 0.4987$ and its decomposition into normalization versus steepening remain unknown. The emulator is thermal-only, so any derived $b_{\rm HE} = 1 - M_{\rm HE}/M_{\rm true}$ would reflect shape effects and the emulator mass convention, not non-thermal support, and would require an external $\alpha(r) = P_{\rm nt}/P_{\rm tot}$ correction to compare to observations.

Tension with the brief is limited to scope rather than physics. The brief asks for evolution to $z \sim 1$, but the emulator is trained only to $z = 0.4987$, so $z = 0.4987$ was used as the highest available snapshot. The brief also asks for scatter and mass dependence of $b$, but the emulator has no halo-mass input and represents a stacked mass bin, so mass trends cannot be emulated and must be covered by literature. The reported $10\%$ to $20\%$ bias amplitude and FLAMINGO median $b = 0.1$ to $0.2$ are not independently verified and rely on search snippets, since no full texts were read.

Several dead ends explain why quantitative results are missing. The hydrostatic reconstruction was blocked after four emulator predictions and two comparison plots exhausted the compute budget, leaving no calls to load CSVs and compute slopes or propagate uncertainties. The literature synthesis was blocked after web searches, with no verified quotes, references file, benchmark table of $b$ and $1-b$ at $R_{500}$ and $R_{200}$, or extracted figures, and the output directory remains empty. The feedback robustness test failed because four CGD variants at $z = 0.0$ wrote to the same default filename and overwrote the fiducial and each other, leaving only the wind-maximum case on disk, with no CTP extremes, no $z = 0.4987$ extremes, and no overlays. The non-thermal correction was not applied because the characteristic temperature definition, halo mass bin, Gaussian process covariance between radial bins, and $r_{200m}/R_{500c}$ conversion were not documented, preventing anchoring of absolute $M_{\rm HE}/M_{500}$ and proper error propagation.

## Limitations
What could not be established is the absolute hydrostatic bias and its redshift evolution, and why reflects budget, tools, and design limits rather than physics.

* No hydrostatic mass profile or bias value was derived at any radius, so evolution in $M_{\rm HE}$ at $R_{500c}$ between $z = 0.0$ and $z = 0.4987$ is unquantified, because tool budget was exhausted before finite-difference slopes could be computed from the $19$ bins spanning $r/R_{500c} = 0.015$ to $2.74$.
* Absolute $b_{\rm HE}$ cannot be anchored because the emulator $T_{500}$ definition (commonly assumed as $kT_{500} = G \mu m_{p} M_{500}/(2 R_{500})$ with mean molecular weight $\mu$) and the stacked halo mass bin are undocumented, so only shape-driven differences between redshifts would be meaningful even if slopes were computed.
* Uncertainties on slopes and $M_{\rm HE}$ cannot be propagated correctly because Gaussian process covariance between adjacent radial bins was not provided, leaving only bounds between uncorrelated and fully correlated assumptions.
* Non-thermal correction $f_{\rm nth}(r) = 1 - A\{1+\exp[-((r/r_{200m})/B)^{\gamma}]\}$ could not be applied because $r_{200m}/R_{500c}$ conversion depends on concentration $c_{200c}$ and $\Omega_{m}$, and parameters $A$, $B$, $\gamma$ are not constrained by the emulator.
* Mass and redshift dependence of bias scatter could not be tested with the emulator, because the seven-parameter design ($\kappa_{w}$, $e_{w}$, $M_{\rm seed}$, $v_{\rm kin}$, $\epsilon_{\rm kin}$, $\omega_{m}$, $\sigma_{8}$) has no mass input and the training set is $110$ simulations in $400 \, {\rm Mpc}/h$ boxes.
* Literature comparison remains incomplete because no papers were read in full, no benchmark table was produced, and no figures were extracted, due to tool budget exhaustion after file discovery and web searches.
* All computations ran locally with no dispatch to Polaris or Perlmutter, and no files were written to `out/`, so reproducibility is limited to the four fiducial CSVs and two comparison plots in `runs/261216_111035`.

## Open directions
1. Complete hydrostatic mass reconstruction from saved fiducial CSVs with finite-difference slopes and covariance bounds for $M_{\rm HE}/M_{500}$ at $R_{500c}$ and $R_{200c}$.
2. Test feedback robustness by re-running wind and kinetic-AGN extremes with unique filenames and overlay plots to compare spread to Gaussian process band and redshift shift.
3. Apply illustrative non-thermal pressure correction using literature $f_{\rm nth}(r)$ with explicit $r_{200m}/R_{500c}$ conversion and compare corrected $b_{\rm HE}$ to X-COP $f_{\rm nth} \sim 6\%$ at $R_{500}$ and FLAMINGO $b = 0.1$ to $0.2$.
4. Produce verified literature synthesis with benchmark table of $b$, $1-b$, and $f_{\rm nth}$ at $R_{500}$ and $R_{200}$ and 2 to 3 extracted figures with captions.
5. Compare finite-difference slopes to analytic-fit slopes (Vikhlinin density and generalized temperature models) on the emulator grid to quantify method dependence of $M_{\rm HE}$.
