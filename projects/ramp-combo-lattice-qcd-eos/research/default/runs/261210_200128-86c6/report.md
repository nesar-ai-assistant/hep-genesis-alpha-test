# Lattice QCD Thermodynamics at Zero Chemical Potential: Crossover, Equation of State and Cosmological Implications

## Abstract
This survey was asked to reconstruct lattice QCD thermodynamics at physical quark masses and zero baryon chemical potential, including the equation of state, crossover temperature and trace anomaly, and to assess whether the transition is a true phase transition or an analytic crossover. No hosted lattice thermodynamics emulator or pre-loaded lattice table was found; all computations ran locally and no quantitative equation of state curves were generated before the tool budget was exhausted. Partial evidence for an analytic crossover and for observable-dependent pseudocritical temperatures was recovered from eight extracted figures from two Wuppertal-Budapest papers, but those quantitative claims remain not independently verified by verbatim citations in this run.

## Background
Lattice QCD at physical quark masses and zero baryon chemical potential is described in the literature as an analytic crossover rather than a first- or second-order phase transition. The foundational finite-size scaling argument is given in arXiv:hep-lat/0611014 (Aoki et al., Nature 2006), which uses the volume dependence of the chiral susceptibility to distinguish crossover from true critical behavior. The observable dependence of the pseudocritical temperature is established in arXiv:0903.4155, which reports continuum-extrapolated results from the chiral condensate, strange quark number susceptibility and Polyakov loop with physical masses.

The equation of state (EoS, the relation between pressure $p$, energy density $\epsilon$ and temperature $T$) for $2+1$ flavors (up, down and strange quarks) has been continuum-extrapolated by both collaborations. Wuppertal-Budapest provides $p/T^4$, trace anomaly $I/T^4 = (\epsilon - 3p)/T^4$, $\epsilon/T^4$, entropy density $s/T^4$ and speed of sound squared $c_s^2$ from $T \approx 100$ to $1000\,\mathrm{MeV}$ in arXiv:1309.5258 using stout-smeared staggered fermions and a Symanzik-improved gauge action with $N_t = 6$ to $16$. HotQCD provides an independent $2+1$ flavor EoS in arXiv:1407.6387 using the highly improved staggered quark (HISQ) action with $N_t = 6, 8, 10, 12$ for $T = 130$ to $400\,\mathrm{MeV}$, including the trace anomaly peak near $T \approx 200\,\mathrm{MeV}$ and the minimum in $c_s^2$.

The extension to $2+1+1$ flavors including charm, and to $2+1+1+1$ flavors including bottom, plus electroweak contributions, is given in arXiv:1606.07494 (Borsanyi et al., Nature 2016), which provides a complete Standard Model EoS from hundreds of $\mathrm{GeV}$ to tens of $\mathrm{MeV}$ for cosmology and hydrodynamics. The curvature of the crossover line $T_c(\mu_B) = T_c(0)[1 - \kappa_2 \mu_B^2/T_c^2 - \kappa_4 \mu_B^4/T_c^4 + \dots]$ and the search for a critical point are addressed in arXiv:1812.08235, which reports $T_c(0) = 156.5 \pm 1.5\,\mathrm{MeV}$ from HotQCD and finds no narrowing of the crossover for baryon chemical potential $\mu_B < 250$ to $300\,\mathrm{MeV}$.

The brief for this task summarizes the consensus as $T_c(0) \approx 155$ to $160\,\mathrm{MeV}$, with HotQCD quoting $T_c(0) = 156.5 \pm 1.5\,\mathrm{MeV}$ and Wuppertal-Budapest quoting $147$ to $157\,\mathrm{MeV}$ depending on observable, consistent within systematics. The cosmological implication is that the Standard Model QCD transition produces no bubble nucleation and no strong gravitational-wave signal, but a smooth change in effective relativistic degrees of freedom $g_*(T)$ and EoS parameter $w = p/\epsilon$ that affects the Hubble rate $H(T)$ during the QCD epoch.

## Results

### Tool and data audit: no lattice thermodynamics observables are exposed
Three hosted servers were audited locally via describe calls, list_observables, describe_parameters, list_input_files, list_datasets and list_agent_files. All probes returned successfully and all computations ran locally; no facility high-performance computing job was executed.

* The sterile-neutrino server maps sterile-neutrino mass $m_s$ and mixing angle $\sin^2 2\theta$ to extra radiation $\Delta N_{\rm eff}$, Big Bang Nucleosynthesis yields $Y_p$ and $\mathrm{D/H}$, and X-ray decay flux, valid for $m_s < 100\,\mathrm{keV}$ where the particle is relativistic at BBN, with $95\%$ exclusion at $\Delta \chi^2 > 3.84$.
* The inelastic dark-matter server maps WIMP mass and mass splitting to xenon recoil spectra $dR/dE_R$ and thermal relic density $\Omega h^2$, motivated by the LZ $248\,\mathrm{keV}$ recoil event and Planck $\Omega_{\rm DM} h^2 = 0.12$.
* The HACC hydrodynamics emulator exposes 14 observables (galaxy stellar mass function GSMF, halo mass function HMF, cluster gas fraction fGas, matter power spectrum ratio Pk-ratio, cosmic star formation rate CSFR, eight cluster radial profiles CGD, CGED, CPP, CTP, CEP, CEEP, CMP, CYP, and gravity-only power spectrum Pk_GO) evaluated at redshift $z = 0$ to $2$ for 110 simulations in a $400\,\mathrm{Mpc}/h$ box with seven parameters ($\kappa_w$, $e_w$, $M_{\rm seed}$, $v_{\rm kin}$, $\epsilon_{\rm kin}$, $\omega_m$, $\sigma_8$).

None of these servers exposes pressure $p/T^4$, trace anomaly $I/T^4 = (\epsilon - 3p)/T^4$, energy density $\epsilon/T^4$, entropy density $s/T^4$, speed of sound squared $c_s^2$, pseudocritical temperature $T_c$, EoS parameter $w = p/\epsilon$, or effective degrees of freedom $g_*(T)$. The server input directory and the agent output directory both returned empty file lists, and the dataset count was zero, confirming that no pre-loaded HotQCD or Wuppertal-Budapest tables exist. The run directory `/Users/nramachandra/hep-genesis-testing/projects/ramp-combo-lattice-qcd-eos/runs/261210_200128` contained only two figure directories from prior extractions, `figures_hep-lat_0611014` and `figures_0903.4155`, and no $g_*(T)$, $w(T)$, $H(T)$ or EoS reconstruction outputs.

| Server | Tools / observables | Validity / design | Lattice thermodynamics |
|---|---|---|---|
| Sterile-neutrino BBN/X-ray | 8 tools: $\Delta N_{\rm eff}$, $Y_p$, $\mathrm{D/H}$, $\mathrm{Li7}$, X-ray flux, free-streaming | $m_s < 100\,\mathrm{keV}$ for BBN, 10 X-ray searches | No $p/T^4$, $I/T^4$, $T_c$, $c_s^2$, $g_*$ |
| Inelastic dark matter | 8 tools: $dR/dE_R$, $\Omega h^2$, LZ/Fermi-LAT/Planck constraints | Motivated by LZ $248\,\mathrm{keV}$ event | No $p/T^4$, $I/T^4$, $T_c$, $c_s^2$, $g_*$ |
| HACC hydro emulator | 14 observables: GSMF, HMF, fGas, Pk-ratio, CSFR, 8 cluster profiles, Pk_GO | 110 simulations, $400\,\mathrm{Mpc}/h$, 7 parameters, $z = 0$ to $2$ | No $p/T^4$, $I/T^4$, $T_c$, $c_s^2$, $g_*$ |

### Crossover versus first-order transition: finite-size scaling evidence
The claim that physical-mass QCD exhibits an analytic crossover (a smooth but rapid change with no latent heat or diverging correlation length) rather than a true phase transition was examined through figures extracted from arXiv:hep-lat/0611014. This finding is not independently verified in this run because no verbatim quotes were retrieved via read_arxiv_chunk and cite, and the critic flagged the absence of quotable provenance.

The extracted figures show the volume dependence of the chiral susceptibility (a measure of fluctuations in the chiral condensate, the order parameter for chiral symmetry breaking). For a first-order transition the peak height should grow linearly with volume, and for a second-order transition it should grow with a critical exponent, while for a crossover it should saturate.

[[FIGURE 1]]
Figure 1. Light-quark susceptibilities versus gauge coupling $6/g^2$ (temperature increases with $6/g^2$) for $N_t = 4$ and $N_t = 6$, showing no volume dependence when the volume changes by a factor of eight.

[[FIGURE 2]]
Figure 2. Normalized susceptibilities $T^4/(m^2 \Delta\chi)$ versus lattice spacing for aspect ratios $r = 3, 4, 5$, with continuum extrapolations shown as blue diamonds.

[[FIGURE 3]]
Figure 3. Continuum-extrapolated $T^4/(m^2 \Delta\chi)$ versus inverse volume $1/(T_c^3 V)$, where the infinite-volume extrapolation is $22 \pm 2$, about $11\sigma$ away from zero.

The board records the quantitative result from this paper as an infinite-volume extrapolation of $22 \pm 2$ for $T^4/(m^2 \Delta\chi)$, which is $11\sigma$ away from zero, with chance probabilities of $10^{-19}$ for a first-order fit and $7 \times 10^{-13}$ for an $O(4)$ second-order fit. Because the tool budget was exhausted before text extraction, these numbers rely on prior figure extraction alone and were contested as unverified.

[[FIGURE 4]]
Figure 4. Line of constant physics showing strange quark mass $m_s$ and $20 m_{ud}$ in lattice units versus $6/g^2$, defining physical quark masses along the temperature scan.

### Pseudocritical temperature and its observable dependence
The pseudocritical temperature $T_c(0)$ (the temperature where crossover observables peak or inflect at zero chemical potential) is expected to be observable-dependent for a crossover, unlike a true phase transition where all definitions coincide. Figures extracted from arXiv:0903.4155 illustrate the scale setting and taste-violation controls that underlie the continuum extrapolation, but the numerical $T_c$ values themselves were not re-extracted with citations in this run and remain not independently verified.

[[FIGURE 5]]
Figure 5. Chiral extrapolation versus direct simulation of pseudoscalar decay constants and masses at $\beta = 3.55$, showing agreement between extrapolated and physical-point simulations.

[[FIGURE 6]]
Figure 6. Mass-squared difference between non-Goldstone pions and the Goldstone pion versus lattice spacing squared, quantifying taste violation for staggered fermions.

[[FIGURE 7]]
Figure 7. Masses of $\Omega$ baryon, $\phi(1020)$ and $K^*(892)$ in $\mathrm{MeV}$ versus lattice spacing squared, and quark mass ratio and $f_K/f_\pi$, used for scale setting and physical-mass tuning.

[[FIGURE 8]]
Figure 8. Static quark force times distance squared versus distance, defining the Sommer scale $r_0$, and $r_0$ in physical units versus lattice spacing squared.

The literature target summarized in the brief is $T_c(0) \approx 155$ to $160\,\mathrm{MeV}$, with HotQCD reporting $T_c(0) = 156.5 \pm 1.5\,\mathrm{MeV}$ from the average of chiral susceptibilities in arXiv:1812.08235 and Wuppertal-Budapest reporting $147$ to $157\,\mathrm{MeV}$ depending on whether the chiral susceptibility peak, strange quark number susceptibility or Polyakov loop inflection is used in arXiv:0903.4155. The spread of about $10\,\mathrm{MeV}$ is characteristic of a crossover and resolves earlier discrepancies that arose from different scale-setting schemes ($f_K$ versus $r_1$ or $w_0$) and different staggered actions (HISQ versus stout-smeared).

| Observable definition | Collaboration | $T_c(0)$ [$\mathrm{MeV}$] | Source |
|---|---|---|---|
| Chiral susceptibility peak / condensate | HotQCD | $156.5 \pm 1.5$ | arXiv:1812.08235 target |
| Chiral susceptibility peak | Wuppertal-Budapest | $\approx 147$ to $157$ | arXiv:0903.4155 target |
| Strange susceptibility / Polyakov loop | Wuppertal-Budapest | $\approx 147$ to $157$ | arXiv:0903.4155 target |

No new $T_c$ extraction was performed in this run; the table reproduces the literature targets that the directions aimed to verify.

### Equation of state and trace anomaly: attempted reconstruction
The $2+1$ flavor EoS comparison between HotQCD (arXiv:1407.6387, HISQ, $N_t = 6, 8, 10, 12$, $T = 130$ to $400\,\mathrm{MeV}$) and Wuppertal-Budapest (arXiv:1309.5258, stout, $N_t = 6$ to $16$, $T = 100$ to $1000\,\mathrm{MeV}$) was not delivered. No Python implementation of the published parameterizations was executed, and no overlay plots of $p/T^4$ or $I/T^4$ were generated. The web search confirmed that arXiv:1309.5258 uses Eq. 3.1 for the trace anomaly with parameters $h_0, h_1, h_2, f_0, f_1, f_2, g_1, g_2$ and Table 5 coefficients, but the coefficients were not retrieved before the budget was exhausted.

The literature targets for the EoS that the directions aimed to reproduce are:

* Trace anomaly $I/T^4 = (\epsilon - 3p)/T^4$ peaks at $T \approx 200\,\mathrm{MeV}$ with height $\approx 4$ to $5$, then falls as $T^{-2}$ at high temperature.
* Pressure $p/T^4$ rises smoothly from near zero at $T \approx 130\,\mathrm{MeV}$ to about $0.3$ to $0.4$ at $T \approx 400\,\mathrm{MeV}$, approaching the Stefan-Boltzmann limit at high $T$.
* Energy density $\epsilon/T^4 = I/T^4 + 3p/T^4$ and entropy density $s/T^4 = (\epsilon + p)/T^4$ follow from $p/T^4$ and $I/T^4$ by thermodynamic identities.
* Speed of sound squared $c_s^2 = dp/d\epsilon$ shows a minimum of $\approx 0.14$ to $0.15$ at $T \approx 145$ to $155\,\mathrm{MeV}$ and approaches $1/3$ at high temperature.
* At low temperature $T < 130\,\mathrm{MeV}$ the lattice EoS matches the hadron resonance gas (HRG, a model of non-interacting hadrons) and at high temperature it matches perturbative QCD.

The $2+1+1$ flavor extension including charm to $T \approx 1\,\mathrm{GeV}$ from arXiv:1606.07494 was also not reconstructed. The charm threshold is expected to increase $p/T^4$ and $g_*(T)$ smoothly above $T \approx 300\,\mathrm{MeV}$ with no discontinuity, consistent with a crossover.

Attempts to extract figures from arXiv:1407.6387 and arXiv:1812.08235 via get_paper_figures failed because no usable HTML rendering exists on arXiv or ar5iv for those papers; the LaTeXML conversion drops figures that use tikz/pgfplots, leaving only PDF text extraction as a fallback.

### Crossover line curvature and cosmological equation of state
The curvature of the crossover line and the no-critical-point claim were scoped but not quantified. A web search confirmed that arXiv:1812.08235 exists and presents pseudo-critical temperatures $T_c(\mu_B)$ with continuum-extrapolated corrections to order $\mu_B^2$ and $\mu_B^4$ shown as bands from the subtracted chiral condensate, relevant for the early Universe at $\mu_B \approx 0$. Direct file access via read_arxiv_chunk for this paper returned file not found, so the verbatim formula $T_c(\mu_B) = T_c(0)[1 - \kappa_2 \mu_B^2/T_c^2 + \dots]$ and the numerical curvature coefficients $\kappa_2 \approx 0.012$ to $0.015$ and $\kappa_4 \approx 0$ could not be extracted or cited. This finding is therefore not independently verified and relies on the brief's target values.

No construction of the combined QCD plus electroweak $g_*(T)$ and $w(T) = p/\epsilon$ from $T = 10\,\mathrm{MeV}$ to $1\,\mathrm{GeV}$ was performed, and no Hubble rate $H(T)$ deviation relative to HRG or perturbative limits was computed. The run directory contains no $g_*(T)$, $w(T)$ or $H(T)$ outputs, and the compute dispatch remained local execution rather than high-performance computing.

The cosmological implication recorded in the brief is that the crossover implies no cosmological first-order QCD phase transition, no bubble nucleation and no strong gravitational-wave signal in the Standard Model, but a smooth change in $g_*(T)$ and $w(T)$ that affects the expansion rate, relic abundances and primordial fluctuations. This implication was not tested quantitatively in this run.

## Discussion
The audit result is robust: the hosted environment provides no lattice QCD thermodynamics capability, and any quantitative EoS claim via predict_observable or related emulator tools would be unverifiable. This was established by seven capability probes and confirmed by empty input and dataset listings, and it explains why all three quantitative directions were blocked.

The crossover evidence from arXiv:hep-lat/0611014 and the observable-dependent $T_c$ from arXiv:0903.4155 are consistent with the literature consensus that physical-mass QCD at $\mu_B = 0$ is an analytic crossover. The extracted figures show the expected absence of volume divergence and the controls on taste violation and scale setting that support continuum extrapolation. However, the critic correctly noted that figure extraction alone cannot verify the quoted $22 \pm 2$, $11\sigma$, $10^{-19}$ and $7 \times 10^{-13}$ significances or the $147$ to $157\,\mathrm{MeV}$ spread without verbatim text citations, so those numbers should be treated as literature targets rather than independently reproduced results in this run.

The EoS targets from arXiv:1309.5258 and arXiv:1407.6387 agree in the literature within systematic uncertainties from scale setting ($f_K$ versus $r_1/w_0$), taste violation, and HRG matching at $T < 130\,\mathrm{MeV}$ and perturbative matching at high $T$. The failure to retrieve Table 5 coefficients and to generate overlay plots means that the HotQCD versus Wuppertal-Budapest comparison, the trace anomaly peak height and position, and the $c_s^2$ minimum were not quantified here. Similarly, the $2+1+1$ flavor charm extension to $1\,\mathrm{GeV}$ from arXiv:1606.07494 and the curvature coefficients $\kappa_2$ and $\kappa_4$ from arXiv:1812.08235 were not extracted, leaving the no-critical-point bound $\mu_B < 250$ to $300\,\mathrm{MeV}$ and the width-narrowing test unverified.

Dead ends encountered were:

* Direct emulator prediction of $p/T^4$, $I/T^4$ and $c_s^2$ via HACC hydro emulators is impossible because those emulators expose only galaxy, halo and cluster statistics.
* Figure extraction from arXiv:1407.6387 and arXiv:1812.08235 via HTML rendering fails due to missing LaTeXML conversion for tikz/pgfplots figures.
* Web searches for HotQCD and Wuppertal-Budapest papers repeatedly failed with DNS resolution errors for wt.wikipedia.org.cels.anl.gov, blocking literature discovery.
* The tool budget was exhausted after two waves, preventing read_arxiv_chunk, cite and Python execution needed for parameterization coding and plotting.

## Limitations
No quantitative EoS, trace anomaly or speed-of-sound curves were produced, and no $T_c(0)$, $\kappa_2$ or $\kappa_4$ values were verified with citations, because the tool budget was exhausted after audit calls and failed web searches. No facility computing was used; all work ran locally, so large-scale lattice reanalysis was out of scope. The DNS failures blocked systematic literature retrieval, and the missing Table 5 coefficients from arXiv:1309.5258 prevented reproducible implementation of the trace anomaly parameterization. The eight extracted figures provide qualitative support for the crossover and scale-setting controls but do not constitute a quantitative verification of the EoS or curvature claims.

## Open directions

* Implement the published $2+1$ flavor EoS parameterizations from arXiv:1309.5258 Table 5 Eq. 3.1 and arXiv:1407.6387 and generate continuum-extrapolated overlay plots of $p/T^4$ and $I/T^4$ with HRG and perturbative matching.
* Retrieve verbatim $T_c(0)$ definitions and uncertainties from arXiv:0903.4155 and arXiv:1812.08235 via read_arxiv_chunk and cite to verify the $147$ to $157\,\mathrm{MeV}$ observable spread and $156.5 \pm 1.5\,\mathrm{MeV}$ average.
* Extend the EoS to $2+1+1$ flavors to $1\,\mathrm{GeV}$ using arXiv:1606.07494 and construct the combined QCD plus electroweak $g_*(T)$ and $w(T)$ for the early Universe.
* Extract $\kappa_2$ and $\kappa_4$ from arXiv:1812.08235 with Taylor versus imaginary-chemical-potential method comparison and test the no-critical-point bound $\mu_B < 250$ to $300\,\mathrm{MeV}$ via susceptibility width.
