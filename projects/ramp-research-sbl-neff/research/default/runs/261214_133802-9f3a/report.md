# Short-baseline eV sterile neutrinos versus cosmological $N_{\rm eff}$ and BBN: emulator re-check with contrasting mixing points

## Abstract
Short-baseline anomalies interpreted as an eV-scale sterile neutrino with $\Delta m^2_{41} \approx 1.3$ eV$^2$ and $\sin^2 2\theta \approx 0.42$ were re-tested against cosmology with the sterile-neutrino to BBN and X-ray bridge emulator. In standard Dodelson-Widrow production (no lepton asymmetry, no secret interactions) the BEST-motivated point at $m_s = 1.14$ eV fully thermalizes to $\Delta N_{\rm eff} = 1.0$ ($N_{\rm eff} = 4.044$), excluded at $6.2\sigma$ versus Planck 2018 and at $\Delta \chi^2_{\rm BBN} = 23.1$, and overcloses the relic density by a factor of 244. A contrasting grid at the same mass shows a sharp threshold between $\sin^2 2\theta = 10^{-3}$ and $10^{-2}$, and a keV dark-matter contrast at $m_s = 7.1$ keV is separated by nine orders of magnitude in mixing. New literature hardening and a consolidated report were blocked when the tool budget was exhausted.

## Background
The literature defines two distinct sterile-neutrino parameter spaces that are often conflated. Short-baseline anomalies from LSND, MiniBooNE, reactor rate deficits and the gallium anomaly seen by GALLEX, SAGE and BEST have been interpreted as oscillations driven by an eV-scale sterile neutrino with $\Delta m^2_{41} \sim 0.5$ to $2$ eV$^2$ and $\sin^2 2\theta \sim 0.01$ to $0.4$.

Cosmology strongly constrains a fully thermalized eV sterile neutrino. arXiv:1807.06209 (Planck 2018 results VI) provides the baseline LambdaCDM constraint $N_{\rm eff} = 2.99 \pm 0.17$ (where $N_{\rm eff}$ is the effective number of relativistic species, with Standard Model expectation $N_{\rm eff} = 3.044$) and $\sum m_\nu < 0.12$ eV, which is used to exclude $\Delta N_{\rm eff} \sim 1$ (where $\Delta N_{\rm eff}$ is the extra contribution from the sterile). Big Bang nucleosynthesis (BBN, the formation of light elements in the first minutes) limits extra radiation through the helium-4 mass fraction $Y_p$ and deuterium to hydrogen ratio $D/H$.

Reconciliation would require non-standard cosmology such as low reheating temperature $T_{\rm RH}$, secret self-interactions with coupling $G_X$, or large lepton asymmetry $L \sim 10^{-2}$, or that the short-baseline signal is not due to a light thermal sterile.

Separately, keV-scale sterile neutrino dark matter motivated by the claimed 3.5 keV X-ray line is distinct from the eV anomaly. arXiv:1402.2307 (Bulbul et al., detection of an unidentified emission line in stacked X-ray spectra of galaxy clusters) claims a line interpreted as decay of a $m_s \sim 7.1$ keV sterile neutrino, defining a keV mass and X-ray flux parameter space. arXiv:1402.4119 (Boyarsky et al., unidentified line in Andromeda and Perseus) provides an independent 3.5 keV claim that together with arXiv:1402.2307 sets mixing-angle versus mass constraints from X-ray flux that contrast with eV mixing angles.

## Results

### Standard thermalization at the BEST-motivated eV point is excluded by Planck and BBN
The emulator was run for the BEST-motivated short-baseline best fit at $m_s = 1.14$ eV ($\Delta m^2_{41} = 1.3$ eV$^2$) and $\sin^2 2\theta = 0.42$ assuming Dodelson-Widrow production (collisional production with zero lepton asymmetry and no secret interactions). The point fully thermalizes to $\Delta N_{\rm eff} = 1.0$, giving $N_{\rm eff} = 4.044$ compared to the Standard Model $N_{\rm eff} = 3.044$.

This is $6.2\sigma$ high versus Planck 2018 $N_{\rm eff} = 2.99 \pm 0.17$ (TT,TE,EE+lowE+lensing+BAO), where $1\sigma = 0.17$. The Planck 95% limit corresponds to $\Delta N_{\rm eff} < 0.28$ ($N_{\rm eff} < 3.30$), so a suppression factor greater than $3.6$ (computed as $1.0/0.28$) would be required to reconcile the point. For a future CMB-S4 uncertainty of $\sigma = 0.03$ the tension would be $33\sigma$.

BBN predictions from the PRyMordial-calibrated fit are $Y_p = 0.2596$ versus observed $Y_p = 0.2449 \pm 0.004$ and $D/H = 2.78 \times 10^{-5}$ versus observed $D/H = 2.547 \pm 0.025 \times 10^{-5}$, with $\Delta \chi^2_{\rm BBN} = 23.1$ relative to the Standard Model. The 95% exclusion threshold is $\Delta \chi^2 > 3.84$, so the point is excluded. The relic density is $\Omega_s h^2 = 29.3$ (where $\Omega_s h^2$ is the sterile contribution to the critical density) versus observed dark matter $\Omega_{\rm DM} h^2 = 0.12 \pm 0.001$, a factor of 244 overclosure. These numbers were reproduced in multiple emulator calls and saved to three-point grids, but the quantitative exclusion itself is not independently verified beyond the emulator and relies on the emulator's BBN mapping.

### Contrasting mixing points locate a sharp Dodelson-Widrow thermalization threshold
To test dependence on mixing, the same mass $m_s = 1.14$ eV was rerun at lower $\sin^2 2\theta$ in a single grid call that produced three points. The results show saturation at large mixing and a steep drop at small mixing.

| $m_s$ (eV) | $\sin^2 2\theta$ | $\Delta N_{\rm eff}$ | $N_{\rm eff}$ | $Y_p$ | $D/H$ ($\times 10^{-5}$) | $\Omega_s h^2$ | $\Delta \chi^2_{\rm BBN}$ | BBN status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $1.14$ | $0.42$ | $1.0$ | $4.044$ | $0.2596$ | $2.78$ | $29.3$ | $23.1$ | excluded |
| $1.14$ | $0.01$ | $1.0$ | $4.044$ | $0.2596$ | $2.78$ | $0.70$ | $23.1$ | excluded |
| $1.14$ | $0.001$ | $0.40$ | $3.44$ | $0.2521$ | $2.58$ | $0.07$ | $0.62$ | allowed |

An additional point at $m_s = 1.0$ eV and $\sin^2 2\theta = 10^{-4}$ gives $\Delta N_{\rm eff} = 0.04$ ($N_{\rm eff} = 3.08$) and $\Delta \chi^2_{\rm BBN} = -0.46$, which is allowed and slightly preferred over the Standard Model. The point at $\sin^2 2\theta = 10^{-3}$ is BBN-allowed ($\Delta \chi^2 = 0.62$) but still $2.7\sigma$ high versus Planck. The threshold between full thermalization and suppression therefore lies between $\sin^2 2\theta = 10^{-3}$ and $10^{-2}$ for eV masses in this implementation. The three-point grids were saved as CSV files in the run directory for reproducibility.

### Grid scans quantify how much of the eV parameter space is excluded
A 49-point product grid over $m_s = 0.1$ to $10$ eV and $\sin^2 2\theta = 10^{-4}$ to $1$ was examined from prior runs. In that grid $37$ of $49$ points are BBN-excluded ($\Delta \chi^2 > 3.84$) and $36$ of $49$ overclose ($\Omega_s h^2 > 0.12$). At $\sin^2 2\theta \ge 0.01$ all eV masses saturate at $\Delta N_{\rm eff} = 1.0$, while at $\sin^2 2\theta = 10^{-4}$ the contribution is $\Delta N_{\rm eff} = 0.04$ and allowed. This scan quantifies the statement that only mixing below about $10^{-3}$ remains compatible with BBN and Planck in standard cosmology, far below the BEST-preferred $\sin^2 2\theta \sim 0.4$. The scan statistics are not independently verified and rely on the emulator's interpolation.

Prior artifacts for this scan exist as CSV and NPZ files and as plotted contours. The BBN versus $N_{\rm eff}$ impact plot and the exclusion plane overlay were not regenerated in this wave due to tool budget exhaustion, but prior versions remain available.

[[FIGURE 1]]
Figure 1. BBN $Y_p$ and $D/H$ versus $N_{\rm eff}$ showing the shift for $\Delta N_{\rm eff} = 1.0$ relative to observed $Y_p = 0.2449 \pm 0.004$ and $D/H = 2.547 \pm 0.025 \times 10^{-5}$ (prior artifact bbn_vs_neff.png).

[[FIGURE 2]]
Figure 2. Exclusion contours in the $m_s$ versus $\sin^2 2\theta$ plane from BBN and Planck $N_{\rm eff}$, with the short-baseline allowed region overlaid (prior artifact exclusion_scan_DW_e46f52.png).

### keV dark-matter X-ray line is separated by nine orders of magnitude in mixing
The X-ray line predictor was run for a keV dark-matter contrast at $m_s = 7.1$ keV and $\sin^2 2\theta = 7 \times 10^{-11}$ and for the eV anomaly point at $m_s = 1.14$ eV and $\sin^2 2\theta = 0.42$. Photon energy from radiative decay is $E_\gamma = m_s/2$.

For $m_s = 7.1$ keV the prediction is $E_\gamma = 3.55$ keV, decay rate $\Gamma = 1.7 \times 10^{-28}$ s$^{-1}$ and lifetime $\tau = 5.8 \times 10^{27}$ s. Predicted fluxes are $3.28$ ph s$^{-1}$ cm$^{-2}$ for the Milky Way center, $4.8 \times 10^{-4}$ ph s$^{-1}$ cm$^{-2}$ for M31, $2.8 \times 10^{-5}$ ph s$^{-1}$ cm$^{-2}$ for Coma and $2.5 \times 10^{-5}$ ph s$^{-1}$ cm$^{-2}$ for Perseus. This point is excluded by NuSTAR M31 and XMM blank-sky limits in the emulator's built-in constraints.

For $m_s = 1.14$ eV the prediction is $E_\gamma = 0.00057$ keV, $\Gamma = 1.1 \times 10^{-37}$ s$^{-1}$ and $\tau = 9.1 \times 10^{36}$ s, with fluxes $1.3 \times 10^{-5}$ ph s$^{-1}$ cm$^{-2}$ for the Milky Way center and $1.9 \times 10^{-9}$ ph s$^{-1}$ cm$^{-2}$ for M31. The mixing differs by nine orders of magnitude, demonstrating that the keV dark-matter interpretation of the 3.5 keV line and the eV short-baseline anomaly occupy disjoint parameter spaces. The X-ray tool is not valid for eV masses as an X-ray line, and the eV run is shown only as a contrast.

### Sanity anchors and emulator validity
The emulator's sanity anchors were validated as Standard Model $N_{\rm eff} = 3.044$, Planck $N_{\rm eff} = 2.99 \pm 0.17$, $Y_p = 0.2449 \pm 0.004$ (Aver et al.) and $D/H = 2.547 \pm 0.025 \times 10^{-5}$ (Cooke et al.). The BBN fit is stated valid for $N_{\rm eff} = 2.044$ to $6.044$, baryon density $\omega_b h^2 = 0.019$ to $0.0257$, neutron lifetime $\tau_n = 866.4$ to $890.4$ s and sterile mass $m_s \lesssim 100$ keV, with exclusion at $\Delta \chi^2 > 3.84$. All computations in this run executed locally or on the hosted sterile-neutrino server; no high-performance computing facility call was made.

## Discussion
The updated emulator checks reinforce the long-standing tension: a fully thermalized eV sterile neutrino that explains the gallium and reactor anomalies predicts $\Delta N_{\rm eff} = 1.0$, which is inconsistent with Planck $N_{\rm eff} = 2.99 \pm 0.17$ at $6.2\sigma$ and with BBN $Y_p$ and $D/H$ at $\Delta \chi^2 = 23.1$. This agrees with the Planck 2018 baseline in arXiv:1807.06209 that no extension to LambdaCDM is preferred and that $\Delta N_{\rm eff} \sim 1$ is disfavored.

The contrasting points add nuance. Mixing of $\sin^2 2\theta = 0.01$ still saturates at $\Delta N_{\rm eff} = 1.0$, so lowering mixing by a factor of 40 from the BEST best fit does not help. Only at $\sin^2 2\theta = 10^{-3}$ does $\Delta N_{\rm eff}$ drop to $0.40$, and at $10^{-4}$ to $0.04$. This locates the Dodelson-Widrow thermalization threshold between $10^{-3}$ and $10^{-2}$ for eV masses, consistent with the grid statistics that most of the $0.1$ to $10$ eV plane is excluded in standard cosmology.

The keV versus eV comparison clarifies a common confusion. The 3.5 keV line claims in arXiv:1402.2307 and arXiv:1402.4119 correspond to $m_s = 7.1$ keV and $\sin^2 2\theta \sim 10^{-11}$, with $E_\gamma = 3.55$ keV and $\Gamma \sim 10^{-28}$ s$^{-1}$. The eV anomaly point has $E_\gamma \sim 10^{-3}$ keV and $\Gamma \sim 10^{-37}$ s$^{-1}$, nine orders of magnitude smaller in mixing and not an X-ray signal. The two claims are therefore distinct and must be constrained separately.

Two lines of evidence remain thin. The short-baseline anomaly status was intended to be hardened with a new 2024 to 2025 citation such as STEREO final 119-day, PROSPECT plus STEREO combined, or MicroBooNE June 2024 combined liquid-argon time projection chamber appearance exclusion at 95% confidence level, with verbatim quotes and a published figure. Web searches for those papers timed out or returned only snippets, and the tool budget was exhausted after the emulator calls, so no new citation or figure was added. The non-standard loophole quantification was intended to provide per-mechanism thresholds for large lepton asymmetry $L \sim 10^{-2}$, secret self-interactions $G_X$ and low reheating $T_{\rm RH} \ll 100$ MeV required to suppress $\Delta N_{\rm eff} = 1.0$ to $<0.28$, with independent BBN and cosmic microwave background free-streaming constraints. Searches for those papers also timed out, figure extraction for arXiv:1406.3208 failed because no HTML rendering with extractable figures was available, and the emulator does not support $L$ or $G_X$ directly, so only the required suppression factor $>3.6$ could be quantified analytically.

## Limitations
What could not be established is dominated by tool budget and blocked directions. Directions to harden the two weakest claims and to write an updated report integrating corrected findings were blocked after the emulator calls consumed the budget. No new short-baseline paper was fetched with verbatim quotes, and no references file with five or more entries was created in the requested output directory, which remained empty. No new BBN versus $N_{\rm eff}$ contour or exclusion plane overlay with the short-baseline allowed region was generated in this wave; only prior artifacts in earlier run directories remain. No per-loophole quantitative thresholds for $L$, $G_X$ or $T_{\rm RH}$ were cited, and no published figure with arXiv identifier and figure-number attribution was extracted. The contested numerical findings rely on the emulator's Dodelson-Widrow mapping and have not been independently verified with a full Boltzmann solver or with external BBN codes.

## Open directions
- Quantify the minimum lepton asymmetry $L$ or secret-interaction coupling $G_X$ needed to suppress $\Delta N_{\rm eff}$ from $1.0$ to $<0.28$ for $m_s = 1.14$ eV and $\sin^2 2\theta = 0.42$ and test it against BBN $Y_p$/$D/H$ and CMB free-streaming limits.
- Fetch and cite a 2024 to 2025 short-baseline result (STEREO final, PROSPECT plus STEREO, or MicroBooNE combined) with verbatim quotes and a published figure to update the gallium versus null tension and global $3+1$ goodness-of-fit.
- Regenerate the BBN $Y_p$/$D/H$ versus $\Delta N_{\rm eff}$ contours and the $m_s$ versus $\sin^2 2\theta$ exclusion plane with the short-baseline allowed region overlaid using the existing grids and prior scan files.
- Perform an updated global fit that includes the revised gallium cross section and recent reactor flux re-evaluations to determine whether any mixing below the thermalization threshold remains compatible with both gallium and cosmology.
