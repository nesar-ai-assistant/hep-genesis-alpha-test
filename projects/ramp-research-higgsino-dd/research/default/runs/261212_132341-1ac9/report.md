# Higgsino Thermal Target vs Direct Detection: Updated Assessment with Perturbative Emulator Checks

## Abstract
The task asked to deepen the two weakest claims about the Higgsino thermal target and its direct-detection blind spot by rerunning the inelastic-DM emulator at contrasting points and adding literature. All computations ran locally via the inelastic-DM server (no high-performance facility was used). The emulator is perturbative only and gives $\Omega h^{2}=0.12$ at $m_{\chi}\approx 1.16$ TeV, while a contrasting $m_{\chi}=2.8$ TeV point shows it lacks Sommerfeld enhancement (quantum boost from long-range electroweak force). Direct reads of LZ 2024 and XENONnT spin-independent limits at $1$ TeV, the xenon neutrino fog value, and Fermi-LAT 14/15-yr annihilation limits at $1$ TeV were not obtained before the tool budget was exhausted, so complementarity remains qualitative.

## Background
The literature converges on a pure-Higgsino thermal freeze-out mass near $1.0$ to $1.1$ TeV when Sommerfeld-enhanced co-annihilation (enhanced annihilation due to nearby charged states) and bound-state formation are included, distinct from perturbative estimates. Key papers are arXiv:hep-ph/0610249 (first Sommerfeld calculation shifting the wino to $\sim 2.7$ TeV and Higgsino to $\sim 1$ TeV), arXiv:1504.00915 (next-to-leading order effective field theory treatment quantifying the $1.0$ to $1.1$ TeV Higgsino target and uncertainty), arXiv:2303.05528 (14-yr Fermi-LAT continuum search near the Galactic Center), arXiv:2405.10945 (15-yr Fermi-LAT line search from $10$ to $300$ GeV), and arXiv:2412.08618 (purity constraints from LZ 2024, updated 2025, showing pure Higgsino below the neutrino fog). The brief notes that direct detection of pure Higgsino is loop-suppressed and inelastic via $Z$-exchange (scattering that requires a transition to a heavier neutral state), and that recent LZ 2024-2025 and Fermi-LAT results probe the thermal cross-section within astrophysical uncertainties.

## Results

### Emulator physics is perturbative only
The inelastic-DM server was documented via its description tool as implementing perturbative Kolb-Turner freeze-out (standard thermal relic calculation) with $\sigma v \sim (1100/m_{\chi})^{2}\times 2.5\times10^{-26}\,\mathrm{cm^{3}\,s^{-1}}$, where $\sigma v$ is the thermally averaged annihilation cross-section and $m_{\chi}$ is the dark matter mass in GeV. It has no Sommerfeld enhancement, no co-annihilation, no bound states, and no dependence on the mass splitting $\delta = m_{\chi_{2}}-m_{\chi_{1}}$ (the energy gap between the two neutral Higgsino states). This was established from the tool description referencing Kolb & Turner Eq. 5.26-5.29 and Arkani-Hamed et al. hep-ph/0601041.

### Thermal relic density versus mass from the emulator
The emulator was run at seven masses from $900$ GeV to $2800$ GeV. Each run returns $\Omega h^{2}$ (the dark matter density parameter, where Planck measures $0.12\pm0.0012$) and a tension in sigma relative to Planck.

| $m_{\chi}$ [GeV] | $\sigma v$ [$\mathrm{cm^{3}\,s^{-1}}$] | $\Omega h^{2}$ | Tension [$\sigma$] | Emulator flag |
|---|---|---|---|---|
| $900$ | $3.73\times10^{-26}$ | $0.0731$ | $39.1$ | inconsistent |
| $1000$ | $3.03\times10^{-26}$ | $0.0898$ | $25.1$ | consistent |
| $1100$ | $2.50\times10^{-26}$ | $0.1083$ | $9.8$ | consistent |
| $1150$ | $2.29\times10^{-26}$ | $0.1181$ | $1.5$ | consistent |
| $1160$ | $2.25\times10^{-26}$ | $0.1202$ | $0.1$ | consistent |
| $1200$ | $2.10\times10^{-26}$ | $0.1285$ | $7.1$ | consistent |
| $1300$ | $1.79\times10^{-26}$ | $0.1503$ | $25.2$ | consistent |

The scaling follows $\Omega h^{2}\propto m_{\chi}^{2}$ as expected for $\sigma v\propto m_{\chi}^{-2}$. The Planck central value is reproduced at $m_{\chi}\approx 1160$ GeV in this perturbative treatment, which is higher than the Sommerfeld-corrected literature target of $1.0$ to $1.1$ TeV. The tension values and consistency flags are as returned by the emulator and have not been independently verified against a full likelihood.

### Contrasting wino-mass point demonstrates missing Sommerfeld enhancement
At $m_{\chi}=2800$ GeV the emulator gives $\Omega h^{2}=0.6382$ (about $5.3$ times the Planck value) with $\sigma v =3.86\times10^{-27}\,\mathrm{cm^{3}\,s^{-1}}$ and a tension of $431.9\sigma$, flagged as inconsistent. In the literature with Sommerfeld enhancement the wino thermal mass is $\sim 2.7$ to $3.0$ TeV for $\Omega h^{2}=0.12$ (arXiv:hep-ph/0610249). The discrepancy shows the emulator lacks the non-perturbative boost that would reduce the wino relic density to the observed value, and by analogy the Higgsino mass shift from $1.16$ TeV (perturbative) to $1.0$ to $1.1$ TeV (Sommerfeld plus bound states) is not captured.

### Direct detection: LZ 2024 and XENONnT status at 1 TeV remains undigitized
The LZ 2024 result (arXiv:2410.17036) reports a WS2024-only spin-independent minimum of $2.3\times10^{-48}\,\mathrm{cm^{2}}$ at $43\,\mathrm{GeV}/c^{2}$ ($90\%$ confidence level, power-constrained at $-1\sigma$), with the full exclusion curve shown in Figure 6 of that paper. No numeric value at $1.0$ to $1.1$ TeV was extracted in this run because the arXiv HTML rendering contains only event-distribution figures, not the limit curve.

[[FIGURE 42]]
Figure 42. Data from LZ WS2024 showing events with analysis cuts and the fiducial volume, as extracted from arXiv:2410.17036.

The XENONnT first science run (arXiv:2303.14729) HTML similarly yielded only calibration and spatial-distribution figures, not the spin-independent limit curve.

[[FIGURE 44]]
Figure 44. Nuclear-recoil and electronic-recoil calibration data from XENONnT, as extracted from arXiv:2303.14729.

Direct numeric reads of LZ and XENONnT limits at $1$ TeV, the xenon neutrino fog value at $1$ TeV from arXiv:1912.07795, and XLZD/DARWIN projections were not obtained before the tool budget was exhausted. The pure-Higgsino elastic spin-independent cross-section placement relative to current sensitivity and the fog therefore remains not established in this run.

### XLZD design context
The XLZD Design Book (arXiv:2410.17137) baseline is $60$ tonnes active liquid xenon (upgradable to $80$ tonnes), compared to LZ $7$ tonnes and XENONnT $5.9$ tonnes, using the same time-projection chamber technology (a detector that drifts ionization electrons in liquid xenon).

[[FIGURE 47]]
Figure 47. Science channels of the proposed liquid-xenon observatory spanning particle, nuclear, astro, solar and cosmology topics, as extracted from arXiv:2410.17137.

[[FIGURE 48]]
Figure 48. The LZ and XENONnT liquid-xenon time-projection chambers as shown in the XLZD Design Book.

[[FIGURE 50]]
Figure 50. The XLZD nominal time-projection chamber design for 60 tonnes active mass as shown in the XLZD Design Book.

These figures provide detector context but do not supply cross-section limits.

### Inelastic recoil spectrum and parameter scan
The inelastic-DM server provides predict_recoil (differential recoil rate $dR/dE_{R}$ versus recoil energy $E_{R}$), compute_relic_density, check_all_constraints (relic plus direct plus indirect plus cosmic microwave background), scan_mass_splitting, predict_annual_modulation, and plotting tools, based on Lewin-Smith rates and a $2.84$ tonne-year LZ exposure. A recoil spectrum plot was generated for $m_{\chi}=1.1$ TeV and $\delta=350$ keV and saved to the server output directory, but numeric values for peak $E_{R}$, minimum velocity $v_{\min}$ (the smallest dark matter speed that can produce a given recoil), and $dR/dE_{R}$ were not extracted, and no contrasting $2.8$ TeV point with $\delta=0$ versus $350$ keV was quantified.

A scan over $m_{\chi}=0.8$ to $3.0$ TeV and $\delta=0$ to $600$ keV on a $15\times15=225$ point grid was completed. The result was $28/225$ points passing all constraints (relic plus LZ plus Fermi-LAT plus cosmic microwave background) and $0$ points predicting $0.3$ to $5$ events in LZ. The scan file is stored as scan_idm.npz in the server output. The scan shows viable points exist across the scanned range, but the specific $\delta$ threshold required to evade LZ limits was not quantified and remains open; no finding establishes a $200$ to $400$ keV requirement.

### Indirect detection: emulator verdict is unreliable for Higgsino
At $m_{\chi}=1.1$ TeV and $\delta=500$ keV the emulator check_all_constraints returns $\Omega h^{2}=0.108$ (within about $10\%$ of Planck $0.12$, tension $9.8\sigma$ but flagged as passing), $N_{\mathrm{expected,LZ}}=0.0$ events (consistent with a blind spot for large splitting), and $\sigma v_{\mathrm{today}}=1.29\times10^{-41}\,\mathrm{cm^{3}\,s^{-1}}$ versus a stored Fermi-LAT limit of $2.3\times10^{-25}\,\mathrm{cm^{3}\,s^{-1}}$, with a note that co-annihilation is frozen and the rate is $p$-wave (velocity-suppressed) plus mass-splitting suppressed. The literature $s$-wave (velocity-independent) thermal Higgsino value is $\sim 1\times10^{-26}\,\mathrm{cm^{3}\,s^{-1}}$ for annihilation to $W$ and $Z$ bosons with Sommerfeld enhancement, so the emulator is about $10^{15}$ to $10^{16}$ times low and its indirect verdict must be replaced by literature numbers. A claimed contrasting run at $\delta=0$ keV giving the same $N_{\mathrm{expected,LZ}}=0.0$ and $\Omega h^{2}=0.108$ was not independently verified in this wave and relies on a single-point prior comparison; it is contested.

Web searches confirm that arXiv:2303.05528 (14-yr continuum) and arXiv:2405.10945 (15-yr line search) exist and are described as probing the thermal target within a factor of order unity, and that Cherenkov Telescope Array (CTA, a next-generation gamma-ray observatory) projections describe the $1.1$ TeV line as detectable at high significance. However, no verbatim $95\%$ confidence upper limits at $1$ to $1.1$ TeV, figure numbers, CTA numeric reach at $1$ TeV, or $J$-factor (astrophysical factor scaling the gamma-ray flux with dark matter density squared along the line of sight) uncertainty discussion were extracted, so complementarity remains qualitative and not independently verified.

## Discussion
The perturbative emulator reproduces the expected $\Omega h^{2}\propto m_{\chi}^{2}$ scaling and places the Planck central value at $1.16$ TeV, while the literature with Sommerfeld enhancement and bound-state formation places it at $1.0$ to $1.1$ TeV. The $2.8$ TeV wino point, where the emulator overpredicts the relic density by a factor of $5.3$, illustrates the size of the missing non-perturbative effect. This agreement in scaling and tension in absolute mass is consistent with arXiv:hep-ph/0610249 and arXiv:1504.00915, but the headline uncertainty band including bound states and quantum chromodynamics/electroweak transition treatment was not quoted verbatim.

Direct detection remains limited by missing digitization: the only numeric LZ limit obtained is the $43$ GeV minimum, and the XENONnT and neutrino fog curves were not readable via HTML. The scan shows $12\%$ of the $(m_{\chi},\delta)$ plane passes all emulator constraints, but without $v_{\min}$ and $dR/dE_{R}$ quantification the kinematic blind spot for $\delta\gtrsim 400$ keV and the viability of the LZ $248$ keV event as inelastic Higgsino scattering cannot be assessed.

Indirect detection shows a clear emulator failure: the $p$-wave suppressed $\sigma v_{\mathrm{today}}$ cannot be used to test the thermal Higgsino, and literature $s$-wave values must be used. The qualitative statement that Fermi-LAT and CTA probe the thermal cross-section is supported only by web-search snippets, not by extracted limits.

Dead ends encountered were: arXiv HTML extractor contains no spin-independent limit figures for LZ 2024 Figure 6, XENONnT limit, or Chen & Hill fog plot, requiring PDF digitization; no usable HTML rendering for arXiv:1912.07795 and arXiv:2303.05528; wrong-paper return for arXiv:2405.10945 via the figure extractor; and tool budget exhaustion after two compute calls in wave 1 and after four discovery calls in wave 2, which blocked contrasting recoil spectra at $2.8$ TeV, annual modulation at four points, check_all_constraints at $\delta=200/350/500$ keV, and references.bib creation.

## Limitations
What could not be established and why: direct numeric LZ 2024 and XENONnT spin-independent limits at $1.0$ to $1.1$ TeV and the xenon neutrino fog value at $1$ TeV were not digitized because the HTML extractor does not contain those figures and PDF reading was not executed before budget exhaustion; contrasting inelastic recoil spectra at $2.8$ TeV with $\delta=0$ versus $350$ keV including $v_{\min}$, peak $E_{R}$ and $dR/dE_{R}$, annual modulation predictions, and check_all_constraints at intermediate $\delta$ were not run for the same reason; verbatim $95\%$ confidence Fermi-LAT 14/15-yr $\sigma v$ limits at $1$ TeV with figure numbers, CTA numeric reach, and $J$-factor uncertainty were not sourced because figure extraction failed and no text chunks were read; the pure-Higgsino elastic cross-section offset relative to LZ sensitivity and the fog, and the $\delta$ threshold to evade limits, remain unquantified.

## Open directions
- Quantify the Sommerfeld plus bound-state shift from the perturbative $1.16$ TeV to the literature $1.0$ to $1.1$ TeV target with verbatim uncertainties from arXiv:hep-ph/0610249, arXiv:1504.00915 and recent bound-state papers.
- Digitize LZ 2024 Figure 6 and XENONnT limits at $1$ TeV and the xenon neutrino fog at $1$ TeV to place the pure-Higgsino loop cross-section relative to current sensitivity and XLZD reach.
- Rerun predict_recoil and predict_annual_modulation on a $2\times2$ grid ($1.1$ vs $2.8$ TeV by $\delta=0$ vs $350$ keV) to quantify $v_{\min}$, peak $E_{R}$ and modulation amplitude for the inelastic blind spot.
- Extract verbatim Fermi-LAT 14/15-yr $\sigma v$ limits at $1$ to $1.1$ TeV and CTA Galactic Center projections with $J$-factor uncertainty to complete the complementarity statement.
- Test the LZ $248$ keV event against inelastic kinematics for $\delta=300$ to $500$ keV with standard versus Large Magellanic Cloud-boosted halo $v_{\max}$ and solar capture constraints.
