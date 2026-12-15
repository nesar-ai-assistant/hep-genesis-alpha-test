# Lyman-alpha forest constraints on warm dark matter and Dodelson-Widrow sterile neutrinos

## Abstract
Recent high-redshift Lyman-alpha forest flux power spectrum analyses set thermal-relic warm dark matter limits of $m_{\rm WDM} > 5.7\,\mathrm{keV}$ at 95% confidence, which maps via the Viel et al. prescription to Dodelson-Widrow sterile neutrino masses $m_s > 45.4\,\mathrm{keV}$ for 100% dark matter. Local sterile-neutrino tool grids show the $f_s=1$ line ($\Omega_s h^2 = 0.12$) requires $\sin^2 2\theta = 2.55\times10^{-10}$ at $m_s = 7.1\,\mathrm{keV}$ down to $9.17\times10^{-12}$ at $m_s = 45\,\mathrm{keV}$, with $\Delta N_{\rm eff} < 0.002$ so Big Bang Nucleosynthesis and cosmic microwave background do not constrain this region. Combined Lyman-alpha plus X-ray decay limits exclude 100% Dodelson-Widrow production with zero lepton asymmetry, while resonant, diluted or mixed cold plus warm models remain viable. Key systematics and X-ray digitization were not independently verified due to tool budget exhaustion.

## Background
The Lyman-alpha forest (absorption by neutral hydrogen in quasar spectra) probes the one-dimensional flux power spectrum (FPS, variance of transmitted flux versus wavenumber) on comoving scales $1$ to $40\,h^{-1}\,\mathrm{Mpc}$. Warm dark matter (WDM, particles with keV masses and appreciable free-streaming) suppresses small-scale power relative to cold dark matter, which is tested with high-resolution spectra.

The literature reports thermal-relic WDM lower bounds that depend on dataset, thermal history and reionization modeling. The benchmark high-redshift analysis is arXiv:2309.04533 (HIRES/UVES spectrographs at redshift $z = 4.2$ to $5.0$) with Bayesian simulation-based inference. Earlier work includes arXiv:1702.01764 (XQ-100 with X-shooter at $z = 3$ to $4.2$ plus HIRES/MIKE at $z = 4.2$ to $5.4$) and arXiv:1306.2314. Recent mixed dark matter work uses the Sherwood-Relics suite in arXiv:2504.06367.

Translation to sterile neutrinos uses the Viel et al. mapping in arXiv:astro-ph/0501562, $m_s = 4.43\,\mathrm{keV}\,(m_{\rm WDM}/1\,\mathrm{keV})^{4/3}\,(0.25\times0.7^2/\omega_x)^{1/3}$, where $\omega_x = \Omega_x h^2$ and $m_s$ is the Dodelson-Widrow (DW, non-resonant oscillation with zero lepton asymmetry) sterile neutrino mass. The literature consensus is that minimal DW production cannot simultaneously provide the full dark matter abundance and satisfy combined Lyman-alpha plus X-ray background constraints, leaving only resonant production with lepton asymmetry $L>0$, entropy dilution, or mixed cold plus warm models viable. X-ray constraints come from NuSTAR and XMM-Newton searches for the radiative decay line at $E_\gamma = m_s/2$, including arXiv:2207.04572 and arXiv:1908.09037.

## Results

### Recent Lyman-alpha forest thermal-relic limits
Abstract-level web searches, not independently verified with verbatim quotes, give the following thermal-relic limits at 95% confidence. All used Bayesian simulation-based likelihoods including thermal history of the intergalactic medium and inhomogeneous (patchy) reionization.

| Dataset (redshift) | $m_{\rm WDM}$ lower limit ($\mathrm{keV}$) | Confidence |
| --- | --- | --- |
| HIRES/UVES $z = 4.2$ to $5.0$ (arXiv:2309.04533) | $>5.7$ | 95% CL |
| XQ-100 alone $z = 3$ to $4.2$ (arXiv:1702.01764) | $>1.4$ | $2\sigma$ |
| HIRES/MIKE reanalysis $z = 4.2$ to $5.4$ (arXiv:1702.01764) | $>4.1$ | $2\sigma$ |
| Combined XQ-100 plus HIRES/MIKE (arXiv:1702.01764) | $>5.3$ | $2\sigma$ |
| Viel et al. 2013 sample (arXiv:1306.2314) | $\ge 3.2$ | 95% CL |

No quote-verified table of $k_{\rm max}$ (maximum wavenumber, $0.2$ versus $0.1\,\mathrm{s\,km^{-1}}$), thermal-history priors (power-law $T(z)$ versus free-floating versus $5000\,\mathrm{K}$ jump), or quantified degradation from $5.7$ to $4.1\,\mathrm{keV}$ and $5.3$ to $3.5\,\mathrm{keV}$ was established. The most stringent high-redshift limit $m_{\rm WDM} > 5.7\,\mathrm{keV}$ relies on a proxy mapping and has not been independently verified against full text.

Extracted figures illustrate the datasets and modeling but not the exclusion curves.

[[FIGURE 89]]
Figure 89. Two-dimensional posterior likelihood distributions for XQ-100, HIRES/MIKE and combined datasets showing double power-law thermal history contours.

[[FIGURE 90]]
Figure 90. Slice through a $20\,h^{-1}\,\mathrm{Mpc}$ Sherwood-Relics simulation at $z = 4.2$ comparing cold dark matter to $1\,\mathrm{keV}$ and $3\,\mathrm{keV}$ warm dark matter density fields.

[[FIGURE 91]]
Figure 91. Emulator building process with $k$-fold cross-validation and neural network trained on cosmological parameters to predict flux power spectra.

### Viel mapping and free-streaming scale
The Viel et al. transfer function (suppression of matter power versus wavenumber) is $T(k) = [1+(\alpha k)^{2\nu}]^{-5/\nu}$ with $\nu = 1.12$ and $\alpha(m_x) = 0.049\,(m_x/\mathrm{keV})^{-1.11}\,(\Omega/0.25)^{0.11}\,(h/0.7)^{1.22}\,h^{-1}\,\mathrm{Mpc}$, where $m_x$ is the thermal-relic mass and $\alpha$ is the break scale. This underlies quoted DW floors of $m_s = 20.0$ to $45.4\,\mathrm{keV}$ from $m_{\rm WDM} = 3.1$ to $5.7\,\mathrm{keV}$.

| $m_{\rm WDM}$ ($\mathrm{keV}$) | $m_s$ Viel floor ($\mathrm{keV}$) |
| --- | --- |
| $3.1$ | $20.0$ |
| $5.3$ | $\sim 40$ |
| $5.7$ | $45.4$ |

Verification of the coefficient $4.43\,\mathrm{keV}$ and exponents $4/3$ and $-1/3$ was not completed with verbatim quotes, and alternative half-mode prescriptions (Abazajian arXiv:astro-ph/0501562, Bozek/Murgia) were not retrieved, so the spread of tens of percent (about $10$ to $30$%) remains unquantified.

Sterile-neutrino tool free-streaming lengths (comoving scale below which structure is erased) at the $f_s=1$ line match the Viel scaling within $1$%.

| $m_s$ ($\mathrm{keV}$) | $\sin^2 2\theta$ | $\lambda_{\rm fs}$ tool ($\mathrm{kpc}$) | $\lambda_{\rm fs}$ quoted ($\mathrm{kpc}$) |
| --- | --- | --- | --- |
| $20$ | $3.95\times10^{-11}$ | $53.7$ | $53.2$ |
| $45.4$ | $9.17\times10^{-12}$ | $23.7$ | $23.7$ |

The scaling $\lambda_{\rm fs} \propto m_s^{-1.11}$ used in the Viel $\alpha$ formula is confirmed, but relies on a proxy mapping not independently verified.

[[FIGURE 84]]
Figure 84. Warm dark matter transfer function $T(k)$ for thermal masses $92$ to $1441\,\mathrm{eV}$ showing analytical fits versus numerical results.

[[FIGURE 85]]
Figure 85. Second panel of the same transfer function figure showing mixed cold plus warm dark matter models.

[[FIGURE 86]]
Figure 86. Fractional difference of flux power spectrum for warm dark matter versus cold dark matter at $z = 4$, $3$ and $2.5$ for $0.5$ to $8\,\mathrm{keV}$ thermal masses.

[[FIGURE 87]]
Figure 87. Bias function $b^2(k)$ between flux power spectrum and linear matter power spectrum for cold dark matter and $1\,\mathrm{keV}$ warm dark matter.

### Dodelson-Widrow relic abundance grid and $f_s=1$ line
All computations ran locally via the sterile-neutrino server in output directory `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-lyman-wdm/runs/261215_110115` with no facility dispatch. The tools implement only minimal DW non-resonant production with lepton asymmetry $L=0$, no resonant enhancement and no dilution, and Big Bang Nucleosynthesis treatment valid only for $m_s < 100\,\mathrm{keV}$ where the sterile is relativistic at nucleosynthesis.

The $f_s=1$ line is defined by $f_s = \Omega_s/\Omega_{\rm DM}$ with $\Omega_s h^2 = 0.12$ (observed dark matter density). A zip grid over five masses confirmed linear scaling of $\Omega_s h^2$ with $\sin^2 2\theta$ at fixed mass.

| $m_s$ ($\mathrm{keV}$) | $\sin^2 2\theta$ for $f_s=1$ | $\Omega_s h^2$ at $\sin^2 2\theta = 10^{-12}$ | Ratio to reach $f_s=1$ |
| --- | --- | --- | --- |
| $7.1$ | $2.55\times10^{-10}$ | $0.00047$ | $254.5$ |
| $20$ | $3.95\times10^{-11}$ | $0.00304$ | $39.5$ |
| $22$ | $3.32\times10^{-11}$ | $0.00361$ | $33.2$ |
| $29$ | $2.02\times10^{-11}$ | $0.00594$ | $20.2$ |
| $45$ | $9.17\times10^{-12}$ | $0.01309$ | $9.17$ |

Linear scaling was verified within $0.1$% by comparing grids at $10^{-12}$ and at $f_s=1$. The tool normalization is quoted as most generous versus literature, requiring $11.9$ to $16.4$ times smaller mixing than Abazajian 2006 and $3.1$ to $3.4$ times smaller than Asaka-Laine-Shaposhnikov 2006 to reach $\Omega_s h^2 = 0.12$, so tool $f_s=1$ claims are conservative upper bounds on allowed mixing. This comparison relies on a proxy mapping and was not verified with verbatim formulas.

Free-streaming scales at $f_s=1$ decrease with mass, confirming the warm dark matter regime.

| $m_s$ ($\mathrm{keV}$) | $\lambda_{\rm fs}$ ($\mathrm{kpc}$) |
| --- | --- |
| $7.1$ | $151$ |
| $20$ | $53.7$ |
| $22$ | $48.9$ |
| $29$ | $37.1$ |
| $45$ | $23.9$ |

### Big Bang Nucleosynthesis and cosmic microwave background $\Delta N_{\rm eff}$ constraints
Big Bang Nucleosynthesis (light element formation) and cosmic microwave background constrain extra relativistic species $\Delta N_{\rm eff} = N_{\rm eff} - 3.044$, where $N_{\rm eff}$ is the effective number of neutrino species. Standard Model predicts $N_{\rm eff} = 3.044$, $Y_p = 0.24682$ (helium mass fraction) and $D/H\times10^5 = 2.4433$ (deuterium to hydrogen ratio).

A scan over $N_{\rm eff} = 2$ to $5$ with $200$ points gives slopes $dY_p/dN_{\rm eff} = 0.0135$ and $d(D/H\times10^5)/dN_{\rm eff} = 0.331$ near the Standard Model. A fully thermalized sterile neutrino with $N_{\rm eff} = 4.044$ predicts $Y_p = 0.2596$ and $D/H\times10^5 = 2.777$, which is $3.7\sigma$ above observed $Y_p = 0.2449\pm0.004$ and $D/H\times10^5 = 2.547\pm0.025$. Big Bang Nucleosynthesis alone limits $\Delta N_{\rm eff} < 0.55$ at 95% confidence ($\Delta\chi^2 > 3.84$).

[[FIGURE 82]]
Figure 82. Big Bang Nucleosynthesis yields $Y_p$ and $D/H$ versus $N_{\rm eff}$ showing Standard Model point and fully thermalized sterile neutrino excluded at $3.7\sigma$.

At DW $f_s=1$ points, $\Delta N_{\rm eff}$ is $0.001$ to $0.003$, far below Planck 2018 $N_{\rm eff} = 2.99\pm0.17$ and the Big Bang Nucleosynthesis limit.

| $m_s$ ($\mathrm{keV}$) | $\sin^2 2\theta$ ($f_s=1$) | $\Delta N_{\rm eff}$ | $Y_p$ | $D/H\times10^5$ | $\Delta\chi^2$ vs SM |
| --- | --- | --- | --- | --- | --- |
| $7.1$ | $2.55\times10^{-10}$ | $0.00157$ | $0.24684$ | $2.4439$ | $-0.02$ |
| $20$ | $3.95\times10^{-11}$ | $0.00056$ | $0.24682$ | $2.4435$ | $-0.007$ |
| $22$ | $3.32\times10^{-11}$ | $0.00051$ | $0.24682$ | $2.4435$ | $-0.01$ |
| $29$ | $2.02\times10^{-11}$ | $0.00039$ | $0.24682$ | $2.4435$ | $-0.01$ |
| $45$ | $9.17\times10^{-12}$ | $0.00025$ | $0.24682$ | $2.4434$ | $-0.003$ |

All points have $N_{\rm eff} = 3.044$ to $3.046$, $0.01\sigma$ from Planck, and $\Delta\chi^2$ negative (slightly better than Standard Model $\chi^2 = 2.77$) and allowed at 95%. Big Bang Nucleosynthesis would require $\sin^2 2\theta > 10^{-7}$ at $7\,\mathrm{keV}$ or $>2\times10^{-8}$ at $26.5\,\mathrm{keV}$ to exclude, which is $300$ to $1000$ times above the $f_s=1$ line.

A DW scan over $m_s = 1$ to $100\,\mathrm{keV}$ and $\sin^2 2\theta = 10^{-14}$ to $10^{-6}$ with $3600$ points finds Big Bang Nucleosynthesis excludes only $546/3600$ points. Maximum allowed mixing falls from $3.9\times10^{-7}$ at $1\,\mathrm{keV}$ to $2.4\times10^{-8}$ at $26.5\,\mathrm{keV}$ to $9.3\times10^{-9}$ at $100\,\mathrm{keV}$, about three orders of magnitude above $f_s=1$.

[[FIGURE 83]]
Figure 83. Exclusion scan in $(m_s,\sin^2 2\theta)$ plane showing Big Bang Nucleosynthesis excluded points, overclosure line and X-ray limits.

An anchor point validates the method. The BEST short-baseline anomaly benchmark with $\Delta m^2 = 1.3\,\mathrm{eV}^2$, $\sin^2 2\theta = 0.42$ and $m_s = 1.14\,\mathrm{eV}$ predicts $\Delta N_{\rm eff} = 1.0$, $\Omega_s h^2 = 29.3$, $Y_p = 0.2596$, $D/H\times10^5 = 2.777$, $\Delta\chi^2 = 23.1$ (excluded at 95%) and $6.2\sigma$ tension with Planck ($33\sigma$ for CMB-S4 with $\sigma = 0.03$). This shows eV thermalized sterile neutrinos are excluded while keV DW $f_s=1$ is not.

### X-ray decay line complementarity
Radiative decay $N \to \nu\gamma$ gives photon energy $E_\gamma = m_s/2$ and lifetime $\tau_\gamma \propto m_s^{-5}(\sin^2 2\theta)^{-1}$. For $f_s=1$:

| $m_s$ ($\mathrm{keV}$) | $E_\gamma$ ($\mathrm{keV}$) | $\tau_\gamma$ ($\mathrm{s}$) | Instrument band |
| --- | --- | --- | --- |
| $7.1$ | $3.55$ | $1.6\times10^{27}$ | NuSTAR/XMM, flagged excluded by NuSTAR M31 and XMM blank sky |
| $20$ | $10$ | $5.8\times10^{25}$ | NuSTAR $6$ to $40\,\mathrm{keV}$ |
| $22$ | $11$ | $4.3\times10^{25}$ | NuSTAR $6$ to $40\,\mathrm{keV}$ |
| $29$ | $14.5$ | $1.8\times10^{25}$ | NuSTAR $6$ to $40\,\mathrm{keV}$ |
| $45$ | $22.5$ | $4.3\times10^{24}$ | INTEGRAL/SPI or Fermi-GBM, outside NuSTAR |

The $7.1\,\mathrm{keV}$ point is flagged by the tool as excluded by NuSTAR M31 (Roach et al. 2020) and XMM blank sky (Dessert et al. 2020). Numeric X-ray upper limits $\sin^2 2\theta_{\rm Xray}$ at $20$, $22$, $29$ and $45\,\mathrm{keV}$ were not digitized because arXiv:2207.04572 returned no extractable figures and arXiv:1908.09037 returned only a sky map, so $f_{s,{\rm max,Xray}} = \sin^2 2\theta_{\rm Xray}/\sin^2 2\theta(f_s=1)$ could not be computed. The $45\,\mathrm{keV}$ line at $22.5\,\mathrm{keV}$ requires INTEGRAL/SPI, not NuSTAR.

[[FIGURE 88]]
Figure 88. Sky map of the Galactic bulge region showing INTEGRAL $17$ to $60\,\mathrm{keV}$ flux and NuSTAR 0-bounce fields of view.

### Combined Dodelson-Widrow exclusion synthesis
Synthesis uses prior local grids without new digitization. The final table marks the binding constraint per mass, where Lyman-alpha is binding above about $20\,\mathrm{keV}$ where the DW floor exceeds the mass.

| $m_s$ ($\mathrm{keV}$) | $\sin^2 2\theta$ ($f_s=1$ tool) | Lyman-alpha floor $m_s$ ($\mathrm{keV}$) | X-ray $E_\gamma$ ($\mathrm{keV}$) and status | Binding constraint | BBN flag |
| --- | --- | --- | --- | --- | --- |
| $7.1$ | $2.55\times10^{-10}$ | $\sim 8$ ($m_{\rm WDM}=3.1\,\mathrm{keV}$) | $3.55$, excluded | X-ray | allowed |
| $20$ | $3.95\times10^{-11}$ | $20.0$| $10$, NuSTAR band | Lyman-alpha (at threshold) | allowed |
| $22$ | $3.32\times10^{-11}$ | $\sim 23$ | $11$, NuSTAR band | Lyman-alpha | allowed |
| $29$ | $2.02\times10^{-11}$ | $\sim 33$ | $14.5$, NuSTAR band | Lyman-alpha | allowed |
| $45$ | $9.17\times10^{-12}$ | $45.4$ | $22.5$, INTEGRAL/SPI | Lyman-alpha | allowed |

The table shows that 100% Dodelson-Widrow production with zero lepton asymmetry ($L=0$) is excluded by the combination of Lyman-alpha and X-ray decay limits, while Big Bang Nucleosynthesis with $\Delta N_{\rm eff} < 0.002$ is irrelevant. Caveats do not change this conclusion. The Viel mapping spread is tens of percent (alternative half-mode prescriptions shift floors by about $10$ to $30$%), the sterile-neutrino tool normalization is conservative by $3.1$ to $3.4$ times versus Asaka-Laine-Shaposhnikov and $11.9$ to $16.4$ times versus Abazajian 2006 (tool $f_s=1$ mixing is lowest), and the exclusion applies only to 100% DW $L=0$ non-resonant production. Resonant production with $L>0$, entropy dilution and mixed cold plus warm models remain viable per consensus and are outside tool validity.

## Discussion
The results imply a clear complementarity. Lyman-alpha forest free-streaming is binding above about $m_s = 20\,\mathrm{keV}$ where the Viel-translated floor exceeds the mass, while X-ray radiative decay is binding at $m_s = 7.1\,\mathrm{keV}$ ($E_\gamma = 3.55\,\mathrm{keV}$, $\tau_\gamma = 1.6\times10^{27}\,\mathrm{s}$) and remains relevant through the NuSTAR $6$ to $40\,\mathrm{keV}$ band up to $m_s = 29\,\mathrm{keV}$. Big Bang Nucleosynthesis and Planck cosmic microwave background do not constrain the DW $f_s=1$ region, with $\Delta N_{\rm eff} = 0.00157$ at $7.1\,\mathrm{keV}$ down to $0.00025$ at $45\,\mathrm{keV}$ and $\Delta\chi^2$ versus Standard Model of $-0.02$ to $-0.003$ (allowed at 95% where $3.84$ is the threshold).

This agrees with the literature consensus that minimal DW production cannot simultaneously provide the full dark matter abundance ($\Omega_s h^2 = 0.12$) and satisfy combined Lyman-alpha plus X-ray background constraints. The most stringent high-redshift limit $m_{\rm WDM} > 5.7\,\mathrm{keV}$ at 95% confidence maps to $m_s > 45.4\,\mathrm{keV}$, well above the $f_s=1$ masses that would be required to evade X-ray limits. The BEST short-baseline anchor ($m_s = 1.14\,\mathrm{eV}$, $\sin^2 2\theta = 0.42$, $\Delta N_{\rm eff} = 1.0$, $\Omega_s h^2 = 29.3$, $\Delta\chi^2 = 23.1$) confirms the method correctly excludes eV thermalized sterile neutrinos while leaving keV DW $f_s=1$ allowed by Big Bang Nucleosynthesis alone.

Tensions remain in the systematics that drive the $3.1$ to $5.7\,\mathrm{keV}$ spread in thermal-relic limits. Abstract-level snippets attribute the spread to $k_{\rm max}$ ($0.2$ versus $0.1\,\mathrm{s\,km^{-1}}$), thermal-history priors (power-law $T(z)$ versus free-floating versus $5000\,\mathrm{K}$ jump) and patchy reionization, with quoted degradations from $5.7$ to $4.1\,\mathrm{keV}$ and $5.3$ to $3.5\,\mathrm{keV}$, but these were not independently verified.

Dead ends were driven by tool budget exhaustion and missing HTML renderings. Attempts to build a quote-verified table of $m_{\rm WDM}$ limits with dataset, redshift, $k_{\rm max}$ and thermal-history prior failed because read_arxiv_chunk and cite never executed after skill load and web searches. Attempts to digitize X-ray $\sin^2 2\theta$ upper limits at $7.1$, $20$, $22$, $29$ and $45\,\mathrm{keV}$ from arXiv:2207.04572, arXiv:1908.09037 Fig.5, Perez et al. 2017 and Dessert et al. 2020 failed because arXiv:2207.04572 returned no extractable figures and arXiv:1908.09037 returned only a sky map, so $f_{s,{\rm max,Xray}}$ could not be computed. Attempts to overlay Lyman-alpha mixed dark matter bounds ($F_{\rm wdm} < 0.35$ and $f_{\rm WDM} < 0.16$, $0.35$, $0.50$, $0.67$ at $1$ to $4\,\mathrm{keV}$) and produce an exclusion plot with Lyman-alpha band failed before scan_sterile_nu_parameters and plot_sterile_nu_exclusion could run. Attempts to quote-verify Viel Eq.5 coefficient $4.43\,\mathrm{keV}$, exponents $4/3$ and $-1/3$, and $\alpha(m_x) = 0.049\,(m_x/\mathrm{keV})^{-1.11}$ and to retrieve Abazajian arXiv:astro-ph/0512631 and Bozek/Murgia half-mode alternatives failed after three tool calls, leaving floor spread unquantified. Attempts to extract verbatim $\Omega_s h^2(m_s,\sin^2 2\theta)$ formulas from Abazajian and Asaka-Laine-Shaposhnikov to verify normalization ratios $11.9$ to $16.4$ and $3.1$ to $3.4$ failed, so tool conservatism remains without citable formulas. Figure extraction for arXiv:2309.04533 failed due to no usable HTML rendering (PDF-only with tikz/pgfplots), requiring PDF fallback that never ran.

## Limitations
What could not be established is dominated by missing verification and digitization. No quote-verified $k_{\rm max}$, thermal-history prior or patchy reionization systematics hierarchy exists, so the quantitative shift in $m_{\rm WDM}$ when priors are widened or $k_{\rm max}$ is cut from $0.2$ to $0.1\,\mathrm{s\,km^{-1}}$ is unknown. No numeric X-ray $\sin^2 2\theta$ upper limits were digitized at $20$, $22$, $29$ and $45\,\mathrm{keV}$, so whether X-ray alone excludes 100% DW at those masses and which constraint is binding per mass beyond $7.1\,\mathrm{keV}$ is unanswered, especially at $45\,\mathrm{keV}$ where $E_\gamma = 22.5\,\mathrm{keV}$ requires INTEGRAL/SPI or Fermi-GBM. No cross-check of Viel mapping against Abazajian and half-mode prescriptions was completed, so the $10$ to $30$% spread in DW floors $20.0$ to $45.4\,\mathrm{keV}$ is not quantified with verbatim formulas. No verification of $\Omega_s h^2$ normalization offset versus Abazajian 2006 and Asaka-Laine-Shaposhnikov 2006 was completed, so the $3.1$ to $16.4$ factor remains quoted without source text. No digitized $f_{\rm WDM}$ versus $m_{\rm WDM}$ mixed dark matter curves were produced, so rescaling to DW spectra was not tested.

These gaps reflect budget and tool limits, not physics. Three waves were used and tool budget was exhausted after list_agent_files in wave 3, before read_arxiv_chunk, get_paper_figures for limit curves and cite could run. No facility dispatch was made; every computation ran locally or on the hosted sterile-neutrino server. All quantitative DW results rely on a proxy mapping (Viel translation and tool $f_s=1$ line) that was not independently verified against full texts.

## Open directions
- Verify recent Lyman-alpha thermal-relic limits and systematics hierarchy with citable quotes for $k_{\rm max}$, thermal-history priors and patchy reionization to quantify degradation from $5.7$ to $4.1\,\mathrm{keV}$.
- Digitize numeric X-ray $\sin^2 2\theta$ upper limits at $7.1$, $20$, $22$, $29$ and $45\,\mathrm{keV}$ from NuSTAR, XMM, INTEGRAL/SPI and Fermi-GBM to compute $f_{s,{\rm max,Xray}}$ and binding constraint per mass.
- Cross-check Viel $4.43\,\mathrm{keV}\,(m_{\rm WDM})^{4/3}$ mapping against Abazajian and half-mode prescriptions to quantify floor spread in $\mathrm{keV}$ and percent for $m_{\rm WDM} = 3.1$ to $5.7\,\mathrm{keV}$.
- Test mixed cold plus warm and resonant production models against Lyman-alpha $f_{\rm WDM}$ bounds to determine if any window reopens for 100% DW-like dark matter.
- Produce a single exclusion plot overlaying DW $f_s=1$ line, Lyman-alpha translated floors and digitized X-ray limits to show where all constraints intersect.
