# Can one value of extra radiation satisfy nucleosynthesis and the CMB and still move $H_0$? A chained test with BBN, sterile-neutrino, CMB, BAO and supernova tools

## Abstract

The question was whether a single amount of extra radiation, $\Delta N_{\rm eff}$ (extra relativistic energy in units of one neutrino species), can satisfy primordial abundances and the CMB while raising the BAO-inferred Hubble constant $H_0$ enough to matter. The run finds that a window exists for generic dark radiation, but it is too small to matter, and a thermalised eV-scale sterile neutrino lies outside it.

- Big Bang nucleosynthesis (BBN) allows $\Delta N_{\rm eff} \lesssim 0.40$ at $2\sigma$ with the baryon density free, and $\lesssim 0.47$ with a Planck baryon-density prior. Both limits are hand-profiled from tool-computed grids.
- Planck 2018 with BAO (baryon acoustic oscillation distances) allows $\Delta N_{\rm eff} \lesssim 0.29$ at 95%, read from the published text. ACT DR6 may tighten this to about $0.08$, but that edge is provisional.
- The overlap is therefore $0 \le \Delta N_{\rm eff} \lesssim 0.29$. The largest $H_0$ shift inside it is $+0.65$ to $+1.6\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, depending on what is held fixed, against a gap of 4.0 to 4.7 to the distance-ladder value.
- The short-baseline sterile neutrino gives $\Delta N_{\rm eff} = 1.0$ in the server's model and is excluded by BBN with $\Delta\chi^2 = 23.1$.

The $H_0$ shifts rest on hand arithmetic with a literature fitting formula whose $N_{\rm eff}$ exponent was not validated. No tool computed the sound horizon as a function of $\Delta N_{\rm eff}$, and no CMB chain with free $N_{\rm eff}$ was available.

## Background

$N_{\rm eff}$ is the effective number of light relativistic species, 3.044 in the Standard Model as used in this run. Extra radiation speeds up the early expansion. That raises the primordial helium mass fraction $Y_p$ and the deuterium abundance D/H, and it shrinks the sound horizon $r_d$ (the standard ruler that calibrates BAO distances). BAO fix the product $h\,r_d$, so a smaller $r_d$ implies a larger $H_0$.

The literature read during the run gives the following anchors.

- Planck 2018 (arXiv:1807.06209) quotes $N_{\rm eff} = 2.99 \pm 0.17$ at 68% for Planck combined with BAO. It takes the Standard Model value as 3.046 rather than 3.044.
- The ACT DR6 extended-models paper (arXiv:2503.14454) quotes $N_{\rm eff} = 2.86 \pm 0.13$ for free-streaming species, and $2.89 \pm 0.11$ once helium and deuterium abundances are added.
- DESI DR2 (arXiv:2503.14738) gives, for flat $\Lambda$CDM from BAO alone, $\Omega_m = 0.2975 \pm 0.0086$ and $h\,r_d = 101.54 \pm 0.73$ Mpc. With a BBN baryon-density prior at standard $N_{\rm eff}$ it gives $H_0 = 68.51 \pm 0.58\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$.
- The SH0ES distance-ladder value $73.04 \pm 1.04$ was validated as a verbatim string in arXiv:2112.04510. The surrounding sentence was not read.
- For sterile neutrinos, arXiv:1204.5861 is a quantum-kinetic calculation (it evolves the full neutrino density matrix) of thermalisation. The papers arXiv:1309.3192 and arXiv:1302.6720 fit eV-scale sterile neutrinos to cosmological data in the 3+1 framework (three active states plus one sterile state).
- The closest precedent, a BAO+BBN analysis with free radiation density recalled as arXiv:1907.11594, was never opened. Its ID remains unconfirmed.

The survey expected a slope of about $6\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ in $H_0$ per unit $N_{\rm eff}$ and a BBN limit of $\Delta N_{\rm eff} \lesssim 0.3$ to $0.5$. The slope remains a recalled number that no published text read in this run confirms.

## Results

### BBN window from helium and deuterium

The BBN server ran PRyMordial (a nucleosynthesis code) with its 12-reaction network on grids of baryon density $\omega_b h^2$ against $\Delta N_{\rm eff}$. All grids ran on the local machine. The largest was $15 \times 13$ (195 runs, 1227 s), below the 200-point threshold for facility dispatch.

The chi-squared compares predictions with $Y_p = 0.2453 \pm 0.0034$ and $\mathrm{D/H} = (2.547 \pm 0.025)\times10^{-5}$. Nuclear-rate theory errors of $0.0003$ and $0.06\times10^{-5}$ are added in quadrature. The effective deuterium error is therefore about 2.6% and is dominated by theory, not by the 1% measurement. The neutron lifetime was fixed at 878.4 s.

With $\omega_b h^2$ free, the joint best fit is $\omega_b h^2 = 0.02182$ and $\Delta N_{\rm eff} = 0$, with $\chi^2 = 0.163$. This sits on the lower edge of the scan. The tool therefore returned no closed $\Delta N_{\rm eff}$ interval on any grid that started at zero.

The upper limits below are hand profiles of the grid files (a parabola in $\omega_b h^2$ at each $\Delta N_{\rm eff}$, then interpolation). They are good to about 0.02 and are not tool outputs.

| Baryon density treatment | Best-fit $\Delta N_{\rm eff}$ | $2\sigma$ upper limit, $\Delta\chi^2 = 4$ | $2\sigma$ upper limit, $\Delta\chi^2 = 6.18$ |
|---|---|---|---|
| Free (profiled) | 0 (scan edge) | 0.40 | 0.52 |
| Planck prior $0.02237 \pm 0.00015$ | about 0.14 to 0.15 | about 0.47 | about 0.55 |

Both limits lie inside the scanned range and are not cut off by its upper edge at 0.6. The Planck-prior case was checked two ways: a 63-point grid run with the prior switched on in the tool, and the prior added by hand to the 195-point grid. They agree on a best fit near $0.146$ with $\chi^2 \approx 1.7$. The prior loosens the limit because the Planck baryon density predicts deuterium 1.6$\sigma$ low, and extra radiation raises deuterium.

[[FIGURE 3]]
Figure 3. Joint BBN chi-squared contours ($\Delta\chi^2 = 2.30$ and $6.18$) in the $\omega_b h^2$ versus $\Delta N_{\rm eff}$ plane from the 195-point local grid, with the baryon density free and the best fit on the $\Delta N_{\rm eff} = 0$ edge.

The profiled chi-squared along the compensating track rises monotonically, as the table shows (hand-derived from the 195-point grid).

| $\Delta N_{\rm eff}$ | best $\omega_b h^2$ | profiled $\chi^2$ |
|---|---|---|
| 0.00 | 0.02180 | 0.17 |
| 0.10 | 0.02199 | 0.67 |
| 0.20 | 0.02214 | 1.51 |
| 0.40 | 0.02250 | 4.14 |
| 0.50 | 0.02268 | 5.90 |
| 0.60 | 0.02284 | 7.90 |

The baryon density that compensates deuterium rises by about $+0.0017$ in $\omega_b h^2$ per unit $\Delta N_{\rm eff}$. Rows at 0.25, 0.30 and 0.35 exist in the file but were not read; neither $2\sigma$ threshold falls in that gap.

A follow-up 63-point grid extended to negative values ($\Delta N_{\rm eff}$ from $-0.8$ to $0.8$, 372.6 s, local). It gives the only tool-returned closed interval, at 68%: $\Delta N_{\rm eff} = [-0.325, 0.144]$. The best fit is interior, at $\Delta N_{\rm eff} = -0.096$ and $\omega_b h^2 = 0.02165$. The 68% upper edge agrees with the hand-profiled $1\sigma$ limit of about 0.16. A tool-returned $2\sigma$ interval is not on the record. The interior minimum lowers $\chi^2_{\rm min}$ by about 0.16, which should tighten the $\Delta\chi^2 = 4$ edge only marginally; this last statement is an inference made while writing this report.

The sensitivities match expectation.

- At fixed $\omega_b h^2 = 0.02237$, two full 63-reaction runs give $dY_p/d\Delta N_{\rm eff} = 0.0130$ and $d\ln(\mathrm{D/H})/d\Delta N_{\rm eff} = 0.129$.
- The 12-reaction grid at $\omega_b h^2 = 0.022$ gives $0.0130$ and $0.128$.

### The short-baseline sterile neutrino

The sterile-neutrino server maps mass and mixing to $\Delta N_{\rm eff}$. It uses a Dodelson-Widrow (non-resonant oscillation) production model and a fitted emulator of PRyMordial. The point tested was the short-baseline best fit from the BEST gallium experiment: $\Delta m^2 = 1.3\,\mathrm{eV}^2$ (mass 1.14 eV) and $\sin^2 2\theta = 0.42$.

| Quantity | Tool value | Meaning |
|---|---|---|
| $\Delta N_{\rm eff}$ | 1.0 ($N_{\rm eff} = 4.044$) | saturated at the model's full-thermalisation cap; outside the 0 to 0.6 scan |
| $Y_p$ | 0.25956 | 3.7$\sigma$ above the server's observed $0.2449 \pm 0.004$ |
| D/H | $2.7769\times10^{-5}$ | observed $(2.547 \pm 0.025)\times10^{-5}$ |
| BBN $\Delta\chi^2$ versus Standard Model | 23.10 | excluded at 95%, where the threshold is 3.84 |
| Tension with Planck $N_{\rm eff} = 2.99 \pm 0.17$ | 6.2$\sigma$ | excluded |

[[FIGURE 1]]
Figure 1. Predicted $Y_p$ and D/H against $N_{\rm eff}$ between 2 and 5 from the sterile-neutrino server, with a fully thermalised sterile neutrino at $N_{\rm eff} = 4.044$ and the server's BBN-only 95% limit $\Delta N_{\rm eff} < 0.548$.

The server's 95% limit of 0.548 is defined by $\Delta\chi^2 = 3.84$ relative to the Standard Model point, not to the best fit. It also uses a slightly different helium input from the BBN server. It is therefore not directly comparable with the 0.40 and 0.47 limits above.

A 28-point grid in mixing at 1.14 eV shows how far the best fit is from partial thermalisation. In the server's fit $\Delta N_{\rm eff} \approx 398 \times \sin^2 2\theta$, saturating at 1.0 by $\sin^2 2\theta = 0.003$.

| $\Delta N_{\rm eff}$ | $\sin^2 2\theta$ | Status |
|---|---|---|
| 0.597 | $1.5\times10^{-3}$ | grid point; excluded by BBN ($\Delta\chi^2 = 5.23$) |
| 0.398 | $1.0\times10^{-3}$ | grid point; allowed ($\Delta\chi^2 = 0.62$) |
| 0.279 | $7\times10^{-4}$ | grid point |
| 0.119 | $3\times10^{-4}$ | grid point |

Bringing $\Delta N_{\rm eff}$ below 0.6 therefore needs a mixing about 280 times smaller than the best-fit 0.42.

The literature cross-check is narrower than the server result and carries conditions.

- arXiv:1204.5861 finds $\delta N_{\rm eff} = 1$ at $\delta m^2 = 0.9\,\mathrm{eV}^2$ and $\sin^2 2\theta = 0.089$, a mixing 4.7 times below 0.42. This holds for zero lepton asymmetry (no neutrino-antineutrino imbalance).
- Its plotted results are for muon-sterile mixing, whereas the BEST point is an electron-neutrino measurement. The paper says the electron case shows the same trend with a slightly smaller thermalised region, without numbers.
- Its grid stops at $\sin^2 2\theta = 0.1$. Full thermalisation at 0.42 is an extrapolation of its stated trend.
- Its abstract states that a large lepton asymmetry ($10^{-2}$) gives partial or null thermalisation. That section was not read.

The exclusion of the short-baseline point is therefore established for the server's model. The quantum-kinetic paper supports it only by extrapolation, and only for a negligible lepton asymmetry.

### CMB window from published text

The CMB server could not supply a limit. Its three chains (Planck 2018, ACT DR6 "lite", and Planck+ACT "lite") are all six-parameter $\Lambda$CDM with $N_{\rm eff}$ fixed, and none is combined with BAO. The statistics tool reported the $N_{\rm eff}$ column as missing. The window below was read from saved paper text. Each $\Delta N_{\rm eff}$ is a hand subtraction of 3.044 from a published number.

| Source and data | Published $N_{\rm eff}$ | Level | Upper edge on $\Delta N_{\rm eff}$ |
|---|---|---|---|
| Planck TT,TE,EE+lowE, no BAO | $2.92^{+0.36}_{-0.37}$ | 95% | 0.24 |
| Planck plus lensing and BAO | $2.99^{+0.34}_{-0.33}$ | 95% | 0.29 (adopted) |
| Planck, massive sterile, mass prior below 10 eV | $< 3.29$, effective mass $< 0.65$ eV | 95% | 0.25 |
| Planck, massive sterile, mass prior below 2 eV | $< 3.34$, effective mass $< 0.23$ eV | 95% | 0.30 |
| ACT DR6 (abstract) | $2.86 \pm 0.13$ | not stated | 0.08 (provisional) |
| ACT DR6 plus helium and deuterium (abstract) | $2.89 \pm 0.11$ | not stated | 0.07 (provisional) |

Several caveats apply to these edges.

- The adopted Planck edge of 0.29 is the upper end of a two-sided 95% interval. It is slightly looser than a one-sided limit with a $\Delta N_{\rm eff} \ge 0$ prior, which neither paper was found to quote.
- The Planck equations were read directly from the saved text but were not passed through the quote validator. Only the abstract value $2.99 \pm 0.17$ was validated.
- The ACT edges are mean plus two standard deviations, assuming the quoted errors are 68%. They are not published limits. They are tight partly because the ACT central value lies 1.4$\sigma$ below 3.044.
- The ACT abstract confirms that $2.86 \pm 0.13$ is $N_{\rm eff}$, but not its data combination or confidence level. This was a contested point during the run and is only partly resolved. The ACT paper uses DESI Year-1 BAO, not DR2.
- The Planck $N_{\rm eff}$ limits apply to massless, non-interacting radiation. Planck also states that one fully thermalised sterile neutrino with $\Delta N_{\rm eff} = 1$ is excluded at about $6\sigma$ irrespective of mass. This excludes that scenario; it does not say that a short-baseline neutrino thermalises.

No numerical $H_0$ versus $N_{\rm eff}$ slope was obtained. Planck says only qualitatively that higher $N_{\rm eff}$ shrinks the sound horizon and raises $H_0$. The passage likely to give $H_0$ in the free-$N_{\rm eff}$ model was not read.

[[FIGURE 2]]
Figure 2. Triangle plot of $H_0$, $r_{\rm drag}$, $\omega_m h^2$ and $\omega_b h^2$ from the published Planck 2018 $\Lambda$CDM chain with $N_{\rm eff}$ fixed; it sets the $\Delta N_{\rm eff} = 0$ reference and has no $N_{\rm eff}$ axis.

The reference values from that chain (25225 samples; published-result extraction, for comparison only) are listed below.

| Quantity | Value | Meaning |
|---|---|---|
| $H_0$ | $67.36 \pm 0.54\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ | expansion rate today |
| $r_{\rm drag}$ | $147.09 \pm 0.26$ Mpc | sound horizon |
| $\omega_b h^2$ | $0.02237 \pm 0.00015$ | baryon density |
| $\omega_m h^2$ | $0.1430 \pm 0.0011$ | matter density |
| $\Omega_m$ | $0.3153 \pm 0.0073$ | matter fraction |

### BAO and supernova refits

Both refits ran locally and reproduce the published values.

| Fit | Result | Fit quality | Published value |
|---|---|---|---|
| DESI DR2 BAO, flat $\Lambda$CDM, 13 points, full covariance | $\Omega_m = 0.2978 \pm 0.0086$; $h\,r_d = 101.52 \pm 0.74$ Mpc | $\chi^2 = 10.3$ for 11 degrees of freedom | $0.2975 \pm 0.0086$; $101.54 \pm 0.73$ Mpc (arXiv:2503.14738) |
| Pantheon+ supernovae, flat $\Lambda$CDM, 1580 objects, Cepheid calibrators excluded, full covariance | $\Omega_m = 0.333 \pm 0.018$ | $\chi^2 = 1386.4$ for 1578 degrees of freedom | $0.334 \pm 0.018$ (tool's anchor; not read from a paper) |

The DESI refit agrees with the published numbers to within 0.04$\sigma$. A second Pantheon+ fit with the tool's default selection (1590 objects, $\chi^2 = 1402.9$) gives $\Omega_m = 0.332 \pm 0.018$. The reason for the different selection was not established.

The supernova $\Omega_m$ lies 1.75$\sigma$ above the DESI value. It is a shape check only, because the fit marginalises over the absolute magnitude and yields no $H_0$. The DESI $\Omega_m$ is also 1.55$\sigma$ below the Planck chain value.

Dividing the DESI $h\,r_d$ by the Planck $\Lambda$CDM sound horizon gives a baseline $H_0 = 69.0 \pm 0.5\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ at $\Delta N_{\rm eff} = 0$. This is hand arithmetic on two tool outputs. The published BBN-calibrated DESI value is $68.51 \pm 0.58$, about 0.5 lower. The baseline therefore depends on the calibration chosen.

### $H_0$ as a function of $\Delta N_{\rm eff}$

No tool computed $r_d(\Delta N_{\rm eff})$. The table below is hand arithmetic with a power-law fit, good to about 0.02 in $H_0$:

$r_d = 147.05\,\mathrm{Mpc} \times (\omega_m/0.1432)^{-0.23} (N_{\rm eff}/3.04)^{-0.1} (\omega_b/0.02236)^{-0.13}$.

The prefactor, the three pivots and the magnitudes 0.23 and 0.13 were each found as strings in arXiv:2404.03002 (DESI 2024 VI). The equation was not read in context, so signs and grouping are unconfirmed. The $N_{\rm eff}$ exponent of $-0.1$ was not validated and remains recalled. At Planck parameters the formula gives 147.07 Mpc, which is 0.02 Mpc below the chain value. It was rescaled by 1.00014 to match.

Three conventions were tabulated.

- Convention A holds $\omega_m$ and $\omega_b$ at the Planck values.
- Convention B raises $\omega_m$ in proportion to $(1 + 0.2271\,N_{\rm eff})$, which keeps matter-radiation equality fixed.
- Convention C uses no CMB input. It takes $\Omega_m = 0.2978$ from DESI and $\omega_b = 0.02180 + 0.0017\,\Delta N_{\rm eff}$ from the BBN track, and solves $h$ from $h\,r_d = 101.52$ Mpc.

| $\Delta N_{\rm eff}$ | $r_d$ A (Mpc) | $H_0$ A (km/s/Mpc) | $r_d$ B (Mpc) | $H_0$ B (km/s/Mpc) | $r_d$ C (Mpc) | $H_0$ C (km/s/Mpc) |
|---|---|---|---|---|---|---|
| 0.0 | 147.09 | 69.02 | 147.09 | 69.02 | 148.51 | 68.36 |
| 0.1 | 146.62 | 69.24 | 146.17 | 69.46 | 147.35 | 68.90 |
| 0.2 | 146.16 | 69.46 | 145.27 | 69.88 | 146.23 | 69.43 |
| 0.3 | 145.71 | 69.67 | 144.40 | 70.31 | 145.14 | 69.95 |
| 0.4 | 145.29 | 69.88 | 143.55 | 70.72 | 144.09 | 70.46 |
| 0.5 | 144.87 | 70.08 | 142.72 | 71.13 | 143.06 | 70.96 |
| 0.6 | 144.47 | 70.27 | 141.92 | 71.54 | 142.07 | 71.46 |

| Convention | $\Delta H_0$ at 0.4 (km/s/Mpc) | $\Delta H_0$ at 0.6 (km/s/Mpc) | $d\ln r_d/d\Delta N_{\rm eff}$ | $dH_0/d\Delta N_{\rm eff}$ (km/s/Mpc per unit) |
|---|---|---|---|---|
| A | +0.86 | +1.25 | $-0.033$ | 2.3 |
| B | +1.70 | +2.52 | $-0.064$ | 4.4 |
| C | +2.10 | +3.10 | $-0.080$ | 5.4 |

Conventions A and B differ by about a factor of two. Convention C comes closest to the recalled slope of about 6.

In A and B the baseline error is $\pm 0.52\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, from the DESI $h\,r_d$ error and the Planck $r_d$ error. In C the DESI $h\,r_d$ error alone gives $\pm 0.92$. The $\Omega_m$ and $\omega_b$ terms (about 0.84 and 0.27) were not combined because the correlation was not used. The shifts $\Delta H_0$ are nearly free of these errors; their real uncertainty is the unverified formula.

### Overlap and the maximum $H_0$ shift

The overlap and all numbers in this subsection are arithmetic done while writing this report, from the values above. They are not tool outputs.

| Probe | Allowed $\Delta N_{\rm eff}$ | Provenance |
|---|---|---|
| BBN, $\omega_b$ free | 0 to about 0.40 ($2\sigma$) | hand profile of tool grid |
| BBN, Planck $\omega_b$ prior | 0 to about 0.47 ($2\sigma$) | hand profile of tool grid |
| Planck + lensing + BAO | up to 0.29 (95%, two-sided) | published text, hand subtraction |
| ACT DR6 | up to about 0.08 | provisional, mean plus $2\sigma$ |
| Thermalised short-baseline sterile neutrino | 1.0 only | server model; outside all windows |

The overlap of BBN and Planck is $0 \le \Delta N_{\rm eff} \lesssim 0.29$, set by the CMB. If the provisional ACT edge holds, it narrows to about $0.08$. The short-baseline sterile neutrino has no overlap with any window.

Taking the $\Delta N_{\rm eff} = 0.3$ row as the top of the Planck-limited overlap gives the following.

| Convention | $\Delta H_0$ at 0.3 (km/s/Mpc) | Gap to 73.04 at $\Delta N_{\rm eff}=0$ (km/s/Mpc) | Gap remaining at 0.3 (km/s/Mpc) | Residual tension |
|---|---|---|---|---|
| A | +0.65 | 4.02 | 3.37 | about $2.9\sigma$ |
| B | +1.29 | 4.02 | 2.73 | about $2.3\sigma$ |
| C | +1.59 | 4.68 | 3.09 | about $2.2\sigma$, error budget incomplete |

The tensions for A and B combine the SH0ES error of 1.04 with the 0.52 baseline error. For C only the 0.92 DESI term is included, so the true significance is lower. That would reflect a larger error bar, not a larger shift.

Two tests of "enough to matter" were proposed in review: closing at least half the gap, or bringing the residual tension below $2\sigma$. On the numbers above, no convention closes half its gap, and none drops below $2\sigma$ with the errors available.

Under the provisional ACT edge of 0.08, the slopes give shifts of only about $+0.2$, $+0.35$ and $+0.4\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ for A, B and C.

## Discussion

The three-part question has a split answer. Parts (a) and (b) can be met together by generic dark radiation with $\Delta N_{\rm eff}$ between 0 and about 0.29. Part (c) fails: the largest shift inside that window is roughly 0.65 to 1.6 $\mathrm{km\,s^{-1}\,Mpc^{-1}}$, well short of the 4 to 4.7 needed. This matches the outcome the survey expected.

The thermalised eV-scale sterile neutrino is the wrong candidate for this window. In the server's model the short-baseline best fit gives a full extra species, and BBN alone rejects it at $\Delta\chi^2 = 23.1$. The quantum-kinetic paper supports full thermalisation at nearby parameters, for muon-sterile mixing and zero lepton asymmetry. Planck separately excludes $\Delta N_{\rm eff} = 1$ at about $6\sigma$. A large lepton asymmetry is the stated escape route and was not quantified.

Several points of agreement and tension with the literature are worth noting.

- The BBN sensitivities ($dY_p/d\Delta N_{\rm eff} = 0.0130$) and the DESI refit reproduce expected and published values closely, which supports the tool chain.
- The BBN-only baryon density ($\omega_b h^2 \approx 0.0218$) sits below the Planck value, which is why the Planck prior pulls the BBN best fit to $\Delta N_{\rm eff} \approx 0.15$. $\Delta N_{\rm eff} = 0$ remains within $1\sigma$.
- Three BBN upper limits appear in the record (0.40, 0.47 and the sterile server's 0.548). They differ by baryon-density treatment, reference point and helium input, and were not re
