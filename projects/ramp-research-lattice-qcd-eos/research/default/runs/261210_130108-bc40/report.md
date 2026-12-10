# Lattice QCD Thermodynamics: Equation of State, Crossover Temperature and Cosmological Implications

## Abstract
Recent lattice quantum chromodynamics (QCD, the theory of the strong interaction) thermodynamics at zero baryon chemical potential was surveyed using continuum-extrapolated (2+1)-flavor results with physical quark masses. The HotQCD highly improved staggered quark (HISQ) parameterization for $130$ to $400\,\mathrm{MeV}$ was reproduced locally, together with a hadron resonance gas (HRG, a non-interacting gas of known hadrons) with $1194$ states. The equation of state is smooth with no discontinuities, the trace anomaly (interaction measure $(\epsilon-3p)/T^4$) peaks near $200\,\mathrm{MeV}$, and the speed of sound squared ($c_s^2$, derivative of pressure with respect to energy density) shows a softest point just below the chiral crossover temperature $T_c(0)=156.5\pm1.5\,\mathrm{MeV}$ reported in the literature. The transition is an analytic crossover, not a first-order phase transition, implying a smooth early-Universe QCD epoch in the Standard Model.

## Background
Continuum-extrapolated (2+1)-flavor lattice QCD with physical quark masses at zero baryon chemical potential ($\mu_B=0$, vanishing net baryon density) is described in four key papers. arXiv:1407.6387 presents the HotQCD equation of state (EoS, relation between pressure, energy density and temperature) using the HISQ action with temporal extents $N_\tau=6,8,10,12$ extrapolated to the continuum for $130$ to $400\,\mathrm{MeV}$, including pressure $p/T^4$, energy density $\epsilon/T^4$, entropy density $s/T^3$, trace anomaly $I/T^4=(\epsilon-3p)/T^4$ and speed of sound $c_s^2$. arXiv:1309.5258 presents the Wuppertal-Budapest EoS with a stout-smeared staggered action and $N_\tau$ up to $16$, with all systematics controlled and physical masses. arXiv:1812.08235 reports the HotQCD chiral crossover temperature $T_c(0)=156.5\pm1.5\,\mathrm{MeV}$ from an average of chiral susceptibility peaks and the curvature of the crossover line $T_c(\mu_B)=T_c(0)[1-\kappa_2\mu_B^2/T_c(0)^2+\dots]$. arXiv:1005.3508 concludes the transition is an analytic crossover, not a true first-order transition, with broad crossover nature and observable-dependent $T_c$. The literature reports a trace anomaly peak near $200\,\mathrm{MeV}$, a minimum in $c_s^2$ near the crossover, agreement with HRG below $T_c$ and approach to the Stefan-Boltzmann (free quark-gluon gas) limits $p/T^4=5.209$ and $\epsilon/T^4=15.627$ at high temperature.

## Results

All computations ran locally via lattice tools with outputs saved to `/Users/nramachandra/hep-genesis-testing/projects/ramp-research-lattice-qcd-eos/runs/261210_130108`. No high-performance computing facility was used. Every computation used the published HotQCD parameterization (Bazavov et al. Phys. Rev. D90 094503 2014, arXiv:1407.6387) and the QMHRG2020 hadron list (Bollweg et al. Phys. Rev. D104 074512 2021). The crossover temperature itself cannot be extracted from the EoS parameterization alone and must be sourced from the literature; the EoS tools provide only proxies such as the trace anomaly peak and $c_s^2$ minimum.

### Continuum-extrapolated equation of state at zero baryon density
The lattice EoS was computed on $200$ points from $130$ to $400\,\mathrm{MeV}$ and saved as `qcd_eos.csv`. Pressure, energy density, entropy density, trace anomaly and speed of sound were obtained at each temperature. No discontinuities appear in $p$, $\epsilon$ or $s$, which is consistent with an analytic crossover rather than a first-order transition with latent heat.

Quantitative values at selected temperatures are:

| $T$ ($\mathrm{MeV}$) | $p/T^4$ | $\epsilon/T^4$ | $s/T^3$ | $c_s^2$ |
|---|---|---|---|---|
| $130$ | $0.44$ | $2.34$ | $2.79$ | $0.160$ |
| $\sim156$ (near $T_c$) | $\sim0.74$ | $\sim4.73$ | $\sim5.47$ | $\sim0.144$ |
| $400$ | approaches $5.209$ | $13.37$ | — | — |

At $400\,\mathrm{MeV}$ the energy density reaches $13.37$, which is about $85\%$ of the Stefan-Boltzmann limit $15.627$ for three colors and three flavors. This shows incomplete approach to a free gas within the validated $130$ to $400\,\mathrm{MeV}$ range. A more precise figure of $85.5\%$ was derived by direct inspection but is not independently verified, and extension to $1\,\mathrm{GeV}$ with $2+1+1$ flavors was blocked because the tool is valid only to $400\,\mathrm{MeV}$.

The EoS with HRG overlay is shown in Figure 1.

[[FIGURE 1]]
Figure 1. Lattice QCD EoS for $130$ to $400\,\mathrm{MeV}$ showing $\epsilon/T^4$, $3p/T^4$ and $3s/4T^3$ versus $T$ with HRG dashed curves, crossover band $T_c=156.5\pm1.5\,\mathrm{MeV}$ and Stefan-Boltzmann limits marked.

### Trace anomaly and speed of sound
The trace anomaly $I/T^4=(\epsilon-3p)/T^4$ (deviation from conformality) peaks at $T=200.6\,\mathrm{MeV}$ with height $I/T^4=4.05$ in the HotQCD parameterization. Neighboring points are $3.777$ at $180.2\,\mathrm{MeV}$ and $3.926$ at $220.9\,\mathrm{MeV}$, indicating a broad smooth peak rather than a divergence. The crossover temperature $T_c=156.5\pm1.5\,\mathrm{MeV}$ lies below the peak, as expected for a broad crossover.

The speed of sound squared shows a softest point at $T=147.6\,\mathrm{MeV}$ with $c_s^2=0.144$, well below the conformal limit $1/3=0.333$ and just below $T_c$. Neighboring points vary by less than $0.0002$ within $\pm1.5\,\mathrm{MeV}$ ($0.14442$ at $146.3\,\mathrm{MeV}$ and $0.14450$ at $149.0\,\mathrm{MeV}$), indicating stability by direct inspection.

Estimates of the trace anomaly width were derived by direct inspection of the CSV file, not by formal percentile tools, and therefore lack documented statistical uncertainty. The reported values are a full width at half maximum of about $80\,\mathrm{MeV}$ (half-maximum $2.02$ near $140$ to $280\,\mathrm{MeV}$), a $90\%$ width of about $40\,\mathrm{MeV}$ ($180$ to $220\,\mathrm{MeV}$ where $I/T^4>3.8$) and a $75\%$ width of about $70\,\mathrm{MeV}$. These widths are not independently verified.

Both diagnostics are shown in Figure 2.

[[FIGURE 2]]
Figure 2. Speed of sound squared $c_s^2(T)$ and trace anomaly $I/T^4$ versus $T$ with HRG dashed overlay and $T_c$ band $156.5\pm1.5\,\mathrm{MeV}$ marked, showing the softest point and broad peak.

### Hadron resonance gas comparison and breakdown
The HRG thermodynamics was computed on $150$ points from $100$ to $180\,\mathrm{MeV}$ with $1194$ hadron states and saved as `hrg_thermodynamics.csv`. The HRG is valid below the crossover, nominally $30$ to $180\,\mathrm{MeV}$, while the lattice EoS is valid $130$ to $400\,\mathrm{MeV}$.

Comparison of energy density shows agreement below $T_c$ and divergence above, locating deconfinement where quarks and gluons become the correct degrees of freedom:

| $T$ ($\mathrm{MeV}$) | HRG $\epsilon/T^4$ | Lattice $\epsilon/T^4$ | Deviation |
|---|---|---|---|
| $150$ | $4.08$ | $4.11$ | $-0.9\%$ |
| $155.8$ | $4.75$ | $4.73$ | $+0.4\%$ |
| $160.6$ | $5.41$ | $5.29$ | $+2\%$ |
| $170.3$ | $7.03$ | $6.45$ | $+9\%$ |
| $180$ | $9.10$ | $7.41$ | $+23\%$ |

Thresholds of $5\%$ near $165\,\mathrm{MeV}$ and $10\%$ near $170$ to $172\,\mathrm{MeV}$ just above $T_c$ were estimated by direct CSV inspection. These thresholds rely on a proxy mapping and are not independently verified because formal statistical tools failed and no automated deviation curve was produced. The HRG overlay peeling away near $T_c$ is visible in Figure 1 and Figure 2.

### Baryon-number fluctuations and curvature of the crossover line
Baryon-number susceptibilities ($\chi_2^B$ and $\chi_4^B$, measures of how baryon number fluctuates, and their ratio $\chi_4^B/\chi_2^B$, the kurtosis) were computed in the HRG model over $100$ to $175\,\mathrm{MeV}$ at $\mu_B/T=0$ ($40$ points) and at $\mu_B/T=1.0$ ($40$ points), saved as `charge_cumulants.csv`.

- At $\mu_B/T=0$, $\chi_2^B$ rises smoothly to $0.295$ at $175\,\mathrm{MeV}$ with kurtosis $\chi_4^B/\chi_2^B\sim1.0$, where $1.0$ means baryon number is carried by particles with baryon charge $|B|=1$ (hadrons).
- At $\mu_B/T=1.0$, $\chi_2^B$ rises to $0.456$ at $175\,\mathrm{MeV}$ with kurtosis remaining near $1.0$, showing no narrowing of fluctuations in the hadronic baseline.
- Lattice QCD predicts the kurtosis drops toward about $0.1$ in the quark-gluon plasma where quarks carry $B=1/3$, so departure from $1$ marks deconfinement.

These results are shown in Figure 4.

[[FIGURE 4]]
Figure 4. HRG baryon susceptibilities $\chi_2^B$, $\chi_4^B$ and kurtosis ratio $\chi_4^B/\chi_2^B$ versus $T$ at finite $\mu_B/T$, showing smooth behavior with ratio near $1.0$.

The curvature of the crossover line $T_c(\mu_B)=T_c(0)[1-\kappa_2\mu_B^2/T_c(0)^2+\dots]$ (how $T_c$ shifts with baryon chemical potential) is quoted in the literature as $\kappa_2\sim0.012$ to $0.015$ from HotQCD and Wuppertal-Budapest, indicating weak $\mu_B$ dependence and no narrowing for $\mu_B<250\,\mathrm{MeV}$. This value was compiled via web search only and is not independently verified; no validated verbatim quotes, no references.bib entries and no $T_c(\mu_B)$ comparison table with uncertainties were produced due to tool budget exhaustion.

### Running coupling and approach to perturbative QCD
The running strong coupling $\alpha_s(\mu)$ (strength of the strong force versus energy scale) was computed at two loops in the $\overline{\mathrm{MS}}$ scheme for $5$ active flavors with $\Lambda_{\overline{\mathrm{MS}}}=210\,\mathrm{MeV}$ over $1\,\mathrm{GeV}$ to $1000\,\mathrm{GeV}$ and saved as `running_coupling.csv`.

- At the $Z$-boson mass, $\alpha_s(M_Z)=0.1167$, where the Particle Data Group world average is $0.118$, demonstrating asymptotic freedom (weakening of coupling at high energy).
- At $\mu=1\,\mathrm{GeV}$, $\alpha_s\sim0.3$ to $0.5$, indicating the $400\,\mathrm{MeV}$ region remains non-perturbative.

Direct comparison of lattice pressure to two-loop perturbative pressure was not implemented, and quantification beyond $400\,\mathrm{MeV}$ was blocked by the tool validity range.

The running coupling is shown in Figure 3.

[[FIGURE 3]]
Figure 3. Two-loop $\overline{\mathrm{MS}}$ running coupling $\alpha_s(\mu)$ for $n_f=5$ and $\Lambda=210\,\mathrm{MeV}$ from $1\,\mathrm{GeV}$ to $1000\,\mathrm{GeV}$, showing asymptotic freedom and agreement with the world average at $M_Z$.

## Discussion
The reproduced HotQCD EoS confirms a smooth analytic crossover at $\mu_B=0$ with no latent heat discontinuity, no divergence in susceptibilities and a finite broad peak in the trace anomaly. The energy density at $400\,\mathrm{MeV}$ at about $85\%$ of the Stefan-Boltzmann limit and the softest point $c_s^2=0.144$ just below $T_c$ are consistent with the literature expectation of a broad transition that matches HRG below $T_c$ and approaches perturbative QCD at high temperature.

Agreement between HotQCD and Wuppertal-Budapest on the EoS, trace anomaly peak near $200\,\mathrm{MeV}$ and speed-of-sound minimum near the crossover is described in the brief but was not independently verified in this run. No validated verbatim quotes or references.bib for arXiv:1407.6387, arXiv:1309.5258, arXiv:1812.08235 and arXiv:1005.3508 were created, no published figures were extracted via `get_paper_figures` because both EoS papers are PDF-only with tikz figures and no HTML rendering, and no HotQCD versus Wuppertal-Budapest systematics table with uncertainties was produced. Similarly, the Wuppertal-Budapest claim of an analytic crossover with $T_c\sim147$ to $157\,\mathrm{MeV}$ depending on observable and the water-vapor analogy is not independently verified.

The curvature $\kappa_2\sim0.012$ to $0.015$ and the statement of no narrowing for $\mu_B<250\,\mathrm{MeV}$ rely on web search only and lack validated citations. The HRG susceptibilities at $\mu_B/T=0$ and $1.0$ provide a hadronic baseline consistent with no narrowing, but no direct lattice narrowing test at finite $\mu_B$ beyond this baseline was performed.

Cosmologically, a smooth crossover implies the early-Universe QCD epoch about $10$ microseconds after the Big Bang at vanishing $\mu_B$ was smooth, with entropy transfer but no bubble nucleation, no latent-heat injection and no Standard Model stochastic gravitational-wave background. Beyond-Standard-Model scenarios that would make the transition first-order (large lepton asymmetry, extra colored sectors, modified Higgs-QCD coupling) are constrained by this lattice baseline because they must introduce a discontinuity absent in physical-mass (2+1)-flavor QCD. This implication follows from the crossover nature but was not separately computed and lacks validated quantitative exclusion in this run.

Dead ends encountered were:
- `load_table_data` expects files in `input/` not `runs/`, so `compute_statistics` and `compute_percentiles` for trace anomaly width and HRG deviation percentiles failed; widths and thresholds were estimated by direct CSV inspection only.
- `get_paper_figures` failed for arXiv:1407.6387 and arXiv:1309.5258 due to PDF-only tikz with no HTML rendering.
- Tool budget exhaustion blocked `cite` and `read_arxiv_chunk` for verbatim quotes, `web_search` DNS failures blocked $\kappa_2$ verification, and `compute_qcd_eos` validity limited to $130$ to $400\,\mathrm{MeV}$ prevented extension to $1\,\mathrm{GeV}$ and $2+1+1$ flavor comparison.

## Limitations
What could not be established and why:
- Validated literature citations with verbatim quotes and published figures for the four key papers were not produced because the tool budget was exhausted before `cite` and `read_arxiv_chunk` could run, and `get_paper_figures` has no HTML rendering for the two EoS papers.
- HotQCD versus Wuppertal-Budapest agreement on EoS and continuum extrapolation systematics (action, $N_\tau$, scale setting, uncertainties) was not quantified with a systematics table.
- Curvature $\kappa_2$ and $T_c(\mu_B)$ comparison, including critical endpoint lower bound for $\mu_B<250\,\mathrm{MeV}$, remain web-search only without validated quotes or uncertainties.
- Trace anomaly widths (full width at half maximum, $90\%$ and $75\%$ widths) and HRG breakdown thresholds ($5\%$ and $10\%$) lack formal statistical uncertainty because `load_table_data` path mismatch blocked percentile tools and `list_datasets` returned zero datasets.
- High-temperature approach to the Stefan-Boltzmann limit beyond $400\,\mathrm{MeV}$, $2+1+1$ flavor comparison and two-loop perturbative pressure curve were blocked by the $130$ to $400\,\mathrm{MeV}$ validity range of the HotQCD parameterization.
- Crossover versus first-order diagnostics beyond continuity of $p$, $\epsilon$, $s$ and finite susceptibilities, including direct lattice narrowing test at finite $\mu_B$ and latent-heat discontinuity computation, were not performed.
- Cosmological implications and beyond-Standard-Model first-order constraints were not separately computed and lack validated source quotes.

## Open directions
- Complete validated HotQCD and Wuppertal-Budapest citations with verbatim quotes and systematics table including $T_c$ and $\kappa_2$ with statistical and systematic uncertainties.
- Validate curvature $\kappa_2\sim0.012$ to $0.015$ and test no narrowing for $\mu_B<250\,\mathrm{MeV}$ with a $T_c(\mu_B)$ comparison table and critical endpoint constraint.
- Recompute trace anomaly widths and HRG breakdown with formal percentile-based methods and documented local calculation to provide uncertainties for full width at half maximum and $5\%$/$10\%$ thresholds.
- Extend EoS to $1\,\mathrm{GeV}$ with $2+1+1$ flavor data and compare to two-loop perturbative pressure to quantify deviation from Stefan-Boltzmann limits.
- Quantify beyond-Standard-Model scenarios that could make the QCD transition first-order and derive lattice-based exclusion limits for bubble nucleation and gravitational-wave production.
