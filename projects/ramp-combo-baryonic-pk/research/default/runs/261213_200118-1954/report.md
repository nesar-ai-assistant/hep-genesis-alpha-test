# Baryonic suppression of the matter power spectrum: emulator predictions and literature assessment

## Abstract
This survey asked how baryonic feedback, especially active galactic nucleus (AGN, energy release from accreting supermassive black holes) driven gas ejection, suppresses the total matter power spectrum and what this implies for Stage-IV weak lensing. Recent work has moved from direct hydrodynamical simulations to fast surrogates. No new verified quantitative result was established in this run. All HACC (Hardware/Hybrid Accelerated Cosmology Code) emulator predictions and literature accuracy claims remain not independently verified because the tool budget was exhausted before file verification, full-text reading, and citation could be completed, and several web searches failed with DNS errors. The report therefore summarizes claimed values as reported on the board, flags their verification status, and lists what would be needed to complete the assessment.

## Background
Baryonic feedback redistributes gas on cosmological scales and suppresses the total matter power spectrum by a reported $\sim 10$--$30\%$ at $k \sim 0.5$--$10\,h\,\mathrm{Mpc}^{-1}$ at $z=0$, with a small-scale upturn from cooling and star formation. The effect is described as the dominant theoretical systematic for Stage-IV weak-lensing surveys (Euclid, LSST, DES, KiDS) and is degenerate with $S_8 = \sigma_8 (\Omega_m/0.3)^{0.5}$ (a lensing amplitude parameter combining matter clustering and matter density) and neutrino mass.

The literature baseline retrieved in this run comes only from web-search snippets, with no verbatim quotes or bibliography produced. Key papers cited in the brief and ledger are:

* arXiv:2506.08783 SYREN-BARYON: analytic emulators for $S(k)=P_{\mathrm{baryon}}/P_{\mathrm{DMO}}$ (ratio of power with baryons to gravity-only power) via symbolic regression, trained on CAMELS (Cosmology and Astrophysics with MachinE Learning Simulations) Astrid, IllustrisTNG, SIMBA and Swift-EAGLE, with reported percent-level accuracy and enforcement of $S \to 1$ at high redshift and large scales.
* arXiv:2011.15018 BACCO (Baryon Correction model with cosmology rescaling): baryonification emulator reported to achieve $\sim 1\%$ accuracy on $S(k)$ at $z=0$ and $z=1$, using a principal-component decomposition with 6 eigenvectors and a neural network validated on 60 test cosmologies.
* arXiv:2108.01663 BCemu (baryonification emulator, Giri et al. 2021, Schneider et al. 2019): reported as a seven-parameter baryonification model connected to gas profiles and stellar abundance, with claimed $1$--$2\%$ accuracy on power spectrum and bispectrum, trained on $>50{,}000$ measurements in 15 dimensions. No figures could be extracted from this paper in this run because no usable HTML rendering was available.
* FLAMINGO (Full-hydro Large-scale structure simulations with All-sky Mapping for the Interpretation of Next Generation Observations) and van Daalen / van Loon resummation: a model that maps observed halo baryon fractions $f_b(M_{500c})$ (gas plus stars divided by total mass within radius enclosing 500 times critical density) to $S(k)$ with zero free parameters, reported with typical precision $\lesssim 1\%$ for $k \lesssim 1\,h\,\mathrm{Mpc}^{-1}$, especially using group-scale halos near $10^{14}\,M_\odot$ and halos with $M_{500c} \gtrsim 10^{12.5}\,M_\odot$.

All accuracy and precision statements above are not independently verified in this run and rely on snippet-level evidence only.

## Results

All computations in this run executed locally or on a hosted server via the hydrodynamics emulator tools. No high-performance computing facility call was made. Earlier runs on this thread (261017_1 and 261023_1, 36 findings) were not repeated here.

### Claimed HACC emulator design and coverage

The HACC emulator was described on the board as providing 14 observables, including $S(k)=P_{\mathrm{hydro}}/P_{\mathrm{grav}}$ (here $P_{\mathrm{grav}}$ denotes the gravity-only reference used by HACC, not necessarily identical to $P_{\mathrm{DMO}}$ used by other emulators) and $f_{\mathrm{gas}}$ (halo gas fraction) and $P_{k,\mathrm{GO}}$ (gravity-only power). For $S(k)$ the emulator was claimed to return 799 wavenumber bins at $z=0$, $0.1$, $0.5$, $1.0$, $2.0$.

The 7-parameter design was claimed to span 110 simulations in $400\,h^{-1}\mathrm{Mpc}$ boxes. This description is not independently verified and is marked as contested on the board.

| Parameter | Description | Claimed range | Unit |
| --- | --- | --- | --- |
| $\kappa_w$ | AGN wind coupling (wind efficiency) | $2.0$--$4.0$ | dimensionless |
| $e_w$ | AGN energy efficiency (wind energy fraction) | $0.2$--$1.0$ | dimensionless |
| $M_{\mathrm{seed}}$ | Black-hole seed mass | $0.6$--$2.0$ | $10^6\,M_\odot$ |
| $v_{\mathrm{kin}}$ | Kinetic velocity | $0.1$--$1.2$ | $10^4\,\mathrm{km}\,\mathrm{s}^{-1}$ |
| $\epsilon_{\mathrm{kin}}$ | Kinetic efficiency | $0.02$--$12$ | $10^{-1}$ (as reported) |
| $\Omega_m h^2$ (reported as omega_m) | Physical matter density | $0.12$--$0.155$ | dimensionless |
| $\sigma_8$ | Matter clustering amplitude | $0.7$--$0.9$ | dimensionless |

The $k$-coverage at $z=0$ was claimed to be $k = 0.022$ to $\sim 10\,h\,\mathrm{Mpc}^{-1}$ in 799 bins, as inferred from file headers and the $x$ column. This claim is not independently verified. The board explicitly flags that the ability to resolve the suppression minimum and the small-scale upturn at $k \gtrsim 10\,h\,\mathrm{Mpc}^{-1}$ was not verified, because no file-content check for $k_{\max}$ and no list-observables verification completed before the tool budget was exhausted. Any statement about a plateau or upturn beyond the supported range would therefore be outside the verified range and was not established.

### Claimed HACC $S(k)$ predictions at $z=0$ for fiducial versus strong-AGN points

Three $z=0$ predictions were reported as generated via the HACC emulator at fiducial cosmology $\Omega_m h^2 = 0.14$ and $\sigma_8 = 0.8$ (with one variant at $\sigma_8 = 0.81$ in an earlier call). Files were reported as written to distinct output directories under `runs/261213_200118/fiducial/`, `strongAGN/` and `weakAGN/` as `Pk-ratio_z0.0000_prediction.csv` with columns $k$, $y_{\mathrm{mean}} = S(k)$ and $y_{\mathrm{std}}$ (emulator standard deviation). This file layout is not independently verified. The board notes that an earlier pair of predictions overwrote each other because the same output directory was used, and that re-extraction with distinct directories was blocked when the tool budget was exhausted before the prediction tool could execute and before any file listing or file reading could confirm existence.

Quantitative $S(k)$ values at $k = 1\,h\,\mathrm{Mpc}^{-1}$ and $k = 3\,h\,\mathrm{Mpc}^{-1}$ were reported on the board but are contested and not independently verified. Evidence in the ledger shows only file creation and the first few $k$-bins, with no row-level CSV reads at the target wavenumbers and no re-verification after the overwrite. The reported numbers are reproduced here only as claimed values, not as verified results.

| Claimed point | $k$ [$h\,\mathrm{Mpc}^{-1}$] | Claimed $S(k)=P_{\mathrm{hydro}}/P_{\mathrm{grav}}$ | Claimed suppression $1-S$ [%] | Claimed $y_{\mathrm{std}}$ |
| --- | --- | --- | --- | --- |
| Fiducial ($\kappa_w=3.0$, $e_w=0.6$, $M_{\mathrm{seed}}=1.3\times10^6\,M_\odot$, $v_{\mathrm{kin}}=0.65\times10^4\,\mathrm{km}\,\mathrm{s}^{-1}$, $\epsilon_{\mathrm{kin}}=6.1$, $\Omega_m h^2=0.14$, $\sigma_8=0.8$) | $1$ | $0.978$ | $2.2$ | $0.001$ |
| Fiducial (same) | $3$ | $0.920$ | $8.0$ | $0.003$ |
| Strong-AGN ($\kappa_w=2.0$, $e_w=1.0$, $M_{\mathrm{seed}}=2.0\times10^6\,M_\odot$, $v_{\mathrm{kin}}=1.2\times10^4\,\mathrm{km}\,\mathrm{s}^{-1}$, $\epsilon_{\mathrm{kin}}=12$, $\Omega_m h^2=0.14$, $\sigma_8=0.8$) | $1$ | $0.964$ | $3.6$ | $0.002$ |
| Strong-AGN (same) | $3$ | $0.870$ | $13$ | $0.007$ |
| Weak-AGN ($\kappa_w=4.0$, $e_w=0.2$, $M_{\mathrm{seed}}=0.6\times10^6\,M_\odot$, $v_{\mathrm{kin}}=0.1\times10^4\,\mathrm{km}\,\mathrm{s}^{-1}$, $\epsilon_{\mathrm{kin}}=0.02$, $\Omega_m h^2=0.14$, $\sigma_8=0.8$) | $1$ | $1.002$ | $-0.2$ (enhancement) | $0.002$ |
| Weak-AGN (same) | $3$ | $1.020$ | $-2.0$ (enhancement) | $0.008$ |

The board explicitly flags that emulator statistical uncertainties of $0.001$--$0.008$ being smaller than the $\sim 0.01$--$0.05$ differences between feedback variants was not demonstrated. No significance test was completed and no CSV extraction supports the comparison, so meaningfulness of the differences cannot be established from this run.

No $f_{\mathrm{gas}}$ predictions were run, no $k=0.5$ or $5\,h\,\mathrm{Mpc}^{-1}$ values were extracted, and no redshift-evolution predictions at $z=0.5$, $1.0$, $2.0$ were tabulated, although the emulator was described as supporting those redshifts.

### Literature emulators and resummation models

All statements in this subsection are based on web-search snippets only, with no full-text reading, no verbatim quotes, and no bibliography file produced. They are therefore not independently verified and are marked as contested, except where noted.

BACCO was reported to achieve $\sim 1\%$ accuracy on $S(k)$ at $z=0$ and $z=1$ in cosmology-rescaling tests, using 6 principal-component eigenvectors and a neural network validated on 60 test cosmologies. The following figures were extracted from arXiv:2011.15018 but were not accompanied by quantitative re-analysis in this run.

[[FIGURE 30]]
Figure 30. Accuracy of the cosmology-rescaling algorithm with baryonification at $z=0$ and $z=1$, shown as the ratio of rescaled to direct $S(k)$ for variations in cosmological parameters.

[[FIGURE 31]]
Figure 31. Principal-component decomposition of baryonified power spectra, showing the first 6 eigenvectors and the ratio of $S(k)$ reconstructed from 6 components to the full measurement.

[[FIGURE 32]]
Figure 32. Ratio of neural-network emulator predictions for $S(k)$ to measurements on baryonified simulations for 60 test cosmologies not in training, with 68% and 95% intervals.

[[FIGURE 33]]
Figure 33. Dependence of neural-network emulator accuracy on number of training points at $k=0.1$, $1$, and $5\,h\,\mathrm{Mpc}^{-1}$.

SYREN-BARYON (arXiv:2506.08783) was reported to provide symbolic-regression analytic emulators for $S(k)$ trained on CAMELS Astrid, IllustrisTNG, SIMBA and Swift-EAGLE, enforcing $S \to 1$ at high redshift and large scales, with claimed percent-level accuracy and error estimates. One figure was extracted.

[[FIGURE 29]]
Figure 29. Extrapolation behaviour of SYREN-BARYON symbolic models outside training range, evaluated at fiducial cosmology and astrophysics, showing $S \to 1$ at high redshift and small $k$ as required physically.

BCemu was reported as a baryonification-based emulator with seven free parameters connected to gas profiles and stellar abundance, with claimed $1$--$2\%$ accuracy on power spectrum and bispectrum. No figures were extracted for arXiv:2108.01663 because no usable HTML rendering was available, and no quantitative comparison table at $k=1$ and $5\,h\,\mathrm{Mpc}^{-1}$ with emulator $1\sigma$ errors was produced.

The van Daalen / van Loon resummation model was reported to map observed halo baryon fractions $f_b(M_{500c})$ to $S(k)$ with zero free parameters and typical precision $\lesssim 1\%$ for $k \lesssim 1\,h\,\mathrm{Mpc}^{-1}$, and to retrieve the gravity-only halo mass function at percent level. One finding supporting this mapping was marked as supported on the board, while the broader precision claim remains contested and snippet-based. No $f_{\mathrm{gas}}(10^{14}\,M_\odot)$ versus $S(k=1\,h\,\mathrm{Mpc}^{-1})$ correlation plot or table was produced, and no comparison to the zero-parameter prediction was completed.

A bispectrum (three-point clustering statistic) suppression emulator was reported to reproduce suppression to better than $2\%$ for the 68th percentile across most triangle configurations for $k$ in $[0.01, 20]\,h\,\mathrm{Mpc}^{-1}$. This finding was marked as supported on the board but was not re-analyzed here.

No cross-validation table of HACC versus BCemu, BACCO, or SYREN-BARYON at $k=1$ and $5\,h\,\mathrm{Mpc}^{-1}$ with percent-level agreement within $1\sigma$ was produced. No $C_\ell$ (angular shear power spectrum) or $\xi_+$ (shear correlation function) forecast was run, and no order-of-magnitude $\Delta S_8$ or $A_{\mathrm{mod}}$ (phenomenological lensing amplitude modifier) bias estimate was established with citations.

## Discussion
The central question is whether current emulators can predict baryonic suppression at the percent level needed for Stage-IV lensing and whether the predicted suppression can reconcile Planck $\Lambda$CDM (Lambda cold dark matter) with KiDS-1000 and DES Y3 lensing amplitudes.

What the literature claims, subject to the snippet-only limitation, is convergence on two approaches. Baryonification emulators (BCemu, BACCO) displace particles in gravity-only simulations according to parametrized gas and stellar profiles and emulate $S(k)$ with neural networks. Symbolic-regression emulators (SYREN-BARYON) provide analytic fits for $S(k)$ as a function of wavenumber and redshift. The halo-baryon-fraction resummation approach argues that the mean baryon fraction on group scales alone predicts $S(k)$ for $k \lesssim 1\,h\,\mathrm{Mpc}^{-1}$ without free parameters, which if verified would tie $S(k)$ directly to X-ray and kinematic Sunyaev-Zel'dovich (kSZ, Doppler shift from moving electrons) observations.

What this run adds is limited to claimed HACC emulator scaffolding. The emulator was exercised locally and files were reported as created, but the quantitative suppression numbers at $k=1$ and $3\,h\,\mathrm{Mpc}^{-1}$ cannot be treated as results because row-level verification was not performed and an overwrite incident was not remediated before the budget was exhausted. The claimed fiducial suppression of $2.2\%$ at $k=1\,h\,\mathrm{Mpc}^{-1}$ and $8.0\%$ at $k=3\,h\,\mathrm{Mpc}^{-1}$, and the strong-AGN suppression of $3.6\%$ and $13\%$ at the same scales, are therefore not independently verified and appear low compared to the $\sim 10\%$ suppression at $k \sim 1\,h\,\mathrm{Mpc}^{-1}$ often discussed for FLAMINGO/BAHAMAS-calibrated models and for eROSITA (extended ROentgen Survey with an Imaging Telescope Array) plus kSZ constraints. Whether this reflects a genuine difference in feedback strength, a difference between $P_{\mathrm{grav}}$ and $P_{\mathrm{DMO}}$ references, or an incomplete parameter mapping was not established.

Agreements and tensions with the literature cannot be assessed quantitatively from this run. The board notes open questions about whether the HACC design range spans the feedback strength now favoured by kSZ and eROSITA, whether the $k$-range reaches the suppression minimum and upturn, and whether emulator uncertainties are small compared to feedback differences. None of these were resolved.

Dead ends encountered were:

* Full-text reading and verbatim citation for SYREN-BARYON, FLAMINGO, BAHAMAS, and KiDS/DES $S_8$ papers was blocked after the tool budget was exhausted following web searches, with several DNS failures. No `read_arxiv_chunk` or `cite` calls executed.
* Figure extraction for BCemu (arXiv:2108.01663) returned no usable HTML, likely due to PDF-only or tikz/pgfplots figures, so no $S(k)$ shape figures were available for that model.
* Quantitative benchmarks for suppression amplitude at $k=1$ and $3\,h\,\mathrm{Mpc}^{-1}$, scale of maximum suppression, redshift evolution, and $A_{\mathrm{mod}}/S_8$ bias values were not found in snippets and were not extracted from papers.
* Web searches for BCemu/BACCO/SYREN-BARYON/FLAMINGO fitting formulas and $S_8$ $A_{\mathrm{mod}}$ scaling failed with DNS errors for three of five queries, leaving only BACCO and van Daalen snippets.
* HACC versus BCemu/BACCO/SYREN-BARYON comparison tables, $f_{\mathrm{gas}}$ versus $S(k)$ correlation, and $\Delta S_8$ estimates were not completed because the second $P_k$-ratio prediction overwrote the first and the budget was exhausted before predictions could be re-run with distinct output directories, files could be listed, or comparison plots could be generated.
* Re-extraction of HACC $S(k)$ at $z=0$ for fiducial versus strong-AGN with distinct directories and tabulation at $k=1$ and $3\,h\,\mathrm{Mpc}^{-1}$ was blocked when the prediction tool could not execute due to budget exhaustion.

## Limitations
What could not be established and why:

* No verified $S(k)$ values at any $k$. The HACC emulator was called and files were reported as created, but no CSV rows at $k=1$ or $3\,h\,\mathrm{Mpc}^{-1}$ were read, no $k_{\max}$ was verified from file contents, and no $1\sigma$ comparison between feedback variants was demonstrated. The overwrite incident and subsequent budget exhaustion prevented remediation.
* No verified emulator design or $k$-coverage. The 7-parameter ranges, 110 simulations, $400\,h^{-1}\mathrm{Mpc}$ boxes, 14 observables, and 799 bins at five redshifts are board-reported but contested and were not verified via `describe_parameters` or `list_observables` in the final waves.
* No literature verification. All BACCO, BCemu, SYREN-BARYON, and FLAMINGO/van Daalen accuracy claims rest on web-search snippets. No full-text chunks were read, no verbatim quotes with section or page were collected, no bibliography was built, and no figures were quantitatively compared. DNS failures and tool-budget exhaustion were the direct causes.
* No weak-lensing impact assessment. No $C_\ell$ or $\xi_+$ code was run, as no such tool is available in this environment, and no cited $\Delta S_8$ or $A_{\mathrm{mod}}$ values were extracted. The brief's requirement to quantify non-linear suppression needed to reconcile Planck with KiDS/DES remains open.
* No redshift evolution, $f_{\mathrm{gas}}$ link, or small-scale upturn test. No predictions at $z=0.5$, $1.0$, $2.0$ were tabulated, no $f_{\mathrm{gas}}$ predictions were run, and no statement about $k \gtrsim 10\,h\,\mathrm{Mpc}^{-1}$ can be made beyond noting that such scales are at or beyond the claimed emulator support.

## Open directions

* Re-run HACC $S(k)$ predictions at $z=0$, $0.5$, $1.0$, $2.0$ for fiducial, strong-AGN and weak-AGN with distinct output directories and extract $S(k) \pm \sigma$ at $k=0.5$, $1$, $3$, $5\,h\,\mathrm{Mpc}^{-1}$ with file-content verification.
* Read full text of arXiv:2506.08783 and arXiv:2011.15018 and build a cited comparison table of HACC versus SYREN-BARYON and BACCO at $k=1\,h\,\mathrm{Mpc}^{-1}$ with percent-level agreement assessed within $1\sigma$.
* Generate $f_{\mathrm{gas}}$ predictions for the same HACC points and test the van Daalen/van Loon zero-free-parameter mapping from $f_b(M_{500c})$ to $S(k)$ for $k \lesssim 1\,h\,\mathrm{Mpc}^{-1}$.
* Perform a literature-based $S_8$ impact assessment using KiDS-1000 and DES Y3 $A_{\mathrm{mod}}$ constraints, explicitly flagging any $C_\ell$ or $\xi_+$ forecast as future work requiring external code.
* Test whether the HACC $P_{\mathrm{grav}}$ reference differs from $P_{\mathrm{DMO}}$ used by other emulators and whether this explains any factor $\sim 2$ offset at $k=3\,h\,\mathrm{Mpc}^{-1}$, and document the supported $k$-range and its implication for the suppression minimum and upturn.
