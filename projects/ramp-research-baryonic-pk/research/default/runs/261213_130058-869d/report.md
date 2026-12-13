# Baryonic suppression of the matter power spectrum: HACC emulator predictions and weak-lensing implications

## Abstract
This run surveyed recent work on baryonic suppression of the matter power spectrum and used the HACC hydrodynamics emulator to generate predictions for the ratio $R(k)=P_{\rm hydro}/P_{\rm DMO}$ at $z=0$ and at higher redshift. Three feedback settings were predicted at fixed cosmology and an overlay comparison was produced, but quantitative extraction of suppression amplitudes, redshift evolution, and the relation to halo gas fraction was not completed because the tool budget was exhausted before the output files could be analyzed.

## Background
The brief describes baryonic feedback, especially gas ejection driven by active galactic nuclei (AGN, accreting supermassive black holes), as suppressing the total matter power spectrum relative to a dark-matter-only model, with an upturn at very small scales from cooling and star formation. Hydrodynamical suites including OWLS, BAHAMAS, IllustrisTNG, EAGLE, Horizon-AGN and FLAMINGO are cited as showing that the amplitude and scale of suppression correlate with halo baryon fractions in groups and clusters. Analytic and halo-model prescriptions are cited as reproducing this suppression and linking it to gas profile parameters: the baryonification model of arXiv:1510.06034, its emulator BCEMU in arXiv:2108.08863, the halo-model fitting function HMCode in arXiv:1505.07833, the BACCO baryonification emulator in arXiv:2009.14225, and the SP(k) model in arXiv:2305.11293. Systematic comparisons across simulations are cited in arXiv:1906.00967 and the FLAMINGO project in arXiv:2306.04024. Mitigation for Stage-III and Stage-IV weak lensing (cosmic shear, the distortion of galaxy shapes by large-scale structure) is reviewed in arXiv:1905.06082. Recent weak-lensing discussions are associated with arXiv:2206.11794 and arXiv:2309.07959. No new literature numbers were independently verified in this run; the statements above summarize the brief and the search hits, and quantitative benchmarks remain to be extracted with verbatim quotes.

## Results

### HACC emulator predictions at $z=0$ for three feedback settings
The HACC emulator was queried for the observable $R(k)=P_{\rm hydro}/P_{\rm DMO}$ at $z=0$. Three predictions were generated at fixed cosmology $\omega_m = 0.142$ and $\sigma_8 = 0.81$, each reported as containing $799$ $k$-bins with columns $x$ ($k$), $y_{\rm mean}$ ($R(k)$), and $y_{\rm std}$ (emulator $1\sigma$ uncertainty). The files were written to separate subdirectories under `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-baryonic-pk/runs/261213_130058/` as `fiducial/Pk-ratio_z0.0000_prediction.csv`, `strong/Pk-ratio_z0.0000_prediction.csv`, and `weak/Pk-ratio_z0.0000_prediction.csv`. An overlay comparison plot of the three predictions was generated as `Pk-ratio_comparison.png`.

The three parameter points are:

| Setting | $\kappa_w$ | $e_w$ | $M_{\rm seed}$ [$10^6\,M_\odot$] | $v_{\rm kin}$ [$10^4\,{\rm km\,s^{-1}}$] | $\epsilon_{\rm kin}$ [$10^1$] | $\omega_m$ | $\sigma_8$ |
|---|---|---|---|---|---|---|---|
| Fiducial | $3.0$ | $0.6$ | $1.3$ | $0.65$ | $0.61$ | $0.142$ | $0.81$ |
| Strong-AGN | $3.8$ | $0.9$ | $1.8$ | $1.0$ | $1.0$ | $0.142$ | $0.81$ |
| Weak-AGN | $2.2$ | $0.3$ | $0.8$ | $0.2$ | $0.1$ | $0.142$ | $0.81$ |

The file headers show the first $k$-bin at $k \approx 0.022\,h\,{\rm Mpc}^{-1}$. The full $k$-coverage, the scale of maximum suppression, and the small-scale upturn were not measured because loading and interpolation of the CSVs was blocked by tool budget exhaustion. Quantitative values of $R(k=1\,h\,{\rm Mpc}^{-1})$, $R(k=5\,h\,{\rm Mpc}^{-1})$, minimum suppression depth and scale, and $1\%$ and $5\%$ suppression thresholds with uncertainties were therefore not established. Any previously quoted numbers for these quantities at $k \approx 1\,h\,{\rm Mpc}^{-1}$ or $k \approx 2.6\,h\,{\rm Mpc}^{-1}$ are not independently verified in this run.

[[FIGURE 37]]
Figure 37. Overlay of HACC emulator $R(k)=P_{\rm hydro}/P_{\rm DMO}$ predictions at $z=0$ for fiducial, strong-AGN and weak-AGN settings at fixed cosmology.

### Redshift evolution predictions for the fiducial model
Three additional $R(k)$ predictions were generated for a fiducial feedback point at $\omega_m = 0.1375$ and $\sigma_8 = 0.8$ with $\kappa_w = 3.0$, $e_w = 0.6$, $M_{\rm seed} = 1.3\times10^6\,M_\odot$, $v_{\rm kin} = 0.65\times10^4\,{\rm km\,s^{-1}}$, and $\epsilon_{\rm kin} = 0.61\times10^1$ at $z=0$, $z=1.0$, and $z=2.0$. Each file contains $799$ $k$-bins and is stored as `Pk-ratio_z0.0000_prediction.csv`, `Pk-ratio_z1.0000_prediction.csv`, and `Pk-ratio_z2.0000_prediction.csv` in the same run directory. No overlay plot of redshift evolution and no tabulated values of $R(k=1\,h\,{\rm Mpc}^{-1})$ versus $z$ were produced, and the strong-AGN redshift sequence at $z=0.5$, $z=1.0$, and $z=2.0$ was not generated because the tool budget was exhausted.

### Gas fraction predictions and the $R(k)$ versus $f_b$ test
The emulator observable $f_{\rm gas}$ (cluster gas fraction at $M_{500c}$, halo mass defined within radius where density is $500$ times the critical density) was predicted at $z=0$ for the same three feedback points at $\omega_m = 0.142$ and $\sigma_8 = 0.81$, each with $3$ mass bins. All three writes targeted the same path `fGas_z0.0000_prediction.csv`, so only the last write (weak-AGN) remains on disk; the fiducial and strong-AGN $f_{\rm gas}$ values were not retained. As a result, the relation between $R(k=1\,h\,{\rm Mpc}^{-1})$ and halo baryon fraction $f_b(M_{500c}\sim10^{14}\,M_\odot)$ could not be quantified, and no scatter plot or comparison to the literature tight relation was produced. The emulator's $f_{\rm gas}$ redshift coverage and the $7$-parameter design details are not independently verified in this run and rely on truncated tool outputs.

### Literature figures extracted
Two figures from arXiv:2108.08863 were extracted to `figures_2108.08863/fig01.png` and `fig02.png`, and one figure from arXiv:2206.11794 was extracted to `figures_2206.11794/fig03.png`. The BCEMU accuracy claims associated with the first two figures (sub-percent agreement, degradation at $k \gtrsim 8\,h\,{\rm Mpc}^{-1}$ at $z=2$) are not independently verified in this run because verbatim quotes were not extracted. The figure from arXiv:2206.11794 illustrates KiDS-1000 two-point shear correlation functions $\xi_{\pm}$ compared to HMCode2020 and a rescaled non-linear power model.

[[FIGURE 38]]
Figure 38. KiDS-1000 $\xi_{\pm}$ measurements versus HMCode2020 and $A_{\rm mod}$ models from arXiv:2206.11794, illustrating how stronger suppression of non-linear power is discussed as a possible contribution to the $S_8$ tension.

Attempts to extract figures from arXiv:1906.00967 returned unrelated axion-simulation images due to an HTML extractor collision, and attempts for arXiv:2305.11293 and arXiv:2309.07959 returned no usable HTML rendering. No verbatim numbers for the weak, intermediate, and strong feedback bracket or for HMCode parameters were extracted.

## Discussion
The run demonstrates that the HACC emulator can generate $R(k)$ predictions for distinct AGN feedback settings at $z=0$ and for redshift evolution, and that the outputs are stored with emulator uncertainties. The overlay plot exists but was not quantitatively analyzed, so no conclusion can be drawn here about the depth or scale of suppression or about non-monotonic $k$-dependence between fiducial and strong-AGN settings.

The literature synthesis was incomplete. The brief's description of $5$–$30\%$ suppression at $k\sim0.5$–$10\,h\,{\rm Mpc}^{-1}$, the cooling upturn at $k>10\,h\,{\rm Mpc}^{-1}$, the dominance of $M_{500c}\sim10^{14}\,M_\odot$ halos, and the tight $R(k=1\,h\,{\rm Mpc}^{-1})$ versus $f_b$ relation were not verified with quoted values. Similarly, the mapping from $R(k)$ to shear power $C_\ell$ (angular power spectrum of cosmic shear) via the Limber integral and the mitigation requirements for Euclid and LSST (scale cuts or marginalization over feedback parameters) were not quantified in this run and remain literature-based.

Dead ends encountered:
- Quantitative extraction of $R(k=1\,h\,{\rm Mpc}^{-1})$, $R(k=5\,h\,{\rm Mpc}^{-1})$, minimum suppression and $1\%$/$5\%$ thresholds was blocked after CSV generation because the tool budget was exhausted before `load_table_data` and statistics calls could run.
- $f_{\rm gas}$ predictions for three feedback points overwrote a single output path, losing two of three values and preventing the $R(k)$ versus $f_b$ test.
- Redshift evolution for the strong-AGN model and the corresponding overlay and scatter plots were not generated for the same budget reason.
- Web searches for $A_{\rm mod}$ and $S_8$ bias numbers failed with DNS errors, and figure extraction for several key papers returned no usable HTML, so no verbatim $A_{\rm mod}\approx0.69$ or $0.858$ values, $S_8$ shifts, or $C_\ell$ suppression fractions were established.
- The HACC parameter mapping to BCEMU ($\log_{10}M_c$, ejection radius) and HMCode ($A_{\rm baryon}$, $\eta_0$) was not established; reproducing those sequences directly with the HACC emulator is not supported without additional literature synthesis.

## Limitations
What could not be established and why:
- No measured $R(k)$ values at $k=1\,h\,{\rm Mpc}^{-1}$ or $k=5\,h\,{\rm Mpc}^{-1}$, no minimum suppression scale, and no $k$-coverage or cooling upturn assessment, because CSV contents were not loaded and interpolated before the budget was exhausted.
- No $R(k)$ versus $f_b$ relation, because $f_{\rm gas}$ outputs were overwritten and the strong-AGN redshift sequence was not generated.
- No benchmark comparison to BCEMU, HMCode, BACCO, or SP(k) $10$–$25\%$ suppression at $k=1\,h\,{\rm Mpc}^{-1}$, because literature numbers were not extracted with `read_arxiv_chunk` and `cite` calls.
- No propagation of $R(k)$ to $C_\ell$ suppression or $S_8=\sigma_8(\Omega_m/0.3)^{0.5}$ bias, because no Limber code is in the toolset and literature $C_\ell$ fractions were not quoted.
- Emulator metadata such as the full $k$-range to $10\,h\,{\rm Mpc}^{-1}$, snapshot redshifts, and the $110$-simulation $400\,h^{-1}{\rm Mpc}$ design are not independently verified here due to truncated `list_observables` and `describe_parameters` outputs.

All computations ran locally or on the hosted emulator server; no facility (HPC) dispatch was used.

## Open directions
- Complete quantitative extraction from the six existing $R(k)$ CSVs: interpolate to $k=1$ and $5\,h\,{\rm Mpc}^{-1}$, compute minimum suppression and $1\%$/$5\%$ scales with $1\sigma$ bands, and document $k$-coverage.
- Regenerate $f_{\rm gas}$ at $z=0$ for fiducial, strong-AGN and weak-AGN in separate output directories and measure $R(k=1\,h\,{\rm Mpc}^{-1})$ versus $f_b(M_{500c}\sim10^{14}\,M_\odot)$.
- Generate the strong-AGN $R(k)$ redshift sequence at $z=0.5$, $1.0$, $2.0$ and produce redshift-evolution overlay and $R(k)$ versus $z$ table with uncertainties.
- Extract verbatim benchmark numbers for BCEMU, HMCode, BACCO and SP(k) suppression at $k=1\,h\,{\rm Mpc}^{-1}$ and the van Daalen and Salcido $R(k)$ versus $f_b$ slope and intercept for direct comparison.
- Propagate the measured $R(k)$ to shear $C_\ell$ suppression at $\ell\sim300$–$5000$ using literature Limber results or a new projection code, and quote $S_8$ bias with and without mitigation.
