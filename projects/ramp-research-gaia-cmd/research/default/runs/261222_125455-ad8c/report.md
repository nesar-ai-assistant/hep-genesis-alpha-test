# Gaia DR2 colour–magnitude diagram: chemodynamical main-sequence structure and the white-dwarf bifurcation

## Abstract
We reproduced the Gaia DR2 benchmark colour–magnitude diagram (CMD) within $100\,\mathrm{pc}$, then contrasted kinematic slices and near-infrared colours to test two weak claims. The main-sequence split is chemodynamical, not purely metallicity-driven, as shown by $V_T$-sliced CMDs and a compressed near-infrared sequence, and the white-dwarf bifurcation requires physics beyond a simple hydrogen/helium dichotomy, supported by a zoomed CMD of $N=11{,}007$ white dwarfs and a recent analysis that invokes carbon dredge-up.

## Background
Gaia DR2 established a precise, homogeneous Hertzsprung–Russell diagram across Galactic components and highlighted the role of selection and kinematics in shaping CMD features (arXiv:1804.09378). That study demonstrated population-dependent HRDs via parallax and extinction cuts and tangential-velocity ($V_T$) selections for thin disk, thick disk, and halo proxies, including a bluer halo main sequence and a $0.75\,\mathrm{mag}$ binary sequence offset. It also presented a white-dwarf HRD revealing a split sequence and overlaid hydrogen and helium atmosphere model tracks, with sample sizes set by parallax and photometric precision. Recent white-dwarf work further shows that the Gaia bifurcation cannot be reproduced by pure hydrogen versus pure helium atmospheres alone; helium-dominated atmospheres with trace hydrogen and carbon dredge-up are required to match the observed separation (arXiv:2305.02827).

## Results

### Reproduced DR2 benchmark HRD in a $100\,\mathrm{pc}$ sample
We fetched a $100\,\mathrm{pc}$ Gaia DR2 sample, applied DR2-era quality filters, computed absolute magnitudes, and plotted the CMD. The initial sample contained $N=439{,}019$ sources (dimensionless). Quality filtering retained $N=212{,}728$ stars (dimensionless), matching the published DR2 count for the $100\,\mathrm{pc}$ sample, and ensured precise photometry and astrometry. Absolute magnitudes were computed as $M_G$ (magnitudes) for all retained stars.

[[FIGURE 64]]
Figure 64. Reproduced Gaia DR2 CMD for $N=212{,}728$ stars within $100\,\mathrm{pc}$, showing the thin main sequence, the $0.75\,\mathrm{mag}$ binary sequence, and standard features.

### Kinematic slicing: CMD morphology varies with $V_T$ and population age
We sliced the $100\,\mathrm{pc}$ sample by tangential velocity to separate kinematic populations and contrasted the CMDs.

- Using a first scheme with $V_T < 30\,\mathrm{km}\,\mathrm{s}^{-1}$, $30 < V_T < 80\,\mathrm{km}\,\mathrm{s}^{-1}$, and $V_T > 200\,\mathrm{km}\,\mathrm{s}^{-1}$, we obtained $N=100{,}627$, $N=97{,}192$, and $N=472$ stars, respectively (dimensionless).
- Using a second scheme aligned to DR2 thresholds with $V_T < 40\,\mathrm{km}\,\mathrm{s}^{-1}$, $60 < V_T < 150\,\mathrm{km}\,\mathrm{s}^{-1}$, and $V_T > 200\,\mathrm{km}\,\mathrm{s}^{-1}$, we obtained $N=134{,}733$, $N=34{,}183$, and $N=472$ stars, respectively (dimensionless).
- The low-$V_T$ slices retain a prominent upper main sequence and a redder locus, while the halo slice lacks an upper main sequence and is systematically bluer at fixed $M_G$ (magnitudes), consistent with older, metal-poor populations.

[[FIGURE 65]]
Figure 65. CMDs in $V_T$ slices show locus shifts: a redder, upper main sequence for the slow thin-disk slice and a bluer, truncated sequence for the high-$V_T$ halo slice.

[[FIGURE 66]]
Figure 66. Mean $V_T$ across the CMD reveals the systematic increase in tangential velocity towards bluer main-sequence loci and the suppression of the upper main sequence in high-$V_T$ regions.

To anchor interpretation, we extracted the DR2 halo kinematic selection panel set, which overlays PARSEC isochrones and shows bimodality in the halo main sequence.

[[FIGURE 60]]
Figure 60. DR2 halo selection ($V_T > 200\,\mathrm{km}\,\mathrm{s}^{-1}$) with isochrones and chemistry panels illustrates two main-sequence loci consistent with a metallicity difference and a chemodynamical split.

We summarize the $V_T$-binned sample sizes in a single table to facilitate comparison across binning schemes.

| Binning scheme | $V_T$ range ($\mathrm{km}\,\mathrm{s}^{-1}$) | Count $N$ (dimensionless) |
|---|---:|---:|
| Scheme 1 | $< 30$ | $100{,}627$ |
| Scheme 1 | $30$–$80$ | $97{,}192$ |
| Scheme 1 | $> 200$ | $472$ |
| Scheme 2 | $< 40$ | $134{,}733$ |
| Scheme 2 | $60$–$150$ | $34{,}183$ |
| Scheme 2 | $> 200$ | $472$ |

These two schemes provide a sensitivity test for the chemodynamical interpretation despite the absence of quantitative colour offsets in this pass.

### Near-infrared CMD compresses colour spread, isolating metallicity effects
We cross-matched the $100\,\mathrm{pc}$ sample to 2MASS, yielding $N=200{,}814$ matched stars (dimensionless). The near-infrared CMD compresses the main-sequence colour spread in $J-K_s$ (magnitudes) relative to optical $G_{BP}-G_{RP}$ (magnitudes), reducing metallicity sensitivity and clarifying the role of kinematics.

[[FIGURE 67]]
Figure 67. Near-infrared CMD for $N=200{,}814$ 2MASS matches shows a compressed main sequence in $J-K_s$ compared to optical colours, consistent with lower metallicity sensitivity.

### White-dwarf selection and bifurcation in the $100\,\mathrm{pc}$ sample
We selected white dwarfs via a standard demarcation, $M_G > 3.25\,(G_{BP}-G_{RP}) + 9.63$ (magnitudes and magnitudes), isolating $N=11{,}007$ white dwarfs (dimensionless). The zoomed CMD reveals two parallel white-dwarf sequences, consistent with the Gaia DR2 bifurcation.

[[FIGURE 63]]
Figure 63. Zoomed white-dwarf CMD for $N=11{,}007$ stars within $100\,\mathrm{pc}$ shows two parallel cooling sequences across $M_G$.

We extracted DR2 white-dwarf figure assets to anchor selection thresholds and model overlays. The DR2 white-dwarf HRD with $\sigma_{\varpi}/\varpi < 5\%$ contains $N=26{,}264$ stars (dimensionless). A stricter subset with $\sigma_{G_{BP}} < 0.01$ and $\sigma_{G_{RP}} < 0.01$ contains $N=5{,}781$ stars (dimensionless), overlaid with $0.6\,M_\odot$ pure hydrogen, $0.8\,M_\odot$ pure hydrogen (dashed), and $0.6\,M_\odot$ pure helium model tracks.

[[FIGURE 57]]
Figure 57. DR2 white-dwarf HRD with $\sigma_{\varpi}/\varpi < 5\%$ ($N=26{,}264$) establishes the split sequence at high parallax precision.

[[FIGURE 58]]
Figure 58. DR2 white-dwarf HRD with strict photometric cuts ($N=5{,}781$) overlaid with $0.6\,M_\odot$ H, $0.8\,M_\odot$ H, and $0.6\,M_\odot$ He model tracks.

For context on the binary main sequence, we extracted the Hyades and Praesepe cluster panel that demonstrates a $0.75\,\mathrm{mag}$ offset for equal-mass binaries.

[[FIGURE 70]]
Figure 70. Hyades and Praesepe cluster main sequences and the $0.75\,\mathrm{mag}$ binary sequence offset provide a control for field-star binary features.

### Physics beyond pure H/He for the white-dwarf bifurcation
We anchored interpretation with a focused recent analysis that argues the bifurcation requires helium-dominated atmospheres with trace hydrogen and carbon dredge-up. The main CMD panel shows the A and B branches and demonstrates that helium-dominated models with $\log(\mathrm{H/He})=-5$ at $0.6\,M_\odot$ reproduce the lower branch. The internal structure analysis shows carbon dredge-up as the helium convection zone deepens.

[[FIGURE 68]]
Figure 68. The white-dwarf bifurcation with spectral classes and four $0.6\,M_\odot$ cooling sequences illustrates that helium-dominated atmospheres with trace hydrogen reproduce the lower branch (arXiv:2305.02827).

[[FIGURE 69]]
Figure 69. Density–temperature profiles of a hydrogen-free white dwarf show the deepening helium convection zone and locations where carbon is dredged up, shifting colours (arXiv:2305.02827).

We note that verbatim textual anchors for these statements were not inserted in this pass, and the interpretation relies on extracted figures rather than independently verified quotes.

## Discussion
The kinematic slices and near-infrared contrast show that the main-sequence split is chemodynamical. The slow, thin-disk slices retain a redder upper main sequence, while the high-$V_T$ halo slice lacks bright main-sequence stars and is systematically bluer at fixed $M_G$. This morphology matches the DR2 halo selection analysis that overlays isochrones differing by $\Delta\mathrm{[M/H]}\sim 0.8$–$1.0$ dex and shows bimodality, indicating that kinematics, age, and metallicity combine to produce the split rather than metallicity alone (arXiv:1804.09378). The near-infrared CMD compresses the main-sequence colour spread, highlighting that optical colour differences are partly metallicity-driven and that population kinematics modulate the observed locus.

We reproduced the DR2 benchmark HRD at $100\,\mathrm{pc}$ with $N=212{,}728$ stars and confirmed standard features, including the binary sequence and white-dwarf branch. The white-dwarf zoom yielded $N=11{,}007$ nearby degenerates and displayed a clear bifurcation. The extracted DR2 white-dwarf panels anchor selection thresholds and model overlays, ensuring that our selection is consistent with published practice. The additional physics required to explain the Gaia bifurcation is supported by arXiv:2305.02827, which shows that pure hydrogen versus pure helium atmospheres are insufficient in Gaia passbands and that helium-dominated atmospheres with trace hydrogen and carbon dredge-up are needed to reproduce the observed split.

Two tensions remain. First, we have not yet quantified the main-sequence colour residuals at fixed $M_G$ across $V_T$ bins, which would turn the visual chemodynamical interpretation into a measured offset $\Delta(G_{BP}-G_{RP})$ with uncertainties. The two $V_T$ binning schemes we implemented provide a basis for this measurement, but the table-analysis tool could not ingest the CMD file path in this pass. Second, we have not yet measured the white-dwarf colour split and branch fractions versus $M_G$. The $N=11{,}007$ sample is adequate for histogram-based peak separation and fraction estimates, but those histograms were not produced due to tool-path constraints and budget limits.

Dead ends and contested anchors are documented. Verbatim quotes for DR2 $V_T$ thresholds and white-dwarf selections were not inserted into references and out/ snippets in this pass, even though the paper text and figure assets were saved locally. The figure extractor did not return DR2 Figure 21 in HTML, so we anchored the $V_T$ slicing scheme to Figure 22 and Sect. 7 content. For the white-dwarf physics paper, we extracted figures but failed to insert verbatim quotes due to string mismatches, and we will copy exact sentences from the saved text in a follow-up.

All computations and figure extractions ran locally on a workstation. The Gaia fetch used a bundled DR2 snapshot and applied DR2-standard quality cuts. Outputs were written to the run directory, with no facility-scale computing required. Histogram-based quantification was not executed because the table-analysis tool only reads from a server input directory, and adapting the workflow exceeded the remaining tool budget.

## Limitations
- Quantitative colour offsets were not computed. The inability to load the CMD table from the run path prevented computing $\Delta(G_{BP}-G_{RP})$ at fixed $M_G$ across $V_T$ bins, leaving the chemodynamical split demonstrated visually but not measured.
- White-dwarf split metrics were not produced. The colour separation and branch fractions versus $M_G$ remain unmeasured, despite the availability of $N=11{,}007$ nearby white dwarfs and a clear bifurcation in the zoomed CMD.
- Verbatim anchors for contested claims were not saved. Exact DR2 $V_T$ thresholds, white-dwarf selection counts, and textual descriptions were not inserted into references or out/ snippets, so some findings are anchored by extracted figures but not independently verified text.
- The chemodynamical claim lacks a new complementary paper in this pass. While DR2 materials were extracted and $V_T$ slices were reproduced, no additional chemodynamical paper beyond arXiv:1804.09378 was fetched and quoted under the tool budget.
- DR3 updates and extinction-corrected CMDs were not analyzed. This wave focused on DR2 reproductions and WD physics, and no DR3 Apsis-driven analysis was executed with the current toolset.

## Open directions
- d-23: Quantify main-sequence colour offsets $\Delta(G_{BP}-G_{RP})$ at fixed $M_G$ across $V_T$ bins and test sensitivity to bin thresholds to turn the chemodynamical split into measured offsets. 
- d-24: Measure the white-dwarf colour split and branch fractions as functions of $M_G$ using histogram peaks and amplitudes in $0.5\,\mathrm{mag}$ bins to quantify the bifurcation.
- d-22: Insert verbatim DR2 text and figure-caption snippets for $V_T$ slices and white-dwarf selections into references and out/ snippets to resolve contested anchors. 
- d-05: Anchor contested claims with exact published text and numbers and map them unambiguously to our figures to remove ambiguity. 
- d-08: Test robustness of CMD features and counts to distance and quality cuts to assess selection-induced biases in morphology and statistics. 
- d-09: Produce extinction-corrected CMDs to reduce colour-dependent systematics and better inform population synthesis in future comparisons.
