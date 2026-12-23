# Adversarial review: can one $\Delta N_{\rm eff}$ reconcile BBN, the CMB and the $H_0$ distance ladder?

## Abstract

This review tested the prior run's answer that extra early-universe radiation cannot close the Hubble-constant gap, and that conclusion survives. The extra radiation is written $\Delta N_{\rm eff}$ and counted in units of one neutrino species. The gap is between the cosmic microwave background (CMB) and the distance-ladder values of $H_0$.

The kill criterion asks whether the $\Delta N_{\rm eff}$ needed to raise $H_0$ by $2\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ is excluded above $2\sigma$ by primordial helium ($Y_p$) and deuterium (D/H) together. The verdict depends on the route used to fix the required $\Delta N_{\rm eff}$.

- On the CMB-text route the required value is $\Delta N_{\rm eff}=0.28$ to $0.35$. This is disfavoured at only $1.6$ to $1.8\sigma$, so the criterion is NOT MET.
- On the CMB-independent route from baryon acoustic oscillations (BAO, galaxy standard-ruler distances) the required value is $0.48$ to $0.51$. The criterion is MET when the baryon density is free, and too close to call when a Planck baryon-density prior is applied.

Both verdicts are conditional. They hold for the tool-default helium measurement and the bottle neutron lifetime, and no chain with $N_{\rm eff}$ free was available to fix the required value. A tighter or lower helium value, or the beam neutron lifetime, flips the CMB-route verdict to MET.

The CMB itself is the binding constraint. The 2025 ACT DR6 analysis (arXiv:2503.14454) limits $\Delta N_{\rm eff}<0.17$ at 95%, below every required value. All computations ran locally; no facility job was submitted.

## Background

A constant $\Delta N_{\rm eff}$ raises the expansion rate before recombination and shrinks the sound horizon $r_d$ (the standard ruler imprinted on the CMB and on galaxy clustering). The CMB-inferred $H_0$ rises as a result. The scout brief recalled a response of roughly $5$ to $7\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ per unit $N_{\rm eff}$. That was a recalled number, not a tool output, and this review had to source it.

Big-bang nucleosynthesis (BBN, the formation of light nuclei in the first minutes) responds mainly through helium. Deuterium responds too, but it is degenerate with the baryon density $\Omega_b h^2$.

The relevant published results are these.

- Planck 2018 (arXiv:1807.06209) gives $N_{\rm eff}=2.99^{+0.34}_{-0.33}$ at 95% for Planck plus lensing plus BAO, with $H_0=67.3\pm1.1\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ when $N_{\rm eff}$ is free.
- The ACT DR6 extended-models paper (arXiv:2503.14454) gives $N_{\rm eff}=2.86\pm0.13$ for Planck plus ACT plus lensing plus DESI BAO, a combination it labels P-ACT-LB. It states that extra radiation "is no longer viable to move the CMB-inferred Hubble constant toward the local SH0ES estimate".
- The EMPRESS helium measurement (arXiv:2203.09617) is lower than the default and links a lepton asymmetry (a neutrino–antineutrino imbalance) to a higher $H_0$.
- The DESI paper arXiv:2404.03002 supplies a fitting formula for $r_d$ that is used below.

The SPT-3G D1 paper (Camphuis et al. 2025) was not located or read. Seven of the twelve scout searches failed with DNS errors, which is a service condition and not evidence of absence.

The prior run's answer was recovered from its report file; only about the first third of the text was read. Its three load-bearing claims are quoted from that file.

- Claim 1: helium and deuterium allow $\Delta N_{\rm eff}\lesssim0.40$ at $2\sigma$ with the baryon density free, and $\lesssim0.47$ with a Planck baryon-density prior.
- Claim 2: Planck 2018 plus BAO allows $\Delta N_{\rm eff}\lesssim0.29$ at 95%, possibly tightened by ACT DR6 to about $0.08$ (marked provisional).
- Claim 3: the largest $H_0$ shift inside the overlap is $+0.65$ to $+1.6\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, against a gap of $4.0$ to $4.7\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ to the ladder.

A secondary claim is that the short-baseline sterile neutrino gives $\Delta N_{\rm eff}=1.0$ and is excluded by BBN with $\Delta\chi^2=23.1$.

The conventions follow the prior run.

- Observed helium is $Y_p=0.2453\pm0.0034$, with a theory error of $0.0003$ added in quadrature.
- Observed deuterium is $\mathrm{D/H}=(2.547\pm0.025)\times10^{-5}$, with a theory error of $0.06\times10^{-5}$ added in quadrature.
- The neutron lifetime is $878.4$ s and the Standard Model value is $N_{\rm eff}=3.044$.
- "Excluded above $2\sigma$" means $\Delta\chi^2>4.0$ with the baryon density profiled (one parameter). The secondary test is $\Delta\chi^2>6.18$ for two parameters.

## Results

### The gap to the distance ladder

The CMB server's comparison tool places the SH0ES ladder value $4.85\sigma$ above Planck 2018 when $N_{\rm eff}$ is fixed. The gaps below are subtractions of the returned $H_0$ values from SH0ES, $73.04\pm1.04\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$.

| Source ($N_{\rm eff}$ fixed) | $H_0$ ($\mathrm{km\,s^{-1}\,Mpc^{-1}}$) | Gap to ladder ($\mathrm{km\,s^{-1}\,Mpc^{-1}}$) | Gap after a $2\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ shift |
|---|---|---|---|
| Planck 2018 (table) | $67.36\pm0.54$ | 5.68 | 3.68 |
| P-ACT chain | $67.62\pm0.51$ | 5.42 | 3.42 |
| CMB-SPA (SPT+Planck+ACT, table) | $67.19\pm0.38$ | 5.85 | 3.85 |
| ACT DR6 chain | $66.17\pm0.80$ | 6.87 | 4.87 |

A $2\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ shift therefore closes about 35% of the Planck-to-ladder gap. As a sanity anchor, the downloaded Planck chain reproduces the published value ($67.3599\pm0.5354$ against $67.36\pm0.54$). This report uses "SH0ES minus the named CMB value" as its single gap convention. The prior run's $4.0$ to $4.7$ sits in the unread part of its report and was not traced.

[[FIGURE 4]]
Figure 4. Published and chain-derived $H_0$ values compared with the Planck 2018 reference; the SH0ES ladder value lies $4.85\sigma$ above it and no CMB entry is pulled toward the ladder.

### The required $\Delta N_{\rm eff}$ and the CMB limits

No chain with $N_{\rm eff}$ free is exposed by the CMB server. The three available chains are all the standard six-parameter model, and the theory-spectrum tool takes no $N_{\rm eff}$ input. The response of $H_0$ was therefore estimated by hand from quoted numbers and one tool output.

| Route | Slope ($\mathrm{km\,s^{-1}\,Mpc^{-1}}$ per unit $N_{\rm eff}$) | $\Delta N_{\rm eff}$ for $2\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ | Kill criterion vs BBN edges $0.39$ / about $0.46$ |
|---|---|---|---|
| Planck text, shift when a ladder prior is added | 7.2 | 0.28 | not met / not met |
| Planck text, ratio of $H_0$ and $N_{\rm eff}$ errors | 6.5 | 0.31 | not met / not met |
| Planck text, Gaussian conditional slope | 5.8 | 0.35 | not met / not met |
| DESI DR2 BAO, matter fraction fixed by BAO | 4.2 | 0.48 to 0.51 | met / too close to call |
| DESI DR2 BAO, physical matter density fixed | 2.3 | about 1.0 | met / met |

The three Planck-text slopes are heuristics, not chain measurements. The margin between $0.35$ and the BBN edge $0.39\pm0.02$ is comparable to the edge uncertainty.

The BAO route uses a local fit to DESI DR2 that returned $H_0 r_d=101.523\pm0.736$ and $\Omega_m=0.2978\pm0.0086$. It combines this with the scaling $r_d\propto N_{\rm eff}^{-0.1}$ quoted in arXiv:2404.03002. The unit of the tool's product and the formula's exponents were taken on trust.

On the BAO slope with the baryon density free, the kill criterion is MET, because the required $0.48$ to $0.51$ exceeds the BBN edge of $0.39$. The reviewing critic raised a caveat. This slope holds the baryon density fixed, while the BBN test lets it float. A hand estimate with the floating baryon density raises the slope to about $5.5$ and lowers the required value to about $0.36$, which would reverse the verdict. That estimate is unverified. The criterion concerns the CMB-inferred $H_0$, so the BAO route is a cross-check and not the primary test.

The published CMB limits, with quotes validated by the citation tool, are these.

| Data combination | $N_{\rm eff}$ | 95% upper limit on $\Delta N_{\rm eff}$ |
|---|---|---|
| Planck 2018 + lensing + BAO (arXiv:1807.06209) | $2.99^{+0.34}_{-0.33}$ (95%) | 0.286 two-tailed; 0.30 one-tailed |
| ACT alone (arXiv:2503.14454) | $2.60^{+0.21}_{-0.29}$ (68%) | 0.32 (positive-only fit) |
| Planck + ACT | $2.73\pm0.14$ (68%) | 0.14 (positive-only fit) |
| P-ACT-LB | $2.86\pm0.13$ (68%) | 0.17 (positive-only fit); 0.036 from $N_{\rm eff}<3.08$ |
| Planck + lensing + BAO, as quoted by ACT | $3.06\pm0.17$ (68%) | 0.36 (positive-only fit) |

The required $0.28$ to $0.35$ sits at or above Planck's own limit and well above the P-ACT-LB limit of $0.17$. By hand Gaussian arithmetic, $\Delta N_{\rm eff}=0.30$ and $0.40$ lie $3.7\sigma$ and $4.5\sigma$ above the P-ACT-LB mean. That approximation is untested so far into the tail, and the posterior includes Planck data.

An earlier estimate on the record gave a 95% edge of $0.07$ and "four times tighter". The critic contested it and it was withdrawn in favour of the paper's stated limits.

[[FIGURE 5]]
Figure 5. Figure 2 of arXiv:2503.14454, comparing ACT DR6, Planck and joint P-ACT constraints on extended models; it was downloaded for context and no number was read from it.

### Kill criterion at baseline

With the baryon density free, the joint helium-plus-deuterium penalty comes entirely from helium, because the baryon density shifts to fit deuterium. Two grids were profiled by hand. The finer one is the prior run's, with its minimum at the grid edge $\Delta N_{\rm eff}=0$. The coarser one is a new 104-point grid whose row minima are upper bounds on the true profile.

| $\Delta N_{\rm eff}$ | $\Delta\chi^2$ | Significance (1 parameter) | Source |
|---|---|---|---|
| 0.30 | 2.55 | $1.6\sigma$ | prior-run grid |
| 0.35 | 3.24 | $1.8\sigma$ | prior-run grid |
| 0.40 | 3.94 | $1.98\sigma$ | prior-run grid |
| 0.40 | 4.16 | $2.04\sigma$ | new single-point run |
| 0.45 | 4.83 | $2.2\sigma$ | prior-run grid |
| 0.50 | 6.18 | $2.49\sigma$ | new 104-point grid |

The $2\sigma$ edge is $\Delta N_{\rm eff}\approx0.39$ for one parameter and about $0.50$ for two. The new grid's best fit is $\Omega_b h^2=0.02163$ and $\Delta N_{\rm eff}=-0.095$, with a 68% interval of $-0.325$ to $+0.14$. A required value of $0.28$ to $0.35$ is therefore not excluded, and $0.40$ sits on the line.

[[FIGURE 7]]
Figure 7. Joint helium-plus-deuterium constraint in the plane of baryon density and $\Delta N_{\rm eff}$ from the new 104-point grid with no CMB prior, with best fit at $\Omega_b h^2=0.02163$ and $\Delta N_{\rm eff}=-0.095$.

Adding the Planck prior $\Omega_b h^2=0.02237\pm0.00015$ moves the best fit to $\Delta N_{\rm eff}=+0.13$ at $\Omega_b h^2=0.02232$. The minimum $\chi^2$ is $1.665$ and the 68% interval is $-0.03$ to $+0.295$. The prior makes BBN more tolerant of extra radiation, because deuterium at the CMB baryon density is predicted $1.57\sigma$ too low and extra radiation raises it. A parabolic extrapolation puts the $2\sigma$ edge near $0.46$, so $0.3$ to $0.4$ is not excluded under this convention.

At $\Delta N_{\rm eff}=0$ the abundances prefer $\Omega_b h^2=0.02181^{+0.00035}_{-0.00034}$, which is $1.46\sigma$ below Planck.

At the CMB baryon density a full-network run at $\Delta N_{\rm eff}=0.4$ gave $Y_p=0.2522$, which is $2.02\sigma$ above the measurement, and $\mathrm{D/H}=2.580\times10^{-5}$, which is $0.51\sigma$ above. The hand-computed joint $\chi^2$ is $4.34$ against $2.83$ at $\Delta N_{\rm eff}=0$, a penalty of about $1.5$ ($1.2\sigma$). A later direction quotes $2.43$ ($1.56\sigma$) for the same configuration. The record does not state its reference point, and the two were not reconciled.

### Prior claim 1 re-derived

| Baryon density treatment | Prior run | This check |
|---|---|---|
| Free, 1 parameter | 0.40 | 0.39 |
| Free, 2 parameters | 0.52 | 0.50 to 0.515 |
| Planck prior, 1 parameter | 0.47 | about 0.465 |
| Planck prior, 2 parameters | 0.55 | about 0.54 |

Both parts hold within the prior run's stated tolerance of $0.02$. The Planck-prior edge rests on a parabola through two single-point runs, with $\chi^2=1.79$ at $\Delta N_{\rm eff}=0.13$ and $5.92$ at $0.47$. The coarse prior grid gives $0.41$ to $0.49$ depending on the reference minimum. The critic noted that the single-point values appear to omit the prior term. The edge is best stated as $0.44$ to $0.49$ until a run brackets it.

### Robustness to helium data and systematics

Three new scans were run and every $\Delta\chi^2$ below is hand arithmetic on their rows.

| Observed $Y_p$ | $\Delta\chi^2$ at 0.3 | $\sigma$ | $\Delta\chi^2$ at 0.4 | $\sigma$ |
|---|---|---|---|---|
| $0.2453\pm0.0034$ (tool default) | 2.67 | 1.63 | 4.14 | 2.04 |
| $0.2453\pm0.004$ (looser error) | 1.94 | 1.39 | 3.00 | 1.73 |
| $0.2370\pm0.0034$ (EMPRESS, arXiv:2203.09617) | 16.5 | 4.07 | 19.9 | 4.47 |
| $0.2458\pm0.0013$ (LBT-type, recalled, not verified) | 14.5 | 3.8 | 23.3 | 4.8 |

The Large Binocular Telescope (LBT) row is illustrative only, because the value was never read from a paper. The EMPRESS strings were confirmed to occur in the paper, but the sentence was not read. With EMPRESS the Standard Model point itself sits at $\chi^2\approx8.0$ ($2.8\sigma$). With the default central value, $\Delta N_{\rm eff}=0.3$ is excluded for any helium error below $0.0028$.

| Variant at $\Delta N_{\rm eff}=0.4$ | Baryon density free: $\Delta\chi^2$ ($\sigma$) | Baryon density fixed at 0.02237: $\Delta\chi^2$ ($\sigma$) |
|---|---|---|
| Baseline | 4.14 (2.04) | 2.43 (1.56) |
| Predicted D/H lowered 3% | 3.93 (1.98) | about 0.5 (0.7) |
| Predicted D/H raised 3% | 4.34 (2.08) | 6.28 (2.51) |
| Neutron lifetime $878.4\mp0.5$ s | 4.02 / 4.27 (2.00 / 2.07) | about 2.4 (1.56) |
| Beam lifetime 887.7 s | 6.77 (2.60) | 4.2 (2.04) |

The 3% deuterium rescaling is a proxy for a reaction-rate change, because the tool exposes no rate variation. Values within $0.1$ of $4.0$ should be read as on the line. At $\Delta N_{\rm eff}=0.3$ only the beam lifetime ($4.84$, $2.2\sigma$) and the alternative helium values flip the verdict.

[[FIGURE 8]]
Figure 8. Predicted helium and deuterium abundances as a function of $\Delta N_{\rm eff}$ at the CMB baryon density, from the robustness scans.

### Cross-server check and the sterile-neutrino claim

The BBN server and the sterile-neutrino server agree on the response to one extra species to about 1 to 2%. Helium rises by $0.0126$ against $0.0127$, and D/H rises by $0.332\times10^{-5}$ against $0.334\times10^{-5}$. This is not an independent physics check, because the second server is a fit to the same PRyMordial network.

The sterile-neutrino server reproduces the prior run's $\Delta N_{\rm eff}=1.0$ and $\Delta\chi^2=23.10$ for the short-baseline point (mass $1.14$ eV, $\sin^2 2\theta=0.42$). Its own limit, with a looser helium error of $0.004$, is $\Delta N_{\rm eff}<0.548$ at 95%.

A mixing scan gave $\Delta N_{\rm eff}=0.398$ at $\sin^2 2\theta=0.001$. The server itself notes that its partial-thermalisation fit is crude, so this mixing should not be read as a physical result. Its relic density of $29.3$ at the short-baseline point looks like a defect.

[[FIGURE 6]]
Figure 6. The sterile-neutrino server's predicted helium and deuterium abundances against $N_{\rm eff}$ between 2.5 and 4.5, used for the cross-server consistency check.

## Discussion

The verdicts on the prior run's claims are as follows.

| Claim | Verdict | Key numbers |
|---|---|---|
| 1. BBN limit 0.40 (free) / 0.47 (Planck prior) | SURVIVED | 0.39; about 0.465, range 0.44 to 0.49 |
| 2. CMB limit 0.29 | SURVIVED as a reading of Planck 2018 + BAO; WEAKENED as the current limit | 0.286 / 0.30 from Planck; 0.17 from P-ACT-LB |
| 2b. Provisional ACT value 0.08 | WEAKENED | not a published number; published values are 0.036 or 0.17 |
| 3. Largest shift $+0.65$ to $+1.6\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ | numbers WEAKENED, conclusion SURVIVED | $+1.2$ to $+2.1$ at 0.29; $+0.7$ to $+1.2$ at 0.17 |
| Secondary: sterile neutrino excluded | SURVIVED as a re-execution only | $\Delta\chi^2=23.10$ on the same server |
| Kill criterion | NOT MET on CMB-text slopes; MET on the BAO slope with baryon density free | required 0.28 to 0.35, or 0.48 to 0.51, against the edge 0.39 |

No claim was killed. Extra radiation does not reconcile the three probes in any tested configuration. Every allowed shift falls well short of the $5.4$ to $5.9\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ gap. With $N_{\rm eff}$ free the ACT combination gives $H_0=67.00\pm0.91\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, which is $6.0\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$ or $4.4\sigma$ (hand arithmetic) below SH0ES.

The 2025 paper that disagrees with a prior number is arXiv:2503.14454. It tightens the like-for-like CMB limit by a factor of $1.7$ and supports the prior conclusion. The disagreement was quantified by hand arithmetic only, not by a tool-computed $\chi^2$ as the task asked.

The kill-criterion result reads differently from what the task framing expected. With the default helium data, BBN is the weaker constraint and the CMB damping tail is the stronger one. The helium-plus-deuterium test also constrains only radiation present during BBN. Dark radiation produced later evades it by construction, and the CMB limit of $0.17$ is then the only bound.

Four attempts failed.

- Extracting the $H_0$–$N_{\rm eff}$ slope from a chain failed because no chain with $N_{\rm eff}$ free is exposed.
- A first literature fallback failed on a DNS error and tool budget; a later direct read of the paper texts succeeded.
- A bandpower $\chi^2$ test at raised $N_{\rm eff}$ failed twice with "camb is not installed". The tool also documents no $N_{\rm eff}$ input.
- The SPT-3G D1 paper could not be used, because the search returned no identifier before the budget ran out.

## Limitations

- The required $\Delta N_{\rm eff}$ is not chain-derived. All slopes are hand arithmetic on quoted numbers.
- The most decisive helium value, the LBT measurement, was never read or cited. If its recalled error holds, the criterion is met at about $3.8\sigma$ and the headline flips.
- Only about 12,000 of 35,672 characters of the prior report were read. The prior run's $H_0$ derivation and gap convention are unverified, and the report's two abstracts are mutually inconsistent.
- The two servers share one nuclear network, so no independent BBN code checked the abundance slopes. Grid files are labelled as a 12-reaction network while single runs use 63 reactions. The two agree at $\Delta N_{\rm eff}=0.40$ ($4.14$ against $4.16$).
- Most $\Delta\chi^2$ values are hand arithmetic on scan rows, and some were corrected once during the run.
- The BBN server has no lepton-asymmetry input, so that escape route is untested. Post-BBN radiation and true reaction-rate variations are also untested.
- Significances against the ACT posterior assume a Gaussian shape and are not independent of Planck.
- The run stopped on the wall-clock budget.

## Open directions

1. Read the LBT helium measurement from its paper and rerun the kill criterion with that value, since it alone can flip the verdict.
2. Obtain a chain with $N_{\rm eff}$ free (the Planck extended grid or the ACT DR6 extended chains) to measure the $H_0$–$N_{\rm eff}$ slope and the required $\Delta N_{\rm eff}$ directly.
3. Recompute the BAO-route slope with the BBN-profiled baryon density, and verify the unit of the tool's $H_0 r_d$ output, to settle whether that route meets the criterion.
4. Run BBN points near $\Delta N_{\rm eff}=0.46$ with the baryon-density prior term included, to bracket the Planck-prior edge.
5. Check the abundance slopes with a BBN code independent of PRyMordial.
6. Use a camb-enabled run with an explicit $N_{\rm eff}$ input to score ACT DR6 bandpowers, and read the SPT-3G D1 paper for a Planck-independent limit.
7. Test the lepton-asymmetry and post-BBN dark-radiation escape routes with a tool that exposes them.
8. Read the remaining two-thirds of the prior report and its grid files to trace its $H_0$ shifts and gap convention.
9. Investigate the sterile-neutrino server's relic density and partial-thermalisation fit before quoting any mixing angle.
