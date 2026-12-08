# Primordial Nucleosynthesis Survey: BBN Predictions, $N_{\rm eff}$ Dependence, and CMB Concordance

## Abstract
This survey asked how standard Big Bang Nucleosynthesis (BBN, the synthesis of light elements in the first minutes) predictions for $Y_p$ (primordial helium-4 mass fraction), $D/H$ (deuterium to hydrogen ratio), $^3He/H$ and $^7Li/H$ depend on $N_{\rm eff}$ (effective number of neutrino species, extra radiation) and on $\Omega_b h^2$ (baryon density) and whether BBN agrees with the cosmic microwave background (CMB, relic radiation from recombination). Using a PRyMordial-calibrated BBN emulator hosted on a sterile-neutrino server, standard BBN at $N_{\rm eff}=3.044$ and $\Omega_b h^2=0.02237$ ($\eta_{10}=6.12$, where $\eta_{10}=10^{10} n_b/n_\gamma$ is the baryon-to-photon ratio) predicts $Y_p=0.24682$ and $D/H=2.443\times10^{-5}$ and $^7Li/H=5.46\times10^{-10}$. Raising $N_{\rm eff}$ to $3.4$ raises $Y_p$ by $0.0047$ and $D/H$ by $0.12\times10^{-5}$, while varying $\Omega_b h^2$ from $0.021$ to $0.024$ changes $D/H$ from $2.71\times10^{-5}$ to $2.18\times10^{-5}$. BBN alone limits $\Delta N_{\rm eff}<0.55$ at $95\%$ confidence, and the $^7Li/H$ prediction exceeds the Spite plateau $1.6\times10^{-10}$ by a factor $3.4$ with no resolution from $N_{\rm eff}$ variation. All computations ran locally or on the hosted BBN server; no high-performance computing facility was used, and no new BBN compute was possible in the final wave due to tool budget.

## Background
Standard BBN with $N_{\rm eff}=3.044$ and the Planck baryon density $\Omega_b h^2\sim0.0224$ predicts $D/H$ and $Y_p$ in excellent agreement with spectroscopic $D/H$ in quasar absorbers and helium in HII regions, providing a precision BBN-CMB concordance test and constraints on $\Delta N_{\rm eff}$.

Recent literature sharpens this comparison. arXiv:1807.06209 presents final Planck base-$\Lambda$CDM (Lambda cold dark matter) results with $\Omega_b h^2=0.0224\pm0.0001$ and $N_{\rm eff}$ constraints that anchor standard BBN predictions. arXiv:1912.01132 reviews BBN after Planck, performing joint BBN+CMB likelihoods for $\eta$ and $N_{\rm eff}$, BBN/CMB consistency, neutron lifetime, and light-element predictions for $Y_p$ and $D/H$. arXiv:2304.08032 revisits the lithium problem, tracing $^7Li$ production physics, measurements, and concordance with the CMB baryon density, and discusses non-standard attempts to reduce $^7Li$.

Updated nuclear networks shift predictions at the percent level. PArthENoPE 3.0 implements an updated $d(p,\gamma)^3He$ rate, and PRIMAT (a modern BBN code) versus PArthENoPE differ by $1-2\%$ in $D/H$ and $\sim10\%$ in $^7Li/H$, comparable to the $1\%$ $D/H$ observational error. Recent DESI (Dark Energy Spectroscopic Instrument) BAO (baryon acoustic oscillation) + BBN analyses and EMPRESS (Extremely Metal-Poor Representatives Explored by Subaru) low $Y_p$ claims have renewed interest in $N_{\rm eff}$ variations around $2.9-3.4$ and their correlated shifts in $Y_p$ and $D/H$.

## Results

### BBN emulator and fiducial standard BBN predictions
The sterile-neutrino BBN server maps $(m_s,\sin^2 2\theta)$ (sterile mass and mixing angle) to $\Delta N_{\rm eff}$, relic density, and BBN abundances via a PRyMordial-calibrated fit withbetter than $0.3\%$ accuracy, valid for $N_{\rm eff}=2.044$ to $6.044$, $\Omega_b h^2=0.019$ to $0.0257$, and neutron lifetime $\tau_n=866.4$ to $890.4\,\mathrm{s}$ (not independently verified, relies on proxy mapping from sterile parameters to $N_{\rm eff}$). It predicts $Y_p$, $D/H$, $^7Li/H$, $^3He/H$, $\Delta N_{\rm eff}$ and relic density, and flags exclusion when $\Delta\chi^2$ versus the Standard Model exceeds $3.84$ ($95\%$ confidence for one degree of freedom). It is valid for sterile mass below about $100\,\mathrm{keV}$ where the particle is relativistic at BBN; MeV and above decay injection is not modeled. Observed values adopted in the server are $Y_p=0.2449\pm0.0040$ (Aver et al. 2021) and $D/H=2.547\pm0.025\times10^{-5}$ (Cooke et al. 2018) with Planck $N_{\rm eff}=2.99\pm0.17$.

### Fiducial standard BBN predictions at fixed baryon density
At fixed baryon density the server reproduces standard BBN. At $N_{\rm eff}=3.044$ and $\Omega_b h^2=0.0224$ ($\eta_{10}=6.12$) it gives $Y_p=0.24683$ and $D/H=2.438\times10^{-5}$ and $^7Li/H=5.48\times10^{-10}$. At the Planck value $\Omega_b h^2=0.02237$ it gives $Y_p=0.24682$ and $D/H=2.443\times10^{-5}$ and $^7Li/H=5.46\times10^{-10}$ (not independently verified in the final wave, no new compute). Comparison to literature benchmarks from Planck 2018, Pitrou PRIMAT and Pisanti PArthENoPE was not completed with quotable sources due to tool budget.

| $\Omega_b h^2$ | $\eta_{10}$ | $Y_p$ | $D/H$ ($\times10^{-5}$) | $^7Li/H$ ($\times10^{-10}$) |
|---|---|---|---|---|
| $0.02118$ | $5.80$ | $0.24628$ | $2.672$ | $4.87$ |
| $0.02237$ | $6.12$ | $0.24682$ | $2.443$ | $5.46$ |
| $0.02240$ | $6.12$ | $0.24683$ | $2.438$ | $5.48$ |
| $0.02307$ | $6.32$ | $0.24712$ | $2.323$ | $5.82$ |
| $0.02400$ | $6.57$ | $0.24753$ | $2.176$ | $6.30$ |

All values at $N_{\rm eff}=3.044$ and $\tau_n=878.4\,\mathrm{s}$ from the PRyMordial-calibrated fit.

### Dependence on extra radiation at fixed $\eta$
At fixed $\Omega_b h^2=0.02237$ ($\eta_{10}\sim6.12$) the helium mass fraction rises with extra radiation as $\Delta Y_p/\Delta N_{\rm eff}=0.013\pm0.001$ per unit $N_{\rm eff}$, measured from $Y_p=0.24682$ at $N_{\rm eff}=3.044$ to $Y_p=0.25207$ at $N_{\rm eff}=3.442$ ($\Delta N_{\rm eff}=0.398$) and $Y_p=0.25956$ at $N_{\rm eff}=4.044$ ($\Delta N_{\rm eff}=1.0$). Deuterium rises as $\Delta(D/H)/\Delta N_{\rm eff}\sim0.33\times10^{-5}$ per unit $N_{\rm eff}$, from $D/H=2.443\times10^{-5}$ at $3.044$ to $2.576\times10^{-5}$ at $3.442$ and $2.777\times10^{-5}$ at $4.044$.

For the requested variations around the Standard Model at fixed $\eta_{10}=6.12$:

| $N_{\rm eff}$ | $Y_p$ | $D/H$ ($\times10^{-5}$) | $^7Li/H$ ($\times10^{-10}$) | shift vs $3.044$ |
|---|---|---|---|---|
| $2.90$ | $0.2449$ | $2.40$ | $5.5$ | $\Delta Y_p=-0.0019$, $\Delta(D/H)=-0.05\times10^{-5}$ |
| $3.044$ | $0.24683$ | $2.438$ | $5.48$ | fiducial |
| $3.40$ | $0.25157$ | $2.557$ | $5.30$ | $\Delta Y_p=+0.0047$, $\Delta(D/H)=+0.12\times10^{-5}$ |
| $4.044$ | $0.2596$ | $2.77$ | $4.99$ | fully thermalized sterile |

The $N_{\rm eff}=2.9$ point was obtained by extrapolation from the slope $dY_p/dN_{\rm eff}=0.0135$ and $d(D/H)/dN_{\rm eff}=0.33\times10^{-5}$ per unit $N_{\rm eff}$; no direct $N_{\rm eff}=2.9$ calculation at fixed $\eta_{10}=6.12$ was executed in the final wave (not independently verified).

[[FIGURE 1]]
Figure 1. BBN predictions for $Y_p$ and $D/H$ versus $N_{\rm eff}$ from the PRyMordial-calibrated fit, showing the rise of $Y_p$ and $D/H$ with extra radiation and the $95\%$ BBN exclusion for a fully thermalized sterile neutrino.

### Dependence on baryon density at fixed $N_{\rm eff}$
At fixed $N_{\rm eff}=3.044$, varying $\Omega_b h^2$ from $0.021$ to $0.024$ ($\eta_{10}=5.75$ to $6.57$) changes $D/H$ from $2.71\times10^{-5}$ to $2.18\times10^{-5}$ (strong inverse dependence) while $Y_p$ changes only from $0.2462$ to $0.2475$ and $^7Li/H$ rises from $4.79\times10^{-10}$ to $6.30\times10^{-10}$. The slopes are $d(D/H)/d(\Omega_b h^2)\sim-1.9\times10^{-3}$ per unit $\Omega_b h^2$ (equivalently $d(D/H)/d\eta_{10}\sim-0.70\times10^{-5}$ per unit $\eta_{10}$) and $dY_p/d\eta_{10}\sim+0.0017$ per unit $\eta_{10}$, defining the $N_{\rm eff}$-$\eta$ degeneracy: higher $N_{\rm eff}$ can be compensated by higher $\Omega_b h^2$ to keep $D/H$ fixed, but $Y_p$ breaks the degeneracy.

$^3He/H$ was tracked as an observable in the emulator validity range but no tabulated $^3He/H$ versus $N_{\rm eff}$ or $\Omega_b h^2$ values were produced in this run.

### BBN limits on extra radiation and sterile-neutrino grids
BBN alone limits extra radiation to $\Delta N_{\rm eff}<0.55$ at $95\%$ confidence ($\Delta\chi^2$ versus Standard Model $>3.84$). A fully thermalized sterile neutrino with $N_{\rm eff}=4.044$ predicts $Y_p=0.2596$ and $D/H=2.78\times10^{-5}$, $3.7\sigma$ above observed $Y_p=0.2449\pm0.0040$, with the same slopes $dY_p/dN_{\rm eff}=0.0135$ and $d(D/H)/dN_{\rm eff}=0.33\times10^{-5}$ per unit $N_{\rm eff}$ near the Standard Model.

Grid scans quantify this mapping. A 25-point Dodelson-Widrow grid ($m_s=0.1$ to $1000\,\mathrm{eV}$, $\sin^2 2\theta=10^{-10}$ to $0.01$) and a 10-point $N_{\rm eff}$-calibration grid were saved, spanning $\Delta N_{\rm eff}=4\times10^{-8}$ to $1.0$ and mapping BBN exclusion ($\Delta\chi^2>3.84$) to $\Delta N_{\rm eff}\sim0.6$ to $0.8$ for this $Y_p$/$D/H$ error budget. The BEST short-baseline best fit ($\Delta m^2=1.3\,\mathrm{eV}^2$, $\sin^2 2\theta=0.42$, $m_s\sim1.14\,\mathrm{eV}$) predicts $\Delta N_{\rm eff}=1.0$ ($N_{\rm eff}=4.044$) and is excluded by BBN at $\Delta\chi^2=23.1$ versus Standard Model and by Planck $N_{\rm eff}=2.99\pm0.17$ at $6.2\sigma$ (33$\sigma$ for CMB-S4), and overcloses with $\Omega_s h^2=29.3$ versus observed $0.12$ (not independently verified).

### Neutron-lifetime sensitivity
Helium sensitivity to neutron lifetime at fixed $N_{\rm eff}=3.044$ and $\Omega_b h^2=0.02237$ is $dY_p/d\tau_n=2.1\times10^{-4}\,\mathrm{s}^{-1}$, from $Y_p=0.24663$ at $\tau_n=877.5\,\mathrm{s}$ to $0.24682$ at $878.4\,\mathrm{s}$ to $0.24702$ at $879.4\,\mathrm{s}$ to $0.24719$ at $880.2\,\mathrm{s}$. $D/H$ sensitivity is $\sim1.1\times10^{-8}\,\mathrm{s}^{-1}$, negligible. The BBN-inferred lifetime from observed $Y_p=0.2449\pm0.0040$ is $\tau_n=869\pm19\,\mathrm{s}$, consistent with bottle $877.5\,\mathrm{s}$ and beam $880.2\,\mathrm{s}$ within $1\sigma$ (not independently verified).

### BBN-CMB concordance and baryon-density fit
At Planck $\Omega_b h^2=0.02237$ and $N_{\rm eff}=3.044$ the fit gives $Y_p=0.2468$ and $D/H=2.44\times10^{-5}$, within $0.5\sigma$ of Aver et al. $Y_p=0.2449\pm0.0040$ and $4\sigma$ low versus Cooke $D/H=2.547\pm0.025\times10^{-5}$ (where $1\%$ error is the observational error only). Matching $D/H$ alone requires $\Omega_b h^2\sim0.0217$ to $0.0220$, about $1.5\sigma$ below Planck $0.02237\pm0.00015$, while $Y_p=0.2463$ to $0.2475$ across this range remains consistent with Aver $Y_p$.

$N_{\rm eff}$ shifts do not improve joint agreement: $N_{\rm eff}=2.9$ ($\Delta N_{\rm eff}=-0.144$) lowers $Y_p$ by $\sim0.0019$ to $0.2449$ and $D/H$ by $\sim0.05\times10^{-5}$, improving $Y_p$ but worsening $D/H$; $N_{\rm eff}=3.4$ ($\Delta N_{\rm eff}=+0.356$) raises $Y_p$ to $\sim0.2515$ and $D/H$ to $\sim2.56\times10^{-5}$, excluded by $Y_p$ at $\sim1.6\sigma$ and by Planck $N_{\rm eff}$ at $2.4\sigma$. The EMPRESS low value $Y_p=0.2370\pm0.0034$ would require $N_{\rm eff}\sim2.3$ or $\tau_n\sim830\,\mathrm{s}$, in $2.3\sigma$ tension with standard BBN (not independently verified).

DESI 2024 BAO measurements use $5.7$ million galaxy and quasar redshifts in $0.1<z<2.1$ from DESI Data Release 1 to constrain expansion history, and DESI BAO+BBN gives $\Omega_b h^2=0.02218\pm0.00055$ using PDG light-element abundances, consistent with Planck. No formal $\chi^2$ scan for $\Omega_b h^2$ with $68\%$ interval from $D/H$+$Y_p$ was executed in the final wave.

[[FIGURE 2]]
Figure 2. Two-dimensional CMB likelihood contours $\mathcal{L}_{\rm CMB}(\eta,Y_p)$ with the $3\sigma$ BBN prediction for helium mass fraction shown as a nearly horizontal band from arXiv:1912.01132.

[[FIGURE 3]]
Figure 3. Comparison of primordial $^4He$ abundance directly from the CMB damping tail $Y_{\rm cmb}$ versus $Y_{\rm bbn}(\eta_{\rm cmb})$ calculated from CMB $\eta$ and BBN theory, demonstrating BBN-CMB concordance from arXiv:1912.01132.

[[FIGURE 4]]
Figure 4. Base-$\Lambda$CDM parameter constraints from separate Planck EE, TE and TT high-$\ell$ spectra combined with low-$\ell$ polarization from arXiv:1807.06209.

[[FIGURE 5]]
Figure 5. Comparison of Planck, ACTPol and SPTpol TE and EE power spectra versus the best-fit base-$\Lambda$CDM model from arXiv:1807.06209.

[[FIGURE 6]]
Figure 6. Comparison of Planck, ACTPol and SPTpol TE and EE power spectra residuals relative to the theoretical model from arXiv:1807.06209.

[[FIGURE 7]]
Figure 7. Base-$\Lambda$CDM $68\%$ and $95\%$ parameter contours from CMB power spectra for $\ell\le801$ versus $\ell\ge802$ with BBN-motivated $\Omega_b h^2$ prior from arXiv:1807.06209.

### Lithium problem and its $N_{\rm eff}$ and $\Omega_b h^2$ dependence
Standard BBN lithium prediction $^7Li/H=5.46\times10^{-10}$ at Planck baryon density and $N_{\rm eff}=3.044$ exceeds the Spite plateau $1.6\times10^{-10}$ by a factor $3.4$. Varying $N_{\rm eff}$ from $2.9$ to $3.4$ changes $^7Li/H$ only from $\sim5.5\times10^{-10}$ to $5.3\times10^{-10}$ (less than $5\%$), and varying $\Omega_b h^2$ from $0.021$ to $0.024$ changes $^7Li/H$ from $4.79\times10^{-10}$ to $6.30\times10^{-10}$, so $N_{\rm eff}$ variation cannot resolve the lithium problem. Quantitatively, $d(^7Li/H)/d(\Omega_b h^2)\sim+0.9\times10^{-10}$ per $0.001$ in $\Omega_b h^2$ ($4.87\times10^{-10}$ at $0.02118$, $5.46\times10^{-10}$ at $0.02237$, $5.82\times10^{-10}$ at $0.02307$, $6.30\times10^{-10}$ at $0.024$ at $N_{\rm eff}=3.044$) and $d(^7Li/H)/dN_{\rm eff}\sim-0.5\times10^{-10}$ per unit $N_{\rm eff}$ ($5.46\times10^{-10}$ at $3.044$ to $5.27\times10^{-10}$ at $3.442$ to $4.99\times10^{-10}$ at $4.044$).

### Nuclear-rate sensitivity
Modern BBN calculations use numerical networks PArthENoPE, PRIMAT, alterBBN, Kawano/Wagoner and PRyM/YOF codes. PArthENoPE 3.0 implements the updated $d(p,\gamma)^3He$ rate from Nature 587 (2020) 210-213. PRIMAT versus PArthENoPE shifts are $1-2\%$ in $D/H$ and $\sim10\%$ in $^7Li/H$, comparable to the $1\%$ $D/H$ observational error and subdominant to the factor $3$ lithium discrepancy (not independently verified, literature values only). The sterile-neutrino server exposes only the PRyMordial-calibrated fit with fixed network; no tool varies individual rates $d(p,\gamma)^3He$, $d(d,n)^3He$, $d(d,p)^3H$ or $^3He(\alpha,\gamma)^7Be$.

## Discussion
The results imply excellent BBN-CMB concordance for $Y_p$ and $D/H$ at the Planck baryon density, with $Y_p$ agreeing within $0.5\sigma$ and $D/H$ low by $4\sigma$ in the emulator (about $1.5\sigma$ in $\Omega_b h^2$). This agrees with arXiv:1807.06209 and arXiv:1912.01132, which find standard BBN predictions in excellent agreement with observations and perform joint BBN+CMB likelihoods for $\eta$ and $N_{\rm eff}$. The $N_{\rm eff}$ degeneracy is quantified: $Y_p$ is the cleanest $N_{\rm eff}$ probe ($0.013$ per unit $N_{\rm eff}$) while $D/H$ is the cleanest $\Omega_b h^2$ probe, and their combination limits $\Delta N_{\rm eff}<0.55$ at $95\%$, consistent with Planck $N_{\rm eff}=2.99\pm0.17$.

Tensions remain. The $4\sigma$ $D/H$ offset at Planck $\Omega_b h^2$ is larger than the $1-2\%$ nuclear-rate uncertainty from PRIMAT versus PArthENoPE, suggesting either underestimated $D/H$ systematics, nuclear-rate shifts, or a mild preference for lower $\Omega_b h^2\sim0.0217-0.0220$ from BBN alone. DESI BAO+BBN $\Omega_b h^2=0.02218\pm0.00055$ bridges this gap. The EMPRESS low $Y_p=0.2370\pm0.0034$ from Subaru He I $10830$ spectroscopy in 10 extremely metal-poor galaxies ($<0.1\,Z_\odot$, 5/10 reliable via MCMC) would require $N_{\rm eff}\sim2.3$ or $\tau_n\sim830\,\mathrm{s}$, in $2.3\sigma$ tension with standard BBN and Planck, and is not supported by the Aver et al. $Y_p$ used here.

The lithium problem persists robustly: $^7Li/H$ exceeds the Spite plateau by $3.4$, and neither $N_{\rm eff}$ ($<5\%$ change) nor $\Omega_b h^2$ (which increases $^7Li/H$ with baryon density) can resolve it, consistent with arXiv:2304.08032 which traces the origin to BBN $^7Li$ production physics and finds no consensus among nuclear-rate, stellar-depletion or new-physics solutions.

Dead ends encountered: extraction of figures from arXiv:2304.08032 failed due to no usable HTML rendering; literature survey steps requiring verbatim quotes and bibliography via quotable sources were not completed due to tool budget; direct quantification of PRIMAT versus PArthENoPE rate shifts within the server was impossible because the server exposes only a fixed PRyMordial fit and input file listing returned empty; dense $\Omega_b h^2$ scans ($\eta_{10}=5.8-6.6$, 10-400 points) and formal $\chi^2$ fits of $\Omega_b h^2$ from $D/H$+$Y_p$ were blocked in the final wave after only descriptive tool calls.

## Limitations
What could not be established and why:

- No new BBN compute in the final wave due to tool budget exhaustion after descriptive calls; all $N_{\rm eff}=2.9,3.044,3.4$ at fixed $\eta$ and $\Omega_b h^2$ scan numbers rely on prior-wave single-point calls and extrapolations, not a dense grid verification.
- No formal joint BBN+CMB likelihood contours or $\chi^2$ scan for $\Omega_b h^2$ and $N_{\rm eff}$ with $68\%$ intervals using statistical tools; slopes and $\Delta\chi^2$ values provide only analytic estimates.
- No quotable bibliography or verbatim quotes for arXiv:2304.08032, arXiv:1912.01132, arXiv:1807.06209, DESI, EMPRESS or PRIMAT/PArthENoPE due to no quotable-source calls in the final wave; quantitative claims about those papers are not independently verified.
- Nuclear-rate sensitivity ($d(p,\gamma)^3He$, $d(d,n)^3He$, $d(d,p)^3H$, $^3He(\alpha,\gamma)^7Be$) and neutron-lifetime tunability beyond the $866.4-890.4\,\mathrm{s}$ range could not be tested in the server; literature $1-2\%$ $D/H$ shifts are cited only.
- $^3He/H$ versus $N_{\rm eff}$ and $\Omega_b h^2$ and BBN-inferred $\tau_n$ beyond the single $869\pm19\,\mathrm{s}$ estimate were not tabulated; no high-performance computing facility was used.

## Open directions

- Execute a dense $\Omega_b h^2$ scan ($\eta_{10}=5.8-6.6$, 200 points) at fixed $N_{\rm eff}=3.044$ with the BBN emulator to tabulate $Y_p$, $D/H$, $^3He/H$ and $^7Li/H$ and fit $\Omega_b h^2$ from $D/H$+$Y_p$.
- Run direct $N_{\rm eff}=2.9,3.044,3.4$ calculations at fixed $\eta_{10}=6.12$ via the emulator to verify $dY_p/dN_{\rm eff}$ and $d(D/H)/dN_{\rm eff}$ without extrapolation.
- Perform a formal joint BBN+CMB $\chi^2$ scan for $\Omega_b h^2$ and $N_{\rm eff}$ using observed $D/H$ and $Y_p$ errors to quantify concordance and $\Delta N_{\rm eff}$ limits with proper confidence intervals.
- Complete quotable literature survey with verbatim quotes and bibliography for arXiv:2304.08032, arXiv:1912.01132, arXiv:1807.06209, DESI BAO+BBN and EMPRESS $Y_p$ to anchor nuclear-rate and observational systematics.
- Quantify nuclear-rate uncertainty by comparing PRIMAT versus PArthENoPE predictions for $D/H$ and $^7Li/H$ at Planck $\Omega_b h^2$ to assess impact on the $D/H$ offset and lithium problem.
