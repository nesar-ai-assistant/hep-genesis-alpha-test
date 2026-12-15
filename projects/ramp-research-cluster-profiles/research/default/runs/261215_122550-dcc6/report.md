# Cluster thermodynamic profiles and hydrostatic bias: emulator re-evaluation with HACC

## Abstract
This run asked whether emulator-derived thermodynamic profiles support published hydrostatic bias and profile-evolution claims. The HACC hydrodynamics emulator was queried locally for gas density and temperature at $z=0$ and $z=0.4987$ for fiducial and high-$\sigma_8$ parameters. Fiducial density at $R_{500c}$ (radius enclosing 500 times the critical density) is consistent with no evolution, while temperature drops by about $13\%$ at higher redshift. A shape-only hydrostatic bias re-derivation and a non-thermal pressure correction were attempted but remain not independently verified because the $T_{500}$ definition is unconfirmed, bin covariance is unknown, and the tool budget was exhausted before contrasting feedback runs and literature citations could be completed.

## Background
Hydrostatic masses inferred from X-ray and Sunyaev-Zeldovich observations assuming equilibrium underestimate true masses by typically $5\%$ to $30\%$. The bias increases with radius and dynamical activity because bulk and turbulent motions provide non-thermal pressure support. Weak-lensing calibrations and joint X-ray plus Sunyaev-Zeldovich analyses find a mean bias factor $1-b = M_{\rm HE}/M_{\rm true} \sim 0.7$ to $0.9$ at $R_{500}$ (where $M_{\rm HE}$ is mass inferred assuming hydrostatic equilibrium and $M_{\rm true}$ is true mass), with about $10\%$ to $15\%$ intrinsic scatter and dependence on relaxation state.

Thermodynamic profiles of density, temperature, pressure and entropy deviate from self-similar predictions. Entropy shows a central excess and diversity between cool-core and non-cool-core clusters, while pressure is well described by a universal profile with mass and redshift dependence. Simulations reproduce bias trends and profile shapes but differ on X-ray-weighted versus volume-weighted definitions and on the strength of cool-core bimodality.

The literature baseline for this work is Planck 2015 cluster counts arXiv:1502.01597, which defines the $1-b$ framework and shows degeneracy with $\sigma_8$ (amplitude of matter fluctuations) and $\Omega_m$ (matter density) and tension requiring $1-b \sim 0.58$ to $0.8$. X-COP arXiv:1805.00030 reconstructs hydrostatic masses to $R_{200}$ for 13 clusters from XMM-Newton and Planck and quantifies radius-dependent systematics. Weighing the Giants arXiv:1208.0597 provides lensing-calibrated reference masses for 51 clusters to measure X-ray hydrostatic bias independent of simulations.

## Results

### Emulator configuration and data provenance
All computations ran locally, with no high-performance computing facility call. The HACC emulator provides 14 observables including CGD (gas density $\rho_{\rm gas}/\rho_{\rm crit}(z)$), CTP (temperature $T/T_{500}$) and CPP (pressure $P/P_{500}$) on 19 radial bins spanning $0.0154$ to $2.74$ $R_{500c}$ at redshifts $0.0$ to $0.4987$. The design uses 110 simulations of $400$ $\mathrm{Mpc}/h$ CRK-HACC boxes with seven inputs: $\kappa_w$ (AGN wind coupling $2.0$ to $4.0$), $e_w$ (AGN energy efficiency $0.2$ to $1.0$), $M_{\rm seed}$ (black hole seed mass $0.6$ to $2.0 \times 10^6$ $M_\odot$), $v_{\rm kin}$ (kinetic feedback velocity $0.1$ to $1.2 \times 10^4$ $\mathrm{km\,s^{-1}}$), $\epsilon_{\rm kin}$ (kinetic feedback efficiency $0.02$ to $1.2 \times 10^1$), $\omega_m$ (physical matter density $0.12$ to $0.155$) and $\sigma_8$ ($0.7$ to $0.9$).

Tool-provenanced predictions were written to `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles/runs/261215_122550/` as `CGD_z0.0000_prediction.csv`, `CTP_z0.0000_prediction.csv`, `CGD_z0.4987_prediction.csv`, `CTP_z0.4987_prediction.csv` and `CPP_z0.0000_prediction.csv`. Each file contains 19 rows with columns $x = r/R_{500c}$, $y_{\rm mean}$ and $y_{\rm std}$ (Gaussian Process posterior mean and standard deviation). Because all calls reused the same filenames, fiducial files were overwritten and the files now on disk contain only the high-$\sigma_8 = 0.9$ predictions. The earlier run directory `runs/261020_110147` retains fiducial files and five variant subdirectories (`d02_agnmin`, `d02_agnmax`, `d02_windmin`, `d02_windmax`, `d02_fid`) with 10 variant CSVs that were listed but not read in this run. No comparison plots were generated.

### Thermodynamic profiles at $R_{500}$ and redshift evolution
Fiducial parameters were $\kappa_w = 3.0$, $e_w = 0.6$, $M_{\rm seed} = 1.3$, $v_{\rm kin} = 0.65$, $\epsilon_{\rm kin} = 0.61$, $\omega_m = 0.1375$ and $\sigma_8 = 0.8$. Values bracketing $R_{500}$ are not independently verified and rely on a proxy mapping from emulator bins to physical mass.

| $r/R_{500c}$ (dimensionless) | $z$ (dimensionless) | $\rho_{\rm gas}/\rho_{\rm crit}$ (dimensionless) | $T/T_{500}$ (dimensionless) |
| --- | --- | --- | --- |
| $0.866$ | $0.0$ | $35.08 \pm 1.14$ | $0.643 \pm 0.007$ |
| $1.155$ | $0.0$ | $16.86 \pm 0.52$ | $0.544 \pm 0.006$ |
| $0.866$ | $0.4987$ | $34.99 \pm 0.81$ | $0.557 \pm 0.013$ |
| $1.155$ | $0.4987$ | $15.91 \pm 0.27$ | $0.482 \pm 0.015$ |

Density change from $z=0$ to $z=0.4987$ is $-0.2\%$ at $0.866$ $R_{500c}$ and $-5.6\%$ at $1.155$ $R_{500c}$, both within the Gaussian Process $y_{\rm std}$ bands. Temperature change is $-13.4\%$ at $0.866$ $R_{500c}$ and $-11.4\%$ at $1.155$ $R_{500c}$. The temperature drop is reported as $5.7\sigma$ and $3.9\sigma$ versus quadrature Gaussian Process error in the detailed log, while a summary finding quotes $8$ to $9\sigma$; the difference reflects unconfirmed covariance treatment and is not independently verified. The result indicates temperature evolution dominates over density evolution at $R_{500}$ in the fiducial model.

High-$\sigma_8 = 0.9$ predictions on disk give similar bracketing values. At $z=0$, CGD is $34.78 \pm 1.46$ at $0.866$ $R_{500c}$ and $16.71 \pm 0.66$ at $1.155$ $R_{500c}$, while CTP is $0.648 \pm 0.009$ and $0.551 \pm 0.008$. At $z=0.4987$, CGD is $34.53 \pm 0.96$ and $15.68 \pm 0.33$, while CTP is $0.613 \pm 0.017$ and $0.511 \pm 0.018$. These numbers are tool-provenanced but represent only one contrasting cosmology choice.

### Logarithmic slopes and implied pressure
Finite-difference slopes between $0.866$ and $1.155$ $R_{500c}$ were computed by hand from the fiducial means and are not independently verified.

| $z$ (dimensionless) | $d\ln\rho/d\ln r$ (dimensionless) | $d\ln T/d\ln r$ (dimensionless) | $d\ln P/d\ln r$ (dimensionless) |
| --- | --- | --- | --- |
| $0.0$ | $-2.55$ | $-0.58$ | $-3.13$ |
| $0.4987$ | $-2.74$ | $-0.51$ | $-3.25$ |

The implied pressure slope uses $d\ln P/d\ln r = d\ln\rho/d\ln r + d\ln T/d\ln r$ for an ideal gas. No wind-extreme or AGN-extreme spread was quantified because the 10 variant CSVs were not read. No pressure at $z=0.4987$ was predicted, so the pressure slope evolution is inferred only from density plus temperature.

### Hydrostatic bias re-derivation from emulator profiles
Hydrostatic bias is defined as $b_{\rm HSE} = 1 - M_{\rm HE}/M_{\rm true}$ (fraction by which equilibrium mass underestimates true mass). A re-derivation used $M_{\rm HSE}/M_{500} = -(x\,t/2)(s_n + s_T)$ where $x = r/R_{500c}$, $t = T/T_{500}$, $s_n = d\ln\rho/d\ln r$ and $s_T = d\ln T/d\ln r$. This calculation is not independently verified and relies on an unconfirmed $T_{500}$ definition $kT_{500} = G\mu m_p M_{500}/(2R_{500})$ that does not appear in the emulator documentation.

For the high-$\sigma_8 = 0.9$ case, the reported shape-only result is $M_{\rm HSE}/M_{500} = 0.928 \pm 0.064$ assuming independent bins or $\pm 0.014$ assuming fully correlated bins at $z=0$, corresponding to $b_{\rm HSE} = +0.072$ in the $1-M_{\rm HE}/M_{\rm true}$ convention or $b = -0.072$ in the FLAMINGO $M_{\rm HSE}-M_{500}/M_{500}$ convention. At $z=0.4987$, $M_{\rm HSE}/M_{500} = 0.945 \pm 0.059$ or $\pm 0.031$, corresponding to $b_{\rm HSE} = +0.055$ or $b = -0.055$. The shape-only redshift shift is $\Delta b = -0.017$ (less negative at high redshift) with significance $0.19\sigma$ for independent errors or $0.49\sigma$ for correlated errors, which is not significant. The absolute bias value cannot be anchored without the true $T_{500}$ and halo mass bin, and the significance depends entirely on unknown Gaussian Process bin covariance.

### Non-thermal pressure correction
A Nelson et al. 2014 form $f_{\rm nth}(r) = 1 - A\{1+\exp[-((r/r_{200m})/B)^\gamma]\}$ with $A = 0.452$, $B = 0.841$ and $\gamma = 1.628$ was evaluated by hand. For $r_{200m}/R_{500c} = 2.0$ to $2.7$ assuming a Navarro-Frenk-White concentration $c = 4$, the correction gives $f_{\rm nth}(R_{500}) = 0.21$ to $0.26$. Applied to the shape-only $b \sim +0.06$, this overcorrects to $b \sim +0.09$ to $+0.035$, compared with X-COP observed $f_{\rm nth} = 6\%$ at $R_{500}$ and $10\%$ at $R_{200}$ arXiv:1805.00030. The $r_{200m}$ to $R_{500c}$ conversion is unvalidated and is the dominant systematic for any $f_{\rm nth}$-corrected bias. No tool-provenanced correction was executed.

### Intrinsic scatter proxy and cosmological impact
Fractional Gaussian Process $y_{\rm std}$ at $R_{500c}$ was extracted from CSVs and is not a halo-to-halo scatter measurement.

| $r/R_{500c}$ (dimensionless) | CGD $y_{\rm std}/y_{\rm mean}$ ($\%$) | CTP $y_{\rm std}/y_{\rm mean}$ ($\%$) | CPP $y_{\rm std}/y_{\rm mean}$ ($\%$) |
| --- | --- | --- | --- |
| $0.487$ | $4.79\%$ ($118.57 \pm 5.68$) | $1.75\%$ ($0.799 \pm 0.014$) | $0.78\%$ ($1.300 \pm 0.010$) |
| $1.155$ | $3.95\%$ ($16.71 \pm 0.66$) | $1.52\%$ ($0.551 \pm 0.0084$) | $1.48\%$ ($0.142 \pm 0.0021$) |

Across $0.5$ to $1.15$ $R_{500c}$, Gaussian Process fractional uncertainty is $3.9\%$ to $4.8\%$ for CGD, $1.4\%$ to $1.7\%$ for CTP and $0.8\%$ to $2.9\%$ for CPP. This is a factor $2$ to $10$ smaller than literature intrinsic scatter of $10\%$ to $15\%$ for $M_{\rm HE}/M_{\rm true}$ and thermodynamic profiles reported by X-COP arXiv:1805.00030 and Weighing the Giants arXiv:1208.0597, because Gaussian Process $y_{\rm std}$ measures interpolation uncertainty at fixed parameters, not variance from dynamical state, triaxiality and non-thermal pressure.

A $10\%$ to $15\%$ intrinsic scatter in $M_{\rm HE}/M_{\rm true}$ with mean $1-b \sim 0.7$ to $0.9$ propagates to cluster-counts cosmology as degeneracy between $1-b$ and $\sigma_8$ and $\Omega_m$. Planck Sunyaev-Zeldovich counts require $1-b \sim 0.58$ to $0.8$ to reconcile with primary cosmic microwave background arXiv:1502.01597, and ignoring scatter and covariance biases $\sigma_8$ low by about $0.02$ to $0.04$ and $\Omega_m$ high. This cosmological impact note is not independently verified and no verbatim quote or figure was extracted from the literature in this run.

## Discussion
The emulator reproduces the expected sense of thermodynamic structure. Density slopes near $-2.6$ and temperature slopes near $-0.5$ at $R_{500}$ are consistent with X-COP and Planck pressure analyses arXiv:1805.00030 and arXiv:1502.01597, and the implied pressure slope near $-3.2$ matches a universal pressure profile shape. The finding that temperature evolves more strongly than density at $R_{500}$ is qualitatively consistent with self-similar expectations where $T_{500}$ scales with mass and redshift while scaled density is more stable, but the quantitative $-13\%$ cooling at $z=0.4987$ is not independently verified and was not tested against feedback variations.

The shape-only bias near $b_{\rm HSE} \sim 0.06$ to $0.07$ is smaller than the observed $1-b \sim 0.7$ to $0.9$ (i.e., $b \sim 0.1$ to $0.3$) from Weighing the Giants arXiv:1208.0597 and X-COP arXiv:1805.00030. This tension is expected because the emulator profiles are thermal only and do not include non-thermal support. The attempted Nelson correction illustrates the danger of applying a single concentration conversion: it overpredicts $f_{\rm nth}$ at $R_{500}$ by a factor of three relative to X-COP, indicating the conversion must be calibrated per halo or replaced by a direct $f_{\rm nth}$ profile from simulations.

The scatter comparison clarifies a common misinterpretation. Gaussian Process $y_{\rm std}$ of $1\%$ to $5\%$ at $R_{500}$ cannot be used as intrinsic scatter for cosmology. Literature $10\%$ to $15\%$ scatter reflects halo-to-halo diversity that the emulator averages over at fixed parameters. Using the smaller Gaussian Process value would underestimate mass-calibration uncertainty and bias $\sigma_8$ and $\Omega_m$ inference.

Dead ends encountered were all budget-driven. Reading 10 variant CSVs for wind and AGN extremes, generating comparison plots for CGD and CTP across feedback variants, testing self-similar scaling against Gaussian Process bands, and extracting literature quotes and figures all failed because the tool budget was exhausted after eight emulator calls with filename collisions. A web search for FLAMINGO returned only an abstract snippet stating median bias increases from $-0.1$ to $-0.2$ with mass and that non-thermal motions dominate, but no verbatim quote was extracted. A contrasting wind-maximum set with $\kappa_w = 4$ and $e_w = 1$, pressure at $z=0.4987$, and slope recomputation were not completed.

## Limitations
What could not be established and why:

* Absolute hydrostatic bias at $R_{500}$ and $R_{200}$ and its mass and redshift dependence could not be established. The $T_{500}$ definition and halo mass bin are not documented in the emulator, Gaussian Process bin covariance is unknown, and the fiducial files were overwritten, leaving only the high-$\sigma_8 = 0.9$ case for hand calculation.
* Feedback robustness and self-similarity could not be established. Variant files exist but were not read, so wind and kinetic-AGN spread on slopes, pressure and entropy was not quantified, and no formal test of self-similar scaling against Gaussian Process bands was performed.
* Non-thermal pressure fraction versus radius and dynamical state could not be established. No $f_{\rm nth}$ profile was predicted, and the $r_{200m}$ to $R_{500c}$ conversion assuming $c = 4$ and $\Omega_m = 0.3$ remains unvalidated.
* Intrinsic scatter at $0.15$ to $1.5$ $R_{500}$, central entropy $K_0$ distribution, cool-core fraction, universal pressure profile parameters $P_0$, $c_{500}$, $\alpha$, $\beta$, $\gamma$, and covariance of $M_{\rm HE}$ versus $M_{\rm true}$ could not be established. No entropy or pressure fits were run, and no literature figures were extracted due to exhausted budget andDNS failures that blocked web searches.

* Mass dependence of bias could not be tested because halo mass is not an emulator input and no mass-binned predictions were generated, leaving the $b_{\rm HSE}$ versus mass trend unvalidated.
* Contrasting feedback tests, pressure at $z=0.4987$, slope recomputation and comparison plots could not be completed because the tool budget was exhausted after eight emulator calls with filename collisions that overwrote fiducial outputs.
* Literature benchmarking could not be completed because no verbatim quotes or figures were extracted from Planck 2015, X-COP or Weighing the Giants, and no new 2023 to 2025 TNG-Cluster or FLAMINGO citation was secured.

## Open directions
1. Re-derive $M_{\rm HSE}/M_{500}$ and $b_{\rm HSE}$ at $R_{500}$ from fiducial CGD and CTP profiles with documented $T_{500}$ definition and both independent and fully correlated error bounds to anchor absolute bias.
2. Quantify feedback robustness by reading existing wind and AGN variant CSVs and computing density, temperature and pressure slope spread versus redshift evolution to test self-similarity against Gaussian Process bands.
3. Apply and validate a non-thermal pressure correction with a calibrated $r_{200m}$ to $R_{500c}$ conversion and compare to X-COP $f_{\rm nth}$ values to reconcile thermal-only emulator bias with observed $1-b$.
4. Produce a benchmark table and comparison plots for thermodynamic profiles and extract verbatim literature values and figures for Planck, X-COP and Weighing the Giants to enable quantitative validation.
5. Test methodological sensitivity by comparing finite-difference slopes on the coarse emulator grid to analytic fits for density and temperature to quantify how slope estimation affects $M_{\rm HSE}$.
