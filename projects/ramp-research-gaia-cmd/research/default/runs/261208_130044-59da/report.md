# Gaia DR2/DR3 Colour-Magnitude Diagrams and Stellar Population Constraints: Reproduction of the 100 pc HRD and Literature Synthesis

## Abstract
This survey asked whether Gaia DR2 and DR3 colour-magnitude diagrams (CMDs, observational Hertzsprung-Russell diagrams) can be reproduced with public tools and what they imply for stellar populations. We reproduced the Gaia DR2 100 pc solar-neighbourhood HRD with $212,728$ stars after quality filtering, quantified distance-dependent completeness and the luminosity function, and produced kinematic and specialized-sequence diagnostics. Literature synthesis shows DR3 adds $34$ months of data, low-resolution spectra and Apsis (Astrophysical Parameters Inference System) parameters for population work, but quantitative morphology and verbatim literature anchoring remain incomplete due to tool budget limits.

## Background
Gaia DR2 (2018) delivered high-precision astrometry and $G$, $BP$, $RP$ photometry for $\sim 1.3$ billion sources. The foundational HRD paper presented a filtered all-sky density CMD with $65,921,112$ stars after quality cuts, using $M_G = G + 5 \log_{10}(parallax/100)$ where $parallax$ is in $\mathrm{mas}$ and colour $BP-RP$, and revealed fine structure in the main sequence, giant branch and white dwarf sequence (arXiv:1804.09378).

Follow-up studies identified new features in that HRD. The Jao gap near $M_G \sim 10$ $\mathrm{mag}$ on the lower main sequence appears as a diagonal dip linked to the partially to fully convective transition near spectral type M3V and $^3$He mixing (arXiv:1807.07770). The white dwarf cooling sequence shows a bifurcation into hydrogen-rich and helium-rich branches and a pile-up from core crystallization with latent-heat release (arXiv:1805.07008).

Gaia EDR3/DR3 (2020-2023) improved parallaxes and photometry and added $BP/RP$ low-resolution spectra and Apsis astrophysical parameters for $\sim 470$ million stars, enabling homogeneous extinction-corrected HRDs from OBA to ultracool dwarfs (arXiv:2206.05864). Population synthesis now confronts synthetic CMDs and luminosity functions $N(M_G)$ (number of stars per absolute-magnitude bin) against Gaia counts to constrain the initial mass function (IMF, distribution of stellar masses at birth), star-formation history (SFH), binary fraction and white dwarf ages, using GaiaUnlimited selection functions and kinematic decomposition by tangential velocity $V_T = 4.74 \mu / parallax$ where $\mu$ is total proper motion in $\mathrm{mas\,yr^{-1}}$ and $parallax$ in $\mathrm{mas}$ gives $V_T$ in $\mathrm{km\,s^{-1}}$.

## Results

### Reproduction of the Gaia DR2 100 pc observational HRD
We fetched a Gaia DR2 sample with $parallax \ge 10$ $\mathrm{mas}$ and $parallax\_over\_error > 10$ from a bundled snapshot because the live archive was unavailable. The fetch returned $439,019$ sources to $gaia\_sample.csv$ in $runs/261208\_130044$.

We applied Babusiaux et al. (2018) quality filters that require precise photometry and astrometry. The filters kept $212,728$ of $439,019$ stars, a retention of $48.5\%$, which exactly matches the published $100$ $\mathrm{pc}$ count of $212,728$ in Fig. 5c. This sample is a solar-neighbourhood subset and is not the $65.9$ million all-sky filtered catalog.

| Filter (applied alone) | Stars removed | Purpose |
|---|---|---|
| $G$ flux signal-to-noise $>50$ | $55,870$ | Keeps $G$ photometry to $\sim 2\%$ |
| $BP/RP$ flux signal-to-noise $>20$ | $152,502$ | Keeps colour to $\sim 5\%$ |
| $phot\_bp\_rp\_excess\_factor$ cut | $159,033$ | Removes blended $BP/RP$ |
| Astrometry cut ($astrometric\_chi2$, $visibility\_periods$) | $195,600$ | Removes poor astrometric solutions, precursor to $RUWE < 1.4$ |

Absolute magnitudes were computed as $M_G = G + 5 \log_{10}(parallax/{\rm mas}) -10$ for $212,728$ stars with no extinction correction, which is valid within $100$ $\mathrm{pc}$. The $parallax\_over\_error >10$ cut makes $1/parallax$ a safe distance estimator and limits Lutz-Kelker bias (systematic distance bias from inverting noisy parallaxes). The resulting $M_G$ spans $-1.74$ $\mathrm{mag}$ to $16.47$ $\mathrm{mag}$ and $BP-RP$ spans $-1$ $\mathrm{mag}$ to $5$ $\mathrm{mag}$, saved to $gaia\_cmd.csv$.

The literature all-sky HRD provides context for the reproduction.

[[FIGURE 7]]
Figure 7. Full Gaia DR2 colour-magnitude diagram with quality filters showing $65,921,112$ stars and the square-root density scale.

Our $100$ $\mathrm{pc}$ density CMD reproduces the morphology of Babusiaux et al. (2018) Fig. 5c.

[[FIGURE 16]]
Figure 16. Density CMD for $212,728$ stars within $100$ $\mathrm{pc}$ with $300 \times 300$ bins, $BP-RP$ from $-1$ to $5$ $\mathrm{mag}$ and $M_G$ from $17$ to $-5$ $\mathrm{mag}$ inverted, showing main sequence, binary sequence, red clump and white dwarf sequence.

The diagram shows a main sequence from $M_G \sim 5$ $\mathrm{mag}$ to $15$ $\mathrm{mag}$, a binary sequence $\sim 0.75$ $\mathrm{mag}$ above it (unresolved equal-mass binaries are twice as luminous), a red clump near $BP-RP \sim 1.2$ $\mathrm{mag}$ and $M_G \sim 0.5$ $\mathrm{mag}$, and a white dwarf sequence in the lower left. These morphology claims remain qualitative visual inspection only and are not independently verified by histograms or percentiles, as noted by the critic.

### Distance shells and luminosity function completeness
We compared volume-limited shells to test completeness and extinction.

| Shell | Distance limit | Stars | Volume relative to $100$ $\mathrm{pc}$ |
|---|---|---|---|
| $d < 25$ $\mathrm{pc}$ | $25$ $\mathrm{pc}$ | $3,724$ | $1/64$ |
| $d < 50$ $\mathrm{pc}$ | $50$ $\mathrm{pc}$ | $29,683$ | $1/8$ |
| $d < 100$ $\mathrm{pc}$ | $100$ $\mathrm{pc}$ | $212,728$ | $1$ |

[[FIGURE 17]]
Figure 17. Distance-shell HRDs for $d < 25$ $\mathrm{pc}$, $d < 50$ $\mathrm{pc}$ and $d < 100$ $\mathrm{pc}$ showing volume-limited parallax selection but magnitude-limited $G$ completeness.

Nearby shells reach fainter $M_G$, which demonstrates that the $100$ $\mathrm{pc}$ sample is magnitude-limited in apparent $G$ and incomplete at the faint end. Extinction is negligible within $100$ $\mathrm{pc}$, so no correction was applied.

The luminosity function $N(M_G)$ quantifies this incompleteness.

[[FIGURE 18]]
Figure 18. Luminosity function $N(M_G)$ for $212,728$ stars showing the fraction fainter than the Sun and the scaled $25$ $\mathrm{pc}$ counts exceeding $100$ $\mathrm{pc}$ at faint magnitudes.

Key numbers are:

* $92.7\%$ of stars ($197,271$ of $212,728$) are fainter than the Sun at $M_G = 4.67$ $\mathrm{mag}$, so M dwarfs (low-mass red stars) dominate the census.
* Binned $N(M_G)$ in $37$ bins of width $\sim 0.49$ $\mathrm{mag}$ from $M_G = -1.74$ $\mathrm{mag}$ to $16.47$ $\mathrm{mag}$ rises from $8$ stars at $M_G = -1.74$ to $-1.25$ $\mathrm{mag}$ to a peak of $20,061$ stars at $M_G = 10.56$ to $11.06$ $\mathrm{mag}$, then falls to $5$ stars at $M_G = 15.98$ to $16.47$ $\mathrm{mag}$.
* Scaled $25$ $\mathrm{pc}$ counts with volume ratio $64\times$ exceed $100$ $\mathrm{pc}$ counts at faint $M_G$, which quantifies faint-end incompleteness.

Raw $N(M_G)$ therefore cannot constrain IMF, SFH, binary fraction or white dwarf age without volume and completeness correction. Only one full-sample histogram was produced; per-shell $0.5$ $\mathrm{mag}$ histograms and $M_G$, $BP-RP$ and $parallax\_over\_error$ percentiles were not completed due to tool budget.

### Kinematic decomposition by tangential velocity
We sliced the HRD by tangential velocity $V_T = 4.74 \mu / parallax$ to separate Galactic populations (thin disk, thick disk and halo).

| Kinematic slice | $V_T$ range | Stars | Fraction of $212,728$ |
|---|---|---|---|
| Thin disk | $V_T < 40$ $\mathrm{km\,s^{-1}}$ | $134,733$ | $63.3\%$ |
| Thick disk | $60 < V_T < 150$ $\mathrm{km\,s^{-1}}$ | $34,183$ | $16.1\%$ |
| Halo | $V_T > 200$ $\mathrm{km\,s^{-1}}$ | $472$ | $0.22\%$ |

[[FIGURE 19]]
Figure 19. Velocity-sliced HRDs for thin disk, thick disk and halo selections showing population-dependent CMD morphology.

[[FIGURE 20]]
Figure 20. Mean tangential velocity map across the CMD for $212,728$ stars.

The thin-disk slice dominates and shows a tight main sequence and red clump. The thick-disk slice is sparser and bluer, and the halo slice contains only $472$ stars with a broad, metal-poor main sequence. The mean $V_T$ map shows higher velocities above the main sequence and on the white dwarf sequence, consistent with older populations.

### White dwarf sequence
We isolated white dwarfs (compact stellar remnants) with $M_G > 3.25 \times (BP-RP) + 9.63$, following Babusiaux et al. (2018) Fig. 13.

[[FIGURE 21]]
Figure 21. Zoom on $11,007$ white dwarfs ($5.2\%$ of $212,728$ stars) showing bifurcation and crystallization pile-up.

The selection yields $11,007$ white dwarfs, or $5.2\%$ of the $100$ $\mathrm{pc}$ sample. The zoom shows a bifurcation into hydrogen-rich (A) and helium-rich (B) tracks and an overdensity from crystallization pile-up where latent heat slows cooling. No quantitative bifurcation ratio or pile-up significance test was produced; the interpretation remains visual and is not independently verified.

### Hyades cluster and field comparison
We extracted Hyades members by parallax and proper motion.

[[FIGURE 22]]
Figure 22. Hyades HRD with $315$ members at mean distance $47.0$ $\mathrm{pc}$ compared to the field showing a razor-thin single-age sequence.

The selection used $parallax = 19$ to $24$ $\mathrm{mas}$, $pmra = 80$ to $140$ $\mathrm{mas\,yr^{-1}}$, $pmdec = -60$ to $-10$ $\mathrm{mas\,yr^{-1}}$, $l = 160$ to $200$ $\mathrm{deg}$ and $b = -42$ to $-2$ $\mathrm{deg}$. It yields $315$ members at mean distance $47.0$ $\mathrm{pc}$ with a razor-thin main sequence consistent with a single age of $\sim 700$ $\mathrm{Myr}$, in contrast to the broad field spread from mixed ages and metallicities.

### Infrared HRD and variable stars and sky distribution
We cross-matched to 2MASS (Two Micron All Sky Survey) infrared photometry.

[[FIGURE 23]]
Figure 23. Infrared HRD in $J-K_s$ versus $M_G$ for $200,814$ of $212,728$ stars ($94.4\%$ matched) showing a metallicity-insensitive main sequence.

The infrared CMD uses $J-K_s$ colour versus $M_G$ and shows a tighter main sequence because infrared colours are less sensitive to metallicity. Faint white dwarfs drop out due to 2MASS sensitivity limits.

Variable stars were flagged from the Gaia variable flag.

[[FIGURE 24]]
Figure 24. Variable star overlay with $1,103$ variables ($0.52\%$ of $212,728$ stars) concentrated on the lower main sequence.

The $1,103$ variables ($0.52\%$) concentrate on the lower main sequence as flaring or spotted M dwarfs. No bright Cepheid or RR Lyrae variables appear within $100$ $\mathrm{pc}$, as expected for their rarity.

The sky distribution in Galactic coordinates shows near-isotropy with structure from the selection.

[[FIGURE 25]]
Figure 25. Sky map in Galactic coordinates for $212,728$ stars showing the Hyades overdensity at $l = 180$ $\mathrm{deg}$, $b = -22$ $\mathrm{deg}$ and scanning-law gaps.

The map shows the Hyades overdensity at $l = 180$ $\mathrm{deg}$, $b = -22$ $\mathrm{deg}$ and empty patches imprinted by the Gaia DR2 scanning law through the $visibility\_periods\_used$ cut.

### Gaia DR3 Apsis and extinction-corrected CMD
Gaia DR3 is based on $34$ months of data from $25$ July $2014$ to $28$ May $2017$, compared to $22$ months for DR2, with improved parallaxes and photometry and new $BP/RP$ low-resolution spectra for $\sim 100$ million stars and Apsis parameters for $\sim 470$ million stars. These numbers are reported in the literature but were not independently verified with verbatim quotes due to tool budget.

Apsis comprises $13$ modules. GSP-Phot (General Stellar Parametrizer from photometry) provides homogeneous effective temperature $T_{\rm eff}$, surface gravity $\log g$, metallicity and line-of-sight extinction $A_0$/$A_G$ and reddening $E(BP-RP)$ from $BP/RP$ spectral shape plus apparent flux levels constrained by isochrone models and parallaxes. Specialized modules include ESP-HS (hot stars to $50,000$ $\mathrm{K}$), ESP-UCD (ultracool dwarfs), ESP-CS (cool stars), GSP-Spec (spectroscopy) and FLAME (evolutionary parameters).

[[FIGURE 1]]
Figure 1. Apsis workflow showing input data and dependencies among $13$ modules producing astrophysical parameters in Gaia DR3.

[[FIGURE 3]]
Figure 3. Example $BP/RP$ model and observed spectra rescaled to $G = 15$ $\mathrm{mag}$ showing variation with $T_{\rm eff}$ and $A_0$, with $BP$ covering $325$ to $680$ $\mathrm{nm}$ and $RP$ covering $610$ to $1050$ $\mathrm{nm}$ in $120$ pixels each.

[[FIGURE 6]]
Figure 6. HR diagram showing parameter spaces covered by Apsis stellar modules from ultracool dwarfs to $50,000$ $\mathrm{K}$ hot stars.

Temperature-extinction degeneracy limits accuracy from optical low-resolution spectra alone, because a cool low-extinction star can mimic a hot high-extinction star. Validation uses repeat observations and cross-checks.

[[FIGURE 12]]
Figure 12. Distribution of $A_0$ from GSP-Phot versus $A_0$ from ESP-HS with the identity line and fits for targets cooler and hotter than $10,000$ $\mathrm{K}$.

[[FIGURE 13]]
Figure 13. Total Galactic extinction map of the Chamaeleon region at optimal HEALPix levels $6$ to $9$ showing spatial extinction structure.

Homogeneous HRD coverage is demonstrated per module.

[[FIGURE 11]]
Figure 11. Distribution in colour-magnitude space of sources with Apsis products per module with density colour-coding and the whole Gaia DR3 sample in grey for reference.

FLAME evolutionary parameters add age and stage information.

[[FIGURE 14]]
Figure 14. FLAME HR diagrams of luminosity versus $T_{\rm eff}$ colour-coded by evolutionary stage and age for $parallax\_over\_error >10$ samples.

[[FIGURE 15]]
Figure 15. FLAME HR diagrams colour-coded by age showing the red clump in grey without age values.

All DR3 Apsis figures were extracted to $runs/261208\_130044/figures\_2206.05864/$ as $fig01.png$, $fig04.png$, $fig07.png$, $fig10.png$, $fig14.png$, $fig16.png$ and $fig24\_1.png$/$fig24\_2.png$, but without verbatim caption extraction.

### Selection function and population synthesis constraints
Interpreting $N(M_G)$ requires the GaiaUnlimited empirical DR3 selection function. Completeness varies strongly with scanning law and source density and is modeled via the $M_{10}$ parameter on HEALPix (Hierarchical Equal Area isoLatitude Pixelization) order $7$ and adaptive order $10$, predicting completeness to a few percent root-mean-square across sky. The function is queried via $DR3SelectionFunctionTCG$ in the $gaiaunlimited$ Python package, and subsample selection functions are available for any Gaia-contained sample. Without this correction, raw counts cannot constrain IMF, SFH, binary fraction or white dwarf age.

Literature population synthesis confronting the Gaia DR3 HRD with the Besançon Galaxy Model finds a star-formation burst in the Galactic disk $2$ to $4$ $\mathrm{Gyr}$ ago and constraints on composite IMF slopes $\alpha_2$ and $\alpha_3$, while the halo white dwarf luminosity function cut-off yields an age of $\sim 12 \pm 0.5$ $\mathrm{Gyr}$. This result is not independently verified in this run and relies on literature synthesis without verbatim quotes, and it demonstrates that volume and completeness-corrected samples are required to avoid over-interpreting raw $N(M_G)$.

## Discussion
The $100$ $\mathrm{pc}$ reproduction agrees with the literature where tested and diverges where the sample differs. The $212,728$-star count after Babusiaux filters exactly matches Babusiaux et al. (2018) Fig. 5c for $parallax \ge 10$ $\mathrm{mas}$ and $parallax\_over\_error > 10$, which confirms the workflow for a volume-limited solar-neighbourhood subset. The same workflow does not reproduce the $65.9$ million all-sky filtered catalog, because the fetched sample is limited to $100$ $\mathrm{pc}$ and is magnitude-limited in $G$.

The distance-shell and luminosity-function results imply that raw stellar counts cannot constrain IMF, SFH, binary fraction or white dwarf age without correction. The $92.7\%$ M-dwarf dominance and the $64\times$ volume-scaled excess of $25$ $\mathrm{pc}$ counts at faint $M_G$ quantify incompleteness, which is consistent with the GaiaUnlimited selection-function requirement described in the literature. This agreement is methodological rather than numerical, because no quantitative cross-check of raw versus selection-corrected $N(M_G)$ was completed.

Several literature claims remain contested and were not independently verified. The DR3 $34$ versus $22$ months, $\sim 100$ million $BP/RP$ spectra, $\sim 470$ million Apsis parameters, $13$ modules, $BP$ $325$ to $680$ $\mathrm{nm}$ and $RP$ $610$ to $1050$ $\mathrm{nm}$ with $120$ pixels each, ESP-HS to $50,000$ $\mathrm{K}$, temperature-extinction degeneracy, and GaiaUnlimited $M_{10}$ on HEALPix order $7$ and adaptive $10$ to a few percent root-mean-square were documented from web search and figure extraction but without verbatim quotes. The Jao gap near $M_G \sim 10$ $\mathrm{mag}$ and $BP-RP \sim 2.3$ to $2.7$ $\mathrm{mag}$ linked to M3V and $^3$He mixing, and the white dwarf A/B bifurcation and crystallization pile-up with $5$ to $7\%$ local volume fraction, are similarly not independently verified and rely on proxy mapping from literature summaries.

Morphology claims from the density CMD are qualitative only. The binary sequence offset of $\sim 0.75$ $\mathrm{mag}$, red clump near $BP-RP \sim 1.2$ $\mathrm{mag}$ and $M_G \sim 0.5$ $\mathrm{mag}$, Jao gap contrast, and white dwarf bifurcation ratio were identified by visual inspection of $300 \times 300$ bin maps without histograms at fixed colour slices or percentile tests, as flagged by the critic.

Dead ends explain what was tried and why it failed. Kinematic and specialized-sequence plots were initially blocked by tool budget before any Gaia sample existed, but were later completed after the $100$ $\mathrm{pc}$ sample was fetched. Verbatim literature anchoring via $read\_arxiv\_chunk$ and $cite()$ for $65,921,112$ stars, the $M_G$ formula, DR3 numbers, Apsis details, and Jao gap and white dwarf details failed when the tool budget was exhausted and $web\_search$ returned DNS errors. Quantitative morphology for binary offset, Jao gap, red clump and white dwarf counts, and parameter-variation tests for $parallax\_over\_error >5$ versus $>10$ versus $>20$ and Lutz-Kelker bias, were not executed despite $22$ loaded datasets being ready, because no $compute\_histogram$, $compute\_percentiles$ or $compute\_statistics$ calls remained. Per-shell $0.5$ $\mathrm{mag}$ $N(M_G)$ histograms and $M_G$, $BP-RP$ and $parallax\_over\_error$ statistics were also not produced for the same reason.

## Limitations
What could not be established is the quantitative link between observed $N(M_G)$ and population parameters. No IMF, SFH, binary fraction or white dwarf age numbers were derived from raw counts, and no selection-corrected luminosity function was computed, because the GaiaUnlimited correction was described only qualitatively and the required $compute\_statistics$ and per-shell histograms were blocked by tool budget.

What could not be established is the robustness of CMD morphology to analysis choices. No $M_G$ histograms at fixed $BP-RP$, no Jao gap contrast versus colour, no red clump statistics, no white dwarf bifurcation ratio, and no sensitivity test for $parallax\_over\_error$ thresholds or extinction within $100$ $\mathrm{pc}$ were quantified, so those features remain visual.

What could not be established is verbatim literature anchoring for contested DR2 and DR3 quantitative claims. The tool budget was exhausted before $read\_arxiv\_chunk$, $cite()$ or $get\_paper\_figures$ for Fig. 10 and Fig. 24 could run, and $web\_search$ for the GaiaUnlimited selection-function paper failed, so findings $f-001$ to $f-010$ lack exact quotes and cannot support population-synthesis constraints on their own.

All computations ran locally or on a hosted server, with no high-performance computing facility call, and every result is tied to files in $runs/261208\_130044$ including $gaia\_sample.csv$, $gaia\_sample\_clean.csv$, $gaia\_cmd.csv$ and $figures\_1804.09378$ and $figures\_2206.05864$.

## Open directions
- Provide verbatim literature anchoring for DR2 and DR3 quantitative claims with exact quotes and figure captions to resolve contested findings.
- Compute volume-corrected $N(M_G)$ in $0.5$ $\mathrm{mag}$ bins for $d < 25$, $50$ and $100$ $\mathrm{pc}$ shells with $64\times$ scaling and GaiaUnlimited completeness versus $G$ and sky position.
- Quantify CMD morphology with $M_G$ histograms at fixed $BP-RP$ slices to measure binary offset and fraction, Jao gap contrast, red clump location and white dwarf bifurcation ratio.
- Test parallax signal-to-noise sensitivity for $parallax\_over\_error >5$ versus $>10$ versus $>20$ and quantify Lutz-Kelker bias and extinction impact on $M_G$.
- Produce a DR3 extinction-corrected CMD using Apsis $A_G$ and $E(BP-RP)$ and compare morphology to the DR2 uncorrected CMD to assess $T_{\rm eff}$-extinction degeneracy.
