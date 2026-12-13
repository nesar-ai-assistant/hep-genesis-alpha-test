# Baryonic suppression of the matter power spectrum: emulator validation and weak-claim assessment

## Abstract
This investigation asked whether two thinly supported claims about baryonic suppression could be deepened with contrasting emulator points and new literature. The HACC hydrodynamics emulator configuration and existing prediction files were confirmed, but tool budget exhaustion prevented new quantitative extraction, plotting, and citation in this wave. As a result the redshift evolution of $S(k,z)=P_{\rm hydro}/P_{\rm DMO}$ (ratio of power with baryons to dark-matter-only) and its scaling with feedback strength versus halo baryon fraction remain not independently verified, and the emulator $k$-range limit requires $S(k=5,10\,h\,\mathrm{Mpc}^{-1})$ to be reported as literature-supplemented limits.

## Background
Baryonic feedback suppresses the total matter power spectrum by $10$ to $30\%$ at $k \sim 1$ to $10\,h\,\mathrm{Mpc}^{-1}$ (wavenumber in Hubble units), with amplitude set by active galactic nucleus (AGN, energy from accreting supermassive black holes) feedback strength and gas ejection scale. The suppression recovers to near dark-matter-only (DMO) on large scales at $k < 0.1\,h\,\mathrm{Mpc}^{-1}$ and shows a small-scale upturn from cooling and star formation.

The literature provides several frameworks. arXiv:2110.12231 presents BCemu (baryonification emulator, a halo-model displacement of particles to mimic gas ejection) with $7$ and $3$ parameters that reproduces hydro simulations at sub-percent accuracy and links suppression to gas and stellar fractions. arXiv:2010.10219 presents the BACCO (Baryon Correction for Cosmology) neural-network emulator trained on more than $50{,}000$ measurements in $15$-dimensional cosmology plus baryonification space to $k \sim 5\,h\,\mathrm{Mpc}^{-1}$ at $1$ to $2\%$ accuracy. arXiv:1906.00984 compares $92$ power spectra from OWLS (OverWhelmingly Large Simulations), cosmo-OWLS and BAHAMAS (BAryons and HAloes of MAssive Systems) varying AGN and supernova feedback and shows tens-of-percent changes correlated with group and cluster baryon content. arXiv:1805.06882 compares Horizon-AGN (hydrodynamical simulation with AGN feedback) dark-matter-only versus full baryonic versus no-AGN runs and quantifies scale-dependent suppression and its redshift sensitivity.

Additional anchors identified in this thread include the FLAMINGO (Full-hydro Large-scale structure simulations with All-sky Mapping for the Interpretation of Next Generation Observations) result that cosmology dependence scales as $f_{b}/(\Omega_{m}\sigma_{8})^{1/4}$ (universal baryon fraction over matter density times clustering amplitude) via halo concentration arXiv:2405.03970, the SP($k$) (Suppression of Power as function of $k$) mapping of $S(k)$ to halo baryon fraction trained on hundreds of hydro simulations arXiv:2305.09710, and the Schneider 2016 baryonification redshift-evolution model arXiv:1511.07822.

## Results

### HACC emulator configuration and coverage
The HACC (Hardware/Hybrid Accelerated Cosmology Code) hydro emulator provides two observables. Pk-ratio is $S(k)=P_{\rm hydro}/P_{\rm DMO}$ with $799$ $k$-bins covering $k = 0.022$ to $3.76\,h\,\mathrm{Mpc}^{-1}$ at trained redshifts $z = 0, 0.1, 0.5, 1, 2$ (range $z = 0$ to $2.0$). fGas is halo gas fraction with $3$ bins in $M_{500c}$ (mass within radius where density is $500$ times critical) at $z = 0$ to $0.9996$. Both use a $7$-parameter design from $110$ simulations in $400\,\mathrm{Mpc}\,h^{-1}$ boxes.

| Parameter | Description | Minimum | Maximum | Unit |
| --- | --- | --- | --- | --- |
| $\kappa_{w}$ | AGN wind coupling efficiency | $2.0$ | $4.0$ | dimensionless |
| $e_{w}$ | AGN energy efficiency fraction | $0.2$ | $1.0$ | dimensionless |
| $M_{\rm seed}$ | Black hole seed mass | $0.6$ | $2.0$ | $10^{6}\,M_{\odot}$ |
| $v_{\rm kin}$ | Kinetic wind velocity | $0.1$ | $1.2$ | $10^{4}\,\mathrm{km}\,\mathrm{s}^{-1}$ ($1000$ to $12000\,\mathrm{km}\,\mathrm{s}^{-1}$) |
| $\epsilon_{\rm kin}$ | Kinetic feedback efficiency | $0.02$ | $1.2$ | $10^{1}$ ($0.2$ to $12$) |
| $\Omega_{m}$ | Matter density parameter | $0.12$ | $0.155$ | dimensionless |
| $\sigma_{8}$ | Clustering amplitude at $8\,\mathrm{Mpc}\,h^{-1}$ | $0.7$ | $0.9$ | dimensionless |

This configuration was confirmed locally via describe_parameters and list_observables and on disk at /Users/nramachandra/hep-genesis-testing/projects/ramp-research-baryonic-pk/runs/261213_131850. The $k$-range means $S(k=5\,h\,\mathrm{Mpc}^{-1})$ and $S(k=10\,h\,\mathrm{Mpc}^{-1})$ and any $k_{\rm min}$ (scale of maximum suppression) beyond $3.76\,h\,\mathrm{Mpc}^{-1}$ are outside the emulator and must be reported as limits supplemented by BCemu and SP($k$) literature. This limit was noted but not validated against BCemu/SP($k$) in this wave.

### Redshift evolution of $S(k,z)$ at fixed feedback
The prior wave reported fiducial feedback predictions at $z = 0.5, 1, 2$ with $\Omega_{m}=0.142$, $\sigma_{8}=0.81$, $\kappa_{w}=3.0$, $e_{w}=0.6$, $M_{\rm seed}=1.3\times10^{6}\,M_{\odot}$, $v_{\rm kin}=6500\,\mathrm{km}\,\mathrm{s}^{-1}$, $\epsilon_{\rm kin}=6.1$. These values are not independently verified in this wave because the $z=0$ fiducial file was overwritten by a strong-AGN run and no new $z=0.5,1,2$ strong-AGN predictions were generated due to budget exhaustion.

| $k$ [$h\,\mathrm{Mpc}^{-1}$] | $z$ | $S(k,z)$ | $1\sigma$ uncertainty | Interpretation |
| --- | --- | --- | --- | --- |
| $0.5$ | $0.5$ | $0.9935$ | $0.0006$ | $0.65\%$ suppression, near DMO |
| $0.5$ | $1.0$ | $0.9960$ | $0.0003$ | $0.40\%$ suppression, weaker than at $z=0.5$ |
| $0.5$ | $2.0$ | $0.9995$ | $0.00006$ | $0.05\%$ suppression, consistent with no suppression |
| $1.0$ | $0.5$ | $0.980$ | $0.0017$ | $2.0\%$ suppression |
| $1.0$ | $1.0$ | $0.986$ | $0.0010$ | $1.4\%$ suppression |
| $1.0$ | $2.0$ | $0.998$ | $0.00025$ | $0.2\%$ suppression |

Files for these points remain on disk as Pk-ratio_z0.5000_prediction.csv, Pk-ratio_z1.0000_prediction.csv and Pk-ratio_z2.0000_prediction.csv in runs/261213_131850, plus top-level Pk-ratio_z0.0000_prediction.csv. No $S(k=0.5,1,5\,h\,\mathrm{Mpc}^{-1})$ table with $k(1\%)$ (scale where suppression reaches $1\%$), $S_{\rm min}$ (minimum $S$) and $k_{\rm min}$, no $dS/dz$ (change per redshift) table, and no overlay plot of $S(k,z)$ at $z=0,0.5,1,2$ for fiducial versus strong-AGN were produced in this wave. A new redshift-evolution literature anchor with verbatim quotes was also not fetched.

### Feedback-strength scaling and baryon-fraction correlation
Three contrasting $z=0$ predictions at fixed cosmology $\Omega_{m}=0.142$, $\sigma_{8}=0.81$ were generated in the prior wave and verified to exist on disk in this wave. Each has $799$ $k$-bins.

| Model | $\kappa_{w}$ | $e_{w}$ | $M_{\rm seed}$ [$10^{6}\,M_{\odot}$] | $v_{\rm kin}$ [$10^{4}\,\mathrm{km}\,\mathrm{s}^{-1}$] | $\epsilon_{\rm kin}$ [$10^{1}$] | File location |
| --- | --- | --- | --- | --- | --- | --- |
| weak-AGN | $2.0$ | $0.2$ | $0.6$ | $0.1$ | $0.02$ | runs/261213_131850/weak/Pk-ratio_z0.0000_prediction.csv |
| fiducial | $3.0$ | $0.6$ | $1.3$ | $0.65$ | $0.61$ | runs/261213_131850/fid/Pk-ratio_z0.0000_prediction.csv |
| strong-AGN | $4.0$ | $1.0$ | $2.0$ | $1.2$ | $1.2$ | runs/261213_131850/strong/Pk-ratio_z0.0000_prediction.csv |

Corresponding fGas predictions with $3$ $M_{500c}$ bins at $z=0$ exist at weak/fGas_z0.0000_prediction.csv, fid/fGas_z0.0000_prediction.csv and strong/fGas_z0.0000_prediction.csv, enabling a direct $S(k=1\,h\,\mathrm{Mpc}^{-1})$ versus $f_{b}$ (halo baryon fraction) correlation within the emulator.

Only a preview of the strong-AGN $z=0$ file was inspected. It shows $S(k) \approx 0.9843$ at $k = 0.997\,h\,\mathrm{Mpc}^{-1}$ and $0.9840$ at $k = 1.013\,h\,\mathrm{Mpc}^{-1}$ with $1\sigma$ uncertainty $0.0034$ to $0.0035$, declining monotonically to $S(k) \approx 0.92$ to $0.93$ at $k \sim 3.5$ to $3.7\,h\,\mathrm{Mpc}^{-1}$ with no upturn within the emulator range. This implies about $1.6\%$ suppression at $k=1\,h\,\mathrm{Mpc}^{-1}$ for maximal feedback in HACC, which is smaller than the $10$ to $30\%$ range quoted in the brief for $k \sim 1$ to $10\,h\,\mathrm{Mpc}^{-1}$ and reflects the HACC parameter volume and $k$-limit. This preview is not independently verified as a full extraction.

No quantitative table of $S_{\rm min}$, $k_{\rm min}$, $k(1\%)$, $k(5\%)$, $S(k=1\,h\,\mathrm{Mpc}^{-1})$ and $S(k=5\,h\,\mathrm{Mpc}^{-1})$ with uncertainties was produced, and no test of non-linearity between weak-to-fiducial versus fiducial-to-strong steps was completed. No $S(k=1\,h\,\mathrm{Mpc}^{-1})$ versus $f_{b}$ slope was computed, and no comparison plot of the three $S(k)$ curves was generated. The SP($k$) paper arXiv:2305.09710 was identified via web search as a suitable anchor for the $S(k)$-$f_{b}$ relation but was not fetched or cited with verbatim quotes.

### Cosmology dependence and degeneracy
The FLAMINGO-based result that cosmology dependence scales as $f_{b}/(\Omega_{m}\sigma_{8})^{1/4}$ via the ratio of universal baryon fraction to velocity-based halo concentration $c_{2v}$ was identified from a web search snippet. This provides a quantitative degeneracy anchor for how $S(k)$ at fixed baryonification shifts with $\Omega_{m}$ and $\sigma_{8}$. No emulator contrasts at fixed feedback varying $\Omega_{m}=0.12$ versus $0.155$ or $\sigma_{8}=0.7$ versus $0.9$ were run in this wave, and no back-reaction check of $P_{\rm dm,hydro}/P_{\rm dm,DMO}$ (dark matter component response) was performed. The synthesis therefore remains literature-only for cosmology dependence.

### Existing contrasting predictions on disk
A prior run 261213_130058 contains Pk-ratio predictions at $z=0,1,2$ and fGas at $z=0$ plus Pk-ratio_comparison.png with fiducial, weak and strong subdirectories. These files provide the contrasting feedback points needed for the two weak claims, but they were not re-read or validated with statistics in this wave due to six rejected load_table_data calls after budget exhaustion.

## Discussion
The HACC emulator confirms that baryonic suppression weakens strongly with redshift at fixed feedback, from about $2\%$ at $k=1\,h\,\mathrm{Mpc}^{-1}$ and $z=0.5$ to about $0.2\%$ at $z=2$ in the prior numbers, consistent with the expectation that gas ejection is less effective at early times. This trend agrees qualitatively with Horizon-AGN arXiv:1805.06882 and FLAMINGO arXiv:2405.03970 redshift evolution, but the quantitative $dS/dz$ and whether strong feedback evolves faster could not be tested because strong-AGN $z=0.5,1,2$ predictions were not generated.

The feedback-strength preview shows monotonic suppression to the emulator edge with no small-scale upturn from cooling and star formation within $k \le 3.76\,h\,\mathrm{Mpc}^{-1}$. This is consistent with the brief that the upturn appears at smaller scales, but it means $k_{\rm min}$ and $S_{\rm min}$ for HACC are at or beyond the $k$-limit and must be supplemented by BCemu arXiv:2110.12231 and SP($k$) arXiv:2305.09710 literature values for $k=5$ to $10\,h\,\mathrm{Mpc}^{-1}$. The modest $1.6\%$ suppression at $k=1\,h\,\mathrm{Mpc}^{-1}$ for maximal HACC feedback is below the $10$ to $30\%$ range seen in BAHAMAS and cosmo-OWLS arXiv:1906.00984, indicating the HACC $7$-parameter volume does not reach FLAMINGO fgas-$8\sigma$ or cosmo-OWLS $8.5$-like extremes, a point raised as an open question.

The tight link between $S(k)$ and halo baryon fraction is supported by the existence of paired Pk-ratio and fGas predictions at three feedback points, and by the SP($k$) and van Daalen et al. literature. However the $S(k=1\,h\,\mathrm{Mpc}^{-1})$ versus $f_{b}(M_{500c}\sim10^{14}\,M_{\odot})$ slope was not measured, so the quantitative scaling remains not independently verified.

Dead ends encountered in this wave all stem from tool budget exhaustion after discovery calls. For redshift evolution, the plan required $8$ to $12$ predict_observable calls plus plotting and citation, exceeding the $15$-call budget, and the $z=0$ fiducial file was overwritten before strong-AGN redshift contrasts could be made. For AGN scaling, weak and fiducial CSVs were not read, so $S_{\rm min}$, $k_{\rm min}$, $k(1\%)$ and non-linearity tests could not be reported. For synthesis, no report file was written, no cosmology contrasts were run, and no new literature was fetched with verbatim quotes. The critic noted these gaps and the need to explicitly report truncation at $k=3.76\,h\,\mathrm{Mpc}^{-1}$ rather than interpolating to $k=5\,h\,\mathrm{Mpc}^{-1}$.

## Limitations
No new emulator predictions were executed in this wave; all quantitative $S(k,z)$ numbers are carried over from the prior wave and are not independently verified here. The $k$-range $0.022$ to $3.76\,h\,\mathrm{Mpc}^{-1}$ prevents direct measurement of $S(k=5\,h\,\mathrm{Mpc}^{-1})$, $S(k=10\,h\,\mathrm{Mpc}^{-1})$, $k_{\rm min}$ beyond $3.76\,h\,\mathrm{Mpc}^{-1}$, and the cooling upturn, which must be treated as limits. The fGas observable has only $3$ $M_{500c}$ bins and was not read, so the $S(k)$-$f_{b}$ correlation could not be quantified. Cosmology dependence at fixed baryonification, back-reaction on the dark matter component, and weak-lensing $S_{8}$ (structure growth parameter) impact were not established because no $\Omega_{m}$ or $\sigma_{8}$ contrasts and no Limber projection code were run. Tool budget exhaustion after list_observables, describe_parameters and list_files blocked all predict_observable, plot_observable_comparison, read_arxiv_chunk and cite executions in directions d-19, d-20 and d-23, and synthesis directions d-21 and d-23 were closed without a report file.

## Open directions
- Extract $S(k)$ with $1\sigma$ uncertainties from the six existing $799$-bin CSVs at $k=0.5,1\,h\,\mathrm{Mpc}^{-1}$ and measure $k(1\%)$ and $S_{\rm min}$ within $k \le 3.76\,h\,\mathrm{Mpc}^{-1}$ to benchmark against BAHAMAS and Horizon-AGN.
- Recover fGas values from the three $z=0$ files and fit $S(k=1\,h\,\mathrm{Mpc}^{-1})$ versus $f_{b}$ to test the SP($k$) mapping and link feedback to power suppression.
- Generate fiducial versus strong-AGN $S(k,z)$ at $z=0,0.5,1,2$ and compare $dS/dz$ to FLAMINGO and SP($k$) redshift trends to assess feedback dependence of evolution.
- Fetch and cite BCemu, BACCO, FLAMINGO and SP($k$) $S(k)$ benchmarks with verbatim quotes and accuracy statements to bracket HACC predictions across hydro suites.
- Establish weak-lensing impact via literature $C_{\ell}$ (angular power spectrum) scale cuts and marginalization numbers since no $C_{\ell}$ calculator is available.
