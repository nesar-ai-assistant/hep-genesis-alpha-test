# Primordial nucleosynthesis after Planck: BBN predictions, baryon-density fits, and the lithium problem

## Abstract
We computed Big Bang Nucleosynthesis (BBN) light-element yields and baryon-density constraints across $N_{\rm eff}=2.899$, $3.044$, and $3.404$, scanned $\omega_b h^2$ to map the deuterium baryometer, and quantified concordance with Planck 2018 and the lithium discrepancy. At fixed $\omega_b h^2=0.02237$ and $\tau_n=878.4\,\mathrm{s}$, the predicted $(Y_p,{\rm D/H},{}^3{\rm He/H},{\rm Li/H})$ are consistent with modern expectations and show the expected sensitivity of $Y_p$ to $N_{\rm eff}$. BBN-only fits to deuterium (with helium optionally included) yield $\omega_b h^2=0.02156^{+0.00034}_{-0.00033}$ at $N_{\rm eff}=2.899$, $0.02183\pm0.00033$ at $3.044$, and $0.02243^{+0.00037}_{-0.00032}$ at $3.404$, respectively $2.16\,\sigma$, $1.49\,\sigma$, and $0.14\,\sigma$ from Planck 2018 ($\omega_b h^2=0.02237\pm0.00015$). The lithium problem persists robustly: predicted ${\rm Li/H}\simeq(5.2\text{–}5.6)\times10^{-10}$ implies $A({\rm Li})\simeq2.72\text{–}2.74$ dex, about a factor $3.2\text{–}3.5$ above the Spite plateau, corresponding to $6.0\text{–}6.8\,\sigma$ discrepancies with the adopted benchmark.

## Background
Modern BBN predictions are driven by the baryon density $\omega_b h^2$ (or equivalently $\eta$) and the effective number of relativistic species $N_{\rm eff}$. The Planck 2018 cosmological analysis provides a high-precision benchmark for $\omega_b h^2$ and competitive constraints on $N_{\rm eff}$, enabling a sharp comparison to BBN-based inferences. Fields et al. (2020, arXiv:1912.01132) present a post-Planck synthesis: deuterium is the tightest baryometer for $\eta$, $Y_p$ (helium-4 mass fraction) is the primary lever on $N_{\rm eff}$, and the long-standing lithium-7 discrepancy persists. Planck 2018 (arXiv:1807.06209) delivers $\omega_b h^2$ at sub-percent precision and provides joint constraints that can be confronting BBN forecasts and deuterium/helium measurements.

The extracted literature figures visualize these themes. Fields et al. emphasize the $Y_p$ vs $\eta$ interplay, with CMB-inferred $Y_{\rm cmb}$ compared to BBN-predicted $Y_{\rm bbn}(\eta_{\rm cmb})$, and display the $Y_p$ sensitivity to $N_{\rm eff}$ near the Standard Model value $N_{\rm eff}\simeq3.044$. Planck shows the precision $\Lambda$CDM parameter constraints and the role of CMB power spectra in setting $\omega_b h^2$.

[[FIGURE 10]]
Figure 10. CMB likelihood $\mathcal{L}_{\rm CMB}(\eta, Y_p)$ with the nearly horizontal BBN $Y_p$ band overlaid, illustrating the $Y_p$–$\eta$ degeneracy direction and the $Y_p$ sensitivity to $N_{\rm eff}$ [arXiv:1912.01132].

[[FIGURE 11]]
Figure 11. Comparison of CMB-inferred helium $Y_{\rm cmb}$ with BBN-computed $Y_{\rm bbn}(\eta_{\rm cmb})$; the near-horizontal trend shows internal consistency when mapped through $\eta$ [arXiv:1912.01132].

[[FIGURE 15]]
Figure 15. Planck 2018 parameter contours for base-$\Lambda$CDM, highlighting the precision on $\omega_b h^2$ and the consistency across multipole ranges used in the likelihood [arXiv:1807.06209].

## Results

### Predicted abundances at fixed $\omega_b h^2$ and varying $N_{\rm eff}$
We computed BBN yields at $\omega_b h^2=0.02237$ (Planck-like), $\tau_n=878.4\,\mathrm{s}$ for three $N_{\rm eff}$. The adopted observational anchors in the tool are $Y_p=0.2453\pm0.0034$ and $({\rm D/H})=(2.547\pm0.025)\times10^{-5}$; these anchors were not independently verified in this run.

- Inputs and outputs:
  - $N_{\rm eff}=2.899$ ($\Delta N_{\rm eff}=-0.144$): $Y_p=0.2449$, $({\rm D/H})=2.3948\times10^{-5}$, $({}^3{\rm He/H})=1.0323\times10^{-5}$, $({\rm Li/H})=5.5468\times10^{-10}$.
  - $N_{\rm eff}=3.044$ (Standard Model): $Y_p=0.2469$, $({\rm D/H})=2.4448\times10^{-5}$, $({}^3{\rm He/H})=1.0395\times10^{-5}$, $({\rm Li/H})=5.4708\times10^{-10}$.
  - $N_{\rm eff}=3.404$ ($\Delta N_{\rm eff}=0.356$): $Y_p=0.2516$, $({\rm D/H})=2.5663\times10^{-5}$, $({}^3{\rm He/H})=1.0569\times10^{-5}$, $({\rm Li/H})=5.2857\times10^{-10}$.

These values quantify the expected behavior: increased $N_{\rm eff}$ raises the expansion rate, increasing $Y_p$ and $({\rm D/H})$ at fixed $\omega_b h^2$.

Table: Predicted abundances at $\omega_b h^2=0.02237$ (mass fraction for $Y_p$; number ratios for the others)

| $N_{\rm eff}$ (–) | $Y_p$ (–) | $({\rm D/H})\times10^5$ (–) | $({}^3{\rm He/H})\times10^5$ (–) | $({\rm Li/H})\times10^{10}$ (–) |
|---|---|---|---|---|
| $2.899$ | $0.2449$ | $2.3948$ | $1.0323$ | $5.5468$ |
| $3.044$ | $0.2469$ | $2.4448$ | $1.0395$ | $5.4708$ |
| $3.404$ | $0.2516$ | $2.5663$ | $1.0569$ | $5.2857$ |

What ran and where: these computations used the local PRyMordial-based BBN tools and did not invoke external or HPC resources. The working CSVs and figures were written to the run directory on the local machine.

### $\omega_b h^2$ scans and baryometer trends
We scanned $\omega_b h^2$ from $0.018$ to $0.026$ in 21 steps at each $N_{\rm eff}$, saving CSVs for subsequent fits:
- $N_{\rm eff}\simeq2.899$ ($\Delta N_{\rm eff}=-0.144$): file bbn_scan_omega_b_h2_32d155.csv.
- $N_{\rm eff}=3.044$ ($\Delta N_{\rm eff}=0$): file bbn_scan_omega_b_h2_3078ce.csv.
- $N_{\rm eff}\simeq3.404$ ($\Delta N_{\rm eff}=0.356$): file bbn_scan_omega_b_h2_0534fd.csv.

Across all three $N_{\rm eff}$ values, $({\rm D/H})$ decreases as $\omega_b h^2$ increases while $Y_p$ increases, consistent with the standard baryometer behavior.

Local slopes near the Planck point were estimated:
- $\partial Y_p/\partial N_{\rm eff}\simeq0.0133$ per unit $N_{\rm eff}$, derived from the $Y_p$ change between $N_{\rm eff}=2.899$ and $3.404$ at fixed $\omega_b h^2$.
- For $N_{\rm eff}\simeq3.044$, the local slope $\,\partial({\rm D/H}\times10^5)/\partial(\omega_b h^2)\simeq-180\,$ near $\omega_b h^2\simeq0.0224$, corresponding to $\partial\ln({\rm D/H})/\partial\ln(\omega_b h^2)\simeq-1.65$.

The Schramm-style plot overlaying the scan curves with observational bands was not generated in this run.

### BBN-inferred $\omega_b h^2$ vs. Planck 2018 across $N_{\rm eff}$
We fit $\omega_b h^2$ from the scan curves using deuterium (with helium optionally included), and compared to the Planck 2018 benchmark $\omega_b h^2=0.02237\pm0.00015$.

- $N_{\rm eff}=2.899$ ($\Delta N_{\rm eff}=-0.144$): $\omega_b h^2=0.02156^{+0.00034}_{-0.00033}$, $\chi^2_{\min}=0.044$, $2.16\,\sigma$ below Planck.
- $N_{\rm eff}=3.000$ ($\Delta N_{\rm eff}=-0.044$): $\omega_b h^2=0.02174\pm0.00033$, $\chi^2_{\min}=0.048$, $1.73\,\sigma$ below Planck.
- $N_{\rm eff}=3.044$ (Standard Model): $\omega_b h^2=0.02183\pm0.00033$, $\chi^2_{\min}=0.161$, $1.49\,\sigma$ below Planck.
- $N_{\rm eff}\simeq3.404$ ($\Delta N_{\rm eff}=0.356$): $\omega_b h^2=0.02243^{+0.00037}_{-0.00032}$, $\chi^2_{\min}=3.45$, $0.14\,\sigma$ from Planck (consistent).

Table: BBN $\omega_b h^2$ fits vs. Planck 2018

| $N_{\rm eff}$ (–) | $\omega_b h^2$ (–) | $1\sigma$ error (–) | $\chi^2_{\min}$ (–) | Offset vs. Planck (–) |
|---|---|---|---|---|
| $2.899$ | $0.02156$ | $^{+0.00034}_{-0.00033}$ | $0.044$ | $-2.16\,\sigma$ |
| $3.000$ | $0.02174$ | $\pm0.00033$ | $0.048$ | $-1.73\,\sigma$ |
| $3.044$ | $0.02183$ | $\pm0.00033$ | $0.161$ | $-1.49\,\sigma$ |
| $3.404$ | $0.02243$ | $^{+0.00037}_{-0.00032}$ | $3.45$ | $+0.14\,\sigma$ |

The D/H-driven ridge in $(\omega_b h^2,N_{\rm eff})$ rises with $N_{\rm eff}$, with a local slope $\mathrm{d}\omega_b h^2/\mathrm{d}N_{\rm eff}\simeq1.7\times10^{-3}$ near $N_{\rm eff}\in[2.9,3.04]$. A full likelihood surface was not constructed in this pass.

### Quantifying the lithium problem
We evaluated $({\rm Li/H})$ at the BBN best-fit and at the Planck $\omega_b h^2$, and compared to the adopted Spite plateau $({\rm Li/H})=(1.6\pm0.3)\times10^{-10}$ (with a theory error $0.5\times10^{-10}$; not independently verified here).

- $N_{\rm eff}=2.899$:
  - At $\omega_b h^2=0.02156$: $({\rm Li/H})=5.1283\times10^{-10}$, $A({\rm Li})\simeq2.71$ dex; factor $\simeq3.21$ above the plateau; $6.05\,\sigma$.
  - At $\omega_b h^2=0.02237$: $({\rm Li/H})=5.5468\times10^{-10}$, $A({\rm Li})\simeq2.74$ dex; factor $\simeq3.47$; $6.77\,\sigma$.
- $N_{\rm eff}=3.044$:
  - At $\omega_b h^2=0.02183$: $({\rm Li/H})=5.1951\times10^{-10}$, $A({\rm Li})\simeq2.72$ dex; factor $\simeq3.25$; $6.17\,\sigma$.
  - At $\omega_b h^2=0.02237$: $({\rm Li/H})=5.4708\times10^{-10}$, $A({\rm Li})\simeq2.74$ dex; factor $\simeq3.42$; $6.64\,\sigma$.
- $N_{\rm eff}\simeq3.404$:
  - At $\omega_b h^2=0.02243$: $({\rm Li/H})=5.3252\times10^{-10}$, $A({\rm Li})\simeq2.73$ dex; factor $\simeq3.33$; $6.39\,\sigma$.
  - At $\omega_b h^2=0.02237$: $({\rm Li/H})=5.2857\times10^{-10}$, $A({\rm Li})\simeq2.72$ dex; factor $\simeq3.30$; $6.32\,\sigma$.

The lithium excess is stable at the $\simeq0.51\text{–}0.54$ dex level across these $N_{\rm eff}$ and $\omega_b h^2$ choices.

## Discussion
These results reinforce the post-Planck concordance picture for deuterium and helium-4 under Standard Model assumptions. At $N_{\rm eff}=3.044$, D/H-based BBN fits prefer $\omega_b h^2$ about $1.5\,\sigma$ below the Planck value, while at $N_{\rm eff}\simeq3.404$ they align within $0.14\,\sigma$. This trend follows the expected $Y_p$ sensitivity to $N_{\rm eff}$ and the compensating shift in $\omega_b h^2$ required by D/H as the expansion rate changes. The local sensitivities we estimate, $\partial Y_p/\partial N_{\rm eff}\simeq0.0133$ and $\partial\ln({\rm D/H})/\partial\ln(\omega_b h^2)\simeq-1.65$, are consistent with the qualitative emphasis in Fields et al. (arXiv:1912.01132).

Planck 2018 (arXiv:1807.06209) sets the benchmark for $\omega_b h^2$ and $N_{\rm eff}$ precision, and our fits are broadly consistent with that standard. The mild BBN–CMB offset at $N_{\rm eff}=3.044$ may reflect adopted nuclear-rate choices or the specific observational anchors for D/H and $Y_p$ encoded in the tool; those anchors were not independently verified in this run. The $(\omega_b h^2,N_{\rm eff})$ degeneracy ridge is only sparsely sampled here; a full surface is needed to fully quantify joint constraints and compare to CMB contours.

The lithium problem remains robust. Predicted $({\rm Li/H})\simeq(5.2\text{–}5.6)\times10^{-10}$ implies $A({\rm Li})\simeq2.72\text{–}2.74$ dex, about a factor $3.2\text{–}3.5$ above the halo plateau. This factor persists across $N_{\rm eff}$ and $\omega_b h^2$, echoing the long-standing discrepancy highlighted in the literature. Our pulls use a tool-adopted Spite plateau benchmark that was not independently verified here, but the factor-level discrepancy is insensitive to small changes in the anchor.

Dead ends and omissions:
- The Schramm-style overlay of scan curves and observational bands was planned but not produced, limiting visual validation of the baryometer trends.
- A broader $N_{\rm eff}$ grid for the $(\omega_b h^2,N_{\rm eff})$ ridge was partially mapped (three to four points) but not completed into a ridge CSV or 2D likelihood.
- Sensitivity to nuclear-rate choices, notably ${\rm d}(p,\gamma){}^3{\rm He}$, was not explored; such choices can shift D/H-based fits.
- The neutron lifetime was fixed at $\tau_n=878.4\,\mathrm{s}$; impacts of $\tau_n$ variations were not assessed, and the adopted value differs from current PDG averages.
- Literature text extraction and .bib entries for arXiv:1912.01132 and arXiv:1807.06209 were blocked by tool-budget and retrieval issues; only figures were extracted.

[[FIGURE 12]]
Figure 12. Planck 2018 constraints on base-$\Lambda$CDM parameters across TT/TE/EE combinations, illustrating the precision benchmark for $\omega_b h^2$ used in BBN concordance tests [arXiv:1807.06209].

## Limitations
- Observational anchors for $Y_p$, $({\rm D/H})$, and $({\rm Li/H})$ used by the tools were not independently verified in this run; quotations and .bib entries could not be generated due to retrieval limits.
- No Schramm-style plots or finite-difference confirmation plots were generated; only numerical slopes were reported.
- The $(\omega_b h^2,N_{\rm eff})$ degeneracy was sampled at few $N_{\rm eff}$ values; a complete ridge and 2D likelihood were not produced.
- Nuclear-rate and neutron-lifetime sensitivities were not quantified; the fixed $\tau_n=878.4\,\mathrm{s}$ may not reflect current PDG values.
- All computations ran locally; path configurations were environment-specific and may not be portable.

## Open directions
- d-07: Map the full BBN likelihood surface in $(\omega_b h^2,N_{\rm eff})$ to replace fixed-$\eta$ comparisons with a robust BBN-only limit on $\Delta N_{\rm eff}$.
- d-08: Quantify sensitivity of D/H-based fits to nuclear-rate choices, particularly ${\rm d}(p,\gamma){}^3{\rm He}$, and compare to $\tau_n$ variations.
- d-09: Survey the lithium discrepancy across the full $(\eta,N_{\rm eff})$ grid and synthesize recent assessments of nuclear versus astrophysical solutions.
- d-10: Document why $({}^3{\rm He/H})$ is non-constraining by compiling stellar processing uncertainties and comparing to BBN prediction precision.
- d-11: Verify the observational error budgets for D/H and $Y_p$ within the tool and align them with literature datasets to solidify fit inputs.
