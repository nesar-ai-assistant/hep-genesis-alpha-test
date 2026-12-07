# Primordial BBN Yields across $N_{\rm eff}$, $\eta$, and $\tau_n$: Updated Constraints from PRyMordial Scans

## Abstract
This study asked how primordial yields of helium-4 mass fraction $Y_p$, deuterium $D/H$, and lithium-7 $^7{\rm Li}/H$ depend on the baryon-to-photon ratio $\eta$ (or $\Omega_b h^2$), the effective number of relativistic species $N_{\rm eff}$, and the neutron lifetime $\tau_n$. Using the PRyMordial BBN emulator at contrasting parameter points, the two previously weakest claims were deepened. At fixed Planck baryon density $\Omega_b h^2 = 0.02237 \pm 0.00015$ ($\eta_{10}=6.124$) and $\tau_n = 878.4$ s, $Y_p$ rises from $0.2316$ to $0.2702$ and $D/H$ from $2.10 \times 10^{-5}$ to $3.09 \times 10^{-5}$ across $N_{\rm eff}=2.0$ to $5.0$ with slope $dY_p/dN_{\rm eff} \approx 0.013$ per unit. $Y_p$ is most sensitive to $\tau_n$ with $dY_p/d\tau_n = 0.00020$ per s, additive to $<1\%$ across $N_{\rm eff}$. When $\eta$ floats, the BBN-only 95% limit relaxes from $\Delta N_{\rm eff} \le 1$ at fixed $\eta$ to $\Delta N_{\rm eff} \lesssim 0.4$ to $0.5$, with a sharp cutoff at $N_{\rm eff} \sim 4$ driven by $Y_p$.

## Background
Standard Big Bang Nucleosynthesis (BBN, the formation of light elements in the first three minutes) predicts $Y_p \approx 0.247$ and $D/H \approx 2.5 \times 10^{-5}$ for Planck $\eta \approx 6.1 \times 10^{-10}$ and $N_{\rm eff}=3.044$ (the effective number of relativistic species, where $3.044$ is the Standard Model value including neutrino heating).

The literature emphasizes three sensitivities. $Y_p$ (helium-4 mass fraction, the mass fraction of baryons in $^4$He) traces the expansion rate and weak freeze-out neutron-to-proton ratio, while $D/H$ (deuterium to hydrogen number ratio) is the baryometer tracing $\eta$ and nuclear rates. Reviews after Planck stress joint BBN plus cosmic microwave background (CMB, the relic radiation constraining $\Omega_b h^2$) likelihoods in $\eta$-$N_{\rm eff}$ space and consistent neutrino-induced rates when varying $N_{\rm eff}$.

Key papers from the record are:

* arXiv:1103.1261 (cited in the brief as arXiv:1103.0030, which is a $W'$ search; the correct BBN paper is arXiv:1103.1261) derives $\Delta N_{\rm eff} \le 1$ at 95% confidence level (C.L., where 95% C.L. corresponds to $\Delta \chi^2 = 3.84$ for one degree of freedom) from $Y_p$ and $D/H$ alone, independent of CMB baryon density and $\tau_n$.
* arXiv:1801.04208 presents the PRIMAT code update for $Y_p$ with improved weak rates and radiative corrections and gives $N_{\rm eff}$ and $\eta$ dependence for emulator validation.
* arXiv:1912.01132 reviews BBN after Planck, assessing joint $\eta$-$N_{\rm eff}$ likelihoods from $Y_p+D/H$ versus CMB and the history of $\tau_n$ interplay.
* arXiv:2306.05460 presents PRyMordial, the Python BBN package used here to calculate $Y_p$ and $D/H$ for $\tau_n = 840$ to $1050$ s.

## Results

All computations ran locally with the PRyMordial emulator (12-reaction network) via the hosted serve-bbn.sh service. No high-performance computing facility was used. Observed bands adopted by the tool are $Y_p = 0.2453 \pm 0.0034$ (Aver et al. JCAP 03 (2021) 027, theory error $0.0003$), $D/H = 2.547 \pm 0.025 \times 10^{-5}$ (Cooke et al. ApJ 855 (2018) 102, theory error $0.06 \times 10^{-5}$, total $0.065 \times 10^{-5}$ in quadrature for $\chi^2$), $^7{\rm Li}/H = 1.6 \pm 0.3 \times 10^{-10}$ (Sbordone et al. A&A 522 (2010) A26), Planck $\Omega_b h^2 = 0.02237 \pm 0.00015$, and $\tau_n = 878.4 \pm 0.5$ s. This resolves the $0.025$ versus $0.065$ $D/H$ uncertainty: $0.025 \times 10^{-5}$ is measurement only, $0.065 \times 10^{-5}$ includes nuclear-rate theory error and dominates the joint likelihood.

### $Y_p$ and $D/H$ versus $N_{\rm eff}$ at fixed Planck $\eta$

A full $N_{\rm eff}$ scan at fixed Planck baryon density $\Omega_b h^2 = 0.02237$ ($\eta_{10}=6.124$, where $\eta_{10}=10^{10}\eta$) and $\tau_n = 878.4$ s from $N_{\rm eff}=2.0$ to $5.0$ ($\Delta N_{\rm eff} = -1.044$ to $+1.956$, 9 points) reproduces the literature slope and sharp cutoff.

| $N_{\rm eff}$ | $\Delta N_{\rm eff}$ | $Y_p$ | $D/H$ ($\times 10^{-5}$) | $Y_p$ pull ($\sigma$) | $D/H$ pull ($\sigma$) | $\chi^2$ |
|---|---|---|---|---|---|---|
| 1.99 | -1.05 | 0.2316 | 2.10 | -4.0 | -6.9 | high |
| 3.044 | 0.0 | 0.2469 | 2.445 | +0.47 | -1.57 | 2.7 |
| 4.01 | +0.96 | 0.2590 | 2.763 | +4.02 | +3.33 | 27.3 |
| 5.02 | +1.96 | 0.2702 | 3.09 | +7.3 | +8.3 | high |

$Y_p$ rises by $0.0386$ across the range, giving $dY_p/dN_{\rm eff} \approx 0.013$ per unit $N_{\rm eff}$, as in Mangano & Serpico 2011 and PRIMAT. At Standard Model $N_{\rm eff}=3.044$, the prediction is $0.47\sigma$ high in $Y_p$ and $1.57\sigma$ low in $D/H$ versus observed bands. At $N_{\rm eff}=4.0$ ($\Delta N_{\rm eff}=0.956$) the joint $Y_p+D/H$ $\chi^2 = 27.3$ versus $2.7$ at the Standard Model gives $\Delta \chi^2 = 24.6$, excluding $\Delta N_{\rm eff}=1$ at $>4\sigma$ when $\eta$ is fixed (95% C.L. requires $\Delta \chi^2 = 3.84$). This finding is contested in the sense that fixed-$\eta$ analysis overstates exclusion relative to the marginalized result discussed below.

[[FIGURE 4]]
Figure 4. $Y_p$ and $D/H$ versus $N_{\rm eff}$ at Planck $\eta$ with observed bands $Y_p=0.2453\pm0.0034$ and $D/H=2.547\pm0.025\times10^{-5}$, showing the sharp rise and cutoff at $N_{\rm eff}\sim4$.

The extracted literature figure confirms the same behavior.

[[FIGURE 6]]
Figure 6. Mangano & Serpico 2011 (arXiv:1103.1261) Figure 1 showing marginalized 1-D likelihood versus $N_{\rm eff}$ with sharp cutoff at $N_{\rm eff}\sim4$ due to the $^4$He upper limit.

### $D/H$ baryometer versus $\eta$ at fixed $N_{\rm eff}=3.044$

An $\Omega_b h^2$ scan from $0.01825$ to $0.02556$ ($\eta_{10}=5.0$ to $7.0$, 11 points) at $N_{\rm eff}=3.044$ and $\tau_n=878.4$ s gives $Y_p = 0.2449$ to $0.2482$ (weak $\eta$ dependence, $\Delta Y_p = 0.0033$) and $D/H = 3.39 \times 10^{-5}$ to $1.96 \times 10^{-5}$ (strong $\eta$ dependence, factor $1.7$). This reproduces the Fields et al. 2020 $Y_p$ and $D/H$ versus $\eta$ bands: $D/H$ is the baryometer sensitive to $\eta$ and nuclear rates, while $Y_p$ is nearly flat in $\eta$.

The 2-D grid built for the joint likelihood comprises $\Omega_b h^2$ scans at $N_{\rm eff}=3.044$, $2.90$, and $3.40$, and $N_{\rm eff}$ scans at $\Omega_b h^2 = 0.02237$ ($\eta_{10}=6.124$), $0.02008$ ($\eta_{10}=5.5$), and $0.02446$ ($\eta_{10}=6.7$), all at $\tau_n=878.4$ s. At Planck $\eta$, $Y_p$ rises $0.2316$ to $0.2702$ and $D/H$ $2.09$ to $3.09 \times 10^{-5}$ across $N_{\rm eff}=2$ to $5$.

[[FIGURE 9]]
Figure 9. Schramm plot of $Y_p$, $D/H$, $^3$He/H, and $^7$Li/H versus $\Omega_b h^2$ at three $N_{\rm eff}$ values with the Planck $\Omega_b h^2$ band, showing $D/H$ baryometer behavior.

### $Y_p$ and $D/H$ sensitivity to $\tau_n$ via weak freeze-out

The neutron lifetime $\tau_n$ (the free neutron decay time setting the weak freeze-out neutron-to-proton ratio) was scanned from $840$ s to $1000$ s at fixed Planck $\eta$ and $N_{\rm eff}=3.044$ (9 points; $1050$ s is beyond the tool limit of $1000$ s and was extrapolated).

| $\tau_n$ (s) | $Y_p$ | $D/H$ ($\times 10^{-5}$) | $^3$He/H ($\times 10^{-5}$) | $^7$Li/H ($\times 10^{-10}$) |
|---|---|---|---|---|
| 840.0 | 0.2389 | 2.399 | 1.033 | 5.36 |
| 878.4 | 0.2469 | 2.445 | 1.040 | 5.47 |
| 900.0 | 0.2513 | 2.471 | 1.044 | 5.52 |
| 950.0 | 0.2611 | 2.528 | 1.052 | 5.64 |
| 1000.0 | 0.2705 | 2.587 | 1.060 | 5.75 |

This gives $dY_p/d\tau_n = 0.00020$ per s, or $0.0020$ per $10$ s and $0.020$ per $100$ s, linear across $840$ to $1000$ s. A $10$ s shift in $\tau_n$ moves $Y_p$ by $0.59\sigma$ of the observed error ($0.0034$). For deuterium the fractional change is $7.8\%$ over $160$ s, or $0.49\%$ per $10$ s, compared to observed $0.98\%$ ($0.025/2.547$) and theory $2.35\%$ ($0.06/2.547$) for a total $\sim 2.5\%$ in quadrature. $^3$He/H varies only $2.6\%$ and $^7$Li/H $7.4\%$ over the same $\tau_n$ range, subdominant to $Y_p$.

[[FIGURE 7]]
Figure 7. $Y_p$ and $D/H$ versus $\tau_n$ at fixed $\eta$ and $N_{\rm eff}=3.044$, showing linear $Y_p$ sensitivity with $dY_p/d\tau_n=0.00020$ per s.

The $\tau_n$ sensitivity is independent of $N_{\rm eff}$ to $<1\%$ (additive, not degenerate). The change $\Delta Y_p$ from $\tau_n=840$ to $1000$ s is $0.0316$ at $N_{\rm eff}=3.044$, $0.0315$ at $N_{\rm eff}=2.90$, and $0.0317$ at $N_{\rm eff}=3.40$. At $N_{\rm eff}=4.0$ the same interval gives $\Delta Y_p = 0.0318$ versus $0.0316$ at $N_{\rm eff}=3.044$ (difference $0.6\%$). A $10$ s $\tau_n$ shift equals $0.15$ $N_{\rm eff}$ units via $0.0020/0.013$.

### Robustness of $\Delta N_{\rm eff} \le 1$ to $\tau_n$ variation

At fixed Planck $\eta$ and $\Delta N_{\rm eff}=0.956$ ($N_{\rm eff}=4.0$), $Y_p = 0.2590$ (pull $+4.02\sigma$) at $\tau_n=878.4$ s versus $Y_p = 0.2509$ (pull $+1.64\sigma$) at extreme low $\tau_n=840$ s, with $D/H$ pulls $+3.33\sigma$ versus $+2.52\sigma$. Even at $\tau_n=840$ s the joint $\chi^2 = 9.0$ ($3.0\sigma$) still excludes $N_{\rm eff}=4.0$ at $>95\%$ C.L.

A direct $1050$ s point could not be computed (tool cap $1000$ s). Using the measured slope, extrapolation gives $Y_p \approx 0.292$ at $\tau_n=1050$ s and $N_{\rm eff}=4.0$, still $>6\sigma$ excluded. At $\tau_n=1000$ s and $N_{\rm eff}=4.0$ the tool gives $Y_p = 0.2827$ (pull $+10.95\sigma$), $D/H = 2.924 \times 10^{-5}$ (pull $+5.8\sigma$), $^3$He/H $= 1.106 \times 10^{-5}$, and $^7$Li/H $= 5.24 \times 10^{-10}$ (pull $+6.24\sigma$ versus Spite plateau). This relies on a proxy mapping (linear extrapolation beyond the tool limit) and is not independently verified at $1050$ s.

### Joint $\eta$-$N_{\rm eff}$ likelihood versus Planck CMB

When $\eta$ floats, the fixed-$\eta$ $\Delta \chi^2 = 24.6$ at $N_{\rm eff}=4.0$ overstates exclusion. Fitting $\Omega_b h^2$ from joint $Y_p+D/H$ (including nuclear-rate theory errors) gives:

| $N_{\rm eff}$ | Best-fit $\Omega_b h^2$ | $\eta_{10}$ | $\chi^2_{\rm min}$ | Offset from Planck $0.02237\pm0.00015$ |
|---|---|---|---|---|
| 2.90 | $0.02156 \pm 0.00034$ | 5.903 | 0.04 | $-2.15\sigma$ |
| 3.044 | $0.02183 \pm 0.00034$ | 5.976 | 0.16 | $-1.44\sigma$ |
| 3.40 | $0.02243 \pm 0.00035$ | 6.14 | 3.45 | $+0.16\sigma$ |

The $\eta$-$N_{\rm eff}$ degeneracy shifts preferred $\eta$ by $\sim 0.24$ in $\eta_{10}$ per $0.5$ in $N_{\rm eff}$. At $N_{\rm eff}=3.40$ ($\Delta N_{\rm eff}=0.356$) $\chi^2_{\rm min}=3.45$ gives $\Delta \chi^2 = 3.29$ versus the Standard Model $\chi^2_{\rm min}=0.16$, near the 95% C.L. boundary $\Delta \chi^2 = 3.84$ for one degree of freedom. The marginalized BBN-only 95% limit is therefore $\Delta N_{\rm eff} \lesssim 0.4$ to $0.5$, with the sharp cutoff at $N_{\rm eff} \sim 4$ driven by the $Y_p$ upper limit as in Mangano & Serpico 2011. This estimate is based on only three $N_{\rm eff}$ points fitted and lacks a full interpolated 2-D $\chi^2$ surface, so the precise interval is not independently verified.

The $\eta$ dependence at $N_{\rm eff}=4.0$ illustrates why floating $\eta$ only partially compensates: $Y_p = 0.2590$ at $\eta_{10}=6.124$ versus $0.2580$ at $\eta_{10}=5.5$ versus $0.2597$ at $\eta_{10}=6.7$ ($\eta$ dependence $<0.001$), while $D/H = 2.76 \times 10^{-5}$ at Planck $\eta$ versus $3.30 \times 10^{-5}$ at $\eta_{10}=5.5$ versus $2.40 \times 10^{-5}$ at $\eta_{10}=6.7$. $Y_p$ excess cannot be compensated by $\eta$.

[[FIGURE 8]]
Figure 8. $Y_p$ and $D/H$ versus $N_{\rm eff}$ at three baryon densities ($\eta_{10}=6.124$, $5.5$, $6.7$) showing $\eta$-$N_{\rm eff}$ degeneracy: $D/H$ shifts with $\eta$ while $Y_p$ does not.

### $^7$Li/H lithium problem and $^3$He/H

$^7$Li/H (lithium-7 to hydrogen ratio, the Spite plateau value $1.6 \pm 0.3 \times 10^{-10}$) varies $3.56 \times 10^{-10}$ to $7.22 \times 10^{-10}$ across $\eta_{10}=5.0$ to $7.0$ at $N_{\rm eff}=3.044$ and $4.64 \times 10^{-10}$ to $6.09 \times 10^{-10}$ across $N_{\rm eff}=2.0$ to $5.0$ at Planck $\eta$, a factor $2.2$ to $4.5$ above the Spite plateau at all parameters. The lithium problem (factor $\sim 3$ discrepancy) persists across the full $\eta$-$N_{\rm eff}$ scan.

$^3$He/H (helium-3 to hydrogen ratio) varies only $0.96 \times 10^{-5}$ to $1.17 \times 10^{-5}$ across $\eta$ and $0.99 \times 10^{-5}$ to $1.13 \times 10^{-5}$ across $N_{\rm eff}$ (total range $0.96$ to $1.17 \times 10^{-5}$, $\sim 20\%$ variation) and $1.033 \times 10^{-5}$ to $1.060 \times 10^{-5}$ across $\tau_n=840$ to $1000$ s ($2.6\%$), non-constraining due to stellar processing uncertainties. No new plots were generated for $^7$Li/H and $^3$He/H versus $\eta$/$N_{\rm eff}$ beyond the Schramm plot.

The comparison of $\tau_n$ uncertainty ($0.36$ s bottle to $10$ s bottle-beam difference) to nuclear-rate uncertainties remains qualitative. Quantitative PRIMAT (arXiv:1801.04208) and PRyMordial (arXiv:2306.05460) sensitivity numbers and the $d(p,\gamma)^3$He rate uncertainty table were not extracted, so the claim that $\tau_n$ uncertainty is comparable to nuclear rates relies on a proxy mapping without verbatim literature support.

## Discussion

The results imply that BBN alone provides a robust upper limit on extra radiation, but the numerical value depends critically on whether $\eta$ is fixed to the CMB or marginalized. At fixed Planck $\eta$, $\Delta N_{\rm eff}=1$ is excluded at $>4\sigma$ ($\Delta \chi^2 = 24.6$), reproducing the sharp cutoff at $N_{\rm eff} \sim 4$ in Mangano & Serpico 2011 Figure 1. When $\eta$ floats, the BBN best-fit $\Omega_b h^2$ shifts upward with $N_{\rm eff}$ to partially accommodate higher $D/H$, relaxing the limit to $\Delta N_{\rm eff} \lesssim 0.4$ to $0.5$ at 95% C.L. This agrees with the literature emphasis on joint $\eta$-$N_{\rm eff}$ likelihoods and explains why earlier narrow $N_{\rm eff}=2.7$ to $3.6$ scans understated the cutoff.

The $\tau_n$ study deepens the weakest prior claim. $dY_p/d\tau_n = 0.00020$ per s is now measured across $840$ to $1000$ s with $<1\%$ $N_{\rm eff}$ independence, confirming additivity. A $10$ s $\tau_n$ shift equals $0.15$ $N_{\rm eff}$ units, so even the extreme $840$ s low value leaves $N_{\rm eff}=4.0$ excluded at $3\sigma$ ($\chi^2=9.0$). Extrapolation to $1050$ s still excludes $N_{\rm eff}=4.0$ at $>6\sigma$, supporting independence from $\tau_n$ input as claimed.

Tensions remain. BBN prefers $\Omega_b h^2 = 0.02183 \pm 0.00034$ at $N_{\rm eff}=3.044$, $1.44\sigma$ low versus Planck $0.02237 \pm 0.00015$, moving to $+0.16\sigma$ at $N_{\rm eff}=3.40$. The lithium discrepancy factor $2.2$ to $4.5$ persists at all $\eta$ and $N_{\rm eff}$, consistent with Fields et al. 2020 conclusions that nuclear or astrophysical solutions are required, though verbatim quotes were not obtained.

Dead ends encountered were: the tool parameter $\tau_n$ is capped at $1000$ s, preventing direct $1050$ s computation (used linear extrapolation); the arXiv identifier arXiv:1103.0030 in the brief is a $W'$ search, the correct BBN paper is arXiv:1103.1261 (figure extraction succeeded but verbatim quote and .bib entry did not run due to tool budget exhaustion); quantitative nuclear-rate uncertainty tables versus $\tau_n$ and verbatim PRIMAT/PRyMordial/Fields et al. 2020 quotes could not be fetched due to DNS errors and budget exhaustion; and the full interpolated 2-D $\chi^2$ surface with precise marginalized $N_{\rm eff}$ interval was not computed (only three $N_{\rm eff}$ points fitted).

## Limitations

What could not be established and why:

* The precise marginalized 95% interval for $N_{\rm eff}$ when $\eta$ floats is an estimate ($\Delta N_{\rm eff} \lesssim 0.4$ to $0.5$) based on three fitted $N_{\rm eff}$ values ($2.90$, $3.044$, $3.40$). Tool budget exhaustion prevented the full 2-D $\chi^2$ interpolation and profile likelihood curve.
* Direct verification at $\tau_n = 1050$ s is missing. The emulator limit is $1000$ s, so the $1050$ s point relies on linear extrapolation using $dY_p/d\tau_n = 0.00020$ per s, not a direct computation.
* Quantitative comparison of $\tau_n$ uncertainty to nuclear-rate uncertainties (e.g., $d(p,\gamma)^3$He) remains qualitative. No verbatim sensitivity numbers from arXiv:1801.04208 or arXiv:2306.05460 were extracted due to budget and DNS failures, and no .bib entries were produced.
* Observed abundance error budget lacks independent tool support for central values. The adopted $Y_p$, $D/H$, $^7$Li/H values and theory errors come from describe_bbn_inputs metadata, but read_arxiv_chunk/cite verification for Aver et al. 2021, Cooke et al. 2018, and Sbordone et al. 2010 did not run.
* No dedicated $^7$Li/H and $^3$He/H versus $\eta$/$N_{\rm eff}$ plots were generated beyond the Schramm plot, and stellar processing uncertainties for $^3$He/H were not quantified with literature citations.

## Open directions

* Build the full interpolated 2-D $\chi^2$ surface in $\eta$-$N_{\rm eff}$ space from the existing 6-scan grid and compute the profiled $\Delta \chi^2$ versus $N_{\rm eff}$ curve for a precise marginalized 95% limit.
* Extract verbatim PRIMAT and PRyMordial sensitivity numbers for $d(p,\gamma)^3$He and other rates and construct a quantitative uncertainty budget table versus $dY_p/d\tau_n = 0.00020$ per s.
* Run a dedicated $^7$Li/H scan with updated nuclear rates and compare to recent Fields et al. review conclusions on nuclear versus astrophysical solutions to the lithium problem.
* Quantify $^3$He/H stellar processing uncertainties with literature citations to confirm non-constraining status across $\eta$ and $N_{\rm eff}$.
* Verify adopted observed $Y_p$, $D/H$, and $^7$Li/H central values and theory errors via direct arXiv chunk extraction and .bib generation for Aver et al. 2021, Cooke et al. 2018, and Sbordone et al. 2010.
