# Sterile Neutrino Dark Matter: Joint BBN and X-ray Constraints — Updated Report

## Abstract
This report updates joint constraints on sterile neutrino dark matter produced by Dodelson-Widrow mixing. The task asked to deepen the two weakest prior claims by rerunning emulators at contrasting parameters and adding primary literature. Contrasting X-ray and Big Bang Nucleosynthesis (BBN, the synthesis of light elements in the first minutes) calculations were run locally and on a hosted server. Dodelson-Widrow points at $m_s = 30$ to $50\,\mathrm{keV}$ are BBN-safe but underproduce dark matter, while Shi-Fuller (resonant production boosted by a lepton asymmetry) grids show the server cannot test the literature viable region. A seven-order lifetime discrepancy with secondary INTEGRAL/SPI quotes remains unresolved, and no primary-source X-ray limit table was completed.

## Background
Sterile neutrinos produced by active-sterile mixing were proposed as dark matter in arXiv:hep-ph/9303287, which defines the relic density relation between mass $m_s$ and mixing $\sin^2 2\theta$ that joint analyses test. Two independent claims of an unidentified $3.5\,\mathrm{keV}$ line in stacked clusters and in Andromeda and Perseus were reported in arXiv:1402.2301 and arXiv:1402.4119, providing a benchmark flux and mixing target near $m_s \approx 7.1\,\mathrm{keV}$ for decay $\nu_s \to \nu_a + \gamma$ with photon energy $E_\gamma = m_s/2$. A comprehensive review of production, structure formation, BBN $N_{\rm eff}$ (effective number of relativistic species) and X-ray limits is given in arXiv:1602.04816, which frames the joint exclusion plane. BBN constraints on thermalization and spectral distortions affecting helium and deuterium are detailed in arXiv:1506.05282, directly reproducible with BBN impact tools. Recent literature explores evasion via low reheating temperature, self-interactions, or twin-sector production, making joint BBN and X-ray scans the decisive test.

## Results

### BBN baselines and server validity
The hosted sterile-neutrino server reports BBN baselines of $Y_p = 0.2449 \pm 0.004$ for the primordial helium mass fraction (from Aver, Olive and Skillman) and $D/H = 2.547 \pm 0.025 \times 10^{-5}$ for deuterium to hydrogen (from Cooke, Pettini and Steidel), with Planck $N_{\rm eff} = 2.99 \pm 0.17$ at the cosmic microwave background. The BBN fit is stated to be valid for $N_{\rm eff} = 2.044$ to $6.044$ and for $m_s \lesssim 100\,\mathrm{keV}$ (relativistic at BBN), with $95\%$ exclusion at $\Delta\chi^2_{\rm BBN} > 3.84$ for one degree of freedom. This baseline description is not independently verified and relies on a truncated server help output, so the provenance of the quoted observational values remains to be confirmed with verbatim citations.

No new BBN impact plot was generated in this wave. Prior validated grids remain the only quantitative BBN test, and no check of the eV-scale short-baseline anomaly point was rerun.

### X-ray decay line predictions at contrasting masses
Three contrasting X-ray line predictions were computed with the hosted emulator assuming $f_{\rm DM}=1$ (all dark matter is sterile neutrinos) and whole-halo masses with no field-of-view cut. All use $\Gamma = 1.38\times10^{-32}\,(\sin^2 2\theta/10^{-10})\,(m_s/\mathrm{keV})^5\,\mathrm{s}^{-1}$ for the radiative decay width and $\tau = 1/\Gamma$ for the lifetime.

| $m_s$ ($\mathrm{keV}$) | $\sin^2 2\theta$ | $E_\gamma$ ($\mathrm{keV}$) | $\Gamma$ ($\mathrm{s}^{-1}$) | $\tau$ ($\mathrm{s}$) | $\tau$ ($\mathrm{yr}$) | MW flux ($\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$) | M31 flux ($\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$) | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $50$ | $3\times10^{-14}$ | $25$ | $1.28\times10^{-27}$ | $7.84\times10^{26}$ | $2.48\times10^{19}$ | $3.46$ | $5.09\times10^{-4}$ | Not excluded by tabulated limits |
| $7.1$ | $4\times10^{-10}$ | $3.55$ | $9.82\times10^{-28}$ | $1.02\times10^{27}$ | $3.23\times10^{19}$ | $18.7$ | $2.76\times10^{-3}$ | Excluded by NuSTAR M31 and XMM-Newton blank sky |
| $20$ | $1\times10^{-12}$ | $10$ | $4.36\times10^{-28}$ | $2.30\times10^{27}$ | $7.28\times10^{19}$ | $2.95$ | $4.34\times10^{-4}$ | Excluded by NuSTAR M31 |

The $50\,\mathrm{keV}$ point also predicts $2.62\times10^{-5}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ toward Perseus, $2.91\times10^{-5}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ toward Coma, and $9.52\times10^{-7}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ for a stacked sample. The $7.1\,\mathrm{keV}$ point predicts $1.42\times10^{-4}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ toward Perseus and $1.58\times10^{-4}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ toward Coma. The $20\,\mathrm{keV}$ point predicts $2.24\times10^{-5}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ toward Perseus and $2.49\times10^{-5}\,\mathrm{ph}\,\mathrm{s}^{-1}\,\mathrm{cm}^{-2}$ toward Coma. Together the three points verify the $\Gamma \propto m_s^5 \sin^2 2\theta$ scaling to within $2\%$ and flux scaling as $\Gamma/m_s \times M/d^2$.

[[FIGURE 15]]
Figure 15. NuSTAR 95% upper limits on $\sin^2 2\theta$ from the unfocused stray-light spectrum with previous constraints and theoretical lower bounds, showing the instrumental excess near $40\,\mathrm{keV}$.

The $7.1\,\mathrm{keV}$ mixing of $4\times10^{-10}$ is excluded by the NuSTAR M31 (Roach et al. 2020) and XMM-Newton blank-sky (Dessert et al. 2020) limits as tabulated in the server, while the $50\,\mathrm{keV}$ mixing of $3\times10^{-14}$ is not excluded under the same whole-halo assumption. No primary NuSTAR, XMM-Newton, XRISM, or INTEGRAL/SPI paper was read verbatim in this wave, so the $95\%$ confidence limits at $10$, $20$, $40$, and $50\,\mathrm{keV}$ remain secondary summaries without provenance.

A seven-order discrepancy persists at $m_s = 50\,\mathrm{keV}$ and $\sin^2 2\theta = 3\times10^{-14}$ between the tool lifetime of $7.84\times10^{26}\,\mathrm{s}$ and a secondary INTEGRAL/SPI quote near $10^{20}\,\mathrm{s}$, a factor of $7.8\times10^{6}$. This gap was not reconciled to $f_{\rm DM}$, halo profile, or $\sin^2 2\theta$ normalization within a factor of two.

[[FIGURE 30]]
Figure 30. X-ray line detections consistent with sterile neutrino dark matter from stacked clusters, Perseus, M31, and Galactic Center, with 1, 2, and 3 sigma regions.

### Dodelson-Widrow relic density and BBN safety
Dodelson-Widrow (non-resonant production via active-sterile mixing with no lepton asymmetry) grids were run locally via the hosted server and saved to `runs/261211_132147/sterile_nu_grid_DW_5d6c37.csv` and `runs/261211_132147/sterile_nu_grid_DW_a4a303.csv`.

| $m_s$ ($\mathrm{keV}$) | $\sin^2 2\theta$ | $\Delta N_{\rm eff}$ | $\Omega_s h^2$ | $\Delta\chi^2_{\rm BBN}$ | $\tau$ ($\mathrm{s}$) | BBN excluded ($95\%$) | Overcloses $\Omega_{\rm DM}h^2=0.12$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $40$ | $1\times10^{-12}$ | $2.47\times10^{-05}$ | $0.0106$ | $\approx 0$ | $2.35\times10^{25}$ | No | No |
| $40$ | $3\times10^{-14}$ | $7.4\times10^{-07}$ | $0.00032$ | $\approx 0$ | $7.8\times10^{26}$ | No | No |
| $40$ | $1\times10^{-14}$ | $2.5\times10^{-07}$ | $0.00011$ | $\approx 0$ | $2.35\times10^{27}$ | No | No |
| $50$ | $1\times10^{-12}$ | $2.5\times10^{-05}$ | $0.0158$ | $\approx 0$ | $2.35\times10^{25}$ | No | No |
| $50$ | $3\times10^{-14}$ | $8.7\times10^{-07}$ | $0.00047$ | $\approx 0$ | $7.84\times10^{26}$ | No | No |
| $50$ | $1\times10^{-14}$ | $2.9\times10^{-07}$ | $0.00016$ | $\approx 0$ | $7.18\times10^{27}$ | No | No |
| $30$ | $1\times10^{-12}$ | $1.96\times10^{-05}$ | $0.0063$ | $\approx 0$ | $3.0\times10^{26}$ | No | No |

Across $m_s = 40$ to $50\,\mathrm{keV}$ with $\sin^2 2\theta = 10^{-14}$ to $10^{-12}$, $\Delta N_{\rm eff}$ ranges from $2.9\times10^{-07}$ to $2.5\times10^{-05}$ and $\Omega_s h^2$ from $0.00011$ to $0.0158$, with $\Delta\chi^2_{\rm BBN} \approx 0$ and zero of six points BBN-excluded or overclosing. The $30\,\mathrm{keV}$ contrast at $\sin^2 2\theta = 10^{-12}$ gives $\Delta N_{\rm eff} = 1.96\times10^{-05}$ and $\Omega_s h^2 = 0.0063$, BBN-safe but underproducing the observed $\Omega_{\rm DM}h^2 = 0.12$ by a factor of $19$. This demonstrates that BBN alone does not constrain the Dodelson-Widrow relic line at keV masses, so X-ray limits are the decisive test for minimal production.

### Shi-Fuller resonant production and server limitations
Shi-Fuller grids (resonant production enhanced by a lepton asymmetry $L$, the excess of leptons over antileptons) were run at $m_s = 10$, $20$, $30\,\mathrm{keV}$ with $\sin^2 2\theta = 10^{-14}$ at $L = 0.01$ and $L = 0.1$, saved to `runs/261211_132147/sterile_nu_grid_SF_4e91da.csv` and `runs/261211_132147/sterile_nu_grid_SF_7698c7.csv`.

| $m_s$ ($\mathrm{keV}$) | $L$ | $\Delta N_{\rm eff}$ | $\Omega_s h^2$ | $\Delta\chi^2_{\rm BBN}$ | Overcloses |
| --- | --- | --- | --- | --- | --- |
| $10$ | $0.01$ | $8.13\times10^{-09}$ | $0.39$ | $\approx 0$ | Yes |
| $20$ | $0.01$ | $1.42\times10^{-08}$ | $1.55$ | $\approx 0$ | Yes |
| $30$ | $0.01$ | $1.96\times10^{-08}$ | $3.49$ | $\approx 0$ | Yes |
| $10$ | $0.1$ | $8.13\times10^{-09}$ | $1.22$ | $\approx 0$ | Yes |
| $20$ | $0.1$ | $1.42\times10^{-08}$ | $4.90$ | $\approx 0$ | Yes |
| $30$ | $0.1$ | $1.96\times10^{-08}$ | $11.0$ | $\approx 0$ | Yes |

$\Delta N_{\rm eff}$ is identical at $L = 0.01$ and $L = 0.1$ for each mass, and $\Delta\chi^2_{\rm BBN} \approx 0$ in all cases, while $\Omega_s h^2$ overcloses by factors of $3$ to $92$. This pattern shows the server uses a heuristic $\Delta N_{\rm eff} = 0.1 \times$ Dodelson-Widrow with no electron-neutrino chemical potential $\xi_e$ in the BBN network and caps $L$ at $0.1$. The literature viable region at $L \gtrsim 0.5$, $m_s \gtrsim 10\,\mathrm{keV}$, and $\sin^2 2\theta \lesssim 10^{-14}$ is therefore untestable with this tool, and the BBN-allowed result is trivial rather than a physical constraint. No 2024 to 2026 production-mechanism paper on flavor-dependent asymmetry or reheating branching ratio was fully read with verbatim quotes.

[[FIGURE 29]]
Figure 29. Final sign of lepton asymmetry as a function of mass splitting and mixing angle for $\nu_\tau \leftrightarrow \nu_s$ mixing, illustrating chaotic sign generation.

### Structure formation framework
Figures from Viel et al. 2005 (arXiv:astro-ph/0501562) were retrieved to `runs/261211_132147/figures_astro-ph_0501562/` as `fig01_1.png`, `fig01_2.png`, `fig02.png`, and `fig03.png`, showing the warm dark matter transfer function $T(k)$ (the suppression of small-scale power relative to cold dark matter) and flux power suppression.

[[FIGURE 45]]
Figure 45. Warm dark matter transfer function $T(k)$ for pure and mixed models with varying $T_x/T_\nu$ and corresponding particle masses.

[[FIGURE 47]]
Figure 47. Fractional difference of flux power spectrum between warm and cold dark matter hydrodynamical simulations at $z = 2.5$, $3$, and $4$ for thermal masses $0.5$ to $8\,\mathrm{keV}$.

[[FIGURE 48]]
Figure 48. Bias function $b^2(k)$ between flux power and linear matter power for cold versus $1\,\mathrm{keV}$ warm dark matter.

The verbatim coefficient $m_s = 4.43\,\mathrm{keV}\,(m_{\rm th}/1\,\mathrm{keV})^{4/3}$ for translating a thermal warm dark matter mass $m_{\rm th}$ to a sterile neutrino mass was not quoted from full text, and translations at $7.1$, $10$, $20$, and $50\,\mathrm{keV}$ were not computed. No per-mechanism viability table combining X-ray, BBN, and Lyman-alpha (absorption by intergalactic hydrogen) bounds was built.

## Discussion
The contrasting runs confirm that BBN is not the limiting factor for keV Dodelson-Widrow dark matter. $\Delta N_{\rm eff}$ values of $10^{-7}$ to $10^{-5}$ are far below the Planck uncertainty of $0.17$ and the BBN sensitivity, so $\Delta\chi^2_{\rm BBN} \approx 0$ across all tested keV points. This agrees with arXiv:1506.05282 and arXiv:1602.04816, where eV-scale thermalized steriles are BBN-excluded but keV dark matter is BBN-allowed. The decisive test is therefore the X-ray decay line, where the $7.1\,\mathrm{keV}$ benchmark at $\sin^2 2\theta = 4\times10^{-10}$ is excluded by NuSTAR M31 and XMM-Newton blank-sky limits, while a $50\,\mathrm{keV}$ point at $3\times10^{-14}$ is not excluded under whole-halo $f_{\rm DM}=1$ fluxes.

Tension remains with secondary INTEGRAL/SPI summaries that quote $\tau \sim 10^{20}\,\mathrm{s}$ at $50\,\mathrm{keV}$ and $3\times10^{-14}$, seven orders below the tool value of $7.84\times10^{26}\,\mathrm{s}$. Without a primary paper defining $f_{\rm DM}$, halo profile, and $\sin^2 2\theta$ normalization, the conversion cannot be reconciled within a factor of two. The Shi-Fuller results illustrate a tool limitation rather than a physical bound: identical $\Delta N_{\rm eff}$ at $L = 0.01$ and $0.1$ and overclosure at all tested masses show the server does not model resonant enhancement or $\xi_e$ effects on $Y_p$, so claims that $L \gtrsim 0.5$ evades BBN and X-ray limits remain analytically inferred.

Dead ends encountered were:
- Fetching Fig. 3 of arXiv:2405.17861 via HTML failed because the paper is PDF-only with tikz/pgfplots figures, leaving $95\%$ limits at $10$, $20$, and $40\,\mathrm{keV}$ numerically unread.
- Collecting prior scan CSVs and exclusion figures from `runs/261211_132147`, `261211_130047`, and `261211_132142` found no files, preventing rebuild of joint tables.
- Synthesizing an updated report with five quantitative tables and verbatim quotes was blocked after three tool calls, with no `plot_sterile_nu_bbn_impact` or `check_sterile_nu_sbl_anomaly` outputs and no `report.md` written.

## Limitations
What could not be established and why:
- Primary-source X-ray limits at $7.1$, $10$, $20$, $40$, and $50\,\mathrm{keV}$ with provenance were not extracted, because the tool budget was exhausted after four calls in the first wave and two calls in the second, and HTML figure extraction does not work for arXiv:2405.17861.
- The seven-order SPI lifetime versus mixing discrepancy was not resolved, because no INTEGRAL/SPI paper was read to check $f_{\rm DM}$, profile, and normalization definitions.
- Shi-Fuller viability at $L \gtrsim 0.5$ and reheating branching ratios near $10^{-4}$ were not tested, because the server caps $L$ at $0.1$ and has no inflaton-decay mechanism, and no analytic $\xi_e$ correction to $Y_p$ was applied.
- BBN baseline provenance and the shift in $\Delta N_{\rm eff} < 0.5$ to $0.6$ bounds between brief values ($Y_p = 0.245 \pm 0.003$, $D/H = 2.53 \pm 0.03 \times 10^{-5}$) and server values were not quantified, because the server help output was truncated and no BBN scan was rerun.
- Structure-formation translations using $m_s = 4.43\,\mathrm{keV}\,(m_{\rm th}/1\,\mathrm{keV})^{4/3}$ and the Dodelson-Widrow normalization factor of $3$ to $17$ versus Abazajian 2017 Eq. 37 were not verified, because no full-text read was completed within budget.
- No facility (high-performance computing) call was made; every computation ran locally or on the hosted server, and prior run directories contained only four CSVs and four Viel figures.

## Open directions
- Quantify X-ray exclusion of the Dodelson-Widrow relic line by numerically reading primary NuSTAR, XMM-Newton, XRISM, and INTEGRAL/SPI $95\%$ limits at $7.1$, $10$, $20$, $40$, and $50\,\mathrm{keV}$ and comparing to server fluxes with documented $f_{\rm DM}$ and profile.
- Establish BBN baseline provenance and compute the $95\%$ $\Delta N_{\rm eff}$ bound under both brief and server $Y_p$ and $D/H$ values, including joint $\Delta N_{\rm eff}$ and $\xi_e$ degeneracy.
- Test Shi-Fuller and reheating islands at $L \gtrsim 0.5$ and branching ratio $\sim 10^{-4}$ with an analytic $\xi_e$ correction to $Y_p$ or a BBN code that includes lepton asymmetry, bypassing the server $L \le 0.1$ cap.
- Resolve the Dodelson-Widrow normalization discrepancy between server, brief formula and Abazajian 1705.01837 Eq.37 to locate where $\Omega_s h^2 = 0.12$ crosses the X-ray ceiling and whether any mass survives.
- Apply Lyman-alpha and satellite structure-formation bounds alongside X-ray limits to test whether colder Shi-Fuller or inflaton-decay spectra rescue $m_s \sim 10\,\mathrm{keV}$ from $m_{\rm th} > 8.4\,\mathrm{keV}$ requirements.
- Reconcile the 7-dex INTEGRAL/SPI lifetime to mixing conversion at $40$ to $50\,\mathrm{keV}$ by reading the primary definition of $f_{\rm DM}$, halo profile and $\sin^2 2\theta$ normalization.
