# Matter Power Spectrum: Nonlinear Corrections, Baryonic Suppression, and Neutrino Response

## Abstract
This survey asked for the nonlinear matter power spectrum $P(k)$ (variance of matter density fluctuations versus wavenumber) at $z=0$ and $z=1$ and its response to massive neutrinos. The HACC hydro emulator provided gravity-only nonlinear $P(k)$ for a fiducial Planck cosmology at both redshifts and quantified baryonic suppression, but it has no explicit $\sum m_\nu$ (sum of neutrino masses) parameter so the neutrino suppression $R_\nu(k)=P(k;\sum m_\nu)/P(k;0)\approx 1-8f_\nu$ could not be computed directly. A literature survey of five modern nonlinear models was completed and three degeneracy points in $\omega_m$ and $\sigma_8$ were generated locally before the tool budget was exhausted.

## Background
The linear matter power spectrum $P(k)$ is well understood, with massive neutrinos causing a scale-dependent suppression of $\Delta P/P \approx -8f_\nu$ for $k \gg k_{\rm fs}$, where $f_\nu=\Omega_\nu/\Omega_m$ (neutrino fraction) and $k_{\rm fs}$ is the free-streaming scale below which neutrinos do not cluster. Nonlinear evolution enhances small-scale power and is modeled by fitting formulas and by emulators trained on $N$-body suites.

Key literature examined in this run:

* arXiv:2010.11288 EuclidEmulator2: percent-level emulator for the nonlinear correction $B(k,z)=P_{\rm nl}/P_{\rm lin}$ in 8-parameter $w_0w_a$CDM+$\sum m_\nu$ over $0.01 \le k \le 10\,h\,{\rm Mpc}^{-1}$ and $z=0$ to $3$.
* arXiv:1705.03388 Mira-Titan Universe II: HACC-based emulator over 8 cosmological parameters including massive neutrinos and dynamical dark energy to $k\sim5\,{\rm Mpc}^{-1}$ and $z\le2$.
* arXiv:2009.01858 HMCode-2020: updated halo-model (analytical halo-based prescription) with baryon acoustic oscillation (BAO, sound-horizon imprint at $k\sim0.1\,h\,{\rm Mpc}^{-1}$) damping and massive-neutrino treatment, validated to $5\%$.
* arXiv:1208.2701 Takahashi 2012 revised Halofit: recalibrated fitting formula for nonlinear $P(k)$ from high-resolution $N$-body simulations, widely used baseline.
* arXiv:2004.06245 BACCO: rescaled $N$-body emulator for linear and nonlinear cold/total matter power including massive neutrinos and dynamical dark energy, with $N$-body codes agreeing to $<1\%$ to $k\sim5\,h\,{\rm Mpc}^{-1}$.

## Results

### Emulator design and validity range
The HACC hydro emulator exposed via the hosted server provides two observables. $P_{\rm k,GO}$ is the gravity-only nonlinear matter power spectrum in $[h^{-1}{\rm Mpc}]^3$ versus $k$ in $h\,{\rm Mpc}^{-1}$. $P_{\rm k-ratio}$ is the hydro-to-gravity suppression factor $P_{\rm hydro}/P_{\rm grav}$ (dimensionless). Both have 799 wavenumber bins from $k=0.022$ to $\sim4\,h\,{\rm Mpc}^{-1}$ and are available at $z=0,0.1,0.5,1.0,2.0$.

The design varies 7 parameters for $P_{\rm k-ratio}$ and 2 parameters for $P_{\rm k,GO}$:

| Parameter | Meaning | Range |
|---|---|---|
| $\omega_m = \Omega_m h^2$ | physical matter density | $0.12$ to $0.155$ |
| $\sigma_8$ | rms fluctuation in $8\,h^{-1}{\rm Mpc}$ spheres | $0.7$ to $0.9$ |
| $\kappa_w$ | AGN wind coupling | $2$ to $4$ |
| $e_w$ | AGN energy efficiency | $0.2$ to $1$ |
| $M_{\rm seed}$ | black-hole seed mass [$10^6\,M_\odot$] | $0.6$ to $2.0$ |
| $v_{\rm kin}$ | kinetic wind velocity [$10^4\,{\rm km\,s^{-1}}$] | $0.1$ to $1.2$ |
| $\epsilon_{\rm kin}$ | kinetic feedback efficiency [$10^{-x}$] | $0.02$ to $1.2$ |

The emulator is trained on 110 simulations in $400\,h^{-1}{\rm Mpc}$ boxes. It has no explicit $\sum m_\nu$ parameter, so neutrino effects must be mapped via $\sigma_8$ and $\omega_m$ degeneracy or analytic $f_\nu$ scaling. All computations ran locally or on the hosted hydro server; no high-performance computing facility dispatch was used.

### Fiducial nonlinear $P(k)$ at $z=0$ and $z=1$
A fiducial Planck-like cosmology with $\omega_m=0.142$ to $0.143$ (corresponding to $\Omega_m\sim0.31$ for $h=0.676$) and $\sigma_8=0.811$ was evaluated at $z=0$ and $z=1$. Each prediction contains 799 $k$-bins and is saved to `Pk_GO_z0.0000_prediction.csv` and `Pk_GO_z1.0000_prediction.csv` with publication plots.

Quantitative amplitudes at fixed scales are:

| Redshift | $k$ [$h\,{\rm Mpc}^{-1}$] | $P_{\rm GO}(k)$ [$[h^{-1}{\rm Mpc}]^3$] | Emulator uncertainty |
|---|---|---|---|
| $z=0$ | $0.494$ | $743.5$ to $743.8$ | $0.3$ to $0.5\%$ |
| $z=0$ | $0.997$ | $384.7$ | $0.3$ to $0.5\%$ |
| $z=1$ | $0.494$ | $188.2$ | not quoted separately |
| $z=1$ | $0.997$ | $78.4$ | not quoted separately |

The $z=1$ to $z=0$ growth suppression factor is $\sim3.9$ at $k=0.5\,h\,{\rm Mpc}^{-1}$ (ratio $743.8/188.2$). The spectra show BAO wiggles near $k\sim0.1\,h\,{\rm Mpc}^{-1}$ and a nonlinear rise for $k>0.2\,h\,{\rm Mpc}^{-1}$, where $B(k,z)=P_{\rm nl}/P_{\rm lin}$ deviates from unity. These fiducial amplitudes were verified in the final wave but rely on prior-wave statistics excerpts and were not independently re-extracted with uncertainty bands in that wave.

[[FIGURE 6]]
Figure 6. HACC emulator prediction for gravity-only nonlinear $P(k)$ at $z=0$ for $\omega_m=0.142$, $\sigma_8=0.811$ showing BAO wiggles at $k\sim0.1\,h\,{\rm Mpc}^{-1}$ and nonlinear enhancement at $k>0.2\,h\,{\rm Mpc}^{-1}$.

[[FIGURE 7]]
Figure 7. HACC emulator prediction for gravity-only nonlinear $P(k)$ at $z=1$ for the same fiducial cosmology showing lower amplitude by factor $\sim3.9$ at $k=0.5\,h\,{\rm Mpc}^{-1}$ relative to $z=0$.

### Baryonic feedback suppression
$P_{\rm k-ratio}=P_{\rm hydro}/P_{\rm grav}$ was predicted at $z=0$ for fiducial cosmology with baryonic parameters $\kappa_w=3$, $e_w=0.5$ to $0.6$, $M_{\rm seed}=1$ to $1.3\times10^6\,M_\odot$, $v_{\rm kin}=0.5$ to $0.65\times10^4\,{\rm km\,s^{-1}}$, $\epsilon_{\rm kin}=0.5$ to $0.61$, saved to `Pk-ratio_z0.0000_prediction.csv`.

| $k$ [$h\,{\rm Mpc}^{-1}$] | $P_{\rm hydro}/P_{\rm grav}$ | Suppression |
|---|---|---|
| $0.5$ | $0.993$ | $0.7\%$ |
| $1.0$ | $0.98$ | $2.0\%$ |
| $\sim3.5$ | $0.91$ to $0.92$ | $8$ to $9\%$ |

Baryonic feedback therefore suppresses power by $1$ to $2\%$ at $k=0.5$ to $1\,h\,{\rm Mpc}^{-1}$ at $z=0$, increasing to $\sim8$ to $9\%$ at $k\sim3.5\,h\,{\rm Mpc}^{-1}$. This scale dependence is distinct from the nearly scale-independent neutrino suppression at $k\gg k_{\rm fs}$.

### Parameter degeneracy scan at fixed $k$
Three additional $P_{\rm k,GO}$ predictions at $z=0$ were generated to probe degeneracy between matter density and fluctuation amplitude at fixed $k=0.5$ to $1\,h\,{\rm Mpc}^{-1}$:

* $\omega_m=0.13$, $\sigma_8=0.811$ ($\Omega_m\sim0.28$ for $h=0.676$) saved to `omega13_s811/Pk_GO_z0.0000_prediction.csv`
* $\omega_m=0.155$, $\sigma_8=0.811$ ($\Omega_m\sim0.34$) saved to `omega155_s811/Pk_GO_z0.0000_prediction.csv`
* $\omega_m=0.142$, $\sigma_8=0.75$ saved to `omega142_s75/Pk_GO_z0.0000_prediction.csv`

Each has 799 bins from $0.022$ to $\sim4\,h\,{\rm Mpc}^{-1}$. A fourth point at $\omega_m=0.142$, $\sigma_8=0.85$ was rejected when the tool budget was exhausted. No tabulated $P(k)$ versus $\omega_m$ and $\sigma_8$ at $k=0.494$ and $0.997\,h\,{\rm Mpc}^{-1}$, no overlay comparison plot, and no quantified $\sigma_8$ and $S_8$ (lensing amplitude $S_8=\sigma_8\sqrt{\Omega_m/0.3}$) shift per $0.1\,{\rm eV}$ in $\sum m_\nu$ were produced. The raw CSVs exist but were not reduced to statistics or figures.

### Literature comparison of nonlinear models
Five models were surveyed with published figures extracted.

EuclidEmulator2 (arXiv:2010.11288) emulates $B(k,z)$ to percent level over $0.01\le k\le10\,h\,{\rm Mpc}^{-1}$ and $z=0$ to $3$ in 8-parameter $w_0w_a$CDM+$\sum m_\nu$. Convergence tests show $L=1024\,h^{-1}{\rm Mpc}$ boxes converged at $1\%$ and mass resolution $\ell^{-1}=3\,h\,{\rm Mpc}^{-1}$ converged to $1\%$ to $k\sim5\,h\,{\rm Mpc}^{-1}$ at $z=0$ and $2\%$ to $k\sim10\,h\,{\rm Mpc}^{-1}$, with resolution-correction uncertainty $0.5\%$ at $z=0$ and $\sim1\%$ at $z\sim2$ on a $5\%$ bias.

[[FIGURE 1]]
Figure 1. Ratio of CDM+baryon transfer functions in $N$-body versus synchronous gauge at $z=99$, $z\sim1$ and $z=0$ showing $\sim4\%$ difference at large scales and $\sim1\%$ at $k\sim0.006\,h\,{\rm Mpc}^{-1}$ for EuclidEmulator2 initial conditions.

[[FIGURE 2]]
Figure 2. Convergence of the nonlinear correction $B(k,z)$ with box size $L=512$ to $8192\,h^{-1}{\rm Mpc}$ showing $L=1024\,h^{-1}{\rm Mpc}$ converged at $1\%$ except isolated modes.

[[FIGURE 3]]
Figure 3. Convergence of nonlinear $P(k)$ with mass resolution $\ell^{-1}=1$ to $8\,h\,{\rm Mpc}^{-1}$ showing $\ell^{-1}=3\,h\,{\rm Mpc}^{-1}$ converged within $1\%$ to $k\sim5\,h\,{\rm Mpc}^{-1}$ at $z=0$.

[[FIGURE 4]]
Figure 4. Resolution correction $f_{\rm res}^{3\to8}(k,z)$ for 20 cosmologies showing cosmology-dependent scatter $0.5\%$ at $z=0$ and $\sim1\%$ at $z\sim2$.

Mira-Titan Universe II (arXiv:1705.03388) emulates total matter $P(k)$ over 8 parameters including $\omega_\nu$ (neutrino density) and dynamical dark energy to $k\sim5\,{\rm Mpc}^{-1}$ and $z\le2$ using HACC simulations. Training-set predictions show errors up to $5\%$ in some cases due to partial-run weighting, expected to improve with more runs.

[[FIGURE 5]]
Figure 5. Mira-Titan total matter $P(k)$ predictions for training set with $\omega_\nu=0$ (red) and $\omega_\nu>0$ (blue) showing up to $5\%$ interpolation error from partial-run weighting.

HMCode-2020 (arXiv:2009.01858) is an updated halo-model with BAO damping and massive-neutrino treatment, validated against FrankenEmu and Mira-Titan nodes at $z=0,0.5,1,2$ within $5\%$ error bands. Neutrino-mass-dependent errors are visible, the unpublished Bird et al. neutrino Halofit performs worse than Takahashi 2012 for high neutrino masses, and error at $k>0.5\,h\,{\rm Mpc}^{-1}$ correlates with early dark energy $w_0+w_a$.

[[FIGURE 8]]
Figure 8. HMCode-2020 versus FrankenEmu nodes at $z=0,0.5,1,2$ showing $5\%$ bands and comparison to Mead 2015, Mead 2016, Takahashi 2012 and Smith 2003 Halofit.

[[FIGURE 9]]
Figure 9. Same as previous but for Mira-Titan nodes coloured by neutrino mass showing correlation of error with $\sum m_\nu$.

[[FIGURE 10]]
Figure 10. Performance of three Halofit versions versus Mira-Titan massive-neutrino nodes showing Bird 2012 neutrino Halofit worse than Takahashi 2012 at high mass.

[[FIGURE 11]]
Figure 11. HMCode-2020 error versus Mira-Titan nodes coloured by $w_0+w_a$ showing error at $k>0.5\,h\,{\rm Mpc}^{-1}$ correlates with early dark energy.

Takahashi 2012 revised Halofit (arXiv:1208.2701) recalibrates the Smith et al. formula from high-resolution $N$-body runs. Comparisons to simulations in $2000$, $800$ and $320\,h^{-1}{\rm Mpc}$ boxes and to the Coyote emulator show agreement within $3\%$ at $z=0$ and $1$, with improved small-scale power and BAO damping relative to the original.

[[FIGURE 12]]
Figure 12. $P(k)$ from different box sizes for WMAP5 at $z=0.35$ to $10$ normalized to original Halofit showing convergence and folding method.

[[FIGURE 13]]
Figure 13. $P(k)$ from $L=1000\,h^{-1}{\rm Mpc}$ simulations divided by Cosmic Emulator for ten Coyote models at $z=0$ and $1$ showing $3\%$ agreement.

[[FIGURE 14]]
Figure 14. $P(k)$ for WMAP models at $z=0$ to $3$ multiplied by $k^{1.5}$ comparing revised Halofit (red) to original Halofit (black) and simulations.

[[FIGURE 15]]
Figure 15. BAO-scale $P(k)$ at $0.05<k<0.3\,h\,{\rm Mpc}^{-1}$ normalized to no-wiggle spectrum comparing revised Halofit, original Halofit and closure theory to linear theory.

BACCO (arXiv:2004.06245) provides rescaled $N$-body emulators. Numerical tests show $<1\%$ impact of accuracy parameters, $N$-body codes agree to better than $1\%$ to $k\sim5\,h\,{\rm Mpc}^{-1}$, and the nonlinear $P(k)$ at $z=0$ exceeds linear theory by factors of several at $k>0.2\,h\,{\rm Mpc}^{-1}$.

[[FIGURE 16]]
Figure 16. Projected mass density in BACCO nenya simulation at $z=0$ in $1440$, $360$ and $90\,h^{-1}{\rm Mpc}$ zooms.

[[FIGURE 17]]
Figure 17. Impact of numerical parameters on BACCO nonlinear $P(k)$ at $z=0$ and $1$ showing fractional differences within $\pm1\%$ band.

[[FIGURE 18]]
Figure 18. Euclid code comparison of nonlinear $P(k)$ at $z=0$ from different $N$-body codes relative to BACCO showing $<1\%$ agreement to $k\sim5\,h\,{\rm Mpc}^{-1}$.

[[FIGURE 19]]
Figure 19. BACCO predictions at $z=0$ for nonlinear $P(k)$ versus linear theory, redshift-space correlation function and halo mass function.

## Discussion
The HACC emulator successfully reproduces the expected shape of the nonlinear matter power spectrum. BAO wiggles at $k\sim0.1\,h\,{\rm Mpc}^{-1}$ and the nonlinear boost at $k>0.2\,h\,{\rm Mpc}^{-1}$ are visible in both $z=0$ and $z=1$ fiducial predictions, consistent with EuclidEmulator2, Mira-Titan, HMCode-2020, Halofit and BACCO literature. The measured baryonic suppression of $0.7\%$ at $k=0.5\,h\,{\rm Mpc}^{-1}$ and $2\%$ at $k=1\,h\,{\rm Mpc}^{-1}$ rising to $8$ to $9\%$ at $k\sim3.5\,h\,{\rm Mpc}^{-1}$ agrees with the expectation that feedback suppresses small-scale power, while leaving large scales unaffected.

The central tension is neutrino treatment. The brief expects $R_\nu(k)\approx1-8f_\nu$ at $k\gg k_{\rm fs}$ with $f_\nu=\Omega_\nu/\Omega_m$ and $\Omega_\nu h^2=\sum m_\nu/93.14\,{\rm eV}$. The HACC emulator used here does not expose $\sum m_\nu$, so $R_\nu(k)$, $k_{\rm fs}(z,\sum m_\nu)$, $B(k,z)=P_{\rm nl}/P_{\rm lin}$ and the $\sigma_8$ and $S_8$ shift per $0.1\,{\rm eV}$ could not be quantified directly. Literature shows EuclidEmulator2 and Mira-Titan include $\sum m_\nu$ explicitly and achieve percent-level accuracy, while HMCode-2020 includes an updated neutrino prescription but retains $5\%$ errors correlated with neutrino mass and early dark energy. The attempted workaround of mapping $\sum m_\nu$ to lower $\sigma_8$ at fixed $\omega_m$ was not completed.

Dead ends encountered:

* Direct scan of $\sum m_\nu=0,0.06,0.1,0.2,0.3\,{\rm eV}$ as an emulator parameter failed because the 7-parameter design contains only $\omega_m$ and $\sigma_8$ plus five baryonic parameters.
* Neutrino-mass variant predictions and derived ratios $R_\nu(k)$ and $B(k,z)$ with overlay plots could not be executed before the tool budget was exhausted.
* Complete degeneracy table at $k=0.494$ and $0.997\,h\,{\rm Mpc}^{-1}$ versus $\omega_m$ and $\sigma_8$ with comparison to HMCode-2020 $5\%$ and EuclidEmulator2 $1\%$ bands was blocked after three predictions; the fourth prediction and all statistics and comparison plots were rejected.

## Limitations
What could not be established and why:

* Neutrino suppression amplitude and scale dependence: no $R_\nu(k)$ versus $-8f_\nu$ check, no $k_{\rm fs}(z)$ estimate, and no redshift dependence of suppression, because the emulator lacks $\sum m_\nu$ and the analytic rescaling was not executed due to budget exhaustion.
* Nonlinear boost quantification: $B(k,z)=P_{\rm nl}/P_{\rm lin}$ and BAO damping envelope at $k\sim0.1\,h\,{\rm Mpc}^{-1}$ were not separated because linear $P(k)$ is not a direct emulator output and no comparison plot was produced.
* Parameter degeneracy and robustness: the grid at $k=0.5$ to $1\,h\,{\rm Mpc}^{-1}$ versus $\sum m_\nu$ and $\Omega_m=0.28$ to $0.35$, and emulator versus Halofit and HMCode-2020 comparison, remain incomplete; only three raw CSVs exist without tabulated amplitudes or figures.
* $\sigma_8$ and $S_8$ variation with $\sum m_\nu$ and nonlinear model: not quantified, requiring additional statistics calls that were blocked.
** Fiducial amplitudes at $k=0.5$ and $1\,h\,{\rm Mpc}^{-1}$ for $z=0$ and $z=1$ were not independently verified in the final wave and rely on prior-wave excerpts, so emulator uncertainty $0.3$ to $0.5\%$ and BAO damping claims are not independently verified in that wave.
* The HACC emulator has no explicit $\sum m_\nu$ parameter, so any neutrino response $R_\nu(k)$ would rely on a proxy mapping via $\sigma_8$ and $\omega_m$ and analytic $f_\nu=\Omega_\nu/\Omega_m$ with $\Omega_\nu h^2=\sum m_\nu/93.14\,{\rm eV}$, which was not completed and remains not independently verified.
* Tool budget was exhausted after three predictions in the degeneracy scan, blocking the fourth point at $\sigma_8=0.85$ and all subsequent statistics and overlay plots, and no facility dispatch was used so every computation ran locally or on the hosted server.
* $k$-coverage is $0.022$ to $\sim4\,h\,{\rm Mpc}^{-1}$ versus $0.01$ to $10\,h\,{\rm Mpc}^{-1}$ in EuclidEmulator2, linear $P(k)$ is not a direct emulator output so $B(k,z)=P_{\rm nl}/P_{\rm lin}$ was not computed, and baryonic suppression was evaluated only at $z=0$ for a single feedback parameter set.

## Open directions
1. Compute neutrino response $R_\nu(k)=P(k;\sum m_\nu)/P(k;0)$ via $\sigma_8$ proxy mapping and analytic $-8f_\nu$ check with $k_{\rm fs}(z,\sum m_\nu)$ and overlay plots at $z=0$ and $z=1$.
2. Complete the degeneracy scan at fixed $k=0.5$ and $1\,h\,{\rm Mpc}^{-1}$ versus $\Omega_m=0.28$ to $0.35$ and $\sigma_8=0.7$ to $0.9$ with tabulated $P(k)$ amplitudes, ratios and comparison plots.
3. Quantify nonlinear boost $B(k,z)=P_{\rm nl}/P_{\rm lin}$ and BAO damping envelope at $k\sim0.1\,h\,{\rm Mpc}^{-1}$ by comparing emulator $P_{\rm nl}$ to linear theory or EuclidEmulator2 $B(k,z)$.
4. Cross-validate HACC $P_{\rm k,GO}$ against EuclidEmulator2 percent-level, Mira-Titan, HMCode-2020 $5\%$ and Takahashi Halofit predictions across $k=0.01$ to $5\,h\,{\rm Mpc}^{-1}$ and $z=0$ to $2$.
5. Map baryonic suppression $P_{\rm hydro}/P_{\rm grav}$ variation across the five feedback parameters and redshift $z=0$ to $1$ to separate it from scale-dependent neutrino suppression.
