# Research tools available to this code

Call them with `hep_tools.call(name, **args)` (see `hep_tools.py`). Every call is
recorded in the project's provenance ledger. Facility (HPC) tools and the agent's own
client tools are not callable from code.

## analyze_chain  [serve-cmb.sh]

[Published result - for comparison only] Published result, comparison only: getdist marginal statistics (mean, std, 68/95%) of a PUBLISHED chain.

Use only to compare against your own fit of maps / bandpowers; never feed these numbers into
a fit as a measurement or prior.

Heavy: downloads/extracts the chain on first use. With set_dispatch('polaris'|
'perlmutter') it runs as one facility job (the node downloads the archive itself).
Sanity check (Planck 2018): H0 67.36+-0.54, omegam 0.3153+-0.0073, sigma8 0.8111+-0.0060.

Parameters:
- `output_dir` (string, required): Directory for chain_stats JSON/CSV.
- `chain` (string): Which public chain.
- `params` (array): Short names: H0, omegam, sigma8, S8, ns, ombh2, omch2, tau, logA, theta.
- `ignore_rows` (any): Burn-in fraction; default per chain (Planck 0: pre-removed; ACT 0.3).

## bin_hubble_diagram  [serve-sn.sh]

Compress a Hubble diagram into redshift bins of mu residuals vs a fiducial cosmology.

    Use to see trends (e.g. the low-z vs high-z offset that drives Om/w differences between
    samples) and to make compact, correlated data vectors. Residuals are mu - mu_fid with the
    best-fit offset removed; binning is a full-covariance GLS compression, so the bin
    covariance (written as .npy) keeps systematic correlations. Union3 is already binned:
    bins with one node are passed through.

Parameters:
- `output_dir` (string, required): Directory for the binned CSV + covariance.
- `dataset` (string): SN sample.
- `n_bins` (integer): Number of log-spaced z bins.
- `zmin` (any): z cut (None = release standard).
- `zmax` (number): Upper z cut.
- `calibrators` (string): include | exclude | only (Pantheon+).
- `fid_Om` (number): Fiducial flat-LCDM Om for residuals.
- `fid_w0` (number): Fiducial w0.
- `fid_wa` (number): Fiducial wa.

## cite  [local]

Add paper to .bib file with validated verbatim quotes.

    Args:
        arxiv_id: Paper ID, e.g. "2301.00774" or "astro-ph/0510346"
        note: JSON list of exact quotes, e.g. '["entropy threshold of 30 keV cm^2"]'
        bib_path: Path to .bib file, use output_dir + "/references.bib"

    Returns:
        Success with citation key, or QUOTE FAILED if quote not found in source.
        If failed, re-read source text, copy exact quote, and retry.

Parameters:
- `arxiv_id` (string, required)
- `note` (string, required)
- `bib_path` (string, required)

## compare_bao_surveys  [serve-galaxy.sh]

[Published result - for comparison only] Compare BAO measurements across surveys: residuals relative to Planck LCDM (comparison only).

Published-result comparison tool. Plots (data - Planck) / error for each data point,
grouped by survey. Useful for spotting tensions between surveys.
The Planck LCDM curve is a published-inference reference line.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `datasets` (string): Comma-separated BAO dataset keys

## compare_sn_samples  [serve-sn.sh]

Compare SN samples: binned residual Hubble diagrams, or cosmology contours + tension.

    Use to see whether Pantheon+, DES-SN5YR and Union3 agree. `residuals` overlays each
    sample's full-covariance binned mu residuals vs the SAME flat LCDM fiducial (each sample's
    offset removed separately - only shapes are comparable). `contours` runs fit_sn_cosmology
    per sample, overlays the 2D contours (Om-w for wcdm, w0-wa for w0wacdm, 1D for lcdm) and
    reports pairwise Gaussian tensions. CAUTION: the samples share SNe (low-z CfA/CSP/Foundation;
    Union3 contains much of Pantheon+), so they are NOT independent. The quoted tension uses
    Cov(diff) = C1 + C2, ignoring the positive cross-correlation, so it UNDER-states the
    significance of a real difference - treat it as indicative, not a formal test.

Parameters:
- `output_dir` (string, required): Directory for PNG + CSV/JSON outputs.
- `datasets` (array): Samples to compare.
- `mode` (string): residuals: overlay binned Hubble residuals vs one fiducial (fast). contours: fit each sample (model) and overlay 68/95% contours + tension (heavy).
- `model` (string): Model for mode=contours.
- `fid_Om` (number): Fiducial flat-LCDM Om for residuals.
- `n_bins` (integer): Bins per sample for residuals.
- `n_grid` (integer): Grid per parameter for contours (0 = model default).

## compare_with_published_constraints  [serve-cmb.sh]

[Published result - for comparison only] Published result, comparison only: whisker plot of PUBLISHED H0, S8, Omega_m, n_s (sigma8) constraints.

Every entry is a published inference product (chains or tables) across CMB experiments
and late-time probes - for the final "compare with published" step of an analysis.

Every point is either a getdist analysis of a public chain (marked 'chain') or a
published table value with its citation. Reports the Gaussian tension of each entry vs
the reference: (x - x_ref) / sqrt(s^2 + s_ref^2) - e.g. SH0ES vs Planck H0 ~ 4.9 sigma.

Parameters:
- `output_dir` (string, required): Directory for the PNG + CSV.
- `params` (array): Parameters for whisker panels.
- `chains` (array): Chains to analyse live with getdist ([] = published tables only). Planck chain needs a 65 MB download.
- `include_published` (boolean): Add the cited published table entries (Planck, SPT-3G D1, ACT DR6, CMB-SPA, SH0ES, DES, KiDS).
- `reference` (string): Entry to measure tensions against (n-sigma, Gaussian).

## compute_cmb_residuals  [serve-cmb.sh]

chi2 of one experiment's bandpowers against an LCDM theory spectrum, plus residuals.

    Uses the full covariance when the release has one (ACT DR6 TT/TE/EE block, all lensing
    datasets, with Hartlap factors) and the bandpower windows when available; otherwise the
    diagonal errors (Planck/SPT plotting products: chi2 is INDICATIVE, correlations ignored;
    Planck unbinned uses the mean of the asymmetric errors). Reports chi2, N, PTE.

Parameters:
- `output_dir` (string, required): Directory for the residual CSV.
- `dataset` (string): Spectrum dataset (lensing datasets use spectrum PP).
- `spectrum` (string): TT, TE, EE, BB or PP.
- `theory_file` (any): Theory CSV from compute_lcdm_theory_spectrum; default = bundled Planck 2018 best fit.
- `ell_min` (number): Drop bandpowers below this ell.
- `ell_max` (number): Drop bandpowers above this ell (0 = no cut).
- `binned` (boolean): Planck: binned (True) or unbinned (False).

## compute_distance_modulus  [serve-sn.sh]

Theory distance modulus mu(z) = 5 log10(D_L/10pc) for a given cosmology (w0waCDM, curvature).

    Use for theory curves to overlay on a Hubble diagram, or to quantify how much two
    cosmologies differ in mu (the CSV includes mu minus flat LCDM Om=0.3, offset-free at
    low z). Radiation is neglected (< 1e-4 mag for z < 3). Cross-checked against
    astropy.cosmology in the tests.

Parameters:
- `output_dir` (string, required): Directory for the CSV.
- `Om` (number): Matter density Omega_m.
- `w0` (number): Dark-energy w0 (CPL).
- `wa` (number): Dark-energy wa (CPL, w = w0 + wa(1-a)).
- `H0` (number): H0 [km/s/Mpc]; only shifts mu by a constant.
- `Ok` (number): Curvature Omega_k (0 = flat).
- `z_min` (number): Lowest redshift.
- `z_max` (number): Highest redshift.
- `n_points` (integer): Number of log-spaced redshifts.

## compute_lcdm_theory_spectrum  [serve-cmb.sh]

Compute a lensed LCDM TT/TE/EE/BB + lensing-potential theory spectrum to CSV.

    Model computation: with camb and YOUR parameters this is your own model for
    fitting the bandpowers. Uses camb (optional dependency, lazily imported; or a facility
    node via set_dispatch). Without camb and without params it falls back to the bundled
    Planck 2018 published best-fit theory file (ell<=2508) - that is a published result
    (comparison only), flagged in metadata.model_source; say so when reporting. Pass the CSV as theory_file to
    plot_cmb_spectra / compute_cmb_residuals / plot_lensing_spectrum.

Parameters:
- `output_dir` (string, required): Directory for the theory CSV.
- `params` (any): LCDM parameters: ombh2, omch2, cosmomc_theta (or H0), tau, logA (or As), ns, mnu. Missing -> Planck 2018 best fit. Requires camb.
- `lmax` (integer): Maximum multipole (ACT needs ~6500).

## compute_nz_histogram  [serve-galaxy.sh]

Compute a redshift histogram n(z) from a galaxy catalog.

    Summary statistic of the catalog. Weights are applied if WEIGHT_TOTAL column exists.
    If catalog_key is a DESI catalog, also fetches the official n(z) for comparison.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `catalog_file` (string, required): Path to catalog CSV (from fetch_galaxy_lss_catalog)
- `n_bins` (integer): Number of redshift bins
- `catalog_key` (any): If a DESI catalog key, also fetch the official n(z)

## compute_sdss_absolute_magnitudes  [serve-galaxy.sh]

Compute absolute magnitudes and colours from SDSS apparent magnitudes.

    Reads the CSV from fetch_sdss_galaxies, applies extinction correction
    (subtracting extinction_X from each band), computes distance modulus
    using FlatLambdaCDM(H0=70, Om0=0.3), and derives absolute mags and
    colours (u-g, g-r, r-i, i-z, u-r).

Parameters:
- `output_dir` (string, required): Directory for output files.
- `input_file` (string, required): Path to CSV from fetch_sdss_galaxies
- `correct_extinction` (boolean): Apply extinction correction first

## compute_sn_chi2  [serve-sn.sh]

Offset-marginalised chi2 of ONE cosmology against a sample (full covariance). Fast.

    Use to test a specific model (e.g. Planck LCDM Om=0.315, or DESI DR2 w0waCDM) against
    a SN sample, or to compute Delta-chi2 between two models without a full fit.

Parameters:
- `dataset` (string): SN sample.
- `Om` (number): Omega_m.
- `w0` (number): w0.
- `wa` (number): wa.
- `zmin` (any): z cut (None = release standard).
- `zmax` (number): Upper z cut.
- `calibrators` (string): include | exclude | only (Pantheon+).

## crossmatch_sdss_gswlc  [serve-galaxy.sh]

Cross-match an SDSS galaxy catalog with GSWLC-A2 on sky coordinates.

    Matches within match_radius_arcsec using astropy SkyCoord. Returns a
    merged CSV with columns from both catalogs. Use ObjID matching when both
    have it (faster), else falls back to ra/dec.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `sdss_file` (string, required): Path to SDSS CSV (from fetch_sdss_galaxies)
- `match_radius_arcsec` (number)

## describe_cmb_dataset  [serve-cmb.sh]

Full description of one dataset: products, units, conventions, URLs, citation.

Parameters:
- `name` (string, required): Dataset key from the list tool.

## describe_galaxy_dataset  [serve-galaxy.sh]

Full description of one dataset: products, units, conventions, URLs, citation.

Parameters:
- `name` (string, required): Dataset key from the list tool.

## describe_gswlc_catalog  [serve-galaxy.sh]

Describe the GSWLC-A2 catalog: columns, types, and filter syntax.

    Use this first to understand what columns are available and how to
    construct filters for query_gswlc_catalog.

## describe_sn_dataset  [serve-sn.sh]

Full description of one dataset: products, units, conventions, URLs, citation.

Parameters:
- `name` (string, required): Dataset key from the list tool.

## fetch_bao_measurements  [serve-galaxy.sh]

Fetch BAO distance measurements for a survey and write to CSV.

    Use this first to get the data. Returns redshifts, DM/rd, DH/rd, DV/rd
    values, errors (diagonal of covariance), and the full covariance as a
    separate file.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `dataset` (string): BAO dataset key: desi_dr2, desi_dr1, eboss_dr16, eboss_dr16_qso, boss_dr12, boss_dr12_bao, sixdf, sdss_mgs

## fetch_cmb_chain  [serve-cmb.sh]

[Published result - for comparison only] Published result, comparison only: download and extract ONE published MCMC chain (never the 11 GB grid).

Returns the getdist chain root path (pass to analyze_chain / plot_triangle) and the
parameter list. First call downloads into the cache; later calls are instant.

Parameters:
- `output_dir` (string, required): Directory for the chain summary JSON.
- `chain` (string): planck_pr3 = Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing (65 MB zip); act_dr6_lite / p_act_lite = ACT DR6 LCDM (5-7 MB).

## fetch_cmb_map  [serve-cmb.sh]

Fetch a Planck PR3 component-separated CMB MAP and its common mask, downgraded.

    Use this to start any map-level analysis (own power spectrum, cutouts, cross-correlation).
    The nside-2048 FITS is downloaded ONCE from IRSA with resumable parallel range requests
    into the data cache, then ud_graded to `nside` (RING, Galactic, muK_CMB); the downgraded
    map and mask are cached so later calls are instant. Planck PR3 SMICA/Commander beam: 5'
    FWHM Gaussian. Returns the map/mask paths (pass to measure_cmb_power_spectrum /
    plot_cmb_map), rms in the mask and fsky. Heavy (first call: minutes of download).

Parameters:
- `output_dir` (string, required): Directory for the downgraded map/mask FITS + JSON.
- `component` (string): smica_nosz (T only, 403 MB download, default), smica (I/Q/U, 2.0 GB) or commander (I/Q/U, 1.6 GB).
- `split` (string): full mission, or half-mission hm1 / hm2 (for noise-free cross-spectra; smica_nosz halves are 201 MB each).
- `nside` (integer): Output HEALPix nside after ud_grade from 2048 (1024 keeps ell<~2000; 512 ell<~1000; 256 for quick looks).
- `mask` (string): Planck PR3 common mask (201 MB at nside 2048).
- `polarization` (boolean): Also keep Q/U (smica / commander only).

## fetch_cmb_spectrum  [serve-cmb.sh]

Fetch one public CMB bandpower spectrum and write it as a tidy CSV.

    Use this first for any spectrum task. Columns: ell, D_ell, err_lo, err_hi (+ ell_min,
    ell_max when bins are known; + planck_best_fit for Planck binned). Units: D_ell =
    ell(ell+1)C_ell/2pi in muK^2; PP is [L(L+1)]^2 C_L^phiphi/2pi (ACT/SPT C^kk converted).
    If the dataset ships a covariance (ACT DR6, all lensing) it is saved as <stem>_cov.npy.

Parameters:
- `output_dir` (string, required): Directory for the tidy CSV.
- `dataset` (string): planck_pr3 | act_dr6 | spt3g_d1 | spt3g_2018.
- `spectrum` (string): TT, TE, EE, BB (Planck low-ell only) or PP (lensing).
- `binned` (boolean): Planck only: True = PLA binned (ell>=30, bundled); False = unbinned 2<=ell (downloaded).

## fetch_galaxy_lss_catalog  [serve-galaxy.sh]

Fetch a subset of a galaxy clustering catalog (data or randoms) from BOSS/eBOSS/DESI.

    Downloads on demand via HTTP Range (partial) for uncompressed FITS or streaming for
    gzipped FITS. Returns RA, DEC, Z, weights as CSV. Use this to get clustering
    catalogs (data + randoms) for correlation function measurement.

    Catalogs include eBOSS DR16 LRG/QSO/ELG (NGC), BOSS DR12 CMASS/LOWZ (North),
    and DESI DR1 LRG/ELG/QSO (NGC). Each comes with systematic + FKP weights.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `catalog` (string): LSS catalog key: eboss_dr16_lrg_ngc, eboss_dr16_qso_ngc, eboss_dr16_elg_ngc, boss_dr12_cmass_north, boss_dr12_lowz_north, desi_dr1_lrg_ngc, desi_dr1_elg_ngc, desi_dr1_qso_ngc
- `kind` (string): 'data' or 'random'
- `max_rows` (integer): Max rows to download
- `z_min` (any): Min redshift filter (null = catalog default)
- `z_max` (any): Max redshift filter (null = catalog default)
- `random_fraction` (number): Fraction of rows to keep (subsampling)

## fetch_published_multipoles  [serve-galaxy.sh]

Fetch released P(k) or xi(s) multipoles and covariances from BOSS DR12 or eBOSS DR16.

    These are summary statistics measured by the survey teams and published
    alongside the BAO/RSD papers. Use for comparison with your own measurements
    from the clustering catalogs, or as direct inputs to cosmological fits.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `dataset` (string): Published multipole key: boss_dr12_pk_z1_ngc, boss_dr12_pk_z3_ngc, eboss_dr16_lrg_xi, eboss_dr16_qso_xi

## fetch_sdss_galaxies  [serve-galaxy.sh]

Fetch a galaxy sample from SDSS with spectroscopic redshifts and ugriz photometry.

    Use this to get a galaxy catalog for colour-magnitude diagrams, redshift
    distributions, or cross-matching with GSWLC. Requires network access.
    Returns CSV with magnitudes, extinction, redshift, clean flag.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `limit` (integer): Max galaxies to return
- `min_z` (number)
- `max_z` (number)
- `max_r_mag` (number)
- `clean_photometry` (boolean): Require clean=1

## fetch_sn_lightcurve  [serve-sn.sh]

Download and parse raw photometric light-curve data for one SN Ia.

    Pantheon+ light curves are individual SNANA .dat files from PantheonPlusSH0ES/DataRelease
    (downloaded on demand). DES-SN5YR light curves come from the SALT3 fit LCPLOT file (data +
    model columns; 7.4 MB download on first use). Returns a CSV with mjd, band, flux, flux_err
    (and mag where available). Use plot_sn_lightcurve to visualise.

Parameters:
- `output_dir` (string, required): Directory for the light-curve CSV(s).
- `cid` (string, required): SN candidate ID (e.g. '2011fe', '523183', '2254').
- `dataset` (string): pantheonplus (SNANA text files, per-SN download) or des5yr (extracted from DES5YR_SALT3_LCFIT.LCPLOT.gz).

## fetch_sn_salt2_params  [serve-sn.sh]

Fetch per-SN SALT2/SALT3 light-curve fit parameters: x1, c, mB and their errors and covariances,
    HOST_LOGMASS and bias corrections.

    Use this to get the per-SN catalog data needed for Tripp standardisation via
    standardize_sn_salt2. Pantheon+ uses SALT2 fits (Brout+22); DES-SN5YR uses SALT3 (Kenworthy+21).
    The output CSV has one row per SN and includes the released distance modulus for comparison.

Parameters:
- `output_dir` (string, required): Directory for the CSV.
- `dataset` (string): pantheonplus or des5yr.
- `zmin` (number): Keep z > zmin.
- `zmax` (number): Keep z <= zmax.

## fetch_sn_sample  [serve-sn.sh]

Download (first use) and tidy one SN Ia Hubble diagram with its FULL stat+sys covariance.

    Use this first: it writes `<dataset>_hd.csv` (cid, survey, z, zhel, mu, mu_err_diag,
    is_calibrator) and `<dataset>_cov.npy` (the matching sub-covariance in mag^2, same row
    order). Every other tool can take the dataset name directly, but the CSV is what you
    hand to plotting or external codes. Union3 is a 22-node binned (compressed) Hubble
    diagram - there is no public per-SN Union3 table.

Parameters:
- `output_dir` (string, required): Directory for the CSV + covariance .npy.
- `dataset` (string): pantheonplus | des5yr | union3 | des_dovekie (see list_sn_datasets).
- `zmin` (any): Keep z_HD > zmin. None = release standard (Pantheon+ 0.01, others 0).
- `zmax` (number): Keep z_HD <= zmax.
- `calibrators` (string): Pantheon+ Cepheid-host calibrators (IS_CALIBRATOR=1): include | exclude | only. Other samples have none.

## fit_bao_cosmology  [serve-galaxy.sh]

Fit BAO data for Om, H0*rd (LCDM) or Om, H0*rd, w0, wa (w0waCDM).

    This is a HEAVY tool (chi-squared grid scan). Can be dispatched to HPC.
    Optional Gaussian priors from CMB or supernovae can be applied.
    Sanity: DESI DR2 BAO-only LCDM should give Om ~ 0.297, H0*rd ~ 101.5.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `dataset` (string): BAO dataset key
- `fit_w0wa` (boolean): If True, fit w0waCDM instead of LCDM
- `cmb_prior` (any): JSON: {"Om":[mean,sigma],"H0rd":[mean,sigma]} or null
- `sn_prior` (any): JSON: {"w0":[mean,sigma],"wa":[mean,sigma]} or null
- `n_grid` (integer): Grid resolution per parameter

## fit_sn_cosmology  [serve-sn.sh]

Fit flat LCDM / wCDM / w0waCDM to one SN sample on a grid (+ Nelder-Mead refinement).

    Use for SN-only cosmology: full stat+sys covariance, offset M/H0 marginalised
    analytically, flat priors over the grid. Writes `<tag>_summary.json` (best fit, chi2,
    1D marginal mean/sd/68/95%), `<tag>_1d_<p>.csv` and `<tag>_2d_<a>_<b>.csv` (posterior,
    profile chi2 and in_68/in_95 HPD flags) for plot_sn_contours. Heavy: w0wacdm with
    the default 41^3 grid on Pantheon+ takes a few minutes locally. When set_dispatch
    points at an HPC site it runs as one facility job (kernel sn.kernels.fit_sn_cosmology).
    SN alone barely constrain w0wa; expect posteriors hitting prior edges (flagged).
    Sanity: Pantheon+ lcdm Om = 0.334 +- 0.018 (Brout+22); DES-SN5YR 0.352 +- 0.017.

Parameters:
- `output_dir` (string, required): Directory for summary JSON + marginal/contour CSVs.
- `dataset` (string): SN sample.
- `model` (string): lcdm (flat, Om) | wcdm (flat, Om+w) | w0wacdm (flat CPL, Om+w0+wa).
- `zmin` (any): z cut (None = release standard: Pantheon+ 0.01).
- `zmax` (number): Upper z cut.
- `calibrators` (string): Pantheon+ calibrators include | exclude | only.
- `n_grid` (integer): Grid points per parameter (0 = 401/121/41 by model).
- `Om_range` (any): [lo, hi] flat prior on Om (default [0.05, 0.65]).
- `w_range` (any): [lo, hi] prior on w (wcdm; default [-2, -0.3]).
- `w0_range` (any): [lo, hi] prior on w0 (default [-2, 0]).
- `wa_range` (any): [lo, hi] prior on wa (default [-6, 3]).

## get_paper_figures  [local]

Extract a paper's figures (plot images + captions) from its arXiv HTML rendering.

    Figures are identified by the PAPER'S OWN numbering (fig16.png = the
    paper's Figure 16). When the user refers to specific published figures
    ("like Fig 9 and 16"), pass figures="9,16" — only those are downloaded.
    Without a selection, the first max_figures are downloaded and the rest
    are listed by number + short caption for follow-up requests.

    Always present a returned figure WITH its caption and cite the paper
    (arXiv ID + source URL from the result) — never show a figure detached
    from its caption and source.

    Args:
        arxiv_id: Paper ID, e.g. "2301.00774" or "astro-ph/0510346"
        output_dir: Directory to save figure images (figures_<id>/ subfolder)
        max_figures: Image budget when no selection is given (default 4):
            leading figures are downloaded until their panel images reach
            this count — keep it small; the rest are listed by number
        figures: Specific figure numbers by the paper's own numbering,
            e.g. "7,16". Overrides max_figures.

    Returns:
        Per-figure file paths and captions plus the source URL, or an error
        explaining the fallback (some papers have no HTML rendering).

Parameters:
- `arxiv_id` (string, required)
- `output_dir` (string, required)
- `max_figures` (integer)
- `figures` (string)

## list_cmb_datasets  [serve-cmb.sh]

List the public datasets this server exposes. Call this first.

    Products are grouped as catalogs (object-level data), summary statistics
    (measurements with covariance) and published results (chains / parameter
    constraints, for comparison only). Build analyses on catalogs and summary
    statistics. Each entry also gives access (bundled vs downloaded on first
    use) and which tools read it.

Parameters:
- `kind` (any): Only datasets offering this kind of product: 'catalog', 'summary_statistic' or 'published_result'. null = all.

## list_cmb_skills  [serve-cmb.sh]

List this server's skills: named multi-tool recipes.

    A skill is procedural know-how - which tools to chain, in which order,
    with what parameters, and how to sanity-check and report. When a task
    matches one, load it with the load-skill tool and follow it.

## list_galaxy_datasets  [serve-galaxy.sh]

List the public datasets this server exposes. Call this first.

    Products are grouped as catalogs (object-level data), summary statistics
    (measurements with covariance) and published results (chains / parameter
    constraints, for comparison only). Build analyses on catalogs and summary
    statistics. Each entry also gives access (bundled vs downloaded on first
    use) and which tools read it.

Parameters:
- `kind` (any): Only datasets offering this kind of product: 'catalog', 'summary_statistic' or 'published_result'. null = all.

## list_galaxy_skills  [serve-galaxy.sh]

List this server's skills: named multi-tool recipes.

    A skill is procedural know-how - which tools to chain, in which order,
    with what parameters, and how to sanity-check and report. When a task
    matches one, load it with the load-skill tool and follow it.

## list_sn_datasets  [serve-sn.sh]

List the public datasets this server exposes. Call this first.

    Products are grouped as catalogs (object-level data), summary statistics
    (measurements with covariance) and published results (chains / parameter
    constraints, for comparison only). Build analyses on catalogs and summary
    statistics. Each entry also gives access (bundled vs downloaded on first
    use) and which tools read it.

Parameters:
- `kind` (any): Only datasets offering this kind of product: 'catalog', 'summary_statistic' or 'published_result'. null = all.

## list_sn_skills  [serve-sn.sh]

List this server's skills: named multi-tool recipes.

    A skill is procedural know-how - which tools to chain, in which order,
    with what parameters, and how to sanity-check and report. When a task
    matches one, load it with the load-skill tool and follow it.

## load_cmb_skill  [serve-cmb.sh]

Load the full instructions of one of this server's skills and follow them.

Parameters:
- `name` (string, required): Skill name from the list-skills tool.

## load_galaxy_skill  [serve-galaxy.sh]

Load the full instructions of one of this server's skills and follow them.

Parameters:
- `name` (string, required): Skill name from the list-skills tool.

## load_sn_skill  [serve-sn.sh]

Load the full instructions of one of this server's skills and follow them.

Parameters:
- `name` (string, required): Skill name from the list-skills tool.

## measure_cmb_power_spectrum  [serve-cmb.sh]

Measure the CMB TT (optionally EE/TE/BB) power spectrum FROM A MAP (from map to power spectrum).

    Use this for your own spectrum from Planck maps (instead of the released bandpowers).
    Pseudo-C_ell via healpy anafast of the (apodised) masked map, divided by fsky = <w^2>,
    the Gaussian beam^2 and the HEALPix pixel window^2; monopole/dipole removed. Binned in
    Delta-ell = 30 bins like the PLA TT file; errors are Knox cosmic-variance only (no noise
    term). Auto-spectra carry noise bias (SMICA: noticeable above ell ~ 1000), so pass the
    hm1/hm2 pair for a cross-spectrum. Heavy, dispatchable (set_dispatch). Sanity: first
    peak at ell ~ 220 with D_ell ~ 5700-5800 muK^2; within a few % of Planck TT at 30<ell<1500.

Parameters:
- `output_dir` (string, required): Directory for the binned CSV / npz / JSON.
- `map_file` (string, required): HEALPix map FITS from fetch_cmb_map (muK).
- `mask_file` (string, required): Mask FITS from fetch_cmb_map.
- `map_file2` (any): Optional second map with independent noise (hm2 when map_file is hm1) -> cross-spectrum without noise bias. Recommended for ell > 1000.
- `beam_fwhm_arcmin` (number): Gaussian beam FWHM of the map (Planck PR3 SMICA/Commander: 5).
- `lmax` (integer): Max multipole (<= 2*nside is safe).
- `apod_deg` (number): Mask apodisation FWHM [deg] (0 = binary).
- `polarization` (boolean): Also EE/BB/TE (needs an I/Q/U map).
- `bin_width` (integer): Bin width (30 = PLA TT binning).
- `method` (string): anafast pseudo-C_ell / fsky (default) or pymaster MASTER if installed.

## measure_correlation_multipoles  [serve-galaxy.sh]

Measure correlation function multipoles xi_0(s), xi_2(s) from data+random catalogs.

    This is a HEAVY reduction from catalogs to correlation-function multipoles. Uses the
    Landy-Szalay estimator with FKP + systematic weights. Uses Corrfunc if available, else scipy cKDTree pair-counting.

    Sanity check: for BOSS CMASS, expect BAO bump near s ~ 100-110 Mpc/h in xi_0,
    and xi_0(s=20 Mpc/h) of order 0.1-0.3. Can be dispatched to HPC.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `data_file` (string, required): Path to data catalog CSV (from fetch_galaxy_lss_catalog)
- `random_file` (string, required): Path to random catalog CSV
- `s_max` (number): Max separation in Mpc/h
- `n_bins` (integer): Number of separation bins

## plot_bao_contours  [serve-galaxy.sh]

Plot Om-H0*rd contour from a BAO fit grid.

    Use after fit_bao_cosmology. Reads the npz grid file and shows
    1-sigma and 2-sigma contours.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `grid_file` (string, required): Path to bao_fit_*_grid.npz from fit_bao_cosmology
- `dataset_label` (string): Label for the plot title

## plot_bao_distances  [serve-galaxy.sh]

Plot Hubble-diagram-style D/rd/sqrt(z) vs z for BAO surveys with Planck LCDM curve.

    Use after fetch_bao_measurements to visualise how BAO distances compare
    across surveys and against the standard cosmological model.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `datasets` (string): Comma-separated BAO dataset keys (default: all)

## plot_clustering_multipoles  [serve-galaxy.sh]

Plot clustering multipoles: xi_0, xi_2 vs s or P_0, P_2 vs k.

    Optionally overlay published multipoles for comparison. Creates a two-panel
    plot showing monopole (top) and quadrupole (bottom).

Parameters:
- `output_dir` (string, required): Directory for output files.
- `data_file` (string, required): Path to multipole CSV (from measure_correlation_multipoles or fetch_published_multipoles)
- `label` (string): Label for the plot legend
- `published_file` (any): Optional: path to published multipoles for comparison
- `published_label` (any): Label for published data
- `plot_type` (string): 'xi' for xi(s) or 'pk' for P(k)

## plot_cmb_map  [serve-cmb.sh]

Mollweide (Galactic) PNG of a HEALPix CMB map, with the mask greyed out.

    Use after fetch_cmb_map to show the component-separated CMB map. Reports the pixel rms inside the mask.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `map_file` (string, required): HEALPix map FITS (from fetch_cmb_map).
- `mask_file` (any): Optional mask: masked pixels shown grey.
- `field` (integer): 0 = I/T, 1 = Q, 2 = U.
- `vmax` (number): Colour scale +-vmax in muK.
- `smooth_fwhm_arcmin` (number): Extra Gaussian smoothing for display (0 = none).
- `title` (any): Plot title (default from the file name).

## plot_cmb_spectra  [serve-cmb.sh]

Plot D_ell bandpowers with error bars for one or more experiments + LCDM + residuals.

    Use to reproduce the Planck 2018 TT/TE/EE figure (datasets=['planck_pr3']) or the
    SPT-3G D1 / ACT DR6 / Planck overlay (Camphuis+25 Fig.1: ['planck_pr3','act_dr6','spt3g_d1'],
    log_y=True for TT/EE). Residuals are D_ell - theory with the same errors.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `datasets` (array): Experiments to overlay.
- `spectrum` (string): Spectrum to plot.
- `show_theory` (boolean): Overlay best-fit LCDM.
- `theory_file` (any): Theory CSV (compute_lcdm_theory_spectrum); default = bundled Planck 2018 best fit.
- `residual_panel` (boolean): Add a (data - theory) panel below.
- `log_x` (boolean): Logarithmic ell axis.
- `log_y` (boolean): Logarithmic D_ell axis (TT/EE high-ell damping tail).
- `ell_max` (number): Upper ell limit for the x axis (0 = auto).

## plot_color_magnitude  [serve-galaxy.sh]

Plot colour-magnitude diagram (g-r vs M_r) showing the red sequence and blue cloud.

    Use after compute_sdss_absolute_magnitudes. Classic bimodal galaxy
    population diagnostic.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `input_file` (string, required): Path to CSV with absolute mags (from compute_sdss_absolute_magnitudes)

## plot_fsigma8  [serve-galaxy.sh]

Plot f*sigma8(z) measurements vs Planck LCDM prediction.

    Use to visualise the growth-rate measurements from RSD analyses.
    Datasets must contain f_sigma8 observables (eBOSS DR16, BOSS DR12).

Parameters:
- `output_dir` (string, required): Directory for output files.
- `datasets` (string): Comma-separated dataset keys with f*sigma8 data

## plot_hubble_diagram  [serve-sn.sh]

Publication-style Hubble diagram: mu(z) with the fiducial curve and a residual panel.

    Use to show a sample (cf. Brout+22 Fig. 4, DES 2024 Fig. 1): per-SN points with
    diagonal errors (grey), full-covariance binned residuals (colour), the fiducial
    model and Pantheon+ calibrators highlighted. Residuals have the best-fit offset removed
    (M/H0 are degenerate), so only the SHAPE of mu(z) is meaningful.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `dataset` (string): SN sample.
- `zmin` (any): z cut (None = release standard).
- `zmax` (number): Upper z cut.
- `calibrators` (string): include | exclude | only (Pantheon+).
- `fid_Om` (number): Fiducial flat-LCDM Om (curve + residual reference).
- `fid_w0` (number): Fiducial w0.
- `fid_wa` (number): Fiducial wa.
- `n_bins` (integer): Binned residuals overlaid (0 = none).

## plot_lensing_spectrum  [serve-cmb.sh]

Plot CMB lensing-potential bandpowers [L(L+1)]^2 C_L^phiphi/2pi for Planck/ACT/SPT.

    Shows Planck PR3 (8<=L<=400), ACT DR6 baseline (40<=L<=763) and SPT-3G D1 GMV bandpowers
    with the LCDM prediction, and reports each dataset's amplitude A_lens = best-fit scaling of
    the theory (full covariance) with its error.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `datasets` (array): Experiments with lensing bandpowers.
- `theory_file` (any): Theory CSV; default = Planck 2018 best fit PP.

## plot_sdss_redshift_distribution  [serve-galaxy.sh]

Plot the redshift distribution N(z) of an SDSS galaxy sample.

    Use after fetch_sdss_galaxies. Histogram of spectroscopic redshifts.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `input_file` (string, required): Path to CSV with redshift column (from fetch_sdss_galaxies)
- `n_bins` (integer)

## plot_sn_contours  [serve-sn.sh]

Plot 68%/95% credible contours (HPD of the gridded marginal posterior) for one parameter pair.

    Use after fit_sn_cosmology (wcdm: Om-w; w0wacdm: w0-wa or Om-w0) to reproduce the
    familiar SN contour figures (Brout+22 Fig. 9, DES 2024 Fig. 4, Rubin+23 Fig. 9);
    pass several CSVs to overlay samples.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `contour_csvs` (array, required): 2D contour CSVs from fit_sn_cosmology (`*_2d_<a>_<b>.csv`), all for the same parameter pair.
- `labels` (any): Legend labels (default: file stems).
- `show_lcdm` (boolean): Mark w = -1 / (w0, wa) = (-1, 0).

## plot_sn_covariance  [serve-sn.sh]

Image of the stat+sys correlation matrix (rows sorted by redshift).

    Use to show how strongly SNe are correlated by calibration/systematics (off-diagonal
    structure is what makes diagonal-error fits wrong) and to sanity-check the matrix.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `dataset` (string): SN sample.
- `zmin` (any): z cut (None = release standard).

## plot_sn_lightcurve  [serve-sn.sh]

Plot a SN Ia multi-band light curve (per-SN photometry).

    Downloads the light curve on demand (same as fetch_sn_lightcurve) and makes a publication-style
    plot with one colour per band. Flux space (default) shows the SALT2 flux calibration; magnitude
    space inverts the y-axis and uses mag where available.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `cid` (string, required): SN candidate ID.
- `dataset` (string): pantheonplus or des5yr.
- `flux_space` (boolean): Plot in flux (True) or magnitude (False, inverted axis).

## plot_star_forming_main_sequence  [serve-galaxy.sh]

Plot the star-forming main sequence: log SFR vs log M* coloured by density.

    Use after query_gswlc_catalog or directly (will load the full catalog).
    Reproduces the classic SFR-M* relation showing the main sequence, green
    valley, and quenched population.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `input_file` (any): Path to CSV from query_gswlc_catalog (null = use full catalog)
- `max_galaxies` (integer)

## plot_triangle  [serve-cmb.sh]

[Published result - for comparison only] Published result, comparison only: getdist triangle plot (68/95% contours) of published CMB chains.

Overlay planck_pr3 with act_dr6_lite to show the Planck-vs-ACT LCDM agreement.

Parameters:
- `output_dir` (string, required): Directory for the PNG.
- `chains` (array): 1-3 chains to overlay.
- `params` (array): Short names (see analyze_chain).

## query_gswlc_catalog  [serve-galaxy.sh]

Query the GSWLC-A2 catalog with flexible column selection and filtering.

    Use this to extract galaxy subsets from the 640k-galaxy GSWLC-A2 catalog.
    First call downloads the catalog (~35 MB compressed) if not cached.
    Filters use the same syntax as the reference code: min/max, eq, in, gt/lt/gte/lte.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `columns` (any): Comma-separated column names (all if null)
- `filters` (any): JSON filter dict: {"logMstar":{"min":10},"z":{"max":0.1}}
- `limit` (integer): Max rows to return
- `sort_by` (any): Column to sort by
- `sort_ascending` (boolean): Sort ascending

## read_arxiv_chunk  [local]

Read a chunk of a text file (a saved paper, a run output). Use to find exact quotes for cite().

    Args:
        filepath: Path to the text file (e.g. a paper saved by read_arxiv_paper, or a run output)
        start: Character position to start reading (default 0)
        length: Number of characters to read (default 10000)

    Returns:
        Text chunk with position info. If has_more=true, call again with next start.

Parameters:
- `filepath` (string, required)
- `start` (integer)
- `length` (integer)

## sdss_sql_query  [serve-galaxy.sh]

Execute an arbitrary read-only SQL SELECT on the SDSS SkyServer (DR18).

    Use this for custom SDSS queries. Only SELECT is allowed; the query runs
    via astroquery and results are cached on disk. Results written to CSV.
    Network access required.

Parameters:
- `output_dir` (string, required): Directory for output files.
- `sql` (string, required): Read-only SELECT SQL query for SDSS SkyServer DR18.
- `timeout` (integer): Query timeout in seconds
- `filter_invalid` (boolean): Filter SDSS sentinel values

## serve-cmb.sh__auth_status  [serve-cmb.sh]

Report the facility sign-in state THIS server sees for its own
    HPC dispatch (ALCF and NERSC).

    Call this before set_dispatch to a remote site, or when one of this
    server's remote calls fails with an auth error. It says nothing about
    the facility servers' own tokens - ask those servers directly. Sign-in
    happens outside this server (hep-genesis auth CLIs or the desktop app's
    HPC panel); tokens are re-read on every call.

## serve-cmb.sh__export_dispatch_pack  [serve-cmb.sh]

Hand THIS server's compute kernels to the client for HPC runs.

    Returns the ``tools/`` package as in-band text files plus a manifest of
    kernel entry points (dotted function path, args shape, node-side
    pip_deps, walltime hint). The CLIENT - which holds the facility tokens,
    Globus endpoint, project and workdir - stages and submits the kernels
    with ITS OWN credentials (e.g. the hep-genesis facility servers'
    run_pack_kernel tool). Nothing credential-shaped or project-shaped is
    needed on, or returned by, this server.

    Clients that recognise the ``dispatch_pack`` key should save the files
    locally and NOT echo their contents into the conversation.

## serve-cmb.sh__get_dispatch  [serve-cmb.sh]

Report where THIS server's heavy tools currently execute.

## serve-cmb.sh__set_dispatch  [serve-cmb.sh]

Set where THIS server's heavy tools execute: 'local' (this machine),
    'polaris' (ALCF) or 'perlmutter' (NERSC).

    Affects only this server's heavy (dispatchable) tools - never other
    servers' dispatch state. Remote sites run each heavy call as one facility
    job (staging + queue + walltime: minutes, not seconds) and need facility
    sign-in - check with auth_status first. Light tools (listing, plotting,
    small reads) always run locally. Optional artifact_dir sets where
    produced files are fetched back to. Returns the active configuration.

Parameters:
- `site` (string, required)
- `artifact_dir` (any)

## serve-galaxy.sh__auth_status  [serve-galaxy.sh]

Report the facility sign-in state THIS server sees for its own
    HPC dispatch (ALCF and NERSC).

    Call this before set_dispatch to a remote site, or when one of this
    server's remote calls fails with an auth error. It says nothing about
    the facility servers' own tokens - ask those servers directly. Sign-in
    happens outside this server (hep-genesis auth CLIs or the desktop app's
    HPC panel); tokens are re-read on every call.

## serve-galaxy.sh__export_dispatch_pack  [serve-galaxy.sh]

Hand THIS server's compute kernels to the client for HPC runs.

    Returns the ``tools/`` package as in-band text files plus a manifest of
    kernel entry points (dotted function path, args shape, node-side
    pip_deps, walltime hint). The CLIENT - which holds the facility tokens,
    Globus endpoint, project and workdir - stages and submits the kernels
    with ITS OWN credentials (e.g. the hep-genesis facility servers'
    run_pack_kernel tool). Nothing credential-shaped or project-shaped is
    needed on, or returned by, this server.

    Clients that recognise the ``dispatch_pack`` key should save the files
    locally and NOT echo their contents into the conversation.

## serve-galaxy.sh__get_dispatch  [serve-galaxy.sh]

Report where THIS server's heavy tools currently execute.

## serve-galaxy.sh__set_dispatch  [serve-galaxy.sh]

Set where THIS server's heavy tools execute: 'local' (this machine),
    'polaris' (ALCF) or 'perlmutter' (NERSC).

    Affects only this server's heavy (dispatchable) tools - never other
    servers' dispatch state. Remote sites run each heavy call as one facility
    job (staging + queue + walltime: minutes, not seconds) and need facility
    sign-in - check with auth_status first. Light tools (listing, plotting,
    small reads) always run locally. Optional artifact_dir sets where
    produced files are fetched back to. Returns the active configuration.

Parameters:
- `site` (string, required)
- `artifact_dir` (any)

## serve-sn.sh__auth_status  [serve-sn.sh]

Report the facility sign-in state THIS server sees for its own
    HPC dispatch (ALCF and NERSC).

    Call this before set_dispatch to a remote site, or when one of this
    server's remote calls fails with an auth error. It says nothing about
    the facility servers' own tokens - ask those servers directly. Sign-in
    happens outside this server (hep-genesis auth CLIs or the desktop app's
    HPC panel); tokens are re-read on every call.

## serve-sn.sh__export_dispatch_pack  [serve-sn.sh]

Hand THIS server's compute kernels to the client for HPC runs.

    Returns the ``tools/`` package as in-band text files plus a manifest of
    kernel entry points (dotted function path, args shape, node-side
    pip_deps, walltime hint). The CLIENT - which holds the facility tokens,
    Globus endpoint, project and workdir - stages and submits the kernels
    with ITS OWN credentials (e.g. the hep-genesis facility servers'
    run_pack_kernel tool). Nothing credential-shaped or project-shaped is
    needed on, or returned by, this server.

    Clients that recognise the ``dispatch_pack`` key should save the files
    locally and NOT echo their contents into the conversation.

## serve-sn.sh__get_dispatch  [serve-sn.sh]

Report where THIS server's heavy tools currently execute.

## serve-sn.sh__set_dispatch  [serve-sn.sh]

Set where THIS server's heavy tools execute: 'local' (this machine),
    'polaris' (ALCF) or 'perlmutter' (NERSC).

    Affects only this server's heavy (dispatchable) tools - never other
    servers' dispatch state. Remote sites run each heavy call as one facility
    job (staging + queue + walltime: minutes, not seconds) and need facility
    sign-in - check with auth_status first. Light tools (listing, plotting,
    small reads) always run locally. Optional artifact_dir sets where
    produced files are fetched back to. Returns the active configuration.

Parameters:
- `site` (string, required)
- `artifact_dir` (any)

## standardize_sn_salt2  [serve-sn.sh]

Tripp standardisation: build a Hubble diagram from per-SN SALT2 fits (from catalog to Hubble diagram).

    Fits alpha (stretch), beta (colour), gamma (host-mass step at 10^10 Msun) and sigma_int
    by maximum likelihood: mu = mB - M + alpha*x1 - beta*c ± gamma/2 - biasCor.
    Literature: Pantheon+ alpha~0.15, beta~3.0, gamma~0.05; DES-SN5YR alpha=0.161, beta=3.12, gamma=0.038.
    The tool compares the resulting mu with the released Hubble diagram (rms_vs_released_mu should be
    ~few mmag for Pantheon+ and ~20 mmag for DES, since we use a diagonal approximation).
    Uses ONLY per-SN light-curve fit parameters; never published posteriors.

Parameters:
- `output_dir` (string, required): Directory for the Hubble diagram CSV + summary JSON.
- `dataset` (string): pantheonplus or des5yr.
- `zmin` (number): Keep z > zmin (Pantheon+ cosmology cut is 0.01).
- `zmax` (number): Keep z <= zmax.
- `exclude_calibrators` (boolean): Drop Cepheid-host calibrators (IS_CALIBRATOR=1).
- `Om` (number): Fiducial flat-LCDM Om for the distance prior.

## web_search  [local]

Search web for scientific info. NOT quotable - use only to find arxiv IDs.

    Args:
        query: Search terms, e.g. "galaxy cluster cool core entropy threshold"

    Returns:
        Search results as text. Use arxiv IDs found here with other tools.

Parameters:
- `query` (string, required)
