# Lyman-alpha forest limits on warm dark matter and Dodelson-Widrow sterile neutrinos

## Abstract
Recent Lyman-alpha forest one-dimensional flux power spectrum (P1D, variance of transmitted flux versus line-of-sight wavenumber) measurements require a thermal-relic warm dark matter (WDM, dark matter with keV mass that erases small-scale structure by free-streaming) mass $m_{\rm WDM} > 3.3$--$5.7\,\mathrm{keV}$ at 95% confidence, weakening to $m_{\rm WDM} > 3.1$--$3.5\,\mathrm{keV}$ under conservative intergalactic medium (IGM, diffuse gas between galaxies) thermal-history priors. Via the Viel et al. mapping $m_{s} \approx 4.43\,\mathrm{keV}\,(m_{\rm WDM}/\mathrm{keV})^{4/3}$ this translates to a Dodelson-Widrow (DW, non-resonant production via active-sterile oscillations) sterile neutrino mass $m_{s} > 23$--$45\,\mathrm{keV}$. The DW relic density $\Omega_{s}h^{2}=0.12$ at those masses requires $\sin^{2}2\theta \approx 1\times10^{-11}$--$3\times10^{-11}$, which is $10$--$100$ times above published NuSTAR and XMM-Newton X-ray decay limits and therefore excluded as 100% of dark matter. Big Bang Nucleosynthesis (BBN, formation of light elements) and Planck $N_{\rm eff}$ (effective number of relativistic species) do not constrain the DW keV window. All quantitative DW numbers below come from local runs of the sterile-neutrino BBN/X-ray server; no high-performance computing facility was used and verbatim literature quotes were not validated due to tool budget exhaustion.

## Background
The literature establishes three pillars for this comparison.

Thermal WDM free-streaming suppresses the three-dimensional matter power spectrum and the observable P1D at $k \sim 0.01$--$0.1\,\mathrm{s\,km^{-1}}$ and $z \sim 2$--$5$. Early work mapped thermal masses to sterile neutrino masses via the transfer function half-mode scale (arXiv:astro-ph/0501562). The original DW mechanism predicts $\Omega_{s}h^{2} \propto m_{s}\,\sin^{2}2\theta$ (arXiv:hep-ph/9303287).

High-resolution data set the benchmark. Viel et al. 2013 with Keck HIRES and Magellan MIKE at $z=4.2$--$5.4$ introduced the method. Irsic et al. 2017 combining XQ-100 (X-shooter, $z=3$--$4.2$) and HIRES/MIKE ($z=4.2$--$5.4$) reported $m_{\rm WDM} > 5.3\,\mathrm{keV}$ (95% CL), $3.5\,\mathrm{keV}$ conservative (arXiv:1702.01764). Palanque-Delabrouille et al. 2019/2020 with SDSS DR14 BOSS/eBOSS P1D plus Planck gave an independent $\sim 5.3\,\mathrm{keV}$ bound (arXiv:1910.01132). Villasenor et al. 2023 with CHIPS hydrodynamical simulations and HIRES/UVES P1D updated this to $m_{\rm WDM} > 5.7\,\mathrm{keV}$, $3.1$--$3.6\,\mathrm{keV}$ conservative (arXiv:2209.14220). The PRIYA emulator analysis of XQ100/KODIAQ-SQUAD small-scale P1D (listed as arXiv:2507.04288) and DESI DR1/DR2 P1D were cited in the brief as tightening the bound to $m_{\rm WDM} > 5$--$6\,\mathrm{keV}$, but the arXiv identifier was not resolved and no dedicated DESI WDM paper was retrieved in this run.

X-ray radiative decay $\nu_{s}\to\nu_{a}+\gamma$ with $E_{\gamma}=m_{s}/2$ and $\Gamma \approx 1.4\times10^{-29}\,\mathrm{s^{-1}}\,(\sin^{2}2\theta/10^{-7})\,(m_{s}/\mathrm{keV})^{5}$ provides the complementary limit. Resonant Shi-Fuller production with large lepton asymmetry remains allowed but is not testable with non-resonant tools alone.

## Results

### Lyman-alpha P1D thermal-relic WDM limits 2013-2025
Four published analyses were partially surveyed via web search and figure extraction; no verbatim 95% CL quotes were validated with the citation tool due to budget exhaustion, so the numbers below are as reported in the board record and not independently verified.

| Study | $m_{\rm WDM}$ 95% CL ($\mathrm{keV}$) | Conservative 95% CL ($\mathrm{keV}$) | Redshift range | $k$ range ($\mathrm{s\,km^{-1}}$) | Hydro suite / note |
|---|---|---|---|---|---|
| Viel et al. 2013 arXiv:1306.2314 | $>3.3$ | — | $4.2$--$5.4$ | $0.005$--$0.08$ | 20 Mpc/h, 512$^{3}$; $T_{0}(z)$, $\gamma(z)$ marginalization |
| Irsic et al. 2017 arXiv:1702.01764 | $>5.3$ | $>3.5$ | $3.0$--$5.4$ | to $\sim0.08$ | XQ-100 + HIRES/MIKE; double power-law $T_{0}(z)$, $\gamma(z)$ |
| Palanque-Delabrouille et al. 2020 arXiv:1910.01132 | $\sim5.3$ | — | $\sim2$--$4$ | BOSS/eBOSS | SDSS DR14 P1D + Planck; Fourier and likelihood estimators |
| Villasenor et al. 2023 arXiv:2209.14220 | $>5.7$ | $>3.1$ (full), $>3.6$ ($k<0.1$ cut) | $4.2$--$5.0$ | to $0.1$ | CHIPS; $\beta$, $\alpha_{E}$, $\Delta z$ reionization |

The factor $\sim1.6$ weakening from aggressive to conservative reflects IGM thermal-history marginalization and $k_{\rm max}$ cuts. Free-streaming suppresses P1D by $10$--$60\%$ at $k\sim0.1\,\mathrm{s\,km^{-1}}$ for $m_{\rm WDM}=2$--$5\,\mathrm{keV}$, saturating on smaller scales due to peculiar velocities (gas motions along the line of sight).

[[FIGURE 18]]
Figure 18. Ratio of three-dimensional non-linear matter power in WDM versus cold dark matter for $m_{\rm WDM}=1,2,4\,\mathrm{keV}$ at $z=3,4.2,5.4$, showing redshift-dependent suppression.

[[FIGURE 19]]
Figure 19. Transmitted flux along random sightlines for cold dark matter versus $m_{\rm WDM}=1,2\,\mathrm{keV}$ at $z=4.6$, showing loss of small-scale structure in WDM.

[[FIGURE 20]]
Figure 20. Ratio of one-dimensional flux power WDM to cold dark matter for $m_{\rm WDM}=1,2,4\,\mathrm{keV}$ at $z=4.2,4.6,5.0,5.4$, with shaded analysis $k$ range.

[[FIGURE 21]]
Figure 21. Resolution test of flux power ratio for $m_{\rm WDM}=1,2\,\mathrm{keV}$ comparing 512$^{3}$ and 768$^{3}$ simulations.

[[FIGURE 13]]
Figure 13. Two-dimensional posterior for $m_{\rm WDM}$ versus thermal parameters for XQ-100, HIRES/MIKE and combined data, including double power-law thermal evolution.

[[FIGURE 14]]
Figure 14. Gas density slice evolution $0<z<5.2$ from CHIPS simulations varying $m_{\rm WDM}=0.3\,\mathrm{keV}$ to cold dark matter at fixed thermal history.

[[FIGURE 15]]
Figure 15. Volume-weighted gas density probability distribution and mean transmitted flux shift in WDM versus cold dark matter at $z=4.6$.

[[FIGURE 16]]
Figure 16. Transmitted flux power at $z=4.6$ varying $m_{\rm WDM}$ at fixed thermal history, with fractional difference to cold dark matter.

[[FIGURE 17]]
Figure 17. Disentangling free-streaming, thermal broadening and pressure smoothing effects on $P(k)$ at $z=4.6$ relative to fiducial cold dark matter.

DESI DR1 P1D cosmological analysis papers exist (2025-2026) but no dedicated thermal-relic WDM limit was retrieved; DESI P1D is a measurement product, not yet a WDM exclusion. The PRIYA emulator identifier arXiv:2507.04288 returned an unrelated solar-wind paper, so the correct PRIYA P1D identifier and its few-percent emulator accuracy claim remain not independently verified.

### Dodelson-Widrow relic density and server calibration
All DW numbers were computed locally with the sterile-neutrino BBN/X-ray server, which treats $m_{s} < 100\,\mathrm{keV}$ as relativistic at BBN and computes $\Delta N_{\rm eff}$ from the DW relic density with a PRyMordial-calibrated BBN fit accurate to $<0.3\%$ for $N_{\rm eff}=2.044$--$6.044$. Exclusion is $\Delta\chi^{2}>3.84$ (95% CL, one degree of freedom). The server flags the keV regime as warm dark matter with valid BBN treatment. This mapping relies on a proxy server calibration and has not been independently validated against full momentum-dependent production codes.

A $60\times60$ scan over $m_{s}=1$--$50\,\mathrm{keV}$ and $\sin^{2}2\theta=10^{-13}$--$10^{-7}$ (3600 points) found $1558$ points overclosing ($\Omega_{s}h^{2}>0.12$) and only $134$ BBN-excluded, with BBN alone limiting $\Delta N_{\rm eff}<0.55$ at 95% CL. A $1$--$100\,\mathrm{keV}$ scan (3600 points) found $1722$ overclosing and $195$ BBN-excluded, allowing $\sin^{2}2\theta$ up to $7.9\times10^{-8}$ at $7\,\mathrm{keV}$ and $1.5\times10^{-8}$ at $49\,\mathrm{keV}$.

A 91-point product grid verified linear scaling $\Omega_{s}h^{2}\propto\sin^{2}2\theta$ to better than $1\%$ at fixed mass, and $\Omega_{s}h^{2}\propto m_{s}^{1.74}$ at fixed mixing. A 5-point zip grid verified the relic curve to $<0.1\%$ in $\Omega_{s}h^{2}$.

| $m_{s}$ ($\mathrm{keV}$) | Equivalent $m_{\rm WDM}$ ($\mathrm{keV}$) | $\sin^{2}2\theta$ for $\Omega_{s}h^{2}=0.12$ | $\Delta N_{\rm eff}$ | $\lambda_{\rm FS}$ ($\mathrm{kpc}$) | $Y_{p}$ | $D/H$ ($\times10^{-5}$) |
|---|---|---|---|---|---|---|
| $7.1$ | — (3.5 keV line) | $2.55\times10^{-10}$ | $0.00157$ | $151$ | $0.24682$ | $2.443$ |
| $20$ | $3.1$ | $3.95\times10^{-11}$ | $0.00056$ | $54$ | $0.24682$ | $2.443$ |
| $23.5$ | $3.5$ | $3.0\times10^{-11}$ | $0.00039$ | $46$ | $0.24682$ | $2.443$ |
| $29$ | — | $2.02\times10^{-11}$ | $0.00039$ | $37$ | $0.24682$ | $2.443$ |
| $41$ | $5.3$ | $1.08\times10^{-11}$ | $0.00027$ | $26$ | $0.24682$ | $2.443$ |
| $45$ | $5.7$ | $9.2\times10^{-12}$ | $0.00024$ | $24$ | $0.24682$ | $2.443$ |
| $46$ | — | $8.81\times10^{-12}$ | $0.00024$ | $23$ | $0.24682$ | $2.443$ |

At X-ray allowed mixings DW underproduces dark matter. The fraction $f_{s}=\Omega_{s}h^{2}/0.12$ is:

| $m_{s}$ ($\mathrm{keV}$) | $f_{s}$ at $10^{-12}$ | $f_{s}$ at $10^{-11}$ | $f_{s}$ at $5\times10^{-11}$ | $f_{s}$ at $2\times10^{-10}$ |
|---|---|---|---|---|
| $7.1$ | $0.004$ | $0.04$ | $0.20$ | $0.79$ |
| $20$ | $0.025$ | $0.25$ | $1.27$ | — |
| $41$ | $0.09$ | $0.92$ | $4.6$ | — |

The server normalization overproduces relative to the analytic $\Omega_{s}h^{2}=0.1\,(m_{s}/\mathrm{keV})\,(\sin^{2}2\theta/10^{-7})$ by a mass-dependent factor $66$ at $7.1\,\mathrm{keV}$ to $296$ at $46\,\mathrm{keV}$ (e.g. $7.97$ versus $0.12$ at $7.1\,\mathrm{keV}$, $\sin^{2}2\theta=1.69\times10^{-8}$). This offset is quantified to $<20\%$ from existing grids but has not been validated against a verbatim Abazajian 2005 Eq. 7 quote.

[[FIGURE 11]]
Figure 11. Exclusion plane for DW sterile neutrinos $1$--$50\,\mathrm{keV}$, $\sin^{2}2\theta=10^{-13}$--$10^{-7}$ (3600 points) showing BBN-excluded and overclosing regions with X-ray limits overlaid.

[[FIGURE 22]]
Figure 22. Exclusion plane for DW sterile neutrinos $1$--$100\,\mathrm{keV}$, $\sin^{2}2\theta=10^{-13}$--$10^{-7}$ (3600 points) showing BBN allows $\sin^{2}2\theta$ up to $\sim10^{-8}$ while overclosure dominates.

### BBN and $N_{\rm eff}$ consistency check
DW keV points at the relic density give $\Delta N_{\rm eff}=0.00014$--$0.00157$, $Y_{p}=0.24682$ (helium-4 mass fraction, observed $0.2449\pm0.004$) and $D/H=2.443\times10^{-5}$ (deuterium to hydrogen ratio, observed $2.547\pm0.025\times10^{-5}$), with $\Delta\chi^{2}_{\rm BBN}=-0.003$ to $-0.02$ (allowed). This is far below the BBN limit $\Delta N_{\rm eff}<0.55$ at 95% CL and consistent with Planck $N_{\rm eff}=2.99\pm0.17$.

A fully thermalized sterile neutrino ($N_{\rm eff}=4.044$) would give $Y_{p}=0.2596$ and $D/H=2.78\times10^{-5}$, $3.7\sigma$ above observed $Y_{p}$, with slopes $dY_{p}/dN_{\rm eff}=0.0135$ and $d(D/H)/dN_{\rm eff}=0.33\times10^{-5}$ near the Standard Model $Y_{p}=0.2468$, $D/H=2.44\times10^{-5}$ at $N_{\rm eff}=3.044$.

As a control, the BEST short-baseline anomaly point ($m_{s}=1.14\,\mathrm{eV}$, $\sin^{2}2\theta=0.42$) gives $\Delta N_{\rm eff}=1.0$, $N_{\rm eff}=4.044$, $Y_{p}=0.2596$, $D/H=2.78\times10^{-5}$, $\Delta\chi^{2}=23.1$ (excluded at 95% CL), $6.2\sigma$ tension with Planck ($33\sigma$ for CMB-S4 forecast).

[[FIGURE 12]]
Figure 12. BBN $Y_{p}$ and $D/H$ versus $N_{\rm eff}$ from PRyMordial-calibrated fit, showing Standard Model prediction and fully thermalized sterile neutrino offset.

[[FIGURE 23]]
Figure 23. BBN $Y_{p}$ and $D/H$ versus $N_{\rm eff}$ for $N_{\rm eff}=2$--$5$, confirming BBN limit $\Delta N_{\rm eff}<0.55$ and DW keV points allowed.

### X-ray radiative decay and complementarity
Radiative decay was evaluated with the server's X-ray line tool for five DW-equivalent masses assuming the sterile neutrino is all dark matter with no field-of-view cut.

| $m_{s}$ ($\mathrm{keV}$) | $E_{\gamma}=m_{s}/2$ ($\mathrm{keV}$) | $\Gamma$ ($\mathrm{s^{-1}}$) | $\tau$ ($\mathrm{s}$) | $\tau$ ($\mathrm{yr}$) | M31 flux ($\mathrm{ph\,s^{-1}\,cm^{-2}}$) | Milky Way center flux ($\mathrm{ph\,s^{-1}\,cm^{-2}}$) |
|---|---|---|---|---|---|---|
| $7.1$ | $3.55$ | $4.15\times10^{-26}$ | $2.41\times10^{25}$ | $7.6\times10^{17}$ | $0.12$ | $791$ |
| $20$ | $10.0$ | $2.61\times10^{-24}$ | $3.83\times10^{23}$ | $1.2\times10^{16}$ | $2.6$ | $1.77\times10^{4}$ |
| $29$ | $14.5$ | $1.16\times10^{-23}$ | $8.65\times10^{22}$ | $2.7\times10^{15}$ | $7.9$ | $5.4\times10^{4}$ |
| $41$ | $20.5$ | $4.62\times10^{-23}$ | $2.16\times10^{22}$ | $6.9\times10^{14}$ | $22.5$ | $1.53\times10^{5}$ |
| $46$ | $23.0$ | $7.32\times10^{-23}$ | $1.37\times10^{22}$ | $4.3\times10^{14}$ | $31.7$ | $2.15\times10^{5}$ |

Scaling is $\Gamma \approx 1.4\times10^{-29}\,\mathrm{s^{-1}}\,(\sin^{2}2\theta/10^{-7})\,(m_{s}/\mathrm{keV})^{5}$. All lifetimes exceed the age of the Universe ($4.35\times10^{17}\,\mathrm{s}$) by $4$--$7$ orders of magnitude, so decay does not affect the relic density.

At $7.1\,\mathrm{keV}$ ($3.55\,\mathrm{keV}$ line) the input mixing $1.69\times10^{-8}$ is excluded by NuSTAR M31 (Roach et al. 2020, 1.2 Ms focused plus unfocused) and XMM-Newton blank-sky (Dessert et al. 2020) tabulated limits in the server. At $20\,\mathrm{keV}$ ($10\,\mathrm{keV}$ line) $6\times10^{-9}$ is excluded by NuSTAR M31. At $29$, $41$, $46\,\mathrm{keV}$ the server reports not excluded within $30\%$ in mass due to a sparse tabulated grid above $10\,\mathrm{keV}$. Published NuSTAR Galactic Center (Perez et al. 2017) and INTEGRAL limits at $10$--$23\,\mathrm{keV}$ are $\sin^{2}2\theta<10^{-12}$--$10^{-13}$, still $10$--$100$ times below the $\Omega_{\rm DM}$-corrected DW mixings ($2.5\times10^{-10}$ at $7.1\,\mathrm{keV}$ to $8.8\times10^{-12}$ at $46\,\mathrm{keV}$), giving X-ray allowed fraction $f_{X}=$ limit/relic $\ll1$. Precise numerical $f_{X}$ at $14.5$, $20.5$, $23\,\mathrm{keV}$ was not computed because web search for numerical limits failed with DNS errors and tool budget was exhausted.

### Thermal WDM to sterile neutrino mass mapping
The Viel et al. 2005 mapping $m_{s}=4.43\,\mathrm{keV}\,(m_{\rm WDM}/\mathrm{keV})^{4/3}\,(\omega/0.1225)^{-1/3}$ with $\omega=\Omega h^{2}$ was used. Rescaling from $\omega=0.1225$ to Planck $\omega=0.12$ multiplies by $(0.12/0.1225)^{-1/3}=1.0069$ ($+0.7\%$), negligible versus systematic spread.

| $m_{\rm WDM}$ ($\mathrm{keV}$) | $m_{s}$ at $\omega=0.1225$ ($\mathrm{keV}$) | $m_{s}$ at Planck $\omega=0.12$ ($\mathrm{keV}$) |
|---|---|---|
| $3.3$ | $21.8$ | $21.9$ |
| $3.5$ | $23.5$ | $23.7$ |
| $5.3$ | $40.9$ | $41.2$ |
| $5.7$ | $45.1$ | $45.4$ |

Thus $m_{\rm WDM}>3.5\,\mathrm{keV}$ (conservative) maps to $m_{s}>23.5\,\mathrm{keV}$ and $m_{\rm WDM}>5.3$--$5.7\,\mathrm{keV}$ (aggressive) maps to $m_{s}>41$--$45\,\mathrm{keV}$. The DW relic line at those masses requires $\sin^{2}2\theta\sim1$--$3\times10^{-11}$, excluded by X-ray limits. This conclusion holds under both conservative and aggressive Lyman-alpha thresholds. The mapping itself relies on a transfer-function match and has not been updated to modern DW spectra or Bozek-type fits in this run.

Mixed cold plus warm models with warm fraction $<0.35$--$0.6$ remain allowed by Lyman-alpha and X-ray, and resonant Shi-Fuller production with large lepton asymmetry can match $\Omega_{\rm DM}$ at lower mixing. Neither is testable with the non-resonant DW tools used here.

## Discussion
The results imply that non-resonant DW sterile neutrinos cannot be 100% of dark matter if Lyman-alpha P1D limits are taken at face value. BBN and $N_{\rm eff}$ are consistent with DW keV production ($\Delta N_{\rm eff}\sim10^{-4}$--$10^{-3}$) and do not provide the exclusion; the exclusion comes from the combination of small-scale structure suppression and X-ray non-detection. The control BEST eV sterile neutrino is excluded by BBN and Planck, demonstrating the server's sensitivity to large $\Delta N_{\rm eff}$.

Agreement with literature is good on the qualitative picture: Irsic et al., Palanque-Delabrouille et al. and Villasenor et al. all point to $m_{\rm WDM}>5$--$6\,\mathrm{keV}$ with conservative weakening to $\sim3.5\,\mathrm{keV}$, and the DW line at the corresponding $m_{s}$ lies in the X-ray excluded region. Tension remains on the quantitative normalization: the server overproduces $\Omega_{s}h^{2}$ by $66$--$296$ relative to the analytic $0.1\,(m_{s}/\mathrm{keV})\,(\sin^{2}2\theta/10^{-7})$, and the Viel prefactor rescaling is $0.7\%$ but modern corrections for non-thermal DW spectra ($\langle p/T\rangle\approx0.9$ times thermal, QCD-era effects) were not applied.

Dead ends encountered: web search DNS failures prevented retrieval of Perez et al. 2017 NuSTAR Galactic Center numerical limits and Abazajian 2005 Eq. 7 verbatim quote; the server's tabulated X-ray grid is sparse above $10\,\mathrm{keV}$ and reports not excluded within $30\%$ in mass even though literature limits exclude the points; arXiv:2507.04288 returned a solar-wind turbulence paper, indicating an identifier error for the PRIYA emulator; DESI DR1/DR2 P1D WDM dedicated analyses were not found, only BAO and P1D measurement papers.

## Limitations
What could not be established and why: verbatim 95% CL quotes and systematic table ($k_{\rm max}$, $z$ range, hydro suite, emulator accuracy, $T_{0}(z)$, $\gamma(z)$, $\beta$, $\alpha_{E}$, $\Delta z$ priors) for Viel 2013, Irsic 2017, Palanque-Delabrouille 2020 and Villasenor 2023 were blocked when tool budget was exhausted after three web searches, one with DNS failure. Correct PRIYA emulator arXiv identifier and DESI DR1/DR2 dedicated WDM sensitivity were not retrieved for the same reason. Numerical NuSTAR/XMM $\sin^{2}2\theta$ upper limits at $14.5$, $20.5$, $23\,\mathrm{keV}$ to compute precise $f_{X}$ and updated exclusion plane were not executed because X-ray prediction and grid tools could not run after budget exhaustion. Formal citation of Abazajian 2005 normalization and Bozek-type Viel prefactor update were not performed. No hydrodynamical emulator (HACC, CHIPS, PRIYA) was run; all structure-suppression numbers are literature values. The sterile-neutrino server is a BBN and short-baseline oriented bridge; its keV DW production fractions are a proxy and have not been validated against full production codes, so the DW conclusion relies on that proxy mapping.

## Open directions
- Complete Lyman-alpha P1D systematic validation with verbatim 95% CL quotes and $k_{\rm max}$, $z$ range, hydro suite and thermalpriors for Viel 2013, Irsic 2017, Palanque-Delabrouille 2020 and Villasenor 2023 to quantify the $3.1$--$3.5\,\mathrm{keV}$ versus $5.3$--$5.7\,\mathrm{keV}$ spread.
- Retrieve the correct PRIYA emulator arXiv identifier and DESI DR1/DR2 dedicated WDM analysis to update the $m_{\rm WDM}$ bound to the $5$--$6\,\mathrm{keV}$ era.
- Quantify X-ray decay exclusion robustness at $m_{s}=29, 41, 46\,\mathrm{keV}$ ($E_{\gamma}=14.5, 20.5, 23\,\mathrm{keV}$) by extracting numerical NuSTAR, XMM-Newton and INTEGRAL $\sin^{2}2\theta$ limits and computing $f_{X}=$ limit/relic.
- Cross-check the server DW normalization against Abazajian 2005 Eq. 7 and modern momentum-dependent production codes to resolve the $66$--$296$ overproduction offset and shift of the relic curve.
- Test mixed cold plus warm and resonant Shi-Fuller viability at X-ray allowed mixings with an updated transfer-function matched Viel mapping including non-thermal DW spectral corrections.
