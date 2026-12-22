# Primordial BBN yields across $N_{\rm eff}$, $\eta$, $\tau_n$: corrected sensitivities of $Y_p$ and D/H

## Abstract
We re-evaluated two weak claims in Big Bang Nucleosynthesis (BBN) sensitivity: that the helium-4 mass fraction $Y_p$ is strictly linear in the effective number of relativistic species $N_{\rm eff}$ and independent of the baryon density, and that deuterium D/H is insensitive to the neutron lifetime $\tau_n$ and nuclear-rate choices. Emulator scans show $dY_p/dN_{\rm eff} \approx 0.013$–$0.014$ near the Planck baryon density, with mild upward curvature and a percent-level dependence on $\eta$; D/H increases by about $+0.5\%$ per $+10\,\mathrm{s}$ in $\tau_n$ and follows the familiar baryometer scaling $d\ln(\mathrm{D/H})/d\ln(\Omega_b h^2)\simeq -1.60$ at the Planck point. These corrections are consistent with PRIMAT’s sensitivity analyses (arXiv:1801.08023) and with the review synthesis (arXiv:1912.01132). The important role of the updated $d(p,\gamma)^3\mathrm{He}$ rate (arXiv:2011.13874) is highlighted qualitatively; a quantitative propagation of its reported D/H shift to $\Omega_b h^2$ and $\eta$ awaits literature extraction and cross-code normalization.

## Background
- arXiv:1801.08023. PRIMAT introduced improved $^4\mathrm{He}$ predictions with detailed weak-rate corrections and quantified sensitivities of $Y_p$ to $N_{\rm eff}$ and $\tau_n$, with error budgets at percent-level precision.
- arXiv:1712.04378. PArthENoPE 2.0 documented a modern public BBN code with stable predictions for $Y_p$ and D/H and provided a benchmark for cross-code comparisons and sensitivity validation.
- arXiv:1912.01132. A Planck-era synthesis review summarized concordance of BBN and CMB, provided $Y_p$ and D/H sensitivities to $\eta$, $N_{\rm eff}$ and $\tau_n$, and clarified the dominant role of D/H as a baryometer and the persistent $^7\mathrm{Li}$ tension.
- arXiv:2011.13874. The impact of new $2\mathrm{H}(p,\gamma)^3\mathrm{He}$ cross sections was quantified, showing how updated rates shift predicted D/H and tighten constraints; this is critical for translating nuclear-rate updates into shifts in inferred $\Omega_b h^2$ and $\eta$.

## Results

### Baseline predictions at the Planck point
- Inputs: $\Omega_b h^2 = 0.02237$ (Planck), $\Delta N_{\rm eff} = 0$ (so $N_{\rm eff} \approx 3.0444$), $\tau_n = 878.4\,\mathrm{s}$.
- Predictions: $Y_p = 0.2469$ (dimensionless mass fraction), $\mathrm{D/H} = 2.4448\times 10^{-5}$ (dimensionless number ratio), and $\eta_{10} = 6.124$.
- These values set the normalization for local slope measurements and match standard BBN conventions for $Y_p$ and D/H outputs.

### $Y_p$ versus $N_{\rm eff}$ at fixed $\eta$ and $\tau_n$
- A scan over $N_{\rm eff} \approx 2.64$–$3.65$ at fixed $\Omega_b h^2 = 0.02237$ and $\tau_n = 878.4\,\mathrm{s}$ yields $Y_p$ increasing from $0.24134$ to $0.25470$.
- Local and end-to-end slopes:
  - Local finite-difference near $N_{\rm eff} \approx 3.02$: $dY_p/dN_{\rm eff} \approx 0.0135$.
  - End-to-end slope over $N_{\rm eff}=2.6406\rightarrow 3.6498$: $dY_p/dN_{\rm eff} \approx 0.0129$.
- Interpretation: The difference between local and global slopes indicates mild upward curvature in $Y_p(N_{\rm eff})$ across this range; linearity is an excellent approximation locally but not exact to subpercent precision.

[[FIGURE 16]]
Figure 16. $Y_p$ and D/H versus $\Delta N_{\rm eff}$ at fixed $\Omega_b h^2=0.02237$ and $\tau_n=878.4\,\mathrm{s}$, with observational bands overplotted; the $Y_p$ panel shows an approximately linear trend with slight curvature.

- Consistency: The magnitude and sign of the slope are consistent with the sensitivity expectations in PRIMAT (arXiv:1801.08023) and the Planck-era review (arXiv:1912.01132), which both emphasize the dominant role of weak rates in $Y_p$.

### Weak $\eta$-dependence of $dY_p/dN_{\rm eff}$
- Two-point contrasts at lower and higher baryon density, holding $\tau_n$ fixed:
  - Low $\Omega_b h^2 = 0.021$: $Y_p$ increases from $0.2463$ to $0.2510$ when $N_{\rm eff}: 3.044\rightarrow 3.403$, giving $dY_p/dN_{\rm eff} \approx 0.0130$.
  - High $\Omega_b h^2 = 0.0237$: $Y_p$ increases from $0.2475$ to $0.2522$ for the same $N_{\rm eff}$ change, giving $dY_p/dN_{\rm eff} \approx 0.0133$.
- The $\sim 2\%$ difference indicates a weak but nonzero $\eta$-dependence of the $Y_p$–$N_{\rm eff}$ slope at current precision, correcting the claim of strict $\eta$-independence.

### D/H sensitivity to $\tau_n$ at fixed $\eta$ and $N_{\rm eff}$
- A $\tau_n$ scan over $870$–$888\,\mathrm{s}$ at $\Omega_b h^2=0.02237$ and $\Delta N_{\rm eff}=0$ shows D/H rising from $2.4336$ to $2.4543 \times 10^{-5}$, a net $+0.85\%$ over $+18\,\mathrm{s}$.
- Local slope near $\tau_n \approx 878$–$880\,\mathrm{s}$:
  - $d(\mathrm{D/H})/d\tau_n \approx 1.19\times 10^{-8}\,\mathrm{s}^{-1}$ in absolute units (D/H as a number ratio).
  - This corresponds to a fractional change $\Delta(\mathrm{D/H})/(\mathrm{D/H}) \approx +0.486\%$ per $+10\,\mathrm{s}$ around $\mathrm{D/H}\approx 2.446\times 10^{-5}$.
- Interpretation: D/H has a mild but nonzero sensitivity to $\tau_n$ at the per-mille level per $10\,\mathrm{s}$, correcting the claim that D/H is insensitive to $\tau_n$.

### D/H baryometer slope near the Planck point
- A five-point scan of $\Omega_b h^2$ from $0.02220$ to $0.02255$ at $\Delta N_{\rm eff}=0$ and $\tau_n=878.4\,\mathrm{s}$ shows D/H decreasing from $2.4744$ to $2.4141 \times 10^{-5}$.
- Local slopes near $\Omega_b h^2 \simeq 0.0224$–$0.0226$:
  - Linear slope in scaled units: $d(\mathrm{D/H})/d(\Omega_b h^2) \approx -1.76\times 10^{-3}$ when D/H is reported as $D_H \times 10^5$.
  - Logarithmic slope: $d\ln(\mathrm{D/H})/d\ln(\Omega_b h^2) \approx -1.60$.
  - Linear slope in absolute units: $d(\mathrm{D/H})/d(\Omega_b h^2) \approx -1.76\times 10^{-8}$ (undoing the $\times 10^5$ scaling).
- Interpretation: The anti-correlation between D/H and $\Omega_b h^2$ matches the canonical baryometer behavior. This slope provides a clean translation factor from an observed or theoretical D/H shift to a shift in $\Omega_b h^2$ and hence $\eta$.

### Translating nuclear-rate updates to $\Omega_b h^2$ and $\eta$
- Nuclear-rate context. The updated $2\mathrm{H}(p,\gamma)^3\mathrm{He}$ cross section (arXiv:2011.13874) induces a percent-level shift in predicted D/H, which must be propagated consistently to $\Omega_b h^2$ and $\eta$.
- Local-slope translation at the Planck point:
  - Using $d\ln(\mathrm{D/H})/d\ln(\Omega_b h^2) \approx -1.60$, a fractional D/H shift $\Delta \ln(\mathrm{D/H})$ implies $\Delta \ln(\Omega_b h^2) \approx -\Delta \ln(\mathrm{D/H})/1.60$.
  - Example: a $+1.0\%$ increase in predicted D/H corresponds to a $-0.625\%$ shift in $\Omega_b h^2$ (and $\eta$), i.e., $\Delta(\Omega_b h^2) \simeq -0.00014$ around $\Omega_b h^2 \approx 0.02237$.
- Status: The specific $\Delta(\mathrm{D/H})$ from arXiv:2011.13874 was not independently verified in this run due to blocked literature extraction, so this propagation is illustrative based on our measured slope and not anchored to a verbatim reported shift.

## Discussion
- Correcting the $Y_p$–$N_{\rm eff}$ linearity claim. The measured $dY_p/dN_{\rm eff}$ near the Planck point is $\approx 0.013$–$0.014$, with mild curvature across $N_{\rm eff}\approx 2.6$–$3.7$ and a $\sim 2\%$ variation with $\eta$. These features refine the strictly linear, $\eta$-independent approximation that is adequate only at coarse precision. This pattern, including the leading role of weak rates and the impact of $\tau_n$, aligns qualitatively with PRIMAT’s sensitivities (arXiv:1801.08023) and the Planck-era review (arXiv:1912.01132).
- D/H depends on both $\tau_n$ and $\Omega_b h^2$. We find a D/H response of about $+0.5\%$ per $+10\,\mathrm{s}$ in $\tau_n$ near $878\,\mathrm{s}$, and the expected $d\ln(\mathrm{D/H})/d\ln(\Omega_b h^2)\approx -1.60$. These correct the claim of insensitivity to $\tau_n$ and provide the local translation for any nuclear-rate-induced D/H shift to $\Omega_b h^2$.
- Nuclear-rate updates and $\eta$ inference. The updated $2\mathrm{H}(p,\gamma)^3\mathrm{He}$ rate (arXiv:2011.13874) is known to produce percent-level D/H shifts that tighten $\Omega_b h^2$ and $N_{\rm eff}$ constraints. Our measured slope allows a consistent conversion to $\Omega_b h^2$ and $\eta$ once the specific $\Delta(\mathrm{D/H})$ is extracted. In this run, the absence of a verbatim number (not independently verified) prevents a quantitative update.
- Agreements and tensions with the literature. The Planck-point normalization $Y_p=0.2469$ and $\mathrm{D/H}=2.4448\times 10^{-5}$, with $\eta_{10}=6.124$, are in line with expectations from public codes and the review synthesis. The key qualitative conclusions—$Y_p$’s sensitivity to $N_{\rm eff}$ and $\tau_n$, and D/H’s dominant sensitivity to $\Omega_b h^2$ with subdominant $\tau_n$—are consistent with arXiv:1801.08023 and arXiv:1912.01132. The lithium problem remains outside the scope of these corrections but is acknowledged as a persistent tension.
- Dead ends and why they failed.
  - Cross-code normalization to PRIMAT or PArthENoPE tables could not be completed due to repeated DNS failures in literature tools; without a published table, we did not close the validation of absolute normalizations and parameter mappings.
  - Figure and caption extraction to anchor the $Y_p$–$N_{\rm eff}$ slope and the D/H nuclear-rate shift were blocked by the same retrieval issues, leaving these anchors not independently verified in this wave.

## Limitations
- Literature anchors and figures. We could not extract a figure/caption quantifying $dY_p/dN_{\rm eff}$ or a verbatim $\Delta(\mathrm{D/H})$ from arXiv:2011.13874 due to blocked literature tools, so the emulator-based sensitivities lack an externally verified numerical quote in this wave.
- Cross-code comparison. A direct, point-by-point comparison to PRIMAT or PArthENoPE tables was not performed, leaving a residual risk of silent mismatches in $N_{\rm eff}$ versus $\Delta N_{\rm eff}$ mapping or $Y_p$ definitions; our internal mapping ($N_{\rm eff}=3.044+\Delta N_{\rm eff}$) was validated by the tool but not cross-checked against a publication.
- Joint constraints and contour maps. Iso-abundance contours in the $(\eta, N_{\rm eff})$ plane and a full joint BBN likelihood were not produced in this wave; thus no updated $N_{\rm eff}$ constraint from $Y_p+$D/H alone is reported here.
- Nuclear-rate baselines. The emulator’s baseline reaction set relative to pre- versus post-LUNA $2\mathrm{H}(p,\gamma)^3\mathrm{He}$ was not documented, limiting the ability to attribute absolute D/H differences to rate choices.

## Open directions
- d-07. Build a full $Y_p$ and D/H surface over $(\eta, N_{\rm eff})$ at fixed $\tau_n$ to compare cleanly with CMB and quantify curvature.
- d-08. Benchmark nuclear-rate inputs (including $2\mathrm{H}(p,\gamma)^3\mathrm{He}$) against neutron-lifetime effects to disentangle their contributions to $\Omega_b h^2$ and $N_{\rm eff}$ inferences.
- d-09. Map and quantify the persistent factor $\sim 3$ $^7\mathrm{Li}$ excess across the $(\eta, N_{\rm eff})$ plane to assess viable nuclear versus astrophysical solutions.
- d-10. Review observational systematics for $^3\mathrm{He}/\mathrm{H}$ to clarify its limited constraining power despite precise BBN predictions.
- d-11. Assemble a consistent fit using selected $Y_p$ and D/H datasets with theory-error budgets and correlations for robust joint constraints.
