# Higgsino Thermal Relic Target at 1.0-1.2 TeV versus LZ/XENONnT and Indirect Probes

## Abstract
The pure higgsino (supersymmetric partner of the Higgs boson) thermal relic that saturates the Planck density $\Omega h^2 \approx 0.12$ was surveyed at $1.0$–$1.2\,\mathrm{TeV}$ and tested with local inelastic-dark-matter tools. Perturbative freeze-out calculations place the target at $m_\chi \approx 1158$–$1160\,\mathrm{GeV}$ where $\Omega h^2 = 0.1202 \pm 0.0012$, consistent with the literature $1.0$–$1.2\,\mathrm{TeV}$ range commonly quoted as $\sim 1.1\,\mathrm{TeV}$ versus $\sim 2.7$–$3\,\mathrm{TeV}$ for pure wino. At this mass elastic scattering is excluded by LZ and Fermi-LAT, while inelastic scattering with mass splitting $\delta \approx 400\,\mathrm{keV}$ is viable in the tool, and a $800$–$1500\,\mathrm{GeV} \times 0$–$500\,\mathrm{keV}$ scan finds $98$ of $225$ points passing all constraints. The pure-higgsino loop-induced spin-independent cross section near $10^{-49}\,\mathrm{cm}^2$ was not quantitatively compared to LZ 2024 and XENONnT limits at $1\,\mathrm{TeV}$ because exclusion curves were not extracted, and indirect and solar complementarity rests on search snippets rather than verbatim paper reads.

## Background
Recent literature revisits the pure higgsino thermal relic as the minimal supersymmetric WIMP (weakly interacting massive particle) that can provide all dark matter through thermal freeze-out. The relic abundance is set by co-annihilation (joint freeze-out of the nearly degenerate neutral and charged higgsino states) and non-perturbative Sommerfeld enhancement (boost of annihilation by long-range electroweak attraction), with bound-state formation and higher-order corrections at the $\sim 30\%$ level. Web searches consistently quote $m_\chi \approx 1.1\,\mathrm{TeV}$ with a $1.0$–$1.2\,\mathrm{TeV}$ Planck-compatible range for the higgsino, versus $m_\chi \approx 2.7$–$3\,\mathrm{TeV}$ for the pure wino (partner of the $W$ boson) with mass splitting $\sim 160$–$170\,\mathrm{MeV}$ driving co-annihilation, as discussed in arXiv:1411.6930 and arXiv:2205.04486 and in 2022–2026 papers including arXiv:2606.31013 and arXiv:2609.09830. This literature was identified only through web-search snippets in this run, not through verbatim paper extraction, so thermal masses and included physics are not independently verified here.

Planck 2018 measures $\Omega_c h^2 = 0.120 \pm 0.001$ as quoted in the brief and referenced as arXiv:1807.06209, with the local tool using $\Omega h^2 = 0.12 \pm 0.0012$. LZ 2024 with $4.2\,\mathrm{tonne}\times\mathrm{years}$ exposure reported in arXiv:2410.17036 imposes strong spin-independent limits that push viable thermal higgsinos to near-pure states or to inelastic regimes where scattering requires a small mass splitting $\delta$ (the gap between the two neutral higgsino states, in $\mathrm{keV}$) to overcome kinematic thresholds. Inelastic higgsino-nucleon scattering via $Z$ exchange with fixed electroweak cross section and $\delta \sim 200$–$400\,\mathrm{keV}$ up to $\sim 475\,\mathrm{keV}$ from solar capture is discussed as compatible with LZ and XENONnT at $\mathrm{TeV}$ masses, while indirect detection with Fermi-LAT dwarfs and H.E.S.S./CTA Galactic Center and solar neutrinos with IceCube provide complementary probes. Collider coverage remains well below the thermal target. All computations in this run used the local inelastic-DM server via serve-idm.sh with Lewin and Smith recoil rates, Kolb and Turner freeze-out, Planck 2018 density and LZ $2.84\,\mathrm{tonne}\times\mathrm{years}$ context, and local web searches; no facility high-performance computing dispatch was used.

## Results

### Thermal relic density versus mass and location of the thermal target
The tool compute_relic_density was run for pure higgsino at $900$, $1000$, $1100$, $1150$, $1160$, $1200$ and $1300\,\mathrm{GeV}$ with perturbative annihilation cross section $\sigma v \propto 1/m_\chi^2$ and without Sommerfeld or bound-state corrections. Freeze-out occurs at $x_f \approx 24.4$–$24.8$, $T_f \approx 36$–$53\,\mathrm{GeV}$ and $g_* = 86.25$, with $x_f = 24.5$ and $T_f = 47.3\,\mathrm{GeV}$ at the thermal mass.

| $m_\chi$ ($\mathrm{GeV}$) | $\Omega h^2$ | Tension vs Planck ($\sigma$) | $\sigma v$ ($\mathrm{cm}^3\,\mathrm{s}^{-1}$) | $T_f$ ($\mathrm{GeV}$) |
|---|---|---|---|---|
| $900$ | $0.0731$ | $39.1$ low | $3.73\times10^{-26}$ | $36.33$ |
| $1000$ | $0.0898$ | $25.1$ low | $3.03\times10^{-26}$ | $40.53$ |
| $1100$ | $0.1083$ | $9.8$ low | $2.50\times10^{-26}$ | $44.76$ |
| $1150$ | $0.1181$ | $1.5$ low | $2.29\times10^{-26}$ | $46.88$ |
| $1160$ | $0.1202$ | $0.1$ | $2.25\times10^{-26}$ | $47.30$ |
| $1200$ | $0.1285$ | $7.1$ high | $2.10\times10^{-26}$ | $48.98$ |
| $1300$ | $0.1503$ | $25.2$ high | $1.79\times10^{-26}$ | $53.24$ |

Planck comparison uses $\Omega h^2 = 0.120 \pm 0.0012$ where $1.0$ is a perfect fit and deviations are quoted in $\sigma$. The density rises from $0.073$ at $900\,\mathrm{GeV}$ to $0.150$ at $1300\,\mathrm{GeV}$ and crosses $0.12$ between $1100$ and $1200\,\mathrm{GeV}$. Linear interpolation places the perturbative thermal target where $\Omega h^2 = 0.12$ at $m_\chi \approx 1158$–$1160\,\mathrm{GeV}$ to $\sim 10\,\mathrm{GeV}$ precision, with $1160\,\mathrm{GeV}$ giving $0.1202$ within $0.1\sigma$ of Planck. This lies $60$–$160\,\mathrm{GeV}$ ($5$–$15\%$) above the literature full-calculation central value near $1.0$–$1.1\,\mathrm{TeV}$, which is within the quoted $\sim 30\%$ non-perturbative correction band and inside the $1.0$–$1.2\,\mathrm{TeV}$ Planck-compatible range. The offset is not independently verified because no verbatim extraction of arXiv:1411.6930 Sec. 3 or arXiv:2205.04486 doublet masses was completed, and the tool limitation that relic uses perturbative $\sigma v$ while indirect applies a $\sim 100\times$ Sommerfeld boost makes the $1.16\,\mathrm{TeV}$ value illustrative only.

### Elastic versus inelastic viability at the thermal mass
The tool check_all_constraints was run at $m_\chi = 1160\,\mathrm{GeV}$ for $\delta = 0\,\mathrm{keV}$ (elastic scattering, no splitting) and $\delta = 400\,\mathrm{keV}$ (inelastic scattering, splitting large enough to suppress low-velocity scattering).

| $\delta$ ($\mathrm{keV}$) | $\Omega h^2$ | $N_{\rm LZ}$ expected vs $1$ observed | $\langle \sigma v \rangle_{\rm today}$ ($\mathrm{cm}^3\,\mathrm{s}^{-1}$) vs Fermi limit $2.48\times10^{-25}$ | $p_{\rm ann}$ ($\mathrm{cm}^3\,\mathrm{s}^{-1}\,\mathrm{GeV}^{-1}$) vs CMB limit $3.2\times10^{-28}$ | Verdict |
|---|---|---|---|---|---|
| $0$ | $0.1202$ pass | $1.05\times10^{7}$ vs $1$ | $2.25\times10^{-24}$ exceeds limit | $2.91\times10^{-28}$ below limit | Excluded |
| $400$ | $0.1202$ pass | $0.0$ vs $1$ | $6.7\times10^{-42}$ below limit | $8.6\times10^{-46}$ below limit | Viable |

Elastic scattering at the thermal mass is excluded by direct detection by more than seven orders of magnitude in expected LZ events and by indirect detection where the Sommerfeld-enhanced present-day annihilation exceeds the Fermi-LAT dwarf limit, while CMB energy injection passes. Inelastic scattering at $\delta = 400\,\mathrm{keV}$ passes all three, with $N_{\rm LZ} = 0.0$ and present-day annihilation suppressed to $6.7\times10^{-42}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ in the tool's inelastic treatment where co-annihilation is frozen and annihilation is $p$-wave and mass-splitting suppressed. Checks at $\delta = 200$ and $500\,\mathrm{keV}$ at the thermal mass and the combined constraint summary plot overlaying the relic contour were not run because the tool budget was exhausted after the $1150$/$1160\,\mathrm{GeV}$ points, one elastic check and the plane scan.

### Scan of the $(m_\chi, \delta)$ plane
A $15 \times 15$ grid over $m_\chi = 800$–$1500\,\mathrm{GeV}$ and $\delta = 0$–$500\,\mathrm{keV}$ with $225$ points was scanned with scan_mass_splitting. The scan found $98$ viable points passing relic, direct, indirect and CMB constraints and $4$ points predicting $0.3$–$5$ events in LZ, saved to /Users/nramachandra/github-integration/inelastic-dm-server/output/scan_idm.npz. No visualization of the scan was generated in this run, and the output file was not plotted, so the shape of the viable band and the location of the relic contour in the plane remain to be shown.

### Inelastic kinematics and recoil suppression at $1.1\,\mathrm{TeV}$
The tool predict_recoil was run at $m_\chi = 1100\,\mathrm{GeV}$ with $Z$-exchange cross section $\sigma_n = 7.4\times10^{-39}\,\mathrm{cm}^2$ for $\delta = 0$, $200$, $400$ and $500\,\mathrm{keV}$. Inelastic scattering requires a minimum velocity $v_{\rm min}$ that grows with $\delta$ and recoil energy $E_R$, and becomes inaccessible when $v_{\rm min}$ exceeds the local maximum $v_{\rm esc}+v_E = 776\,\mathrm{km}\,\mathrm{s}^{-1}$.

| $\delta$ ($\mathrm{keV}$) | $v_{\rm min}$ at $248\,\mathrm{keV}$ ($\mathrm{km}\,\mathrm{s}^{-1}$) | $E_R^{\rm peak}$ ($\mathrm{keV}$) | $v_{\rm min}$ at peak ($\mathrm{km}\,\mathrm{s}^{-1}$) | $N_{\rm LZ}$ extended NR vs $1$ observed | LZ $248\,\mathrm{keV}$ accessible |
|---|---|---|---|---|---|
| $0$ | $336$ | $0.0$ | $\infty$ | $1.10\times10^{7}$ | Yes |
| $200$ | $579$ | $180.0$ | $572$ | $5.12\times10^{4}$ | Yes |
| $400$ | $823$ | $360.1$ | $809$ | $0.0$ | No |
| $500$ | $945$ | $450.1$ | $905$ | $0.0$ | No |

The kinematic threshold for the $248\,\mathrm{keV}$ LZ event lies between $200$ and $400\,\mathrm{keV}$, consistent with the $\sim 350$–$370\,\mathrm{keV}$ estimate noted in the literature. Expected LZ events drop from $1.1\times10^{7}$ at $\delta = 0\,\mathrm{keV}$ to $5.1\times10^{4}$ at $\delta = 200\,\mathrm{keV}$ to $0.0$ at $\delta = 400$–$500\,\mathrm{keV}$, demonstrating suppression by more than five orders of magnitude before the cutoff. The tool uses the fixed electroweak inelastic cross section, not the loop-suppressed pure-higgsino spin-independent cross section near $10^{-49}\,\mathrm{cm}^2$, so rates illustrate kinematic suppression only. No recoil spectra plot or annual modulation prediction was generated because the budget was exhausted after the four predict_recoil calls.

### Direct detection context from LZ 2024 and XENONnT
Figure sets were extracted from arXiv:2410.17036 and arXiv:2303.14729 to provide detector context, but they are calibration and fiducial-volume views, not spin-independent cross-section versus mass exclusion curves, so no quantitative limits at $1.0$, $1.1$ or $1.2\,\mathrm{TeV}$ were obtained in this run.

[[FIGURE 33]]
Figure 33. LZ 2024 WS2024 data in the fiducial volume with veto-coincident events, showing the active volume and fiducial-volume boundaries.

[[FIGURE 34]]
Figure 34. LZ 2024 salt-event distribution used for blinding, showing the parameter distribution from which salt events are drawn.

[[FIGURE 35]]
Figure 35. XENONnT nuclear-recoil and electronic-recoil calibration data with model contours, showing AmBe, Rn-220 and Ar-37 calibration populations.

[[FIGURE 36]]
Figure 36. XENONnT spatial distribution of search data in the $4.18\,\mathrm{t}$ fiducial volume, showing event positions relative to cathode, gate and TPC radius.

[[FIGURE 37]]
Figure 37. XENONnT horizontal-plane distribution of search data, showing fiducial-volume selection and transverse wire positions.

These figures confirm the run directory 261212_130053 contains prior extractions for LZ and XENONnT, but the published spin-independent limits at $\mathrm{TeV}$ masses, the neutrino fog level, and the ratio of the pure-higgsino prediction to those limits were not computed. The pure-higgsino prediction itself was not verbatim quoted because read_arxiv_chunk for arXiv:1104.0228 and arXiv:1912.07795 returned file-not-found and no arXiv text was staged, and get_paper_figures for arXiv:1912.07795 returned no extractable figures.

### Loop-induced spin-independent cross section
One- and two-loop diagrams that generate the pure-higgsino spin-independent scattering were extracted from arXiv:1104.0228, which evaluates $W$ and $Z$ loop contributions to quark and gluon operators.

[[FIGURE 38]]
Figure 38. One-loop diagrams inducing effective interactions of electroweak-multiplet dark matter with light quarks, showing $W$ and $Z$ exchange.

[[FIGURE 39]]
Figure 39. One-loop quantum corrections to the electroweak-multiplet $Z$ and photon vertex, which vanish in the calculation.

[[FIGURE 40]]
Figure 40. Two-loop diagrams contributing to the effective scalar coupling of electroweak-multiplet dark matter with gluons.

[[FIGURE 41]]
Figure 41. Spin-independent proton cross section for an electroweak quintuplet with hypercharge $2$, showing dependence on Higgs mass from $115$ to $500\,\mathrm{GeV}$.

The literature scale for the pure higgsino is $\sim 10^{-49}\,\mathrm{cm}^2$, below the neutrino fog where coherent neutrino scattering becomes an irreducible background, but this value relies on a delicate cancellation between Higgs exchange and twist-2 gauge contributions and was not verified with a verbatim quote in this run. The tool's $7.4\times10^{-39}\,\mathrm{cm}^2$ is the tree-level inelastic $Z$-exchange value and must not be presented as the loop-suppressed elastic prediction.

### Indirect and solar complementarity
Web searches identified recent 2026 literature on indirect and solar probes, but no paper was read and no arXiv identifier, verbatim quote or figure was extracted, so all numbers in this subsection are not independently verified and rely on search snippets.

- Present-day annihilation for the thermal higgsino is $s$-wave (velocity-independent) to $WW$ and $ZZ$ with $\langle \sigma v \rangle \approx 1\times10^{-26}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ after Sommerfeld enhancement, not the $p$-wave suppressed $\sim 10^{-41}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ from earlier tool runs, and agrees within $1\sigma$ with a mild Fermi-LAT Galactic Center preference for a FIRE-2 Romulus halo profile.
- Fermi-LAT dwarf spheroidal limits with $17$ years and $45$ dwarfs show no $>5\sigma$ signal, and H.E.S.S. and CTA Galactic Center line searches are sensitive to the $\sim 1\,\mathrm{TeV}$ higgsino line at high significance, with sensitivity varying by a factor of a few between Einasto and FIRE-2 profiles.
- Solar capture and IceCube neutrino limits depend strongly on $\delta$ because the Sun's escape velocity $\sim 600\,\mathrm{km}\,\mathrm{s}^{-1}$ keeps inelastic scattering accessible where direct detection is blind. Snippets quote IceCube alone requiring $\delta > 475$–$510\,\mathrm{keV}$, Super-Kamiokande plus IceCube requiring $\delta > 557\,\mathrm{keV}$, and an updated robust limit $\delta > 566\,\mathrm{keV}$, while the LZ $248\,\mathrm{keV}$ interpretation prefers $\delta \approx 380\,\mathrm{keV}$, well below the $510$–$560\,\mathrm{keV}$ needed to suppress capture-annihilation equilibrium for the canonical full-density thermal higgsino.
- Complementarity is that direct detection has a blind spot at $\delta > 300$–$400\,\mathrm{keV}$ for $v_{\rm max} = 776\,\mathrm{km}\,\mathrm{s}^{-1}$, exactly where solar capture remains sensitive, while annihilation limits are $\delta$-independent but halo-profile and Sommerfeld and bound-state uncertain at the $10$–$20\%$ level.

## Discussion
The perturbative tool locates the Planck-saturating higgsino at $1.16\,\mathrm{TeV}$, inside the literature $1.0$–$1.2\,\mathrm{TeV}$ band but $5$–$15\%$ high relative to full Sommerfeld plus co-annihilation plus bound-state calculations near $1.0$–$1.1\,\mathrm{TeV}$. The agreement to within the $\sim 30\%$ correction band means the Planck comparison is robust to this shift, but the internal inconsistency noted by the critic remains: the relic uses perturbative $\sigma v \propto 1/m_\chi^2$ while the indirect check applies a $\sim 100\times$ Sommerfeld boost, so the $1.16\,\mathrm{TeV}$ target is illustrative and must be cross-checked against arXiv:1411.6930 and arXiv:2205.04486 with verbatim citations.

Where the higgsino sits relative to current limits depends on $\delta$. Elastic scattering at the thermal mass is excluded by LZ by seven orders of magnitude in rate and by Fermi-LAT dwarfs in annihilation, while inelastic scattering at $\delta = 400\,\mathrm{keV}$ passes all tool constraints with zero expected LZ events and strongly suppressed present-day annihilation. The kinematic calculation shows why: $v_{\rm min}$ at $248\,\mathrm{keV}$ rises from $336\,\mathrm{km}\,\mathrm{s}^{-1}$ at $\delta = 0\,\mathrm{keV}$ to $823\,\mathrm{km}\,\mathrm{s}^{-1}$ at $\delta = 400\,\mathrm{keV}$, exceeding $776\,\mathrm{km}\,\mathrm{s}^{-1}$ and closing the direct-detection window, consistent with the $\sim 365\,\mathrm{keV}$ hand estimate for $v_{\rm max} = 776\,\mathrm{km}\,\mathrm{s}^{-1}$.

The pure-higgsino elastic spin-independent cross section near $10^{-49$\,\mathrm{cm}^2$ is expected to lie well below LZ 2024 and XENONnT limits at $1\,\mathrm{TeV}$ and below the neutrino fog where coherent neutrino scattering becomes an irreducible background, so a near-pure higgsino would be invisible to current direct detection without gaugino mixing, but this was not quantitatively established here because no spin-independent exclusion curves were extracted and no verbatim loop prediction was obtained.

The perturbative $1.16\,\mathrm{TeV}$ target agrees with the literature $1.0$–$1.2\,\mathrm{TeV}$ band within the quoted $\sim 30\%$ non-perturbative correction, so the Planck comparison is robust to the $60$–$160\,\mathrm{GeV}$ shift, but the internal inconsistency flagged in review remains and the offset is not independently verified. Elastic scattering at the thermal mass is excluded by more than seven orders of magnitude in LZ rate and by Fermi-LAT dwarfs in the tool, while inelastic scattering at $\delta = 400\,\mathrm{keV}$ passes all tool constraints, which matches the expectation that LZ 2024 purity constraints push viable thermal higgsinos to near-pure or inelastic regimes. The kinematic threshold between $200$ and $400\,\mathrm{keV}$ for $v_{\rm esc}+v_E = 776\,\mathrm{km}\,\mathrm{s}^{-1}$ explains the more than five orders of magnitude suppression seen in the tool, and the complementarity noted in snippets that direct detection is blind at $\delta > 300$–$400\,\mathrm{keV}$ exactly where solar capture remains sensitive is consistent with this threshold. Tension appears for the LZ $248\,\mathrm{keV}$ event interpreted as thermal higgsino, because snippets place the preferred $\delta \approx 380\,\mathrm{keV}$ well below the $475$–$566\,\mathrm{keV}$ needed to suppress solar capture-annihilation equilibrium for standard halo velocities, but no quantitative annihilation or neutrino limits were extracted to test this.

Several dead ends prevented verification. The tool budget was exhausted after the $1150$ and $1160\,\mathrm{GeV}$ relic points, one elastic constraint check and the $225$-point plane scan, so inelastic checks at $\delta = 200$ and $500\,\mathrm{keV}$ at the thermal mass and the combined constraint summary plot overlaying the relic contour were not run. Literature grounding relied on web-search snippets only after DNS errors blocked several searches, and no verbatim Planck 2018 $\Omega_c h^2 = 0.120 \pm 0.001$ quote from arXiv:1807.06209, no thermal masses from arXiv:1411.6930 Sec. 3 or arXiv:2205.04486 doublet, and no LZ 2024 purity discussion from arXiv:2410.17036 were obtained with citations. Attempts to read arXiv:1104.0228 and arXiv:1912.07795 for the pure-higgsino spin-independent prediction returned file-not-found because no arXiv text was staged, and figure extraction for those papers and for LZ and XENONnT returned only detector and calibration views, not exclusion curves, so ratios to limits and to the neutrino fog could not be computed. Facility dispatch to Polaris was blocked pending user approval, so all computations ran locally, and recoil spectra plots and annual modulation predictions were not generated after the four recoil calculations exhausted the budget. Indirect and solar complementarity was not quantified because the budget was exhausted after web searches and no paper was read for Fermi-LAT dwarf, H.E.S.S. and CTA Galactic Center, or IceCube solar thresholds.

## Limitations
What could not be established is whether the perturbative $1.16\,\mathrm{TeV}$ target shifts to $1.0$–$1.1\,\mathrm{TeV}$ with full Sommerfeld, co-annihilation and bound-state corrections, because no verbatim literature masses or uncertainties were extracted. No quantitative placement of the pure-higgsino loop cross section near $10^{-49}\,\mathrm{cm}^2$ relative to LZ 2024 with $4.2\,\mathrm{tonne}\times\mathrm{years}$ and XENONnT with $1.1\,\mathrm{tonne}\times\mathrm{years}$ limits at $1.0$, $1.1$ and $1.2\,\mathrm{TeV}$ or to the neutrino fog was possible, because exclusion curves were not extracted and the Higgs and twist-2 interference stability was not checked. No quantitative present-day annihilation cross section near $10^{-26}\,\mathrm{cm}^3\,\mathrm{s}^{-1}$ versus Fermi-LAT dwarf and H.E.S.S. and CTA Galactic Center limits at $1\,\mathrm{TeV}$ with halo-profile dependence, and no IceCube and Super-Kamiokande solar capture limits versus $\delta$ with arXiv identifiers, were established, because those papers were not read. The scan file exists but was not visualized, and recoil spectra were calculated but not plotted, so the shape of the viable band and the suppression versus $\delta$ remain to be shown. All tool results use perturbative freeze-out without Sommerfeld in the relic and a fixed electroweak inelastic cross section for recoils, so they are illustrative only for the pure-higgsino loop-suppressed case.

## Open directions
- Extract verbatim Planck 2018 density and full Sommerfeld plus co-annihilation plus bound-state thermal masses from arXiv:1807.06209, arXiv:1411.6930 and arXiv:2205.04486 to quantify the $1.0$–$1.2\,\mathrm{TeV}$ spread and its uncertainty.
- Extract quantitative LZ 2024 and XENONnT spin-independent limits at $1.0$, $1.1$ and $1.2\,\mathrm{TeV}$ and the neutrino fog level to place the pure-higgsino loop prediction near $10^{-49}\,\mathrm{cm}^2$ and the gaugino mixing needed for visibility.
- Generate the $(m_\chi, \delta)$ constraint summary plot overlaying the relic contour and run inelastic checks at $\delta = 200$ and $500\,\mathrm{keV}$ at $1160\,\mathrm{GeV}$ to complete the viability map.
- Read Fermi-LAT dwarf, H.E.S.S. and CTA Galactic Center, and IceCube solar capture papers to quote present-day annihilation limits at $1\,\mathrm{TeV}$ and $\delta$ thresholds near $475$–$566\,\mathrm{keV}$ with halo-profile caveats.
- Produce recoil spectra and annual modulation for $\delta = 0$, $200$ and $400\,\mathrm{keV}$ at $1.1\,\mathrm{TeV}$ to demonstrate kinematic suppression versus the elastic case for LZ and XENONnT.
