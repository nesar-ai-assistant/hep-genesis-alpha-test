# Lyman-alpha forest constraints on warm and sterile neutrino dark matter: updated assessment

## Abstract
The Lyman-alpha forest (absorption by neutral hydrogen in quasar spectra) 1D flux power spectrum $P_F(k,z)$ (variance of transmitted flux versus wavenumber $k$ and redshift $z$) constrains dark matter free-streaming on $\sim 0.5$--$10\,\mathrm{Mpc}\,h^{-1}$ scales. This update re-examines thermal-relic warm dark matter (WDM, dark matter with keV-scale mass and non-negligible thermal velocity) limits $m_{\rm WDM} > 3.1$--$5.3\,\mathrm{keV}$ and their mapping to Dodelson-Widrow (DW, non-resonant production via active-sterile oscillations) sterile-neutrino dark matter, and the complementarity with Big Bang Nucleosynthesis (BBN, light-element formation) and X-ray radiative decay bounds. No new hydrodynamical emulator rerun or numerical X-ray limit digitization was completed in this wave because the tool budget was exhausted; all quantitative results below are from prior local and hosted-server runs and extracted literature figures, with several claims remaining not independently verified.

## Background
The literature reports thermal-relic WDM lower limits that depend on dataset and intergalactic medium (IGM, diffuse gas between galaxies) thermal priors. arXiv:1702.01764 obtains $m_{\rm WDM} > 5.3\,\mathrm{keV}$ at $2\sigma$ using XQ-100 (medium-resolution, intermediate-redshift) plus HIRES/MIKE (high-resolution, high-redshift) $P_F(k,z)$ with improved hydrodynamical modelling of IGM thermal history and cosmology dependence. arXiv:1306.2314 obtains $m_{\rm WDM} > 3.3\,\mathrm{keV}$ from high-redshift $z > 4$ HIRES/MIKE data and defines the flux power likelihood, simulation grid, and thermal-history marginalization methodology. arXiv:0812.0010 revisits $\Lambda$WDM and $\Lambda$CWDM (mixed cold plus warm dark matter, a fraction $f_{\rm WDM}$ of warm component) bounds combining WMAP5 (cosmic microwave background) with SDSS (Sloan Digital Sky Survey) and high-resolution Lyman-alpha data, and provides the approximate transfer function $T(k) = [P_{\rm WDM}/P_{\rm CDM}]^{1/2}$ (square root of power ratio to cold dark matter) mapping used for sterile-neutrino resonant (Shi-Fuller, lepton-asymmetry-enhanced) production via mixed cold+warm transfer functions. The dominant systematic is degeneracy between WDM-induced small-scale suppression and IGM thermal parameters $T_0(z)$ (temperature at mean density), $\gamma(z)$ (slope of temperature-density relation), pressure smoothing scale $\lambda_P$ (filtering scale from gas pressure), and reionization history. Mixed cold+warm models and resonant production remain less robustly constrained due to approximate transfer-function treatments and limited thermal-history coverage.

## Results

### Lyman-alpha flux power spectrum limits and IGM thermal-history degeneracy
Combined XQ-100 plus HIRES/MIKE analyses give the strongest quoted limit $m_{\rm WDM} > 5.3\,\mathrm{keV}$ at $2\sigma$, where larger mass means less free-streaming suppression. This result is not independently verified in this wave and relies on a power-law parameterization of $T_0(z)$ and $\gamma(z)$; a double power-law variant shifts posterior contours and demonstrates prior dependence.

[[FIGURE 126]]
Figure 126. Two-dimensional marginalized posteriors for XQ-100, HIRES/MIKE and combined data showing thermal-prior dependence via double power-law evolution.

High-redshift $z = 4.2$--$5.4$ HIRES/MIKE data alone give $m_{\rm WDM} > 3.3\,\mathrm{keV}$, with $k$-range $\log_{10} k\,[\mathrm{s\,km^{-1}}] = [-2.3, -1.1]$ (wavenumber in velocity units). WDM with $m_{\rm WDM} = 1$--$2\,\mathrm{keV}$ suppresses $P_F(k,z)$ by $10$--$60\%$ at $k \sim 0.1\,\mathrm{s\,km^{-1}}$, degenerate with hot versus cold IGM shifts $\Delta T_0 = \pm 3000\,\mathrm{K}$ and $\gamma = 1.0$--$1.6$ variations. This degeneracy is the dominant systematic and determines which DW floor is quoted.

[[FIGURE 127]]
Figure 127. Ratio of 3D non-linear matter power for $m_{\rm WDM}=1,2,4\,\mathrm{keV}$ to $\Lambda$CDM at $z=3,4.2,5.4$ showing redshift-independent linear suppression.

[[FIGURE 128]]
Figure 128. Transmitted flux along random lines of sight for $\Lambda$CDM versus $1\,\mathrm{keV}$ and $2\,\mathrm{keV}$ WDM at $z=4.6$ showing reduced substructure in WDM.

[[FIGURE 129]]
Figure 129. Ratio of 1D flux power for $1,2,4\,\mathrm{keV}$ WDM to $\Lambda$CDM at $z=4.2,4.6,5.0,5.4$ with analysis $k$-range shaded.

[[FIGURE 130]]
Figure 130. Same flux power ratio at $z=4.2,5.4$ comparing $(20,512)$ and high-resolution $(20,768)$ simulations.

An independent high-resolution, high-redshift sample gives $m_{\rm WDM} > 3.1\,\mathrm{keV}$ at $2\sigma$ with full $k_{\rm max} = 0.2\,\mathrm{s\,km^{-1}}$, shifting to $m_{\rm WDM} > 3.6\,\mathrm{keV}$ when $k_{\rm max}$ is cut to $0.1\,\mathrm{s\,km^{-1}}$. Free-streaming suppression of $10$--$60\%$ at $k \sim 0.1\,\mathrm{s\,km^{-1}}$ for $m_{\rm WDM} \sim 2$--$5\,\mathrm{keV}$ dominates over thermal broadening ($10$--$20\%$ per $1000$--$2000\,\mathrm{K}$) and pressure smoothing ($1$--$2\%$ per $\Delta z = 0.5$ in reionization redshift), with saturation at $k \sim 0.1\,\mathrm{s\,km^{-1}}$ due to peculiar velocities (gas motions along line of sight).

[[FIGURE 131]]
Figure 131. Gas density slice evolution at $0 < z < 5.2$ for $m_{\rm WDM}=0.3\,\mathrm{keV}$ to $\infty$ at fixed thermal history showing smoothing of baryonic structures.

[[FIGURE 132]]
Figure 132. Volume-weighted gas density probability distribution and mean transmitted flux $\langle F \rangle$ shift in WDM versus $\Lambda$CDM at $z=4.6$.

[[FIGURE 133]]
Figure 133. Transmitted flux power at $z=4.6$ varying WDM mass at fixed thermal history showing $k \gtrsim 0.02\,\mathrm{s\,km^{-1}}$ suppression.

[[FIGURE 134]]
Figure 134. Comparison of free-streaming, thermal broadening and pressure smoothing effects on $P(k)$ at $z=4.6$ relative to fiducial $\Lambda$CDM.

The spread $3.1\,\mathrm{keV}$ to $5.3\,\mathrm{keV}$ (and $5.7\,\mathrm{keV}$ versus $4.1\,\mathrm{keV}$ when $k_{\rm max}=0.2$ versus $<0.1\,\mathrm{s\,km^{-1}}$) is driven by $k_{\rm max}$ choice and $T(z)$ prior (power-law versus double power-law, cold versus hot $T_0$, early versus late reionization, $5000\,\mathrm{K}$ jumps, patchy reionization). No contrasting thermal-history emulator rerun (power-law versus jump, cold versus hot $T_0$) was executed in this wave; the emulator has no hydro $T_0/\gamma/\lambda_P$ coverage beyond its training grid.

### Thermal-relic to DW sterile-neutrino mass mapping
The Viel et al. 2005 mapping was quote-verified from full text as $m_{\rm sterile} = 4.43\,\mathrm{keV}\,(m_{\rm thermal}/1\,\mathrm{keV})^{4/3}\,(0.25 \times 0.7^{2}/\omega_x)^{1/3}$, where $\omega_x = \Omega_x h^{2}$ is the dark matter physical density, derived by equating $\omega_x$ and $m_x/T_x$ for thermal versus sterile species. The transfer function is $T(k) = [1+(\alpha k)^{2\nu}]^{-5/\nu}$ with $\nu = 1.12$ best-fit for $k < 5\,h\,\mathrm{Mpc^{-1}}$ and $\alpha = 0.049\,(m/\mathrm{keV})^{-1.11}\,(\Omega/0.25)^{0.11}\,(h/0.7)^{1.22}\,h^{-1}\,\mathrm{Mpc}$ for thermal relics. The coefficient $4.43\,\mathrm{keV}$ is verified; the $\alpha(m)$ form and $\nu = 1.12$ were not quote-verified in this wave and remain not independently verified.

DW floors under this mapping are:

| $m_{\rm thermal}$ [keV] | $m_{\rm sterile}$ at $\omega_x=0.1225$ [keV] | $m_{\rm sterile}$ at $\omega_x=0.12$ [keV] |
|---|---|---|
| $3.1$ | $20.0$ | $20.2$ |
| $3.3$ | $21.8$ | $21.9$ |
| $4.1$ | $29.1$ | $29.3$ |
| $5.7$ | $45.1$ | $45.4$ |

The shift from $\omega_x = 0.1225$ to $0.12$ (Planck value) is $+0.7\%$, or $0.14$--$0.31\,\mathrm{keV}$. No second mapping (Abazajian, Schneider/Murgia, Villasenor/Vogel half-mode matching) was fetched and verified in this wave, so the spread between prescriptions remains unquantified. The Viel 2005 fit was calibrated only for $k < 5\,h\,\mathrm{Mpc^{-1}}$, while the half-mode wavenumber $k_{1/2} = 0.325/\alpha$ for these floors is $23$--$46\,h\,\mathrm{Mpc^{-1}}$, a factor $5$--$9$ extrapolation beyond validated range, implying DW floors $20$--$45\,\mathrm{keV}$ are extrapolated and carry unquantified uncertainty. The factor $2$--$3$ definition offset in free-streaming length $\lambda_{\rm fs}$ was not demonstrated with an analytic table versus tool $\lambda_{\rm fs}$ in this wave.

### Dodelson-Widrow relic density and BBN impact
Sterile-neutrino server runs (hosted BBN/X-ray bridge, DW mechanism) give the $f_s = 1$ line (fraction of dark matter in sterile neutrinos equals one, $\Omega_s h^{2} = 0.12$) as:

| $m_s$ [keV] | $\sin^{2}(2\theta)$ at $f_s=1$ | $\Delta N_{\rm eff}$ | $\Omega_s h^{2}$ | BBN $\Delta\chi^{2}$ |
|---|---|---|---|---|
| $7.1$ | $2.55\times10^{-10}$ | $0.0016$ | $0.12$ | $-0.02$ (allowed) |
| $20$ | $3.95\times10^{-11}$ | $<0.002$ | $0.12$ | $\sim 0$ (allowed) |
| $22$ | $3.32\times10^{-11}$ | $<0.002$ | $0.12$ | $\sim 0$ (allowed) |
| $29$ | $2.02\times10^{-11}$ | $<0.002$ | $0.12$ | $\sim 0$ (allowed) |
| $45$ | $9.17\times10^{-12}$ | $<0.002$ | $0.12$ | $\sim 0$ (allowed) |

All points have extra radiation $\Delta N_{\rm eff} < 0.002$ (change in effective number of relativistic species) and BBN $\Delta\chi^{2} \sim 0$ (allowed at $95\%$ threshold $3.84$). At X-ray-allowed mixings $\sin^{2}(2\theta) = 1\times10^{-12}$, the server gives $\Delta N_{\rm eff} = 7\times10^{-6}$ to $3\times10^{-5}$ and $\Omega_s h^{2} = 0.00067$ at $8.6\,\mathrm{keV}$ to $0.0158$ at $50\,\mathrm{keV}$, with BBN $\Delta\chi^{2} \sim 0$, confirming BBN impact is negligible at X-ray-allowed mixings. The server's BBN treatment is valid for $m_s \lesssim 100\,\mathrm{keV}$ (relativistic at BBN) with $N_{\rm eff} = 2.044$--$6.044$ and exclusion $\Delta\chi^{2} > 3.84$; the $\langle p/T \rangle$ (mean momentum over temperature) consistency check requires an external momentum distribution not in the server.

At $m_s = 7.1\,\mathrm{keV}$ the $3.5\,\mathrm{keV}$ line benchmark $\sin^{2}(2\theta) = 7\times10^{-11}$ gives $\Omega_s h^{2} = 0.033$ ($27.5\%$ of dark matter), $\Delta N_{\rm eff} = 0.00043$, radiative lifetime $\tau = 5.8\times10^{27}\,\mathrm{s}$, and free-streaming length $151\,\mathrm{kpc}$, flagged as excluded by the tool's tabulated NuSTAR M31 and XMM-Newton blank-sky limits. This flag is not independently verified and relies on the tool's sparse tabulated limits.

BBN alone provides an independent floor not degenerate with IGM $T_0/\gamma$. A fully thermalized sterile neutrino $\Delta N_{\rm eff} = 1$ ($N_{\rm eff} = 4.044$) predicts primordial helium mass fraction $Y_p = 0.2596$ and deuterium abundance $D/H \times 10^{5} = 2.777$, $3.7\sigma$ above observed $Y_p = 0.2449 \pm 0.0040$. BBN alone limits $\Delta N_{\rm eff} < 0.55$ at $95\%$ ($\Delta\chi^{2} > 3.84$ versus Standard Model), with slopes $dY_p/dN_{\rm eff} = 0.0135$ and $d(D/H)/dN_{\rm eff} = 0.331$ near Standard Model $Y_p = 0.2468$, $D/H \times 10^{5} = 2.443$ at $N_{\rm eff} = 3.044$.

[[FIGURE 140]]
Figure 140. BBN impact of $\Delta N_{\rm eff}$ on $Y_p$ and $D/H$ showing $3.7\sigma$ excess for $\Delta N_{\rm eff}=1$ and $95\%$ limit $\Delta N_{\rm eff}<0.55$.

### X-ray radiative decay limits and complementarity
The sterile neutrino radiative decay photon energy is $E_{\gamma} = m_s/2$ and decay rate $\Gamma \propto \sin^{2}(2\theta)\,m_s^{5}$. Server X-ray line predictions assuming the sterile neutrino makes all dark matter (whole-halo flux) are:

| $m_s$ [keV] | $E_{\gamma}$ [keV] | $\sin^{2}(2\theta)$ | $\Gamma$ [s$^{-1}$] | $\tau$ [s] | Flux at M31 [ph s$^{-1}$ cm$^{-2}$] | Tool flag |
|---|---|---|---|---|---|---|
| $20$ | $10$ | $3.95\times10^{-11}$ | $1.72\times10^{-26}$ | $5.81\times10^{25}$ | $0.017$ | Excluded (NuSTAR M31) |
| $45$ | $22.5$ | $9.17\times10^{-12}$ | $2.3\times10^{-25}$ | $4.34\times10^{24}$ | $0.102$ | Not excluded (within $30\%$ in mass) |

The tool's X-ray check uses $10$ tabulated limits across $5$ targets (Perseus, M31, Milky Way center, Coma, stacked galaxies) and returns only an excluded or not-excluded flag with no numerical $\sin^{2}(2\theta)_X$ value. At $45\,\mathrm{keV}$ the $f_s=1$ point is flagged not excluded, revealing a gap beyond NuSTAR $40\,\mathrm{keV}$ coverage where INTEGRAL/SPI (hard X-ray spectrometer) or Fermi-GBM (Gamma-ray Burst Monitor) is needed. No numerical $\sin^{2}(2\theta)_X$ table at $7.1,20,22,29,45\,\mathrm{keV}$ was digitized in this wave, so $f_{s,\max} = \sin^{2}_X/\sin^{2}(f_s=1)$ (maximum allowed dark matter fraction from X-ray) and the binding constraint per mass (X-ray versus Lyman-alpha mixed-DM $F_{\rm WDM} < 0.35$) were not computed. Literature search identified Foster et al. 2021 XMM-Newton blank-sky (arXiv:2102.02207) and Roach et al. 2023 NuSTAR $6$--$40\,\mathrm{keV}$ (arXiv:2207.04572) plus Dessert et al. 2020, but figure extraction failed for both due to no HTML rendering (tikz/pgfplots), and no quote-verified numerical limits were extracted.

### Mixed cold+warm models and emulator framework
Mixed cold+warm transfer functions $T(k) = [P_{\Lambda{\rm CWDM}}/P_{\Lambda{\rm CDM}}]^{1/2}$ show a plateau $T_{\rm plateau}$ at $k = 100\,h\,\mathrm{Mpc^{-1}}$ that depends only on warm fraction $f_{\rm WDM}$ (not mass), with analytic prediction Eq. 25 $\alpha = 2.75\times10^{3}$ matching CAMB (Boltzmann code) for $m_{\rm NRP} = 2\,\mathrm{keV}$ (non-resonantly produced) and $f_{\rm WDM} = 0.1$--$1.0$. This provides the mapping for resonant Shi-Fuller sterile neutrinos via mixed-DM approximation, but applying thermal-relic mixed-DM bounds to DW spectra requires the same mapping caveats noted above.

[[FIGURE 135]]
Figure 135. Mixed cold+warm transfer functions for $m_{\rm NRP}=2\,\mathrm{keV}$ and $f_{\rm WDM}=0.1$--$1.0$ showing mass-independent plateau.

[[FIGURE 136]]
Figure 136. Plateau height versus $f_{\rm WDM}$ for $2\,\mathrm{eV}$ and $20\,\mathrm{eV}$ masses showing mass independence.

[[FIGURE 137]]
Figure 137. Suppression factor $T_{\rm plateau}$ at $k=10^{2}\,h\,\mathrm{Mpc^{-1}}$ versus $f_{\rm WDM}$ comparing CAMB to analytic Eq. 25.

The Sherwood-Relics mixed-DM emulator uses $20\,h^{-1}\,\mathrm{Mpc}$, $2\times1024^{3}$ particle simulations with a neural-network emulator (10-fold cross-validation, $16$ $k$-bins at $z=4.2,4.6,5.0$) to constrain mixed models. A simulation slice at $z=4.2$ shows $1\,\mathrm{keV}$ versus $3\,\mathrm{keV}$ WDM suppression of small-scale structure relative to CDM.

[[FIGURE 138]]
Figure 138. Slice through $20\,h^{-1}\,\mathrm{Mpc}$ Sherwood-Relics simulation at $z=4.2$ showing gas and dark matter for CDM versus $1\,\mathrm{keV}$ and $3\,\mathrm{keV}$ WDM.

[[FIGURE 139]]
Figure 139. Emulator building process with $k$-fold cross-validation and neural network trained on cosmological parameters.

No digitized $f_{\rm WDM}$ versus mass curves from arXiv:0812.0010 Figs 7/12/13 or arXiv:2504.06367 constraint plots wereextracted in this wave; only Figs 1-3 and 1,4 were extracted, and arXiv:2309.04533 has no HTML figures. No contrasting thermal-history emulator rerun at $m_{\rm WDM}=2\,\mathrm{keV}$ versus $5\,\mathrm{keV}$ with cold versus hot $T_0$ or early versus late reionization was executed, and no scan of sterile-neutrino parameters for $N_{\rm eff}$, relic density, and Lyman-alpha exclusion was completed. All computations in this wave ran locally or on the hosted sterile-neutrino BBN/X-ray bridge server; no facility dispatch was used.

## Discussion
The Lyman-alpha forest remains the leading probe of free-streaming on $\sim 0.5$--$10\,\mathrm{Mpc}\,h^{-1}$, but the quoted thermal-relic limit $m_{\rm WDM} > 3.1$--$5.3\,\mathrm{keV}$ is dominated by IGM thermal-history priors rather than statistical power. The $10$--$60\%$ suppression at $k \sim 0.1\,\mathrm{s\,km^{-1}}$ for $m_{\rm WDM}=1$--$2\,\mathrm{keV}$ is degenerate with $\Delta T_0 = \pm 3000\,\mathrm{K}$ and $\gamma = 1.0$--$1.6$, and the shift from $m_{\rm WDM} > 3.1\,\mathrm{keV}$ to $>3.6\,\mathrm{keV}$ when $k_{\rm max}$ is cut from $0.2$ to $0.1\,\mathrm{s\,km^{-1}}$ shows that the smallest scales drive the bound. This agrees with arXiv:1702.01764 and arXiv:1306.2314, but the double power-law $T_0(z)$ variant and $5000\,\mathrm{K}$ jump systematics discussed in the literature were not quote-verified here and remain not independently verified.

The mapping to DW sterile neutrinos via $m_{\rm sterile} = 4.43\,\mathrm{keV}\,(m_{\rm thermal}/1\,\mathrm{keV})^{4/3}\,(0.25\times0.7^{2}/\omega_x)^{1/3}$ is quote-verified for the coefficient, but the transfer-function calibration $k < 5\,h\,\mathrm{Mpc^{-1}}$ with $\nu = 1.12$ and $\alpha = 0.049\,(m/\mathrm{keV})^{-1.11}\,h^{-1}\,\mathrm{Mpc}$ was not verified in this wave and the half-mode $k_{1/2}=23$--$46\,h\,\mathrm{Mpc^{-1}}$ lies $5$--$9$ times outside that range. Published DW floors $20.2$, $21.9$, $29.3$, $45.4\,\mathrm{keV}$ for $m_{\rm thermal}=3.1$, $3.3$, $4.1$, $5.7\,\mathrm{keV}$ at $\omega_x=0.12$ are therefore extrapolated, and the spread between Viel 2005 and alternative half-mode or Abazajian prescriptions was not quantified. This is the second weakest claim and limits the robustness of the $100\%$ DW exclusion.

BBN provides an independent constraint that does not mimic IGM degeneracy. The hosted-server result $\Delta N_{\rm eff} < 0.55$ at $95\%$ from $Y_p$ and $D/H$ is supported by the BBN impact plot, while the sterile-neutrino server gives $\Delta N_{\rm eff} < 0.002$ and $\Delta\chi^{2} \sim 0$ for all DW $f_s=1$ points, confirming BBN does not exclude DW at X-ray-allowed mixings. The $3.7\sigma$ excess for $\Delta N_{\rm eff}=1$ ($Y_p=0.2596$, $D/H\times10^{5}=2.777$ versus observed $Y_p=0.2449\pm0.0040$) is robust to IGM systematics.

X-ray complementarity is the thinnest tool support. The server's $f_s=1$ line $\sin^{2}(2\theta)=2.55\times10^{-10}$ at $7.1\,\mathrm{keV}$ down to $9.17\times10^{-12}$ at $45\,\mathrm{keV}$ is not independently verified and relies on the server's DW normalization, which is $3$--$16$ times higher than Abazajian or Asaka-Laine-Shaposhnikov formulas noted by the critic. The tool flags $20\,\mathrm{keV}$ $f_s=1$ as excluded and $45\,\mathrm{keV}$ $f_s=1$ as not excluded, but it returns only excluded or not-excluded flags from $10$ tabulated limits across $5$ targets with no numerical $\sin^{2}(2\theta)_X$ value. No digitized X-ray limits at $7.1$, $20$, $22$, $29$, $45\,\mathrm{keV}$ were obtained, so $f_{s,\max}=\sin^{2}_X/\sin^{2}(f_s=1)$ and the binding constraint per mass (X-ray versus Lyman-alpha mixed-DM $F_{\rm WDM}<0.35$) could not be computed. The $45\,\mathrm{keV}$ gap beyond NuSTAR $40\,\mathrm{keV}$ coverage requires INTEGRAL/SPI or Fermi-GBM, which was not retrieved.

Dead ends encountered and why they failed:
- Digitizing numerical $\sin^{2}(2\theta)_X$ limits from X-ray exclusion figures via get_paper_figures failed for arXiv:2102.02207 and arXiv:2207.04572 because no HTML rendering exists (tikz/pgfplots, PDF-only); fallback to PDF text reading was not completed within budget.
- Computing $f_{s,\max}$ and binding constraint per mass failed because the denominator $\sin^{2}_X$ was not obtained and the tool provides no numerical value, only a sparse flag.
- Quantifying spread between Viel 2005 and alternative mappings failed after a single file read because the tool budget was exhausted; no second mapping paper was fetched, no DW floor spread table was built, and no contrasting server reruns at $2$ versus $5\,\mathrm{keV}$ equivalents were executed.
- Verifying Lyman-alpha limits with verbatim quotes and testing robustness to contrasting thermal priors failed after $10$ figure extractions; read_arxiv_chunk, scan_sterile_nu_parameters, and cite were blocked, and arXiv:2309.04533 figures are not extractable.

## Limitations
What could not be established and why:
- Numerical X-ray $\sin^{2}(2\theta)$ limits at $7.1$, $20$, $22$, $29$, $45\,\mathrm{keV}$ and thus $f_{s,\max}$ under tool versus Abazajian or Asaka-Laine-Shaposhnikov normalizations could not be established because the tool budget was exhausted after describe_sterile_nu_tools and file listings, and all remaining research tools were rejected; prior wave figure extraction also failed for the two leading X-ray papers.
- Spread in DW mass floors between Viel $4.43\,\mathrm{keV}\,(m_{\rm WDM})^{4/3}$ and half-mode or Abazajian mappings could not be quantified because no alternative prescription was fetched and verified, $\alpha(m)=0.049\,(m/\mathrm{keV})^{-1.11}$ and $\nu=1.12$ were not quote-verified, and no analytic $k_{1/2}$ table versus tool $\lambda_{\rm fs}$ was built.
- Quantitative shift in $m_{\rm WDM}$ lower bound when $T_0/\gamma$ priors are widened from power-law to free-floating or $5000\,\mathrm{K}$ jumps, and when $k_{\rm max}$ is cut from $0.2$ to $0.1\,\mathrm{s\,km^{-1}}$, could not be established because no contrasting thermal-history emulator rerun was executed and the emulator has no hydro $T_0/\gamma/\lambda_P$ coverage; BBN impact plot is not a proxy for IGM degeneracy.
- Emulator interpolation error on $P_F(k,z)$ suppression at $k=0.01$--$0.1\,\mathrm{s\,km^{-1}}$, $z=4.2$--$5.0$ in $\mathrm{keV}$ on $m_{\rm thermal}$ could not be established because no scan_sterile_nu_parameters grid or hydro suite comparison was run.
- Whether X-ray alone excludes $100\%$ DW dark matter at $20$--$45\,\mathrm{keV}$ or Lyman-alpha is binding at each mass could not be decided because the tool's X-ray table is sparse beyond $20\,\mathrm{keV}$ and $45\,\mathrm{keV}$ lies beyond NuSTAR coverage with no INTEGRAL/SPI limit retrieved.

All findings flagged as contested in the board rely on prior server runs or figure extraction messages without independent verification in this wave and should be treated as provisional.

## Open directions
- Quantify thermal-history degeneracy impact on $m_{\rm WDM}$ by rerunning the emulator at contrasting $T_0$ and reionization histories with $k_{\rm max}=0.1$ versus $0.2\,\mathrm{s\,km^{-1}}$ and quote-verified priors.
- Digitize numerical X-ray $\sin^{2}(2\theta)_X$ limits at $7.1$, $20$, $22$, $29$, $45\,\mathrm{keV}$ from Foster 2021, Roach 2023, and INTEGRAL/SPI beyond $40\,\mathrm{keV}$ to compute $f_{s,\max}$ and binding constraint per mass.
- Fetch and verify an alternative thermal-relic to DW mapping (Abazajian or half-mode) and compute DW floor spread for $3.1$, $3.3$, $4.1$, $5.7\,\mathrm{keV}$ limits with percent difference.
- Test resonant Shi-Fuller non-thermal distributions with mixed cold+warm transfer functions to see if windows reopen where $100\%$ DW is excluded but resonant is allowed.
- Build a combined Lyman-alpha plus BBN plus X-ray exclusion plot in $(m_s,\sin^{2}(2\theta))$ showing $f_s=1$ line and which probe is binding per mass.
