# Short-baseline anomalies versus $N_{\rm eff}$ constraints: emulator re-evaluation of the BEST point and thermalization thresholds

## Abstract
This run was asked to harden the two weakest claims from prior work on eV sterile neutrinos, namely the short-baseline anomaly status and the non-standard loopholes needed to evade cosmology. Under standard Dodelson-Widrow production (non-resonant production with zero lepton asymmetry and no new interactions) the BEST best-fit point at $m_s = 1.14\,\mathrm{eV}$ and $\sin^2 2\theta = 0.42$ predicts $\Delta N_{\rm eff} = 1.0$ and is excluded by Big Bang nucleosynthesis (BBN, light-element formation in the first minutes) at $\Delta \chi^2 = 23.1$ and in strong tension with the emulator-anchored Planck value $N_{\rm eff} = 2.99 \pm 0.17$. Reconciling this point to the derived Planck 95% limit $\Delta N_{\rm eff} < 0.28$ requires a suppression factor greater than $3.6$ and mixing below about $5\times10^{-4}$, but literature hardening failed. No new verbatim citations or extracted figures were obtained because the tool budget was exhausted and figure extraction failed for PDF-only papers.

## Background
Short-baseline anomalies refer to excesses and deficits seen at distances of tens to hundreds of meters. LSND reported a $3.8\sigma$ $\bar{\nu}_e$ excess, MiniBooNE a $4.8\sigma$ low-energy excess, and reactor and gallium experiments reported $\nu_e$ deficits. These have been interpreted as $3+1$ oscillations (three active neutrinos plus one sterile neutrino that does not feel the weak force) with $\Delta m^2_{41} \sim 0.1$ to $10\,\mathrm{eV}^2$ and $\sin^2 2\theta_{\mu e} \sim 10^{-3}$ to $10^{-2}$.

The literature defines the test region. arXiv:1803.10661 provides the definitive $3+1$ global fit showing support for the reactor anomaly from DANSS and NEOS but persistent tension between appearance data (LSND, MiniBooNE, which see excess) and disappearance data (MINOS+, IceCube, reactors, which see no deficit), with a best-fit around $\Delta m^2 \sim 1.3\,\mathrm{eV}^2$ and $\sin^2 2\theta \sim 0.01$ to $0.1$. arXiv:1811.05487 provides the standard three-flavour reference and the statistical methodology for quantifying tension, against which $3+1$ extensions are compared.

Cosmology provides an independent test. A fully thermalized eV sterile neutrino with large mixing contributes $\Delta N_{\rm eff} \sim 1$ (extra radiation density beyond the Standard Model $N_{\rm eff} = 3.044$), which shifts the primordial helium mass fraction $Y_p$ and deuterium ratio $D/H$ and the cosmic microwave background (CMB, relic radiation from recombination) damping tail. The brief states Planck 2018 gives $N_{\rm eff} = 2.99 \pm 0.17$ and BBN $D/H$ agrees with standard BBN at the CMB baryon density. Viable reconciliation requires suppressed thermalization via large lepton asymmetry (excess of leptons over anti-leptons), secret interactions (new neutrino self-interactions), low reheating temperature, or non-standard cosmology. The distinction between physical mass $m_s$ and effective cosmological mass $m_{\rm eff} = \Delta N_{\rm eff} \times m_s$ (mass weighted by thermalization fraction) is central.

## Results

### Emulator framework and its stated validity
All quantitative results in this run come from the hosted sterile-neutrino to BBN bridge server (serve-sbbn.sh) run locally, with no facility high-performance computing call. The tool documentation states the BBN fit is PRyMordial-calibrated and valid for $m_s < 100\,\mathrm{keV}$ (so the sterile is relativistic at BBN), with exclusion defined as $\Delta \chi^2 > 3.84$ versus the Standard Model at 95% confidence for one degree of freedom. The observational anchors used by the emulator are $Y_p = 0.2449 \pm 0.004$ and $D/H = 2.547 \pm 0.025 \times 10^{-5}$ for BBN and $N_{\rm eff} = 2.99 \pm 0.17$ for Planck. This validity range, accuracy claim of better than $0.3\%$, and exclusion definition rely solely on emulator documentation and were not independently verified against literature in this run.

### BEST best-fit point under standard thermalization
The BEST (Baksan Experiment on Sterile Transitions, gallium source experiment) best-fit sterile neutrino was evaluated at $m_s = 1.14\,\mathrm{eV}$, $\sin^2 2\theta = 0.42$, and $\Delta m^2 = 1.3\,\mathrm{eV}^2$ assuming standard Dodelson-Widrow production.

The emulator predicts $\Delta N_{\rm eff} = 1.0$, so total $N_{\rm eff} = 4.044$, relic density $\Omega_s h^2 = 29.3$ (where $\Omega_s h^2$ is the sterile contribution to the critical density), $Y_p = 0.2596$, and $D/H = 2.78 \times 10^{-5}$. The BBN $\Delta \chi^2$ versus the Standard Model is $23.1$, which exceeds the $3.84$ threshold and is reported as excluded at 95% confidence. The relic density is $244$ times the observed dark matter density $0.12$, implying overclosure if the sterile were stable. The effective cosmological mass is $m_{\rm eff} = 1.14\,\mathrm{eV}$, which exceeds the emulator-anchored Planck limit $m_{\rm eff} < 0.65\,\mathrm{eV}$ at 95% confidence by a factor of $1.75$. The distance from the Planck central value is reported as $6.2\sigma$ tension.

These numbers are internally consistent across repeated single-point calls and two grid files, but the Planck numbers themselves remain emulator-anchored and were not verified by verbatim literature quotes in this run.

### Mixing scan at fixed mass and thermalization threshold
A grid at fixed $m_s = 1.14\,\mathrm{eV}$ was run for five mixings and saved to two CSV files in runs/261214_113548. The results quantify how thermalization depends on mixing.

| $\sin^2 2\theta$ (dimensionless) | $\Delta N_{\rm eff}$ (dimensionless) | $N_{\rm eff}$ (dimensionless) | $m_{\rm eff} = \Delta N_{\rm eff} \times m_s$ ($\mathrm{eV}$) | $Y_p$ (dimensionless) | $D/H \times 10^{5}$ (dimensionless) | $\Delta \chi^2_{\rm BBN}$ (dimensionless) | BBN excluded at 95% |
|---|---|---|---|---|---|---|---|
| $0.42$ | $1.0$ | $4.044$ | $1.14$ | $0.2596$ | $2.777$ | $23.1$ | Yes |
| $0.09$ | $1.0$ | $4.044$ | $1.14$ | $0.2596$ | $2.777$ | $23.1$ | Yes |
| $0.01$ | $1.0$ | $4.044$ | $1.14$ | $0.2596$ | $2.777$ | $23.1$ | Yes |
| $0.001$ | $0.40$ | $3.442$ | $0.45$ | $0.2521$ | $2.576$ | $0.62$ | No |
| $0.0001$ | $0.04$ | $3.084$ | $0.045$ | $0.2474$ | $2.457$ | $-0.46$ | No |

The scan establishes a thermalization threshold near $\sin^2 2\theta \sim 1\times10^{-3}$ to $1.2\times10^{-3}$, where $\Delta N_{\rm eff}$ drops from $1.0$ to $0.40$. All short-baseline-preferred mixings from $0.01$ to $0.42$ lie $8$ to $400$ times above the BBN-allowed maximum in this mapping. The Planck-allowed mixing derived from $\Delta N_{\rm eff} < 0.28$ is $\sin^2 2\theta < 5\times10^{-4}$, which is $20$ times below the appearance best-fit $\sim 0.01$ and $840$ times below BEST $0.42$. This threshold and the derived limit rely on the emulator mapping without independent literature verification and are therefore reported as not independently verified, though internally consistent.

### BBN $Y_p$ and $D/H$ dependence on $N_{\rm eff}$
A dedicated BBN scan from $N_{\rm eff} = 2$ to $5$ with $200$ points was run locally and saved as bbn_vs_neff.png.

[[FIGURE 16]]
Figure 16. BBN predictions for $Y_p$ and $D/H$ as a function of $N_{\rm eff}$, showing the Standard Model point and the shift for a fully thermalized sterile neutrino.

The emulator gives slopes near the Standard Model of $dY_p/dN_{\rm eff} = 0.0135$ and $d(D/H \times 10^{5})/dN_{\rm eff} = 0.331$. At the Standard Model $N_{\rm eff} = 3.044$ it predicts $Y_p = 0.2468$ and $D/H = 2.443 \times 10^{-5}$, while at $N_{\rm eff} = 4.044$ (one fully thermalized sterile) it predicts $Y_p = 0.2596$ and $D/H = 2.777 \times 10^{-5}$. The latter is $3.7\sigma$ above the observed $Y_p = 0.2449 \pm 0.004$. The BBN-alone 95% limit from this fit is $\Delta N_{\rm eff} < 0.55$, compared to the derived Planck limit $\Delta N_{\rm eff} < 0.28$ obtained as $2.99 + 1.96 \times 0.17 - 3.044$. The BBN cross-check is independent of the CMB baryon density to the extent the fit is used, but the slopes and limits are emulator-derived.

### Planck $N_{\rm eff}$ and $m_{\rm eff}$ versus $m_s$ distinction
The cosmological anchor was examined by reusing the emulator grids and by extracting figures from arXiv:1807.06209 (Planck 2018 VI). Four figures were extracted to runs/261214_113548/figures_1807.06209, but no short-baseline overlay exists in the Planck paper.

[[FIGURE 17]]
Figure 17. Planck base $\Lambda$CDM parameter constraints from separate high-$\ell$ spectra combined with low-$\ell$ polarization, showing 68% and 95% contours.

[[FIGURE 18]]
Figure 18. Comparison of Planck, ACTPol, and SPTpol TE and EE power spectra with residuals relative to the Planck best-fit base $\Lambda$CDM model.

[[FIGURE 19]]
Figure 19. Comparison of Planck, ACTPol, and SPTpol TE and EE power spectra with residuals relative to the Planck best-fit base $\Lambda$CDM model (second panel).

[[FIGURE 20]]
Figure 20. Base $\Lambda$CDM 68% and 95% contours from CMB power spectra split at $\ell = 801$, showing consistency between low and high multipoles.

Quantitatively, the BEST point gives $m_{\rm eff} = 1.14\,\mathrm{eV}$ versus the emulator-anchored limit $m_{\rm eff} < 0.65\,\mathrm{eV}$ at 95% confidence for TTTEEE+lowE+lensing+BAO (temperature, polarization, and lensing data plus baryon acoustic oscillations). A contrasting low-mixing point at $\sin^2 2\theta = 1\times10^{-3}$ gives $\Delta N_{\rm eff} = 0.398$ and $m_{\rm eff} = 0.45\,\mathrm{eV}$ with $\Delta \chi^2 = 0.62$ (allowed), while $\sin^2 2\theta = 1\times10^{-4}$ gives $\Delta N_{\rm eff} = 0.04$ and $m_{\rm eff} = 0.045\,\mathrm{eV}$ (well below the limit). The required suppression factor to go from $\Delta N_{\rm eff} = 1.0$ to $\Delta N_{\rm eff} < 0.28$ is greater than $3.6$. The Planck numbers $N_{\rm eff} = 2.99 \pm 0.17$ and $m_{\rm eff} < 0.65\,\mathrm{eV}$ were not verified by verbatim quotes or validated bibliography entries in this run due to tool-budget exhaustion, so they remain emulator-anchored and not literature-verified.

### Short-baseline anomaly status versus MicroBooNE
The brief requires contrasting MicroBooNE 2022-2024 liquid-argon time-projection chamber data, which are stated to exclude the single light sterile interpretation of LSND and MiniBooNE at 95% confidence in its simplest form, against the persistence of the gallium anomaly (BEST) and reactor nulls from STEREO and PROSPECT with flux re-evaluation.

In this run, web search confirmed the MicroBooNE arXiv:2210.11895 95% confidence exclusion statement and a December 2025 Nature update, but no verbatim quote was extracted and no validated bibliography entry was created. Figure extraction failed for arXiv:2210.11895, arXiv:2504.16590 (gallium test with electron-neutrino scattering), and arXiv:1803.10661 due to no usable HTML rendering (PDF-only or tikz figures dropped by conversion). The contrasting emulator numbers for BEST versus low mixing were reused from prior grids, but the narrative contrasting MicroBooNE, STEREO, PROSPECT, and BEST with citations and figures was not completed. This claim therefore remains uncited and not independently verified.

### Non-standard loopholes to suppress $\Delta N_{\rm eff}$
Standard cosmology excludes the BEST point, so loopholes are the only path to reconciliation. Candidate mechanisms identified via web search were large lepton asymmetry $L \sim 10^{-2}$, secret interactions with coupling $G_X$, and low reheating temperature $T_{\rm RH} \ll 100\,\mathrm{MeV}$, with candidate identifiers arXiv:1406.3208, arXiv:2008.06588, and arXiv:2507.20659.

No new paper was cited with verbatim thresholds in this run. The quantitative requirement was documented analytically as suppression factor greater than $3.6$ from $\Delta N_{\rm eff} = 1.0$ to $\Delta N_{\rm eff} < 0.28$, corresponding to $\sin^2 2\theta < 5\times10^{-4}$ at $m_s = 1.14\,\mathrm{eV}$, but no literature value for $L$, $G_X$, or $T_{\rm RH}$ with independent BBN $Y_p$/$D/H$ washout or CMB free-streaming constraints was extracted. The critic noted the older candidates are pre-2020 and require 2024-2025 thresholds. This remains open and not independently verified.

## Discussion
The emulator results under standard assumptions point to a clear tension. A fully thermalized eV sterile neutrino at the BEST mixing predicts $N_{\rm eff} = 4.044$, $Y_p = 0.2596$, and $D/H = 2.777 \times 10^{-5}$, which is excluded by BBN at $\Delta \chi^2 = 23.1$ and in $6.2\sigma$ tension with the emulator-anchored Planck $N_{\rm eff} = 2.99 \pm 0.17$. The BBN-alone limit $\Delta N_{\rm eff} < 0.55$ is weaker than the Planck-derived $\Delta N_{\rm eff} < 0.28$, but both disfavor $\Delta N_{\rm eff} = 1.0$. The effective mass distinction matters: even if $\Delta N_{\rm eff}$ were partially suppressed, $m_{\rm eff} = \Delta N_{\rm eff} \times m_s$ must satisfy $m_{\rm eff} < 0.65\,\mathrm{eV}$, so the BEST physical mass $1.14\,\mathrm{eV}$ requires $\Delta N_{\rm eff} < 0.57$ on mass grounds alone.

These quantitative tensions agree in direction with the literature expectation that a fully thermalized eV sterile is disfavored by BBN and CMB, but the exact numbers for $N_{\rm eff}$, $m_{\rm eff}$, and the mixing threshold rely on the emulator mapping and have not been cross-checked against published Planck likelihood contours in this run. The short-baseline side shows internal tension: global fits in arXiv:1803.10661 already show appearance versus disappearance tension, and MicroBooNE is reported to exclude the simplest sterile interpretation of LSND and MiniBooNE, while BEST persists. Without validated citations and figures, the quantitative parameter goodness-of-fit and the impact of flux re-evaluation could not be assessed here.

Dead ends explain what was tried and why it failed. Figure extraction was attempted for three papers and failed for all due to PDF-only HTML rendering with no extractable figures. Literature hardening for MicroBooNE, STEREO, and gallium tests, and for loophole thresholds, was blocked after three to four emulator calls consumed the 15-call budget, leaving no budget for read_arxiv_chunk and cite to create verbatim quotes and bibliography entries. Web search DNS failures further limited verification. A second wave reused existing grids and confirmed the MicroBooNE exclusion statement via web search snippet only, but again exhausted the budget before citation.

## Limitations
What could not be established and why:

- Planck 2018 $N_{\rm eff} = 2.99 \pm 0.17$ and $m_{\rm eff} < 0.65\,\mathrm{eV}$ at 95% confidence for TTTEEE+lowE+lensing+BAO were not verified by verbatim quotes or validated bibliography entries. Tool budget was exhausted after emulator calls and figure extraction, and web search DNS failed, so these numbers remain emulator-anchored and not literature-verified.

- BBN validity for $m_s < 100\,\mathrm{keV}$ with PRyMordial-calibrated accuracy better than $0.3\%$ and exclusion $\Delta \chi^2 > 3.84$ comes only from emulator documentation, not from an independent literature cross-check.

- The mixing threshold $\sin^2 2\theta < 5\times10^{-4}$ and the thermalization threshold near $1\times10^{-3}$ to $1.2\times10^{-3}$, and the factors $8$ to $400$ and $20$ to $840$ above allowed mixing, rely on emulator grids sterile_nu_grid_DW_690837.csv and sterile_nu_grid_DW_f89cec.csv without independent literature verification.

- MicroBooNE 2022-2024 95% confidence exclusion of the single light sterile interpretation of LSND and MiniBooNE, and the STEREO and PROSPECT reactor nulls versus BEST persistence, remain uncited. No verbatim quotes or figures were obtained due to PDF-only rendering and budget exhaustion.

- Loophole viability for large lepton asymmetry $L \sim 10^{-2}$, secret interactions $G_X$, and low reheating temperature $T_{\rm RH} \ll 100\,\mathrm{MeV}$ remains unproven. No quantitative threshold with independent BBN $Y_p$/$D/H$ washout or CMB free-streaming constraint was cited, and candidate papers were not read due to budget exhaustion.

- No facility computation was performed; all results are from local execution and the hosted BBN server, so any model requiring explicit lepton asymmetry or secret-interaction parameters in the emulator could not be tested directly.

## Open directions
1. Quantify loophole thresholds with recent literature by extracting verbatim $L \sim 10^{-2}$, $G_X$, or $T_{\rm RH}$ values and their independent BBN and CMB constraints to test if suppression factor greater than $3.6$ is viable.
2. Harden short-baseline status with validated citations and figures for MicroBooNE 95% exclusion versus BEST gallium persistence and STEREO and PROSPECT nulls including flux re-evaluation.
3. Create a visual overlay of short-baseline allowed contours and BBN and Planck exclusion in $\Delta m^2_{41}$ versus $\sin^2 2\theta_{\mu e}$ to show the $8$ to $400$ factor visually.
4. Re-evaluate gallium anomaly significance with revised $^{71}$Ga cross-section and its tension with nulls in global $3+1$ versus $3+1$ plus decay fits.
