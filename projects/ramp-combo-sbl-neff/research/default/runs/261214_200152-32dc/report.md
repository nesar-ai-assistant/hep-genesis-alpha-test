# eV-Scale Sterile Neutrinos Confront BBN/CMB $N_{\rm eff}$ and Short-Baseline Anomalies (2024-2026)

## Abstract
The question was whether an eV-scale sterile neutrino in a simple 3+1 model can still explain short-baseline anomalies given 2024-2026 data and cosmology. In standard cosmology the answer is no. A fully thermalized sterile with $\Delta N_{\rm eff} = 1.0$ is excluded by Big Bang Nucleosynthesis (BBN, formation of light elements in the first minutes) at $\Delta \chi^2 = 23.1$ and by Planck+BAO (baryon acoustic oscillations) $N_{\rm eff} = 2.99 \pm 0.17$ at $6.2\sigma$, and the short-baseline (SBL, $\sim 10-100$ m baseline) preferred mixing $\sin^2 2\theta \approx 0.01-0.42$ lies more than five times above the thermalization threshold. All quantitative BBN numbers below come from a hosted sterile-neutrino BBN bridge server, not from an independent BBN code run, and key SBL literature claims could not be independently verified due to tool-budget exhaustion and DNS failures.

## Background
By 2024-2026 the literature described a shift in the SBL landscape. The reactor antineutrino anomaly (RAA, $\sim 6\%$ deficit versus Huber-Muller flux) first seen in 2011 was reported to have faded after 2023 flux re-evaluations and null searches, while the gallium anomaly (deficit of $\nu_e$ from $^{51}$Cr sources in GALLEX/SAGE radiochemical detectors, confirmed by BEST) was reported to persist. MicroBooNE (Micro Booster Neutrino Experiment, a liquid-argon time-projection chamber at Fermilab) with Booster Neutrino Beam (BNB) and Neutrinos at Main Injector (NuMI) beams was reported to exclude the single light sterile interpretation of LSND and MiniBooNE appearance signals at 95% confidence level (CL). Global 3+1 fits (three active plus one sterile neutrino) were described as showing severe tension between appearance (LSND/MiniBooNE) and disappearance (reactor, MINOS+, IceCube) data. These SBL claims are not independently verified in this run; they rest on web-search snippets and server metadata, with no verbatim quotes or extracted figures retrieved.

Cosmology was described as providing the strongest independent constraint. Planck 2018 TT TE EE+lowE+lensing+BAO gives $N_{\rm eff} = 2.99 \pm 0.17$ (effective number of relativistic species, where $N_{\rm eff}$ counts light relics contributing to radiation density) versus Standard Model (SM) $N_{\rm eff} = 3.044$, leaving no room for $\Delta N_{\rm eff} \approx 1.0$. BBN primordial abundances $Y_p$ (helium-4 mass fraction) and $D/H$ (deuterium to hydrogen ratio) plus free-streaming limits were reported to exclude Dodelson-Widrow (DW, non-resonant production through oscillations) thermalization for $\Delta m^2_{41} \approx 1\,\mathrm{eV}^2$ and $\sin^2 2\theta \approx 0.1-0.4$ unless non-standard cosmology is invoked.

One paper was flagged for the gallium re-evaluation but not retrieved: arXiv:2504.16590 Testing the Gallium anomaly using Electron-Neutrino Scattering (submitted 23 Apr 2025, v2 29 Apr 2025), which lists explanations as overestimated $^{71}$Ga cross-section, incorrect source activity, or sterile neutrinos.

## Results

### BBN and CMB $N_{\rm eff}$ anchors and abundance shifts
The BBN comparison was anchored to $Y_p = 0.2449 \pm 0.004$ (Aver et al. JCAP 2021) and $D/H = 2.547 \pm 0.025 \times 10^{-5}$ (Cooke et al. ApJ 2018) and to Planck $N_{\rm eff} = 2.99 \pm 0.17$ versus SM $N_{\rm eff} = 3.044$. The server reports a PRyMordial-calibrated fit for $Y_p$ and $D/H$ versus $N_{\rm eff}$ with $<0.3\%$ accuracy, valid for $N_{\rm eff} = 2.044-6.044$ and $m_s < 100\,\mathrm{keV}$ where the sterile is relativistic at BBN. This accuracy and validity range is not independently verified and relies on server help text; the Planck likelihood assumption of $\Lambda$CDM+$N_{\rm eff}$ and the choice of $Y_p$/$D/H$ anchors remain open questions.

Near SM $N_{\rm eff} = 3.044$ the server gives slopes $dY_p/dN_{\rm eff} = 0.0135$ and $d(D/H \times 10^{5})/dN_{\rm eff} = 0.331$, where $dY_p/dN_{\rm eff}$ is the change in helium mass fraction per unit $N_{\rm eff}$. SM predicts $Y_p = 0.2468$ and $D/H \times 10^{5} = 2.44$ (or $D/H = 2.443 \times 10^{-5}$), while a fully thermalized sterile with $N_{\rm eff} = 4.044$ ($\Delta N_{\rm eff} = 1.0$) predicts $Y_p = 0.2596$ and $D/H \times 10^{5} = 2.78$ (or $D/H = 2.777 \times 10^{-5}$). The helium prediction is $3.7\sigma$ above the observed $Y_p = 0.2449 \pm 0.004$. BBN alone limits $\Delta N_{\rm eff} < 0.55$ at 95% CL, defined by $\Delta \chi^2 > 3.84$ versus SM.

[[FIGURE 1]]
Figure 1. BBN $Y_p$ and $D/H$ versus $N_{\rm eff}$ showing SM and fully thermalized sterile predictions relative to observed bands.

### Direct test of the SBL best-fit point
The BEST SBL best-fit point was tested as $m_s = 1.14\,\mathrm{eV}$ (corresponding to $\Delta m^2_{41} \approx 1.3\,\mathrm{eV}^2$, where $\Delta m^2_{41}$ is the squared-mass splitting between the fourth and first mass states) with $\sin^2 2\theta = 0.42$ (where $\sin^2 2\theta$ is the effective mixing amplitude). Via DW production the server predicts $\Delta N_{\rm eff} = 1.0$ and $N_{\rm eff} = 4.044$, with relic density $\Omega_s h^2 = 29.3$ (where $\Omega_s h^2$ is the sterile contribution to the critical density, versus observed dark matter $\Omega_c h^2 = 0.120 \pm 0.001$) and BBN $\Delta \chi^2 = 23.1$ versus SM. This exceeds the 95% CL threshold of $3.84$ and is $6.2\sigma$ from Planck $N_{\rm eff} = 2.99 \pm 0.17$. Predicted abundances are $Y_p = 0.2596$ versus $0.2449 \pm 0.004$ and $D/H = 2.777 \times 10^{-5}$ versus $2.547 \pm 0.025 \times 10^{-5}$.

### Thermalization threshold at eV mass
At fixed $m_s = 1.14\,\mathrm{eV}$ the server was queried for bracketing mixings. Results are summarized below, where $\Delta N_{\rm eff}$ is the sterile contribution to $N_{\rm eff}$ and $\Delta \chi^2_{\rm BBN}$ is the BBN chi-squared difference versus SM.

| $m_s$ ($\mathrm{eV}$) | $\sin^2 2\theta$ | $\Delta N_{\rm eff}$ | $N_{\rm eff}$ | $\Delta \chi^2_{\rm BBN}$ | $\Omega_s h^2$ | BBN excluded (95% CL) |
|---|---|---|---|---|---|---|
| $1.14$ | $0.42$ | $1.0$ | $4.044$ | $23.1$ | $29.3$ | Yes |
| $1.14$ | $0.10$ | $1.0$ | $4.044$ | $23.1$ | $6.98$ | Yes |
| $1.14$ | $0.01$ | $1.0$ | $4.044$ | $23.1$ | $0.70$ | Yes |
| $1.14$ | $0.001$ | $0.40$ | $3.444$ | $0.62$ | $0.07$ | No |

The SBL-preferred band $\sin^2 2\theta = 0.01-0.42$ is fully thermalized with $\Delta N_{\rm eff} = 1.0$ and overcloses ($\Omega_s h^2 > 0.12$) for all three points. Only $\sin^2 2\theta = 0.001$ gives partial thermalization $\Delta N_{\rm eff} = 0.40$ and is allowed by BBN. A finer threshold scan at $m_s = 1.14\,\mathrm{eV}$ gives $\Delta N_{\rm eff} = 0.40$ at $\sin^2 2\theta = 0.001$, $0.80$ at $0.002$, and $1.0$ at $\ge 0.005$, so the SBL region is more than five times above threshold. The server's partial thermalization at eV scale is crude and conservative; at $\Delta m^2 = 1\,\mathrm{eV}^2$ and $\sin^2 2\theta = 1 \times 10^{-3}$ the server gives $\Delta N_{\rm eff} = 0.40$ versus $0.93$ from a full quantum kinetic equation, so limits quoted here are conservative.

### Parameter-plane scans ($m_s$ versus $\sin^2 2\theta$)
Two 3600-point DW scans of $m_s = 0.1-10\,\mathrm{eV}$ versus $\sin^2 2\theta$ were run. They differ only in the lower mixing cutoff, not in physics, but the causal attribution of the difference in excluded fractions is not independently verified and relies on file metadata.

| Scan | $m_s$ range ($\mathrm{eV}$) | $\sin^2 2\theta$ range | BBN-excluded (95% CL) | Overclosing ($\Omega_s h^2 > 0.12$) | 95% CL upper limit on $\sin^2 2\theta$ |
|---|---|---|---|---|---|
| scan_DW_9bdb63 | $0.1-10$ | $1 \times 10^{-4}$ to $1$ | $2597/3600$ ($72\%$) | $2362/3600$ ($66\%$) | $<0.00122$ for $0.1-5\,\mathrm{eV}$ |
| scan_DW_83f5ca | $0.1-10$ | $1 \times 10^{-3}$ to $1$ | $3423/3600$ ($95\%$) | $2822/3600$ ($78\%$) | $<0.00126$ for $0.1-5\,\mathrm{eV}$ |

Both scans rule out the entire SBL-preferred band $0.01-0.42$; the maximum BBN-allowed mixing is $\sin^2 2\theta \approx 0.0012-0.0013$ at all sampled masses $0.1-5\,\mathrm{eV}$, well below the SBL best-fit $0.42$.

[[FIGURE 2]]
Figure 2. Exclusion plane in $m_s$ versus $\sin^2 2\theta$ for scan_DW_83f5ca showing BBN-excluded and overclosure regions covering the SBL parameter space.

[[FIGURE 3]]
Figure 3. Exclusion plane in $m_s$ versus $\sin^2 2\theta$ for scan_DW_9bdb63 showing BBN and overclosure regions with the lower mixing cutoff.

### Short-baseline anomaly status 2024-2026 (not independently verified)
All SBL status statements below are not independently verified and rely on web-search snippets and server metadata; no paper text was retrieved and no verbatim citations or extracted figures were obtained due to DNS failures and tool-budget exhaustion.

- Reactor antineutrino anomaly was described as faded after 2023 CEA flux re-evaluation and null results from DANSS, NEOS, PROSPECT and STEREO. A quantitative claim that NEOS/DANSS hints drop from $3.1\sigma$ to $1.1\sigma$ when Wilks theorem violation is accounted for via Monte Carlo is not independently verified.
- Gallium anomaly was described as persisting at $\sim 4\sigma$ under conservative assumptions (rising to $6\sigma$ with BEST) corresponding to a $10-15\%$ deficit in $^{71}$Ge production, but in severe tension with reactor disappearance limits in 3+1 global fits. The re-examination via arXiv:2504.16590 is an active caveat but the paper was not retrieved, so whether the significance survives cross-section updates is unresolved.
- MicroBooNE LArTPC with BNB and NuMI beams was described as excluding the single light sterile interpretation of LSND and MiniBooNE at 95% CL as of December 2025, using two accelerator beams. No arXiv ID, paper text, or exclusion curve was retrieved.
- Global 3+1 fits were described as maintaining severe appearance versus disappearance tension (LSND/MiniBooNE versus MINOS+, IceCube, reactor) despite MicroBooNE alleviating muon disappearance tension, with posterior density and machine-learning frequentist approaches explored. No quantitative tension metrics ($\Delta \chi^2$, parameter goodness-of-fit, p-values) were quotably verified.

### Non-standard cosmology loopholes (not independently verified)
Three loopholes to evade $N_{\rm eff}$ limits were assessed from web snippets only, with no formal citations or quantitative recalculation verified:

- Secret self-interactions mediated by a massive gauge boson can suppress production via finite-temperature effects, but much previously open space was described as ruled out by sum of neutrino masses and active free-streaming constraints.
- Large lepton asymmetry $L \sim 1 \times 10^{-2}$ can relax BBN bounds only with tuned flavor asymmetries that wash out by MeV temperatures and remain constrained by Lyman-alpha and CMB phase-shift limits in 2025-2026 studies.
- Low reheating temperature $T_{\rm RH} \lesssim 5\,\mathrm{MeV}$ can prevent thermalization but is itself limited by BBN light-element yields.

A heuristic Shi-Fuller (SF, resonant production with lepton asymmetry) test at $m_s = 1.14\,\mathrm{eV}$ with $L = 0.01$ gave $\Delta N_{\rm eff} \approx 0.1$ and no BBN exclusion, but this is not a full calculation and still overclosed in relic density.

## Discussion
In standard cosmology the BBN and CMB $N_{\rm eff}$ results imply that a fully thermalized eV sterile neutrino is excluded. The SBL best-fit point predicts $\Delta N_{\rm eff} = 1.0$, which is $6.2\sigma$ from Planck $N_{\rm eff} = 2.99 \pm 0.17$ and $\Delta \chi^2 = 23.1$ from BBN, with $Y_p$ and $D/H$ shifts of $+0.0128$ and $+0.33 \times 10^{-5}$ per unit $N_{\rm eff}$ driving the exclusion. The thermalization threshold $\sin^2 2\theta \approx 0.001-0.002$ is more than five times below the SBL-preferred $0.01-0.42$, and plane scans find $72-95\%$ of the $0.1-10\,\mathrm{eV}$ plane BBN-excluded with an upper limit $\sin^2 2\theta < 0.0012-0.0013$, so the SBL region is deep in the excluded area. This agrees with the literature statement that fully thermalized $\Delta N_{\rm eff} \approx 1$ is definitively ruled out.

Tensions remain between SBL anomalies themselves. The reported fade of the reactor anomaly and the MicroBooNE 95% CL exclusion of the LSND/MiniBooNE single-sterile interpretation, if confirmed, would remove two pillars of the 3+1 motivation, leaving only the gallium deficit. The gallium anomaly's persistence at $\sim 4\sigma$ is in severe tension with disappearance limits, and its interpretation hinges on the $^{71}$Ga cross-section update in arXiv:2504.16590, which was not examined here.

Non-standard suppression mechanisms could in principle reconcile eV sterile neutrinos with cosmology, but the snippets reviewed describe them as tightly constrained and fine-tuned, requiring large lepton asymmetries, secret interactions already limited by mass-sum and free-streaming data, or low reheating temperatures limited by BBN itself. No quantitative suppression calculation was verified in this run.

Dead ends encountered: retrieval and close reading of 3-4 key papers via read_arxiv_chunk and figure extraction via get_paper_figures for MicroBooNE, reactor global fits, and arXiv:2504.16590 was blocked by tool-budget exhaustion; direct arXiv ID resolution for loophole papers failed with DNS resolution errors for wt.wikipedia.org.cels.anl.gov and budget exhaustion; dedicated web searches for Planck $N_{\rm eff}$ likelihood details and BBN $Y_p$/$D/H$ anchors returned DNS errors, so values used come from server metadata; the complete SBL survey with three verbatim citations and one extracted figure with quantitative tension metrics remains unmet.

## Limitations
What could not be established and why:

- No independent literature verification was achieved for SBL claims. After 6 web searches and server description calls the tool budget was exhausted, with 2 DNS failures and 3 budget-blocked calls preventing arXiv ID resolution, paper retrieval, figure extraction, and cite() calls. Findings on reactor fade, gallium persistence, MicroBooNE exclusion, and global-fit tension therefore rest on snippets, not quotable sources.
- BBN and $N_{\rm eff}$ numbers come entirely from the sterile-neutrino BBN bridge server (PRyMordial-calibrated fit). No facility (HPC) BBN code was run, and the server's $<0.3\%$ accuracy claim and validity range $N_{\rm eff} = 2.044-6.044$, $m_s < 100\,\mathrm{keV}$ were not validated against literature. Partial thermalization at eV scale is known to be crude and conservative.
- Planck $N_{\rm eff} = 2.99 \pm 0.17$ likelihood assumptions ($\Lambda$CDM+$N_{\rm eff}$) and $Y_p$/$D/H$ anchor choices (Aver et al. 2021 versus PDG 2024 versus EMPRESS) were not validated; open questions q-01 and q-02 remain.
- The gallium cross-section update arXiv:2504.16590 was flagged but not read, so whether $4-6\sigma$ persists is unresolved.
- Non-standard loopholes were assessed from snippets only, with no formal citations or BBN-code verification of suppression.
- The synthesis overlay of MicroBooNE/SBN 95% CL exclusion with BBN/CMB $N_{\rm eff}$ exclusion in the same $m_s$ versus $\sin^2 2\theta$ plane, requested in the brief, was not produced; it requires literature digitization plus tool scans.
- Scan count reconciliation ($2597/3600$ versus $3423/3600$ BBN-excluded) is attributed to the lower mixing cutoff, but this attribution is not independently verified beyond file metadata.

## Open directions
- Complete the 2024-2026 SBL literature survey with verbatim citations and extracted MicroBooNE/SBN exclusion curves to quotably verify reactor fade, gallium persistence, and appearance-disappearance tension metrics.
- Retrieve and read arXiv:2504.16590 to quantify whether updated $^{71}$Ga cross-sections resolve the gallium anomaly or leave $4-6\sigma$ tension.
- Validate Planck $N_{\rm eff} = 2.99 \pm 0.17$ likelihood assumptions and $Y_p$/$D/H$ anchors against PDG 2024 and recent EMPRESS measurements to confirm BBN $\Delta N_{\rm eff} < 0.55$ robustness.
- Produce the synthesis overlay of MicroBooNE/SBN 95% CL and BBN/CMB $N_{\rm eff}$ exclusions in the $m_s$ versus $\sin^2 2\theta$ plane using digitized literature limits plus server scans.
- Quantitatively recalculate non-standard suppression (secret interactions, large lepton asymmetry $L \sim 10^{-2}$, low $T_{\rm RH}$) with full quantum kinetic equations and BBN codes to test fine-tuned viability.
