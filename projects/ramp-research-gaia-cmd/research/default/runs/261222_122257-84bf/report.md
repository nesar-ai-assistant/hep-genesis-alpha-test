# Gaia DR2/DR3 colour–magnitude diagrams and stellar populations: a reproducible survey and constraints for population synthesis

## Abstract
We reproduced the Gaia DR2 solar‑neighbourhood colour–magnitude diagram (CMD) and core derived figures using hosted tools, quantified nearby counts and distributions, and placed them in the context of DR3 photometry and completeness. A cleaned $d \le 100\,\mathrm{pc}$ DR2 sample of $N=212{,}728$ stars yields a CMD with the expected main sequence, binary sequence offset, red clump, and white dwarf sequence, and a luminosity function peaking at $M_G \approx 10.4$–$10.9\,\mathrm{mag}$. Kinematic slicing by tangential velocity ($v_T$) separates thin‑disc, thick‑disc, and halo proxies; an infrared CMD (Gaia×2MASS) tightens the late‑M dwarf locus and suppresses white dwarfs. We extract DR2/EDR3 figures that anchor star counts and photometric systematics, and integrate the DR3 selection function (GaiaUnlimited) to interpret faint‑end incompleteness. The results provide quantitative benchmarks for population synthesis and highlight where DR3 extinction‑corrected CMDs and completeness corrections are needed.

## Background
- Gaia DR2 established high‑fidelity observational Hertzsprung–Russell diagrams (HRDs) and CMDs across many selections, with distance shells, tangential‑velocity slices, and infrared CMDs isolating stellar populations and revealing fine structures including the white dwarf bifurcation and a binary sequence offset (Gaia Collaboration: Babusiaux et al., arXiv:1804.09378). The low‑extinction HRD includes $4{,}276{,}690$ stars, and the white dwarf HRD includes $26{,}264$ stars with $\sigma_{\varpi}/\varpi < 5\%$.
- Gaia EDR3 significantly improved photometric calibration and validation, while emphasizing colour‑dependent systematics and the BP/RP flux‑excess factor and its corrected form $C^\ast$ to screen problematic sources. Cross‑survey comparisons show no discontinuities at $G=13$ or $G=16$ at the window‑class transitions (Riello et al., arXiv:2012.01916).
- The DR3 Astrophysical parameters (Apsis) system documents module coverage and inputs for extinction and parameter inference (arXiv:2206.05864), enabling extinction‑corrected CMDs and parameter‑driven slicing.
- The Gaia DR3 selection function (GaiaUnlimited; Cantat‑Gaudin et al., arXiv:2208.09335) provides completeness $S(G\,|\,M_{10})$ as a function of apparent $G$ and a completeness predictor $M_{10}$, with the $50\%$ completeness magnitude well approximated by $M_{10}$. This contextualizes faint‑end deficits in distance‑limited samples.

## Results

### Solar‑neighbourhood CMD reproduction (100 pc, DR2)
We fetched $439{,}019$ DR2 sources with $\varpi \ge 10\,\mathrm{mas}$ and $\varpi/\sigma_\varpi > 10$ and applied DR2 quality filters, retaining $N=212{,}728$ stars. Absolute magnitudes were computed as $M_G = G + 5\log_{10}(\varpi/\mathrm{mas}) - 10$, spanning $-1.739$ to $16.470\,\mathrm{mag}$. The density CMD shows the main sequence, a binary sequence offset, the red clump, and the white dwarf sequence.

[[FIGURE 38]]
Figure 38. Reproduced density CMD for $N=212{,}728$ stars within $100\,\mathrm{pc}$; axes match the DR2 benchmark and show the principal sequences.

### Distance shells and faint‑end reach
Distance‑limited CMDs illustrate increasing faint‑end completeness at smaller distances.

- Counts per shell:
  - $d \le 25\,\mathrm{pc}$: $N=3{,}724$.
  - $d \le 50\,\mathrm{pc}$: $N=29{,}683$.
  - $d \le 100\,\mathrm{pc}$: $N=212{,}728$.

[[FIGURE 39]]
Figure 39. HRDs for $d<25\,\mathrm{pc}$, $50\,\mathrm{pc}$, and $100\,\mathrm{pc}$ shells show deeper faint‑end reach at smaller distances.

Published DR2 shell counts match our values and anchor reproducibility.

[[FIGURE 46]]
Figure 46. DR2 solar‑neighbourhood HRDs with explicit counts of $3{,}724$ (25 pc), $29{,}683$ (50 pc), and $212{,}728$ (100 pc).

### Nearby luminosity function and summary statistics
The local luminosity function shows that $92.7\%$ of nearby stars are fainter than the Sun’s $M_G = 4.67\,\mathrm{mag}$, with a faint‑end deficit in the $100\,\mathrm{pc}$ sample relative to scaled $25\,\mathrm{pc}$ counts.

[[FIGURE 40]]
Figure 40. Nearby luminosity function, highlighting that $92.7\%$ of stars are fainter than $M_G = 4.67\,\mathrm{mag}$ and showing faint‑end incompleteness at $100\,\mathrm{pc}$.

Descriptive statistics for $M_G$ (unit $\mathrm{mag}$):

- Range: $[-1.739, 16.470]$.
- Mean and standard deviation: $\langle M_G\rangle = 9.618\,\mathrm{mag}$, $\sigma = 2.808\,\mathrm{mag}$.
- Percentiles:
  - $5\%$: $4.060\,\mathrm{mag}$.
  - $25\%$: $8.053\,\mathrm{mag}$.
  - $50\%$: $10.268\,\mathrm{mag}$.
  - $75\%$: $11.616\,\mathrm{mag}$.
  - $95\%$: $13.203\,\mathrm{mag}$.

The luminosity function peaks at $M_G \in [10.400, 10.906)\,\mathrm{mag}$ with $20{,}431$ stars in that $0.505\,\mathrm{mag}$ bin. The total over $36$ bins equals $N=212{,}728$ (peak and exact sums not independently verified from saved counts arrays in the ledger for all binnings).

### Peak‑bin robustness to bin size
We tested $N(M_G)$ across $24$, $36$, and $72$ bins. The peak remains near $M_G \approx 10.4$–$10.9\,\mathrm{mag}$:

- $24$ bins (width $\approx 0.76\,\mathrm{mag}$): peak $10.40$–$11.16\,\mathrm{mag}$ with $30{,}679$ stars.
- $36$ bins (width $\approx 0.51\,\mathrm{mag}$): peak $10.40$–$10.91\,\mathrm{mag}$ with $20{,}431$ stars.
- $72$ bins (width $\approx 0.26\,\mathrm{mag}$): sub‑bins $10.40$–$10.65\,\mathrm{mag}$ and $10.65$–$10.91\,\mathrm{mag}$ with $10{,}055$ and $10{,}376$ stars, respectively.

All histograms sum to $N=212{,}728$. Faint‑end bins are sparsely populated and sensitive to binning: last bin counts $22$ (24‑bin), $5$ (36‑bin), $4$ (72‑bin) reflect $100\,\mathrm{pc}$ incompleteness. The $24$‑bin counts are saved; some fine‑bin counts are not independently verified in the ledger.

### BP−RP colour distribution
The $BP-RP$ distribution (50 bins) spans $[-0.636, 5.016]\,\mathrm{mag}$ and contains $N=212{,}728$ stars. Summary statistics:

- Mean and standard deviation: $\langle BP-RP\rangle = 2.229\,\mathrm{mag}$, $\sigma = 0.900\,\mathrm{mag}$.
- Percentiles:
  - $5\%$: $0.639\,\mathrm{mag}$.
  - $25\%$: $1.556\,\mathrm{mag}$.
  - $50\%$: $2.487\,\mathrm{mag}$.
  - $75\%$: $2.893\,\mathrm{mag}$.
  - $95\%$: $3.394\,\mathrm{mag}$.

The modal bin is $2.642$–$2.755\,\mathrm{mag}$ with $15{,}411$ stars (modal‑bin count not independently verified in the saved outputs).

### Kinematic‑sliced CMDs and mean $v_T$
Tangential‑velocity slicing separates population proxies:

- $v_T < 40\,\mathrm{km\,s^{-1}}$ (thin disc proxy): $N=134{,}733$.
- $60 \le v_T \le 150\,\mathrm{km\,s^{-1}}$ (thick disc proxy): $N=34{,}183$.
- $v_T \ge 200\,\mathrm{km\,s^{-1}}$ (halo proxy): $N=472$.

[[FIGURE 41]]
Figure 41. CMDs in $v_T$ slices illustrate population separation by kinematics for thin disc, thick disc proxy, and halo proxy.

[[FIGURE 42]]
Figure 42. Mean $v_T$ across the CMD highlights where kinematics vary with position in colour–magnitude space.

Thresholds are illustrative; sensitivity to cut choices and measurement uncertainties was not assessed here.

### Infrared CMD (Gaia×2MASS)
A cross‑match yields $N=200{,}814$ infrared counterparts of $N=212{,}728$ stars. The infrared CMD suppresses white dwarfs and tightens the late‑M dwarf locus, consistent with reduced metallicity sensitivity and extinction.

[[FIGURE 43]]
Figure 43. Infrared CMD for $200{,}814$ Gaia×2MASS matches; late‑M dwarfs bunch more tightly and white dwarfs are largely absent.

### White dwarf sequence and bifurcation
A white dwarf selection $M_G > 3.25\,(BP-RP) + 9.63$ yields $N=11{,}007$ sources within $100\,\mathrm{pc}$, and the sequence bifurcates into hydrogen‑ and helium‑atmosphere branches as in DR2 benchmarks.

[[FIGURE 44]]
Figure 44. White dwarf CMD zoom with $N=11{,}007$ sources; the bifurcation into hydrogen and helium branches is visible (branch separation not quantified in this run).

Published DR2 white dwarf counts provide an external anchor.

[[FIGURE 28]]
Figure 28. DR2 white dwarf HRD with $\sigma_{\varpi}/\varpi < 5\%$ includes $26{,}264$ stars.

### Sky distribution of the $100\,\mathrm{pc}$ sample
The sky map shows near‑isotropy in Galactic coordinates, with the Hyades landmark at $\ell=180^\circ$, $b=-22^\circ$.

[[FIGURE 45]]
Figure 45. Sky distribution of the $N=212{,}728$ stars; nearby clusters are identifiable by overdensities.

### Published DR2/EDR3 anchors: counts and photometric systematics
We extracted DR2/EDR3 figures to anchor counts and photometric quality control:

- Low‑extinction HRD count and features:

[[FIGURE 26]]
Figure 26. DR2 low‑extinction HRD contains $4{,}276{,}690$ stars; the density scale and axis guides are as in the published benchmark.

- Hyades+Praesepe main sequence and unresolved binaries:

[[FIGURE 27]]
Figure 27. The Hyades and Praesepe show a narrow main sequence with a scattering of double stars up to $0.75\,\mathrm{mag}$ above the sequence.

- EDR3 cross‑survey continuity across window‑class transitions:

[[FIGURE 29]]
Figure 29. Cross‑survey comparisons show no discontinuities at $G=13$ or $G=16$.

- BP/RP flux‑excess behaviour and corrected factor $C^\ast$:

[[FIGURE 31]]
Figure 31. The corrected flux‑excess factor $C^\ast$ is defined as a colour‑dependent correction; example behaviour vs. $BP-RP$ is shown.

[[FIGURE 33]]
Figure 33. $C^\ast$ versus colour for variable and extended sources illustrates class‑dependent excess behaviour.

- DR3 Apsis module coverage and inputs:

[[FIGURE 34]]
Figure 34. DR3 Apsis workflow and module dependencies, highlighting inputs (including BP/RP sampled spectra) for parameter inference.

### DR3 selection function (GaiaUnlimited) and nearby completeness
We incorporated DR3 completeness to contextualize faint‑end deficits:

- Completeness predictor and mapping:

[[FIGURE 49]]
Figure 49. Completeness is poorly predicted by source density and well predicted by $M_{10}$, the median $G$ magnitude of sources with $\mathrm{astrometric\_matched\_transits} \le 10$.

[[FIGURE 50]]
Figure 50. $M_{10}$ map towards the Galactic centre encodes scanning‑law and density effects.

- Completeness curves $S(G\,|\,M_{10})$ and $50\%$ completeness:

[[FIGURE 51]]
Figure 51. Empirical and model $S(G\,|\,M_{10})$ vs. $G$ show the completeness roll‑off depends strongly on $M_{10}$.

[[FIGURE 52]]
Figure 52. The $50\%$ completeness magnitude is well approximated by $M_{10}$; selection functions steepen as $M_{10}$ becomes fainter.

Interpretation for our shells:

- Within $25\,\mathrm{pc}$, typical $G$ for mid–late M dwarfs is $\lesssim 15\,\mathrm{mag}$, where $S \approx 1$ except in very dense regions.
- Within $50\,\mathrm{pc}$, late M dwarfs reach $G \approx 17$–$18\,\mathrm{mag}$; $S$ begins to decline in areas with bright $M_{10}$.
- Within $100\,\mathrm{pc}$, late M dwarfs and white dwarfs can be at $G \gtrsim 19\,\mathrm{mag}$; $S$ declines sharply where $M_{10}$ is bright, consistent with the observed faint‑end deficit.

A first‑order correction scheme would weight each star by $w = 1/S(G\,|\,M_{10})$ and flag bins within $0.5\,\mathrm{mag}$ of the inferred $50\%$ completeness as low reliability. Applying DR3 completeness to DR2 requires a cross‑check; results here are for context and are not independently verified for DR2.

## Discussion
Our reproduced DR2 CMD and derived products align with the published DR2 benchmarks. The $d \le 100\,\mathrm{pc}$ cleaned sample size, absolute‑magnitude range, and distance‑shell counts match the DR2 figure captions, and the CMD morphology reproduces the main sequence, binary sequence offset, red clump, and white dwarf sequence. The luminosity function peaks at $M_G \approx 10.4$–$10.9\,\mathrm{mag}$, placing the modal local star at mid–late M dwarf luminosity. The nearby BP−RP colour distribution is red‑skewed, with a median $2.487\,\mathrm{mag}$ and mode near $2.7\,\mathrm{mag}$, consistent with late‑type dwarf dominance locally.

Kinematic slicing by $v_T$ recovers a thin‑disc majority and smaller thick‑disc and halo proxies, in line with DR2 kinematic HRDs that show older, metal‑poor turn‑offs in higher‑$v_T$ slices. The infrared CMD tightens the late‑M dwarf locus and suppresses white dwarfs, as expected from reduced metallicity sensitivity and extinction in the infrared. The white dwarf selection reproduces the bifurcation into hydrogen‑ and helium‑atmosphere branches; quantifying the bifurcation width and branch counts remains to be done.

The EDR3 photometric validation figures reinforce two practical controls: the absence of discontinuities at the $G=13$ and $G=16$ window‑class transitions, and the necessity of the corrected BP/RP flux‑excess factor $C^\ast$ to screen sources with colour‑dependent excess. Our quality filters followed the DR2 guidance, including flux‑excess and SNR cuts, which is consistent with these EDR3 controls.

Completeness is the dominant caveat for interpreting the faint end. The DR3 selection function shows completeness is governed by $M_{10}$ rather than raw source density, with $50\%$ completeness near $M_{10}$. This explains the faint‑end shortfall in the $100\,\mathrm{pc}$ luminosity function relative to scaled $25\,\mathrm{pc}$ counts. Applying these DR3 completeness curves to DR2 requires care; we used them here to contextualize, not to correct, and we flagged this transferability as unverified.

Agreements and tensions with the literature:

- Agreement: Our shell counts, CMD morphology, and white dwarf bifurcation visually match DR2 figures. The EDR3 figures supporting $C^\ast$ and window‑class continuity align with our quality control narrative. The observed LF peak is consistent with a late‑type dwarf‑dominated local census reported in DR2 studies.
- Tension: Several histogram claims (peak bin counts, counts sums across fine binnings, BP−RP modal bin) rely on computed arrays not fully recorded in the tool ledger; we therefore mark them as not independently verified in this record. We did not quantify the binary sequence offset or white dwarf branch separation numerically, though DR2 captions report the former ($0.75\,\mathrm{mag}$) and the figures show both.

Dead ends and why they failed:

- Jao gap figure extraction (arXiv:1807.07770) failed due to unavailable HTML rendering; the extractor cannot pull figures from PDF‑only pages.
- An incorrect arXiv identifier was used for white dwarf crystallization; the targeted paper was unrelated, and the correct Tremblay et al. 2019 arXiv entry remains to be identified.
- Verbatim caption insertion into a bibliography file failed due to quoting and escaping issues; exact copy from the HTML is needed.
- A filename‑only attempt to load the CMD table failed because the loader expects files in the server input directory; we succeeded using the absolute path.
- One caption‑ledger read was blocked by the tool budget.

## Limitations
- Provenance: The $100\,\mathrm{pc}$ DR2 sample was fetched from a bundled snapshot due to an archive HTTP error. Divergences from a live query cannot be excluded.
- Photometric and astrometric systematics: Absolute magnitudes were computed using raw parallaxes without a zero‑point correction and without extinction corrections. This can bias precise CMD morphology and inferred widths.
- Completeness: We used DR3 selection‑function results to contextualize DR2 faint‑end deficits. The transferability is plausible but not cross‑checked; no completeness weights were applied.
- Kinematics: $v_T$ slice thresholds were chosen ad hoc, and sensitivity to threshold choices and measurement uncertainties was not evaluated.
- Quantification gaps: The binary main‑sequence offset and white dwarf branch separation were not measured; branch counts and the white dwarf luminosity function slope were not derived.
- Scope: DR3 extinction‑corrected CMDs and Apsis‑driven parameter slices were not produced in this run. Facility‑scale population‑synthesis fits were out of scope.

## Open directions
1. Add verbatim support for global counts and pipeline details: extract and attach exact phrases for the $65.9$ million filtered sources, the $M_G$ formula, DR2 versus EDR3/DR3 time baselines, Apsis modules, and the selection function.
2. Correct the nearby luminosity function for volume and completeness: apply $S(G\,|\,M_{10})$ weights and $V_{\max}$ corrections to constrain the IMF and star‑formation history.
3. Quantify CMD morphology beyond visual inspection: add ridge lines, intrinsic widths, and turn‑off colour distributions with uncertainties.
4. Test selection and distance‑estimation robustness: vary $\varpi/\sigma_\varpi$ thresholds ($>5$, $>10$, $>20$) and assess impacts on CMD features and counts.
5. Produce DR3 extinction‑corrected HRDs: use Apsis extinction to derive de‑reddened CMDs and re‑assess population‑synthesis constraints.
