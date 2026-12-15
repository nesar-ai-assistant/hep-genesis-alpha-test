# Hydrostatic Mass Bias and Emulated Cluster Profile Evolution at $z=0$ and $z=0.4987$

## Abstract
This investigation surveyed recent work on hydrostatic mass bias in galaxy clusters and used the HACC hydrodynamics emulator to predict stacked cluster gas density and temperature profiles at two redshifts. Fiducial predictions were retrieved for $z=0$ and $z=0.4987$ on 19 radial bins, but numerical gradients, hydrostatic equilibrium mass reconstruction, non-thermal pressure corrections, and literature verification were not completed because the tool budget was exhausted after directory discovery and file reads. All computations ran locally with no high-performance computing facility configured.

## Background
Hydrostatic masses inferred from X-ray and Sunyaev-Zel'dovich observations under hydrostatic equilibrium (HSE, the assumption that thermal gas pressure balances gravity) systematically underestimate true cluster masses. The bias is defined as $b = 1 - M_{\rm HSE}/M_{\rm true}$, where $M_{\rm HSE}$ is the mass inferred from gas pressure gradients and $M_{\rm true}$ is the true halo mass.

The literature reports median $b \sim 0.1$ to $0.2$ at $r_{500c}$ (the radius enclosing 500 times the critical density), with weak dependence on redshift, mass, and concentration when averaged over large samples, but strong transient excursions during mergers and dependence on dynamical state and radius ($r_{500c}$ versus $r_{200c}$). Simulations attribute the bias primarily to non-thermal pressure support from bulk and turbulent motions, rotation, mergers, and asphericity, with additional contributions from temperature inhomogeneities and X-ray weighting. Weak-lensing calibrations of Planck Sunyaev-Zel'dovich masses and analytic non-thermal pressure corrections are used to reconcile cluster counts with cosmic microwave background cosmology.

Key papers identified for this survey were:
- arXiv:2409.07849, the FLAMINGO (a large-volume hydrodynamical simulation suite) analysis of $b$ versus mass, feedback variations, and virial and Euler equation decomposition.
- arXiv:1308.6589, the foundational study of the origin of HSE bias in cosmological hydrodynamical simulations quantifying contributions of random motions, rotation, and acceleration terms.
- arXiv:1404.4636, the Nelson et al. characterization of the non-thermal pressure fraction $P_{\rm nt}/P_{\rm tot}$ (the ratio of non-thermal to total pressure) versus redshift, mass, and accretion rate.

These identifications rely on web search snippets and have not been independently verified with verbatim quotes or extracted figures in this run.

## Results

### Emulator configuration and available predictions
The HACC emulator was queried for two observables: CGD (cluster gas density, the gas density profile) and CTP (cluster temperature profile). The following description is not independently verified and relies on emulator metadata. The emulator is described as providing predictions on 19 radial bins spanning $x = r/R_{500c} = 0.0154$ to $2.74$, where $R_{500c}$ is the radius enclosing 500 times the critical density, at redshifts $z=0$ to $z=0.4987$. The design space is described as having 7 inputs from 110 simulations in $400\,h^{-1}{\rm Mpc}$ boxes, with ranges $ \kappa_{w} = 2$ to $4$ (AGN wind coupling parameter), $e_{w} = 0.2$ to $1.0$ (wind energy fraction), $M_{\rm seed} = 0.6$ to $2.0 \times 10^{6}\,M_{\odot}$ (black hole seed mass), $v_{\rm kin} = 0.1$ to $1.2 \times 10^{4}\,{\rm km\,s^{-1}}$ (kinetic wind velocity), $\epsilon_{\rm kin} = 0.02$ to $1.2 \times 10^{1}$ (kinetic feedback efficiency), $\Omega_{m} = 0.12$ to $0.155$ (matter density parameter), and $\sigma_{8} = 0.7$ to $0.9$ (amplitude of matter fluctuations).

Fiducial parameters used for all predictions in this run were $ \kappa_{w} = 3.0$, $e_{w} = 0.6$, $M_{\rm seed} = 1.3 \times 10^{6}\,M_{\odot}$, $v_{\rm kin} = 0.65 \times 10^{4}\,{\rm km\,s^{-1}}$, $\epsilon_{\rm kin} = 0.61 \times 10^{1}$, $\Omega_{m} = 0.1375$, and $\sigma_{8} = 0.8$.

Output definitions are contested and have not been independently verified beyond the emulator interface. CGD is described as $\rho_{\rm gas}/\rho_{\rm crit}(z)$ (dimensionless gas density scaled by the critical density at the observed redshift) and CTP as $T/T_{500}$ (dimensionless temperature scaled by the self-similar temperature $kT_{500} = G \mu m_{p} M_{500c} / (2 R_{500c} k_{B})$ with $\mu \sim 0.59$, where $G$ is the gravitational constant, $m_{p}$ is the proton mass, and $k_{B}$ is the Boltzmann constant). The halo mass bin implicit in the stacked profiles and the temperature weighting (mass-weighted versus spectroscopic-like) remain undocumented, which affects interpretation of $T/T_{500}$ in the HSE formula.

Four fiducial comma-separated value files were verified on disk in `runs/261215_120150` for these parameters: `CGD_z0.0000_prediction.csv`, `CTP_z0.0000_prediction.csv`, `CGD_z0.4987_prediction.csv`, and `CTP_z0.4987_prediction.csv`. Each file contains 19 bins with columns $x = r/R_{500c}$, mean $y$, and Gaussian process standard deviation. Variant files for a minimal feedback test were confirmed to exist in a prior run at `runs/261020_110147/d02_agnmin` and `d02_agnmax`, each containing CGD and CTP at $z=0$ and $z=0.4987$ (4 files per variant), plus `d02_fid` with 2 files at $z=0.4987$. The ledger verifies only these comma-separated value files; no figure files are verified in that prior run.

Project structure was verified at `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-cluster-profiles` as containing `runs`, `research`, `reports`, `data`, `jobs`, and `provenance` directories with `checkpoint.db`. The `runs` directory contains 5 prior runs (`261020_110142`, `261020_110147`, `261020_111231`, `261215_120146`, `261215_120150`). The server input directory was empty with no loadable tables via the data loader. The `research` directory contains a `default` entry, `reports` contains `261020_111235`, and `data` contains `downloads`. The agent output directory `out/` was empty with no `references.bib` or extracted figures produced in this run. Compute dispatch was local execution with no high-performance computing facility configured.

### Fiducial CGD and CTP values at $z=0$ and $z=0.4987$
At $z=0$, the fiducial CGD (dimensionless gas density) falls by three orders of magnitude from the core to the outskirts. At $z=0.4987$, the core value is lower and has much larger fractional uncertainty, while values near $R_{500c}$ are consistent with $z=0$ within the Gaussian process uncertainty band.

| $x = r/R_{500c}$ (dimensionless) | CGD $z=0$ $\rho_{\rm gas}/\rho_{\rm crit}$ (dimensionless) | CGD $z=0.4987$ $\rho_{\rm gas}/\rho_{\rm crit}$ (dimensionless) |
| :--- | :--- | :--- |
| $0.0154$ | $2154 \pm 258$ | $1018 \pm 689$ |
| $0.866$ | $35.08 \pm 1.14$ | $34.99 \pm 0.81$ |
| $1.15$ | $16.86 \pm 0.52$ | $15.91 \pm 0.27$ |
| $2.74$ | $1.25 \pm 0.04$ | $1.22 \pm 0.03$ |

The $z=0$ CGD spans $2154 \pm 258$ at $0.0154\,R_{500c}$ to $1.25 \pm 0.04$ at $2.74\,R_{500c}$, with $35.08 \pm 1.14$ at $0.866\,R_{500c}$ and $16.86 \pm 0.52$ at $1.15\,R_{500c}$ bracketing $R_{500c}$. The $z=0.4987$ CGD spans $1018 \pm 689$ at $0.0154\,R_{500c}$ to $1.22 \pm 0.03$ at $2.74\,R_{500c}$, with $34.99 \pm 0.81$ at $0.866\,R_{500c}$ and $15.91 \pm 0.27$ at $1.15\,R_{500c}$. The fractional Gaussian process error in the core is $68\%$ at $z=0.4987$ versus $12\%$ at $z=0$, indicating much weaker emulator constraint at high redshift in the innermost bin.

At $z=0$, the fiducial CTP (dimensionless temperature) peaks just outside the core and declines outward by a factor of about 5.

| $x = r/R_{500c}$ (dimensionless) | CTP $z=0$ $T/T_{500}$ (dimensionless) |
| :--- | :--- |
| $0.0154$ | $1.01 \pm 0.04$ |
| $0.0205$ (peak) | $1.12 \pm 0.04$ |
| $0.866$ | $0.643 \pm 0.007$ |
| $1.15$ | $0.544 \pm 0.006$ |
| $2.74$ | $0.226 \pm 0.005$ |

The $z=0$ CTP spans $1.01 \pm 0.04$ at $0.0154\,R_{500c}$ to $0.226 \pm 0.005$ at $2.74\,R_{500c}$, with $0.643 \pm 0.007$ at $0.866\,R_{500c}$ and $0.544 \pm 0.006$ at $1.15\,R_{500c}$, peaking at $1.12 \pm 0.04$ at $0.0205\,R_{500c}$. The $z=0.4987$ CTP file exists on disk and was read in an earlier wave, but its full binned values were not extracted in the final wave before the tool budget was exhausted, so no quantitative comparison at $z=0.4987$ can be reported here.

No logarithmic slopes $s_{n} = d\ln\rho/d\ln r$ and $s_{T} = d\ln T/d\ln r$, thermal pressure $P_{\rm th} = n_{e} k_{B} T$, hydrostatic mass $M_{\rm HSE}(<r) = -r^{2}/(G \rho_{\rm gas})\, d(P_{\rm th}+P_{\rm nt})/dr$, bias $b(r) = 1 - M_{\rm HSE}/M_{\rm true}$, non-thermal pressure fraction $\alpha(r) = P_{\rm nt}/P_{\rm tot}$, or profile shape parameters were computed in this run.

### Literature survey status
A literature survey was attempted covering FLAMINGO, The Three Hundred and Magneticum simulations, X-COP (X-ray Cluster Outskirts Project), South Pole Telescope, Planck Sunyaev-Zel'dovich weak-lensing calibration, and Shi and Komatsu and Nelson et al. non-thermal pressure models including 2023 to 2025 results. Web searches returned snippets mentioning Magneticum Pathfinder median masses at $r_{500}$ and $r_{200}$, weak-lensing bias in merging systems, and gas-fraction constraints on bias evolution, but no papers were downloaded in full, no `references.bib` was created with validated verbatim quotes, no figures were extracted, and no benchmark table of $b$, $1-b$, and $f_{\rm nth} = P_{\rm nt}/P_{\rm tot}$ at $r_{500c}$ and $r_{200c}$ with redshift trends was compiled.

The following literature characterizations are not independently verified and rely on web search snippets without full-text reads:
- FLAMINGO (arXiv:2409.07849) is described as finding median bias from $-0.1$ to $-0.2$ across mass scales driven by non-thermal motions including rotation.
- Rasia et al. (arXiv:1308.6589) is described as analyzing 62 massive clusters to quantify random motions, rotation, and acceleration contributions.
- Nelson et al. (arXiv:1404.4636) is described as characterizing $P_{\rm nt}/P_{\rm tot}$ profile dependence on redshift, mass, and mass accretion rate.

The `papers` directory contains 20 prior papers including 2026-10-20 cluster-profile papers, but no FLAMINGO, Rasia, or Nelson source texts were downloaded in this run.

## Discussion
The emulator successfully returned stacked CGD and CTP predictions at $z=0$ and $z=0.4987$ for a fixed cosmology and feedback choice, demonstrating that the hydrodynamics emulator can generate self-similarly scaled profiles over $0.0154$ to $2.74\,R_{500c}$. The near-identical CGD values at $0.866\,R_{500c}$ ($35.08 \pm 1.14$ at $z=0$ versus $34.99 \pm 0.81$ at $z=0.4987$) and at $1.15\,R_{500c}$ ($16.86 \pm 0.52$ versus $15.91 \pm 0.27$) are consistent with self-similar evolution at $R_{500c}$ within the Gaussian process uncertainty, while the large core uncertainty at $z=0.4987$ suggests the emulator is poorly constrained in the innermost bin at higher redshift.

These results cannot yet be translated into hydrostatic mass bias because the HSE mass reconstruction was not performed. The intended calculation $M_{\rm HSE,500c}/M_{500c} = -(x\,t/2)(s_{n}+s_{T})$ at $x=1$, where $t = T/T_{500}$, $s_{n} = d\ln\rho/d\ln r$, and $s_{T} = d\ln T/d\ln r$, requires finite-difference logarithmic slopes and interpolation to $R_{500c}$, with uncertainty propagation under independent versus fully correlated Gaussian process bins. Without these steps, the shape-driven bias and its redshift evolution remain unquantified, and comparison to FLAMINGO $b$ versus $M_{\rm true}$ relations and The Three Hundred redshift-independence tests ($0.07 < z < 1.3$) is not possible.

Several dead ends were encountered, all due to tool budget exhaustion after directory discovery and limited file reads:
- Feedback robustness and self-similarity tests requiring reading 10 variant comma-separated value files, computing slopes and $M_{\rm HSE}$, and generating comparison plots were not completed.
- Literature surveys requiring full-text reads, validated quotes, and figure extraction for FLAMINGO, Three Hundred, X-COP, South Pole Telescope, Planck, Shi and Komatsu, and Nelson et al. were blocked after web searches, with two searches failing due to domain name system resolution errors.
- Nelson et al. non-thermal pressure corrections $f_{\rm nth}(r) = 1 - A\{1+\exp[-((r/r_{200m})/B)^{\gamma}]\}$ (where $r_{200m}$ is the radius enclosing 200 times the mean density) and corrected versus uncorrected $b_{\rm HSE}$ at $r_{500c}$ and $r_{200c}$ with sensitivity tests for concentration $c=3$ to $5$ were not applied.
- Fiducial HSE reconstruction with documented definitions and uncertainty propagation was verified for file existence but not computed.

The emulator profiles are thermal only, so any derived $b_{\rm HSE}$ would reflect profile shape effects and the emulator's own mass convention, not non-thermal support, unless an $f_{\rm nth}$ correction is applied as a follow-up. The method for computing slopes (finite differences on a coarse 19-bin grid versus analytic Vikhlinin density and generalized temperature fits) is known to matter for $M_{\rm HSE}$ and remains untested here.

## Limitations
What could not be established and why:
- No HSE mass profile $M_{\rm HSE}(<r)$ or bias $b(r) = 1 - M_{\rm HSE}/M_{\rm true}$ at $r_{500c}$ and $r_{200c}$ was derived, because logarithmic slopes, pressure gradients, and interpolation to $R_{500c}$ were not computed before the tool budget was exhausted.
- No redshift evolution of profile shape or its impact on reconstructed mass slope was quantified, because the $z=0.4987$ CTP binned values were not extracted in the final wave and no slope comparison was performed.
- No feedback robustness versus redshift evolution test was completed, because variant files at `d02_agnmin`, `d02_agnmax`, `d02_windmin`, and `d02_windmax` were discovered but not read, so feedback spread versus redshift shift at $R_{500c}$ could not be compared to Gaussian process bands.
- No non-thermal pressure correction was applied, because the Nelson et al. $f_{\rm nth}(r)$ form, $r_{200m}$ to $R_{500c}$ conversion, and corrected versus uncorrected $b_{\rm HSE}$ synthesis were not executed.
- No verified literature survey with citable quotes, extracted figures, or benchmark table was produced, because full-text downloads and citation tools were blocked by budget exhaustion and domain name system failures.
- Absolute $b_{\rm HSE}$ values remain unverifiable because the halo mass bin, temperature weighting, exact $T_{500}$ normalization, and Gaussian process covariance between adjacent radial bins are undocumented.

All file reads and emulator calls ran locally via the hydrodynamics emulator interface; no high-performance computing facility was used, and no figures were generated in `out/` during this run.

## Open directions
- Compute finite-difference logarithmic slopes and HSE masses at $R_{500c}$ from the four fiducial CSVs with independent versus fully correlated Gaussian process error propagation.
- Quantify feedback robustness versus redshift evolution by reading the four-file minimal variant set and comparing feedback spread to redshift shift at $R_{500c}$ against Gaussian process bands.
- Apply the Nelson et al. non-thermal pressure correction to thermal pressure profiles and synthesize corrected versus uncorrected $b_{\rm HSE}$ at $r_{500c}$ and $r_{200c}$ with concentration sensitivity tests.
- Complete the verified literature survey for FLAMINGO, Rasia, and Nelson with full-text reads, validated quotes, extracted figures, and a benchmark table of $b$, $1-b$, and $f_{\rm nth}$.
- Test analytic fit versus finite-difference slope methods for $M_{\rm HSE}$ using Vikhlinin density and generalized temperature models to assess method dependence.
