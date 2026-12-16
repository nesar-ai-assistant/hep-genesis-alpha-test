# Cluster Thermodynamic Profiles and Hydrostatic Bias: Emulator Validation Against the Universal Pressure Profile

## Abstract
This run continued prior work on cluster thermodynamic profiles and hydrostatic mass bias by testing the HACC hydrodynamics emulator against the Arnaud et al. universal pressure profile and against self-similar redshift scaling. Tool-provenanced predictions for normalized pressure $P/P_{500}$, gas density $\rho_{\rm gas}/\rho_{\rm crit}$, and temperature $T/T_{500}$ were generated at $z=0$ and $z=0.4987$ for fiducial feedback parameters. The emulator pressure exceeds the Arnaud10 universal pressure profile by $23\%$ to $40\%$ from $0.5$ to $1.5\,R_{500}$, which is highly significant relative to Gaussian Process interpolation error but comparable to observed intrinsic scatter. Gas density at $R_{500}$ changes by less than $6\%$ between $z=0$ and $z=0.4987$. Hydrostatic mass bias, non-thermal pressure corrections, and feedback-robustness quantification were not completed because the tool budget was exhausted before profile slopes could be computed.

## Background
Hydrostatic masses inferred from X-ray and Sunyaev-Zeldovich observations assuming equilibrium underestimate true masses by $10\%$ to $30\%$ because turbulent and bulk motions provide non-thermal pressure support. Weak-lensing calibrations from Weighing the Giants and X-COP find a typical hydrostatic-to-lensing mass ratio $(1-b) = 0.7$ to $0.8$, where $(1-b) = M_{\rm HSE}/M_{\rm true}$ and $b$ is the bias fraction.

The literature establishes four benchmarks used here. The universal pressure profile (UPP, a generalized Navarro-Frenk-White form for mean pressure after scaling by mass and redshift) was defined from the REXCESS sample in arXiv:1004.2487 and provides the baseline for testing self-similarity and bias corrections. Simulation calibration of non-thermal pressure support and its increase with radius and dynamical state was presented in arXiv:1308.6589, predicting bias of $20\%$ to $30\%$ at $R_{200}$ for unrelaxed systems. Direct X-ray plus Sunyaev-Zeldovich measurement of the non-thermal fraction at $R_{500}$ and $R_{200}$ was reported in arXiv:1805.10238 for comparison to simulations. Weak-lensing calibration of Chandra hydrostatic masses for 51 massive clusters was provided in arXiv:1402.2670, establishing the observational $(1-b) \sim 0.7$ to $0.8$ benchmark with $\sim 6\%$ scatter for lensing versus $\sim 30\%$ for hydrostatic masses.

Simulations predict that the non-thermal fraction increases with radius and mass, violating strict self-similarity, while current constraints show no strong redshift evolution but remain limited by selection and mass-proxy systematics.

## Results

### Emulator configuration and tool-provenanced predictions
The HACC emulator provides 14 observables including CGD (gas density, defined as $\rho_{\rm gas}/\rho_{\rm crit}$ versus $r/R_{500c}$), CTP (temperature, defined as $T/T_{500}$ versus $r/R_{500c}$), and CPP (normalized pressure, defined as $P/P_{500}$ versus $r/R_{500c}$). Each profile has 19 radial bins spanning $r/R_{500c} = 0.015$ to $2.74$ and is available at five redshifts from $z=0$ to $z=0.4987$ ($z = 0$, $0.0998$, $0.2509$, $0.3001$, $0.4987$). The design uses 110 simulations in $400\,{\rm Mpc}/h$ boxes with seven parameters: wind coupling $\kappa_{w} = 2.0$ to $4.0$, wind energy fraction $e_{w} = 0.2$ to $1.0$, black hole seed mass $M_{\rm seed} = 0.6$ to $2.0 \times 10^{6}\,M_{\odot}$, kinetic kick velocity $v_{\rm kin} = 0.1$ to $1.2 \times 10^{4}\,{\rm km\,s^{-1}}$, kinetic efficiency $\epsilon_{\rm kin} = 0.02$ to $1.2 \times 10^{1}$, matter density $\omega_{m} = 0.12$ to $0.155$, and clustering amplitude $\sigma_{8} = 0.7$ to $0.9$.

Fiducial parameters $\kappa_{w}=3.0$, $e_{w}=0.6$, $M_{\rm seed}=1.3$, $v_{\rm kin}=0.65$, $\epsilon_{\rm kin}=0.61$, $\omega_{m}=0.1375$, $\sigma_{8}=0.8$ were used to generate tool-provenanced predictions at $z=0$ and $z=0.4987$. Four CSV files with Gaussian Process mean $y_{\rm mean}$ and standard deviation $y_{\rm std}$ in 19 bins were written to `runs/261216_120035/` for CGD and CTP at both redshifts, and two additional CSVs plus two publication-quality plots with $2\sigma$ Gaussian Process bands were written for CPP. All computations ran locally or on a hosted server; no high-performance computing facility call was made in this run. The existence of these files is supported, but absolute mass calibration remains not independently verified because the emulator's $T_{500}$ definition and halo mass bin were not confirmed.

Variant predictions for feedback-robustness tests already exist in `runs/261020_110147/d02_fid`, `d02_agnmin`, `d02_agnmax`, `d02_windmin`, and `d02_windmax`, each containing CGD and CTP at $z=0$ and $z=0.4987$ without requiring new emulator runs. These files were confirmed by directory listing but their contents were not read in this run due to budget exhaustion.

### Normalized pressure profile compared to the Arnaud10 universal pressure profile
CPP at fiducial parameters was interpolated to three apertures and compared to the Arnaud et al. 2010 UPP with parameters $P_{0}=8.403$, $c_{500}=1.177$, $\gamma=0.3081$, $\alpha=1.051$, $\beta=5.4905$. The comparison is not independently verified against a feedback envelope and relies on a proxy mapping for the UPP analytic form, as noted by the critic.

| $r/R_{500}$ | $P/P_{500}$ emulator $z=0$ | $P/P_{500}$ emulator $z=0.4987$ | $P/P_{500}$ Arnaud10 UPP | Excess at $z=0$ ($\%$) |
|---|---|---|---|---|
| $0.5$ | $1.30 \pm 0.01$ | $1.40 \pm 0.02$ | $1.06$ | $23$ |
| $1.0$ | $0.22 \pm 0.01$ | $0.22 \pm 0.01$ | $0.17$ | $30$ |
| $1.5$ | $0.060 \pm 0.001$ | $0.056 \pm 0.001$ | $0.043$ | $40$ |

The emulator exceeds the UPP by $23\%$ at $0.5\,R_{500}$, $30\%$ at $1.0\,R_{500}$, and $40\%$ at $1.5\,R_{500}$. The Gaussian Process $1\sigma$ fractional uncertainty at these radii is $0.8\%$ to $2\%$, so the excess exceeds the interpolation error by more than $10\sigma$. The excess is within the literature intrinsic scatter of $\sim 30\%$ at $0.5$ to $1.0\,R_{500}$ and marginally above it at $1.5\,R_{500}$.

Self-similar scaling after $P_{500}$ normalization holds to within $\sim 8\%$ between $z=0$ and $z=0.4987$. The redshift change is $+7.7\%$ at $0.5\,R_{500}$, $+1\%$ at $1.0\,R_{500}$, and $-6\%$ at $1.5\,R_{500}$, where percent change is defined as $(y_{z=0.4987}-y_{z=0})/y_{z=0} \times 100\%$.

[[FIGURE 10]]
Figure 10. Emulator normalized pressure $P/P_{500}$ versus $r/R_{500c}$ at $z=0$ for fiducial parameters with $2\sigma$ Gaussian Process uncertainty bands.
[[FIGURE 11]]
Figure 11. Emulator normalized pressure $P/P_{500}$ versus $r/R_{500c}$ at $z=0.4987$ for fiducial parameters with $2\sigma$ Gaussian Process uncertainty bands.

No feedback scatter envelope was quantified at $0.5$, $1.0$, and $1.5\,R_{500}$, and no custom overlay plot of the UPP on the emulator data was produced. Extreme-feedback CPP predictions for wind-minimum/maximum and kinetic-AGN-minimum/maximum were requested but the output was overwritten before it could be read, so the $23\%$ to $40\%$ excess cannot be judged against emulator feedback variation in this run.

### Gas density redshift evolution at $R_{500}$
Fiducial CGD values bracketing $R_{500}$ show little redshift evolution, but the result is contested because only two bins were inspected and no temperature information was included.

| $r/R_{500c}$ | $\rho_{\rm gas}/\rho_{\rm crit}$ at $z=0$ | $\rho_{\rm gas}/\rho_{\rm crit}$ at $z=0.4987$ | Change ($\%$) | GP fractional error ($\%$) |
|---|---|---|---|---|
| $0.866$ | $35.08 \pm 1.14$ | $34.99 \pm 0.81$ | $-0.3$ | $3.3$ at $z=0$, $2.3$ at $z=0.4987$ |
| $1.155$ | $16.86 \pm 0.52$ | $15.91 \pm 0.27$ | $-5.6$ | $3.1$ at $z=0$, $1.7$ at $z=0.4987$ |

The change at $R_{500}$ is less than $6\%$, which is comparable to the Gaussian Process fractional uncertainty of $\sim 2\%$ to $3\%$ at these radii. No slopes $d\ln\rho/d\ln r$ or $d\ln T/d\ln r$, no normalized temperature $t(R_{500}) = T/T_{500}$, and no hydrostatic mass $M_{\rm HSE}/M_{500} = -t\,(d\ln\rho/d\ln r + d\ln T/d\ln r)$ were computed. Variant CGD and CTP values for kinetic-AGN and wind extremes at both redshifts were not read, so redshift evolution was not compared to feedback scatter or to Gaussian Process uncertainty at $0.5$, $1.0$, and $1.5\,R_{500}$.

### Hydrostatic mass bias and non-thermal pressure correction not derived
No hydrostatic mass bias was derived in this run. The plan required finite-difference slopes at $R_{500}$ interpolated between $0.866$ and $1.155\,R_{500c}$, bracketed errors for independent versus fully correlated Gaussian Process bins, and a Nelson et al. 2014 non-thermal fraction correction $f_{\rm nth}(r)$ under two $R_{200m}/R_{500c}$ conversions (emulator cosmology $\Omega_{m}=0.1375$ versus assumed $\Omega_{m}=0.3$, and Navarro-Frenk-White concentration $c_{200c}=3$ versus $4$). All four read operations to extract $y_{\rm mean}$ and $y_{\rm std}$ at 19 bins were rejected after the tool budget was exhausted following three discovery calls, so $M_{\rm HSE}/M_{500}$, $f_{\rm nth}(R_{500})$, $f_{\rm nth}(R_{200})$, and corrected $(1-b)$ were not computed. No comparison to X-COP $f_{\rm nth} \sim 6\%$ at $R_{500}$ or to Weighing the Giants $(1-b) \sim 0.7$ to $0.8$ was performed, and no new literature citation with verbatim quote or extracted figure was produced for the bias or feedback tests.

## Discussion
The emulator predicts higher normalized pressure than the Arnaud10 UPP at all radii from $0.5$ to $1.5\,R_{500}$, with the excess growing outward from $23\%$ to $40\%$. This direction is consistent with simulations that include non-thermal support and feedback-driven deviations from the mean REXCESS profile, but the magnitude cannot be claimed as a tension because the literature intrinsic scatter is $\sim 30\%$ and the emulator feedback envelope was not measured. The Gaussian Process error alone is far smaller than the excess, so the difference is not an interpolation artifact.

Gas density at $R_{500}$ is consistent with self-similar evolution after scaling by critical density, changing by less than $6\%$ from $z=0$ to $z=0.4987$. This agrees with the brief's statement that current constraints show no strong redshift evolution, but the test is incomplete without temperature slopes and without quantifying whether feedback variation exceeds the redshift signal.

Five dead ends prevented quantitative conclusions on the two weakest claims identified at the start of the run:

* Full feedback-robustness and self-similarity test for CGD and CTP at $z=0$ and $z=0.4987$ was blocked after two calls; only fiducial CGD bins were inspected and no slopes, hydrostatic masses, comparison plots, or new feedback literature were produced.
* Feedback scatter on CPP and UPP overlay plot was blocked after fiducial predictions; extreme-feedback predictions were overwritten and not read, so no envelope at $0.5$, $1.0$, $1.5\,R_{500}$ could be quoted.
* Re-derivation of $M_{\rm HSE}/M_{500}$ with proper slopes and contrasting $R_{200m}/R_{500c}$ conversions was blocked after three discovery calls; CSV contents were not read and no $f_{\rm nth}$ correction was applied.
* Completion of the redshift versus feedback versus Gaussian Process test at $0.5$, $1.0$, $1.5\,R_{500c}$ was blocked after six directory listings; no variant CSVs were read and the output directory `runs/261216_120035` remained without comparison plots.
* Validation of CPP versus UPP with feedback envelope and self-similar scaling was blocked after four discovery calls; no extreme-feedback predictions or overlay plots were generated.

The critic contested the absolute bias, the radius conversion, the feedback-robustness test, and the CPP comparison for the same reasons: unconfirmed $T_{500}$ definition, unknown halo mass bin, unknown Gaussian Process covariance between adjacent bins, and missing contrasting corrections.

## Limitations
What could not be established and why:

* Absolute hydrostatic bias $b_{\rm HSE} = 1 - M_{\rm HSE}/M_{500}$ could not be anchored because the emulator's exact $T_{500}$ definition (assumed $kT_{500}=G\mu m_{p}M_{500}/2R_{500}$) and halo mass bin were not confirmed via `describe_parameters` or emulator documentation, and the tool budget was exhausted before slopes were computed.
* Significance of any redshift shift could not be assessed because Gaussian Process covariance between adjacent radial bins is unknown; only bracketed limits for independent ($\pm 0.05$ on $M_{\rm HSE}$) versus fully correlated ($\pm 0.01$) errors were planned but not computed.
* Non-thermal pressure correction could not be tested because the $R_{200m}$ to $R_{500c}$ conversion depends on $\Omega_{m}$ and $c_{200c}$, and no contrasting calculation for emulator $\Omega_{m}=0.1375$ versus assumed $\Omega_{m}=0.3$ was performed.
* Feedback robustness could not be quantified because variant CSVs in `runs/261020_110147/d02_*` were listed but not read, and no `compute_statistics` or `plot_observable_comparison` calls executed.
* Literature grounding for the two weakest claims was not deepened with a new paper per claim; no `web_search`, `read_arxiv_chunk`, `cite`, or `get_paper_figures` calls succeeded in the final waves, and no benchmark table for $Y_{SZ}-M_{500}$ or entropy was produced.
* The emulator is thermal-only, so any derived $b_{\rm HSE}$ would reflect profile shape effects and mass-convention bias, not non-thermal support, requiring an external $\alpha(r)$ correction that was not applied.

## Open directions

* Re-derive $M_{\rm HSE}/M_{500}$ at $R_{500}$ from CGD and CTP finite-difference slopes with bracketed Gaussian Process errors and confirm $T_{500}$ definition and mass bin.
* Complete feedback-robustness versus redshift evolution test at $0.5$, $1.0$, $1.5\,R_{500}$ by reading existing variant CSVs and quantifying redshift shift versus feedback spread versus Gaussian Process bands.
* Apply Nelson et al. 2014 $f_{\rm nth}(r)$ correction under two $R_{200m}/R_{500c}$ conversions ($\Omega_{m}=0.1375$ versus $0.3$, $c_{200c}=3$ versus $4$) and report $f_{\rm nth}$ at $R_{500}$ and $R_{200}$ for aperture dependence.
* Produce quantitative literature comparison table and overlay plots for CPP versus Arnaud10 UPP including feedback envelope and $2\sigma$ Gaussian Process bands, and cite one new feedback paper and one new bias paper with verbatim quotes.
* Test method dependence of slopes by comparing finite-difference slopes on the 19-bin grid to analytic fits (Vikhlinin density and generalized temperature model) for $M_{\rm HSE}$.
