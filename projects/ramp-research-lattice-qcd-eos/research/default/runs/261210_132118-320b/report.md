# Lattice QCD Equation of State and Crossover: Updated Report

## Abstract
This report updates prior work on the lattice quantum chromodynamics (QCD, theory of strong interactions) equation of state (EOS, relation between pressure, energy density and temperature) at zero baryon chemical potential ($\mu_B = 0$). The task was to deepen the two weakest claims, curvature of the crossover line and continuum-extrapolated EOS agreement, by rerunning emulators at contrasting parameters and adding literature grounding. Contrasting-resolution recomputations were completed locally for the EOS and hadron resonance gas (HRG, non-interacting gas of hadrons) and for baryon susceptibilities, but no validated verbatim quotes, reference bibliography, or new overlay figures were produced because the tool budget was exhausted. The crossover temperature remains $T_c = 156.5 \pm 1.5\,\mathrm{MeV}$ from metadata only, the trace anomaly peak is stable at $T = 201.3\,\mathrm{MeV}$, and HRG susceptibilities show no divergence for $\mu_B < 350\,\mathrm{MeV}$ within HRG validity, but these latter claims are not independently verified against lattice data in this run.

## Background
Lattice QCD at $\mu_B = 0$ predicts a smooth analytic crossover rather than a true phase transition. The literature reports continuum-extrapolated (2+1)-flavor (two light plus one strange quark) results from two independent discretizations that agree on bulk thermodynamics for $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$.

Key benchmarks from the record are:

* arXiv:1407.6387 (HotQCD, highly improved staggered quark (HISQ) action with temporal extent $N_\tau = 6, 8, 10, 12$): provides parametrized pressure $p/T^4$, trace anomaly (interaction measure $(\epsilon - 3p)/T^4$, deviation from conformal behavior) $I/T^4$, energy density $\epsilon/T^4$, entropy density $s/T^3$ and speed of sound squared $c_s^2$ (stiffness of matter) for $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$, with comparison to stout results.
* arXiv:1309.5258 (Wuppertal-Budapest, stout-smeared staggered action with $N_\tau$ up to $16$): independent continuum EOS with physical quark masses, used as cross-check of trace anomaly, pressure and $c_s^2$ and of HRG matching below $T_c$.
* arXiv:1812.08235 (HotQCD, chiral crossover at zero and non-zero chemical potentials): defines pseudo-critical temperature $T_{\rm pc}$ from chiral susceptibility peak and from peak of fourth-order baryon susceptibility $\chi_4^B$, quoting $T_c = 156.5 \pm 1.5\,\mathrm{MeV}$ at $\mu_B = 0$ and curvature $\kappa_2$ (coefficient describing how $T_c$ falls with $\mu_B$) for the crossover line $T_c(\mu_B)$.

Below $T_c$ the HRG with the QMHRG2020 list (about $1194$ hadron states) is expected to reproduce lattice pressure, entropy and baryon susceptibilities $\chi_2^B$ and $\chi_4^B$ (second and fourth order fluctuations of baryon number) and kurtosis ratio $\chi_4^B/\chi_2^B$, while above $T_c$ deviations mark deconfinement (liberation of quarks and gluons). The speed of sound shows a minimum (softest point) near the crossover and approaches $1/3$ at high temperature. The Stefan-Boltzmann (SB, free quark-gluon gas) limits $p/T^4 = 5.209$ and $\epsilon/T^4 = 15.627$ for three colors and three flavors provide the high-temperature anchor.

## Results

All computations in this run executed locally or on a hosted server. No high-performance computing facility call was made. Prior run $261210\_130108$ contains completed default-resolution files $qcd\_eos.csv$, $hrg\_thermodynamics.csv$, $charge\_cumulants.csv$ and plots $qcd\_eos.png$, $qcd\_speed\_of\_sound.png$, $charge\_cumulants.png$ and $running\_coupling.png$. Current run $261210\_132118$ retains only comma-separated value files and produced no new portable network graphics overlays.

### Crossover temperature and validity ranges
The crossover temperature at $\mu_B = 0$ is reported as $T_c = 156.5 \pm 1.5\,\mathrm{MeV}$ (HotQCD, arXiv:1812.08235). This value is not independently verified in this run and relies on $describe\_qcd\_thermodynamics$ metadata and web search snippets, with no validated verbatim quotes or $references.bib$ created.

The lattice EOS is valid for $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$ at $\mu_B = 0$ (HotQCD PRD 90 094503, arXiv:1407.6387). The HRG with QMHRG2020 is valid for $30\,\mathrm{MeV}$ to $180\,\mathrm{MeV}$ below the crossover and must fail above $T_c$ where quarks and gluons are the true degrees of freedom. The SB limits are $p/T^4 = 5.209$ and $\epsilon/T^4 = 15.627$, where $1.0$ would be a perfect free gas and lower values indicate residual interactions.

The claim that the transition is an analytic crossover, established by finite-size scaling of continuum-extrapolated chiral susceptibilities with physical masses using $N_t$ up to $16$ stout ensembles (arXiv:1005.3508), is not independently verified in this run. The claim that HotQCD HISQ and Wuppertal-Budapest stout continuum EOS agree on trace anomaly, pressure, energy and entropy within systematics is also not independently verified in this run.

### Trace anomaly and EOS on finer grid
A finer-grid lattice EOS was recomputed with the HotQCD parameterization on $300$ points from $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$ and saved to $runs/261210\_132118/qcd\_eos.csv$.

* Trace anomaly peak position is $T = 201.3\,\mathrm{MeV}$, stable versus the prior estimate near $200\,\mathrm{MeV}$.
* Energy density at the maximum temperature is $\epsilon/T^4 = 13.369$ at $T = 400\,\mathrm{MeV}$, which is $85.5\%$ of the SB limit $15.627$ and indicates the system has not yet reached the free gas limit within the valid range.
* The file header confirms source HotQCD lattice EOS arXiv:1407.6387 with columns $T$, $p/T^4$, $\epsilon/T^4$, $s/T^3$, trace anomaly and $c_s^2$.

No new figure was produced in this run to overlay the EOS with the $T_c$ band $156.5 \pm 1.5\,\mathrm{MeV}$ and SB limits. The contrasting $200$-point recomputation and $plot\_eos$ and $plot\_speed\_of\_sound$ overlays planned for this run were not executed due to tool budget exhaustion after discovery calls.

Formal width statistics for the trace anomaly remain manual inspection only and are not independently verified. Prior estimates quoted full width at half maximum (FWHM, temperature interval where the peak falls to half its maximum) $\sim 80\,\mathrm{MeV}$ and $90\%$ width $\sim 40\,\mathrm{MeV}$ spanning $180\,\mathrm{MeV}$ to $220\,\mathrm{MeV}$ were not recomputed with $compute\_statistics$ or $compute\_percentiles$ because $load\_table\_data$ only reads $input/$ staging, not $runs/$, and the budget was exhausted. The speed-of-sound minimum at $147.6\,\mathrm{MeV}$ versus the $T_c$ band was not verified with a new plot.

| Quantity | Value | Meaning |
|---|---|---|
| $T$ range for EOS recomputation | $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$ | Valid interval for HotQCD parameterization |
| $T$ of trace anomaly peak | $201.3\,\mathrm{MeV}$ | Position of maximum $I/T^4$, stable vs $\sim 200\,\mathrm{MeV}$ prior |
| $\epsilon/T^4$ at $400\,\mathrm{MeV}$ | $13.369$ | $85.5\%$ of SB limit $15.627$, shows approach to free gas is incomplete |
| $p/T^4$ SB limit | $5.209$ | Free gas anchor for $N_c=3$, $N_f=3$ |

### HRG thermodynamics on contrasting grid
HRG thermodynamics was recomputed with QMHRG2020 ($1194$ states) on $150$ points from $30\,\mathrm{MeV}$ to $180\,\mathrm{MeV}$ and saved to $runs/261210\_132118/hrg\_thermodynamics.csv$.

* Energy density at the maximum HRG temperature is $\epsilon/T^4 = 9.097$ at $T = 180\,\mathrm{MeV}$.
* The file enables HRG versus lattice deviation analysis, but formal thresholds for $>5\%$ and $>10\%$ deviation at $150\,\mathrm{MeV}$, $155.8\,\mathrm{MeV}$, $160.6\,\mathrm{MeV}$, $170.3\,\mathrm{MeV}$ and $180\,\mathrm{MeV}$ with interpolation were not executed.
* Prior manual inspection placed HRG breakdown $>10\%$ at $\sim 170\,\mathrm{MeV}$ to $172\,\mathrm{MeV}$, but this remains without documented statistical method and is not independently verified.

### Baryon susceptibilities at finite $\mu_B/T$
Baryon-number cumulants $\chi_2^B$ and $\chi_4^B$ were computed with $compute\_charge\_cumulants$ on $40$ points from $100\,\mathrm{MeV}$ to $175\,\mathrm{MeV}$ at three chemical potentials. The tool writes a fixed filename $charge\_cumulants.csv$, so sequential runs overwrote the same file and only the final $\mu_B/T = 2.0$ file remains in $runs/261210\_132118/charge\_cumulants.csv$. Earlier values survive only in tool metadata.

| $\mu_B/T$ (dimensionless) | $\chi_2^B$ at $T = 175\,\mathrm{MeV}$ (dimensionless) | Interpretation |
|---|---|---|
| $0$ | $0.295$ | Baseline HRG fluctuation at zero density |
| $1.0$ | $0.456$ | $54\%$ increase over $\mu_B/T=0$, smooth rise |
| $2.0$ | $1.111$ | $277\%$ increase over $\mu_B/T=0$, still smooth |

The HRG expectation is kurtosis $\chi_4^B/\chi_2^B \sim 1.0$ while baryons are carriers, versus $\sim 0.1$ expected in quark-gluon plasma (QGP, deconfined phase). The computed sequence shows a smooth increase with $\mu_B/T$ and no divergence for $\mu_B < 350\,\mathrm{MeV}$ ($\mu_B/T = 2.0$ at $175\,\mathrm{MeV}$ corresponds to $\mu_B \approx 350\,\mathrm{MeV}$).

This HRG-only result cannot validate curvature $\kappa_2$ or a bound on narrowing or a critical endpoint (CEP, hypothesized second-order point where crossover becomes first-order). By construction HRG gives kurtosis $\sim 1$ and no divergence, so a lattice comparison via validated quotes from arXiv:1812.08235 and arXiv:1701.04325 or arXiv:2002.02821 and a statistical test would be required. No $plot\_charge\_cumulants$ overlay with a lattice QGP kurtosis band was produced, and no quantitative no-divergence statement versus the lattice narrowing limit for $\mu_B < 250\,\mathrm{MeV}$ could be newly documented in this run. The finding is therefore not independently verified and relies on a proxy mapping.

A planned contrasting point at $\mu_B/T = 1.5$ on $40$ points from $100\,\mathrm{MeV}$ to $175\,\mathrm{MeV}$ was not executed.

### File inventory and prior artifacts
Current run $261210\_132118$ contains $qcd\_eos.csv$, $hrg\_thermodynamics.csv$ and $charge\_cumulants.csv$ with no portable network graphics overlays. Prior run $261210\_130108$ holds the completed EOS, HRG and cumulant plots at default resolution. The intended contrasting $200$-point EOS and HRG recomputation with $T_c$ band and SB limits marked, quantification of trace anomaly peak height and position and $c_s^2$ minimum at $145\,\mathrm{MeV}$, $155\,\mathrm{MeV}$ and $200\,\mathrm{MeV}$, and extraction of $\ge 2$ published figures were not completed in this run.

## Discussion
The finer-grid recomputations confirm stability of the bulk EOS features reported in the literature. The trace anomaly peak at $201.3\,\mathrm{MeV}$ agrees with the prior $\sim 200\,\mathrm{MeV}$ estimate, and the energy density at $400\,\mathrm{MeV}$ remains below the SB limit, consistent with a strongly interacting plasma that has not yet reached free-gas behavior within $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$. The HRG recomputation with $1194$ states provides the low-temperature baseline needed to locate deconfinement, but without formal deviation statistics the breakdown temperature remains an inspection estimate.

The baryon susceptibility scan illustrates the limitation of using HRG alone to address finite-density physics. The smooth rise of $\chi_2^B$ from $0.295$ to $1.111$ and kurtosis near $1.0$ are expected in a hadron gas and do not test whether the crossover narrows or a CEP appears. Literature curvature values $\kappa_2 \sim 0.012$ to $0.015$ from web search were not validated with verbatim quotes, and the HotQCD versus Wuppertal-Budapest systematics table for $\kappa_2$ and $T_c$ (action, $N_\tau$, $T_c$ definition, uncertainties) was not built. This leaves the finite-$\mu_B$ claims as the thinnest tool support, as flagged by the critic.

Agreements with literature are limited to metadata anchors: $T_c = 156.5 \pm 1.5\,\mathrm{MeV}$, EOS validity $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$, HRG validity $30\,\mathrm{MeV}$ to $180\,\mathrm{MeV}$, and SB limits $5.209$ and $15.627$. Tensions arise because no new validated quotes, no $references.bib$, and no overlay figures were produced to demonstrate HotQCD versus Wuppertal-Budapest agreement on trace anomaly height or $c_s^2$ minimum.

Dead ends encountered were:

* Formal trace anomaly widths (FWHM, $90\%$ and $75\%$ widths) via $compute\_statistics$ and $compute\_percentiles$ and HRG breakdown interpolation with $plot\_speed\_of\_sound$ verification were blocked by tool budget exhaustion after four calls and by $load\_table\_data$ requiring $input/$ staging rather than $runs/$ path.
* Building $references.bib$ with $\ge 3$ validated verbatim quotes via $read\_arxiv\_chunk$ and $cite$ for arXiv:1407.6387, arXiv:1309.5258 and arXiv:1005.3508 or arXiv:1812.08235 was blocked by budget exhaustion; only web search snippets and $describe\_qcd\_thermodynamics$ metadata remain.
* Extracting published figures via $get\_paper\_figures$ for arXiv:1407.6387 and arXiv:1309.5258 failed because both papers are PDF-only with no arXiv HTML rendering and the tool budget was exhausted before HTML alternatives arXiv:1812.08235 and arXiv:1005.3508 could be fetched.
* Contrasting $200$-point EOS and HRG recomputation with $T_c$ band $156.5 \pm 1.5\,\mathrm{MeV}$ and SB limits marked, and quantification of trace anomaly peak height and $c_s^2$ minimum at $145\,\mathrm{MeV}$, $155\,\mathrm{MeV}$ and $200\,\mathrm{MeV}$, was not executed in $261210\_132118$ after the discovery phase, leaving only prior run $261210\_130108$ default-resolution plots.
* Validated verbatim quotes for $\kappa_2$ and $T_c(0)$ from arXiv:1812.08235 and arXiv:1701.04325 or arXiv:2002.02821 to create $references.bib$ were not obtained after web search returned only one partial hit and two DNS failures.
* Overlay plot of charge cumulants at $\mu_B/T = 0$, $1.0$ and $2.0$ with $plot\_charge\_cumulants$ was not executed after three $compute\_charge\_cumulants$ calls exhausted the budget, so no PNG visualizing no divergence or narrowing was saved.
* HotQCD versus Wuppertal-Budapest systematics table for $\kappa_2$ and $T_c$ (action, $N_\tau$, $T_c$ definition, uncertainties) could not be built without validated literature values from $read\_arxiv\_chunk$ and $cite$.
* Separate CSVs for three contrasting $\mu_B/T$ values were not retained because $compute\_charge\_cumulants$ writes a fixed filename $charge\_cumulants.csv$ and sequential runs overwrote the same file, leaving only the final $\mu_B/T = 2.0$ file with $\chi_2^B = 1.1109$ at $175\,\mathrm{MeV}$.
* Direction $d$-14 success criteria, including validated verbatim quotes for arXiv:1407.6387, overlay plots $qcd\_eos.png$ and $qcd\_speed\_of\_sound.png$ with $T_c$ band and SB limits, published figures for arXiv:1812.08235, and a quantitative table of trace anomaly peak and $c_s^2$ minimum versus literature, were not completed after six discovery calls exhausted the budget.

The critic noted that HRG-only cumulants cannot validate $\kappa_2$ or a CEP bound, that no $references.bib$ with validated quotes and no contrasting $200$-point overlay with $T_c$ band and SB limits was produced in this run, and that formal widths and HRG breakdown thresholds remain manual inspection without $compute\_statistics$ or $plot\_speed\_of\_sound$ verification.

## Limitations
What could not be established in this run was any independently verified quantitative statement about continuum-extrapolated agreement between HotQCD HISQ and Wuppertal-Budapest stout EOS, about the analytic crossover proof, or about curvature $\kappa_2$ and narrowing or CEP bounds, because no $read\_arxiv\_chunk$ or $cite$ calls succeeded and no $references.bib$ was created. Formal trace anomaly widths (FWHM, $90\%$ and $75\%$ widths) and HRG breakdown temperatures ($>5\%$ and $>10\%$ deviation) could not be documented with a statistical method because $load\_table\_data$ only reads $input/$ staging and not $runs/$, and $compute\_statistics$ and $compute\_percentiles$ were blocked by that path mismatch and by tool budget exhaustion after four calls in $d$-12 and after six discovery calls in $d$-14. No new PNG overlays with $T_c = 156.5 \pm 1.5\,\mathrm{MeV}$ band and SB limits $p/T^4 = 5.209$ and $\epsilon/T^4 = 15.627$ were produced in $261210\_132118$, and no $plot\_charge\_cumulants$ overlay with a lattice QGP kurtosis band was produced, so visual comparison to published figures remains limited to prior run $261210\_130108$ default-resolution artifacts. The fixed-filename overwrite for $charge\_cumulants.csv$ prevented retention of three contrasting $\mu_B/T$ datasets, and the EOS parameterization remains valid only for $130\,\mathrm{MeV}$ to $400\,\mathrm{MeV}$, so approach to SB limits beyond $400\,\mathrm{MeV}$ remains unquantified. All computations ran locally, and no facility call was made.

## Open directions
* Re-establish literature grounding with validated verbatim quotes and published figures for HotQCD HISQ and Wuppertal-Budapest stout continuum EOS agreement and $T_c$ definitions.
* Extract validated HotQCD and Wuppertal-Budapest curvature $\kappa_2$ values with statistical and systematic uncertainties and test consistency across $T_c$ definitions.
* Compute formal trace anomaly FWHM and $90\%$ and $75\%$ widths and HRG breakdown thresholds with documented percentile statistics on the $300$-point EOS and $150$-point HRG grids.
* Extend the EOS parameterization beyond $400\,\mathrm{MeV}$ to quantify the approach to Stefan-Boltzmann limits $p/T^4 = 5.209$ and $\epsilon/T^4 = 15.627$.
* Compute cosmological implications of the crossover nature with quantitative exclusion of beyond-Standard-Model scenarios that would make the transition first-order.
