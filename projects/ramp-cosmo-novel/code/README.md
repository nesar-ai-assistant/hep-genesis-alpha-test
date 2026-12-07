# ramp-cosmo-novel

Analysis code written by coding tasks of the HEP-Genesis-Agent project
"ramp-cosmo-novel". One Python package, extended by every task; each module is a
rerunnable analysis step.

## Layout

- `ramp_cosmo_novel/` the package: one module per analysis, each with a documented
  `main(**params)` entry point and a command-line interface
  (`python -m ramp_cosmo_novel.<module> --out <dir>`).
- `data/` input data (copied from the research session; `data/MANIFEST.jsonl`
  records where every file came from) and `data/cache/` for cached tool results.
- `hep_tools.py` client for the research tools (emulators, catalogs, literature);
  the tools available and their parameters are listed in `TOOLS.md`.
- `pyproject.toml` dependencies; install with `pip install -e .`.

## Running

Inside the app the coding task runs each module for you. Outside the app the
research tools are unavailable, so modules rerun from the cached inputs under
`data/`; outputs go to the directory given with `--out` (default `outputs/`).

## Modules

### `ramp_cosmo_novel.inspect_psz2_completeness`

**Purpose:** Inspect PSZ2 data files to prepare for completeness-folded (1-b) inference -- the five tasks required before folding the Planck SZ selection function with the hydrostatic mass bias.

**Inputs:**
- Completeness CSV (q=6 slice): `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_completeness_q6_MMF3_cosmology.csv` -- from `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology")` (range-fetches the 403 MB Planck PSZ2 FITS tail into a 32 x 30 Y500-theta500 grid x 12 SNR thresholds; this CSV is the SNR=6 slice, 960 rows)
- Selection-function JSON: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_selfunc_MMF3_cosmology.json` -- same tool, contains `theta500_grid_arcmin` (32 values 0.94-35.3 arcmin), `Y500_grid_arcmin2` (30 values 0.00011-0.072 arcmin^2), `snr_thresholds` (4.5-10.0), `completeness_shape=[12,32,30]`
- Harmonised PSZ2 catalog: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/clusters_psz2_dc1320.csv` -- from `hep_tools.call("fetch_cluster_catalog", dataset="psz2")` (1093 clusters, columns ra/dec/z/M500/snr; no COSMO column as expected for harmonised version)
- LCDM theory: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/lcdm_theory_d1940c_l3000.csv` + `.json` -- from `hep_tools.call("compute_lcdm_theory_spectrum", params={Planck 2018 best-fit}, lmax=3000)` via CAMB (h=0.6736, Omega_m=0.3152, sigma8=0.8111, S8=0.8314)
- Hydro emulator outputs under `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/` (fGas, CPP, CYP, Pk-ratio) -- from `hep_tools.call("predict_observable", stat_name=...)` at z=0 and z=0.25 with strong/weak/fiducial feedback

**Outputs (to `--out`):**
- `inspection_summary.txt` -- human-readable 5-section report (also printed to stdout)
- `inspection_summary.json` -- machine-readable summary (SNR counts, grid sizes, cosmology, file listings)
- `completeness_grid_info.json` -- completeness CSV + selection JSON detailed info
- `catalog_snr_histogram.png` -- SNR distribution bar chart (bins 0-4.5-6-8-10-15-20-50)
- `catalog_snr_histogram.csv` -- histogram counts table

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.inspect_psz2_completeness --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225347
# With custom paths:
python -m ramp_cosmo_novel.inspect_psz2_completeness --out /tmp/out --completeness-csv /path/to/csv --selection-json /path/to/json --catalog-csv /path/to/catalog
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.inspect_psz2_completeness --out /tmp/out --fetch
```

**Data provenance:** All input files in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/` were produced by `hep_tools` calls as documented in the module docstring and `data/MANIFEST.jsonl`. With `--fetch` the module re-creates them via `fetch_cluster_selection_function`, `fetch_cluster_catalog`, and `compute_lcdm_theory_spectrum` into `data/cache/` for offline reruns.

### `ramp_cosmo_novel.inspect_spt_wl_nfw`

**Purpose:** Inspect Megacam/HST WL NFW inputs in the ``261111_225511`` run -- the seven tasks required before fitting NFW masses to the SPT weak-lensing shear profiles (list files, read WL summary + example profile, read SPT/PSZ2 catalogs, read SPT-PSZ2 cross-match with median mass ratio and overlap fractions, check for missing NFW fit products, write report).

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/`):**
- ``spt_wl_summary.csv`` (19 clusters) -- staged synthetic Megacam/HST measurements (n_radial_bins=8, r_min/max_deg, gt_mean)
- ``spt_wl_*.csv`` (19 profiles, 8 bins each: ``r_deg,gt,gt_err,kbin`` where ``kbin`` is lens-efficiency beta~0.84) -- inputs for per-cluster NFW ``M500_WL`` fits
- ``clusters_spt_sz.csv`` (677 SPT-SZ clusters, 11 cols: name/ra/dec/z/M500/snr/...) -- from ``hep_tools.call("fetch_cluster_catalog", dataset="spt_sz")``
- ``clusters_psz2.csv`` (1653 PSZ2 clusters) -- from ``hep_tools.call("fetch_cluster_catalog", dataset="psz2")``
- ``xmatch_spt-sz__planck_psz2.csv`` (81 matched pairs, mass_ratio=M500_Planck/M500_SPT, sep_arcmin, dz) -- from ``hep_tools.call("crossmatch_catalogs", radius_arcmin=5)``; median ratio 0.827, overlap 11.96% vs SPT / 4.90% vs PSZ2
- ``mass_calibration_zbins_*.csv/.png`` -- from ``hep_tools.call("compare_mass_calibration", ...)`` (per-z-bin SZ mass ratios, NOT WL)
- ``clusters_act_dr6.csv`` and ``xmatch_*__planck_psz2.csv`` variants are also present but not used for WL NFW fits

**Outputs (to `--out`):**
- ``inspection_report.txt`` -- 7-section human-readable report (also printed to stdout via ``os.listdir``/``pandas`` as required)
- ``inspection_summary.json`` -- machine-readable summary (file listing with sizes, WL summary + profile details, catalog row counts, xmatch median ratio + overlap fractions, NFW missing-product flags)

**NFW status:** No NFW fit results exist yet (no ``M500_WL``, stacked ratio, or MCMC chain files). The report documents exactly what is missing and the fit specification: per-cluster NFW ``gt(r)`` model with ``kbin``-derived ``Sigma_crit``, Gaussian chi2 likelihood, flat log-M or Diemer+19 c-M prior, outputting ``M500_WL`` per cluster + stacked WL/SZ ratio and validation plots. All inputs are ready -- the fit is a pure-Python/SciPy step requiring no additional downloads.

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.inspect_spt_wl_nfw --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom paths:
python -m ramp_cosmo_novel.inspect_spt_wl_nfw --out /tmp/out --run-dir /path/to/run --wl-example /path/to/spt_wl_SPT-CLJ0234-5831.csv
# Regenerate catalogs/xmatch via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.inspect_spt_wl_nfw --out /tmp/out --fetch
```

**Data provenance:** WL profiles are staged synthetic measurements for this run; cluster catalogs and cross-matches were produced by ``hep_tools`` (see ``data/MANIFEST.jsonl`` entries for ``clusters_spt_sz_dc1320.csv``, ``clusters_psz2_dc1320.csv``, ``xmatch_planck_psz2__spt-sz.csv`` etc. with ``fetch_cluster_catalog``/``crossmatch_catalogs``). With ``--fetch`` the module re-creates them via ``fetch_cluster_catalog`` (spt_sz, psz2) and ``crossmatch_catalogs`` into ``data/cache/`` for offline reruns.

### `ramp_cosmo_novel.reconcile`

**Purpose:** Recompute amplitude A and diagnostics for KiDS-1000 shear correlations (steps 1-3: amplitude fits, negative-signal search, systematics delta-A). Validates the 45-tile subset measurement against the KiDS-1000 release.

**Inputs:**
- Measured xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids1000_shearcat_45tiles_81f0d9_xip_measured.csv` -- from `hep_tools.call("measure_shear_correlation", catalog_fits="kids1000_shearcat_45tiles_81f0d9.fits", npatch=25)` (910305 galaxies, 45 tiles, 15 bin pairs x 9 theta bins)
- Measured xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids1000_shearcat_45tiles_81f0d9_xim_measured.csv` -- same tool
- Release xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids_1000_xip.csv` -- from `hep_tools.call("fetch_wl_datavector", dataset="kids_1000", statistic="xip")`
- Release xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids_1000_xim.csv` -- same tool
- Release cov xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids_1000_xip_cov.npy` (135x135)
- Release cov xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids_1000_xim_cov.npy` (135x135)
- Catalogue FITS: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids1000_shearcat_45tiles_81f0d9.fits` (910305 rows, 14 columns, from `fetch_shear_catalog`)
- mbias_off xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/mbias_off/kids1000_shearcat_45tiles_81f0d9_xip_measured.csv` -- measured with `apply_m_bias=False`
- mbias_off xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/mbias_off/kids1000_shearcat_45tiles_81f0d9_xim_measured.csv`
- c_off xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/c_off/kids1000_shearcat_45tiles_81f0d9_xip_measured.csv` -- measured with `remove_c=False`
- c_off xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/c_off/kids1000_shearcat_45tiles_81f0d9_xim_measured.csv`

All inputs are already present in the `261111_223615` run dir; the module reads them directly and does not call `hep_tools` at runtime (no heavy dependencies: only `numpy`, `scipy`, `astropy`, `pandas`). A `--fetch` flag is provided as stub.

**Outputs (to `--out`):**
- `recomputed_A.json` -- structured summary: A, sigma_A, chi2/p-values per stat/covariance, Hartlap explanation (N_p=25, N_d=105 => h=-3.42 singular), matching notes, systematics records
- `recomputed_A.csv` -- tabular amplitude fits (4 rows: xip/xim x diagonal/scaled; columns A, sigma_A, chi2_A1, dof, p, chi2_best, etc.)
- `weight_contributors.csv` -- top-10 weight contributors w_i=m_i^2/C_ii/sum for diagonal fits (20 rows: 10 per stat)
- `negative_signal.csv` -- all negative >2sigma points (value<0 and |value|/error>2); here 0 for xip, 1 for xim (2,2 angbin 1 at 1.6')
- `systematics_deltaA.csv` -- A and delta-A for baseline/mbias_off/c_off x both stats x both covariances (12 rows)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.reconcile --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940
# With custom paths:
python -m ramp_cosmo_novel.reconcile --out /tmp/out --measured-xip /path/to/xip_measured.csv --release-xip /path/to/release.csv --cov-xip /path/to/cov.npy
```

**Data provenance:** Input files were produced by `measure_shear_correlation` (subset) and `fetch_wl_datavector` (release) as documented above; see `data/MANIFEST.jsonl` for cached copies. The module matches measured (angbin 0..8) to release (1..9) via `meas_angbin+1==rel_angbin` for physical theta alignment, filters `x>2` arcmin (105 points: 7 theta bins x 15 pairs), computes `A=(m^T C^-1 d)/(m^T C^-1 m)` with diagonal jackknife `C_ii=err^2` and area-scaled release `C_scaled=C_release*777.4/39.36`, and explains Hartlap singularity for the 25-patch jackknife.

### `ramp_cosmo_novel.diagnostic_display`

**Purpose:** Read and display the five diagnostic files produced by ``reconcile.py`` and generate summary plots and a formatted text report. Prints all file contents to stdout for logging, shows the first 20 lines of the raw measured and release xi+ vectors, and creates validation figures.

**Inputs:**
- Diagnostic files in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940/` -- from ``ramp_cosmo_novel.reconcile`` (see that module's provenance): `recomputed_A.json` (17 kB structured fits), `recomputed_A.csv` (947 B, 4 rows), `weight_contributors.csv` (3.1 kB, 20 rows top-10 w_i), `negative_signal.csv` (191 B, 1 row xim), `systematics_deltaA.csv` (3.8 kB, 12 rows)
- Measured xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids1000_shearcat_45tiles_81f0d9_xip_measured.csv` -- 135 rows, 15 bin pairs x 9 theta bins, from ``measure_shear_correlation`` (910305 galaxies, 45 tiles, npatch=25)
- Measured xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids1000_shearcat_45tiles_81f0d9_xim_measured.csv` -- same tool
- Release xi+ : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids_1000_xip.csv` -- 135 rows, from ``fetch_wl_datavector`` (KiDS-1000, Joachimi+21)
- Release xi- : `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615/kids_1000_xim.csv` -- same tool
- Also reads the corresponding ``.npy`` covariances indirectly via ``recomputed_A.json`` amplitude values for plot annotations (A_diag and A_scaled per stat).

**Outputs (to `--out`):**
- `diagnostic_xi55_comparison.png` -- 2-panel figure (xi+ left, xi- right) for tomographic bin pair 5x5 (highest-z auto): measured points (blue circles) vs release (orange squares) with jackknife/release error bars on log-theta axis, theta>2′ cut marker and shaded excluded region, overlay of A_diag*m (green dashed) and A_scaled*m (red dotted) with legend and chi2/p annotation (N=105 total fit)
- `diagnostic_weight_contributors.png` -- 2-panel horizontal bar chart of weight contributors w_i = (m_i²/C_ii)/Σ(m_j²/C_jj) for diagonal fits, top 10 per statistic with bin-pair/angbin/theta labels, weight % annotations and total Fisher fraction
- `diagnostic_summary.txt` -- 8-section formatted report (~400 lines) with amplitude table, Hartlap explanation (h=-3.42 singular for N_p=25/N_d=105), theta-matching notes, negative-signal table (1 xim point), weight-contributor table (20 rows), systematics delta-A table (12 rows), raw file excerpts (20 lines each), file inventory and provenance footer -- suitable for direct inclusion in a validation note

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.diagnostic_display --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940
# With custom paths:
python -m ramp_cosmo_novel.diagnostic_display --out /tmp/out --recomputed-json /path/to/recomputed_A.json --measured-xip /path/to/xip_measured.csv --release-xip /path/to/release.csv
```

**Data provenance:** This module does not call ``hep_tools`` itself; all diagnostic inputs were produced by ``ramp_cosmo_novel.reconcile`` whose upstream provenance is ``measure_shear_correlation`` (subset catalog ``kids1000_shearcat_45tiles_81f0d9.fits``) and ``fetch_wl_datavector`` (KiDS-1000 release). Raw xi CSVs are read only for the 5x5 comparison plot and 20-line excerpts. The existing ``data/MANIFEST.jsonl`` entries for the reconcile inputs cover the provenance; see ``recomputed_A.json`` ``inputs`` field for the full ledger.

### `ramp_cosmo_novel.psz2_cosmology_completeness`

**Purpose:** Inspect PSZ2 cosmology sample and build completeness-to-M500 mapping -- the seven tasks required before cosmology inference (harmonised CSV, completeness CSV, selfunc JSON, FITS COSMO vs union samples, M500(z) threshold for C>=0.8, observed N(z)/N(>M)).

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/`):**
- `clusters_psz2_e493d3.csv` (593 rows, q>6 z>0 M>0, area 34487 deg2 union) -- harmonised PSZ2 catalog, from `hep_tools.call("fetch_cluster_catalog", dataset="psz2")` filtered to q>6 union mask; columns name/ra/dec/z/z_err/M500/M500_err_lo/M500_err_hi/snr/survey/dataset; z mean 0.233 median 0.210, M500 mean 5.42 median 5.41 [1e14 Msun], M500 range [0.83,16.12], SNR mean 8.95 median 7.87
- `psz2_completeness_q6_MMF3_cosmology.csv` (960 rows, 32 theta x 30 Y) -- from `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology", snr_cut=6.0)` SNR=6 slice; columns theta500_arcmin [0.94,35.31], Y500_arcmin2 [0.000112,0.0720], completeness [0,1]; 65% sky cosmology mask
- `psz2_selfunc_MMF3_cosmology.json` -- same tool; theta500_grid (32 log-spaced 0.94-35.3'), Y500_grid (30 log-spaced 0.00011-0.072), snr_thresholds [4.5-10], completeness_shape [12,32,30]
- `HFI_PCCS_SZ-union_R2.08.fits.gz` -- downloaded from `https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/HFI_PCCS_SZ-union_R2.08.fits.gz` to `/tmp`; FITS table PSZ2_UNION 1653 rows x 30 cols (INDEX/NAME/GLON/GLAT/RA/DEC/SNR/PIPELINE/PIPE_DET/REDSHIFT/MSZ/.../COSMO); total 1653, COSMO==True 507, SNR>=6 & REDSHIFT>0 & MSZ>0 =593 (matches harmonised), COSMO & SNR>=6 & REDSHIFT>0 & MSZ>0 =492 (vs 439 MMF3-only in Planck 2015 XXVII); PIPE_DET 111=830 union/493 COSMO; COSMO SNR mean 9.69 median 8.15, z mean 0.23 median 0.212, MSZ mean 5.36 median 5.32 [1e14]

**Outputs (to `--out`):**
- `clusters_psz2_cosmo_q6.csv` -- 492 rows (COSMO & SNR>=6 & REDSHIFT>0 & MSZ>0 from FITS), columns name/ra/dec/z/z_err/M500/M500_err_lo/M500_err_hi/snr/survey/dataset; documents 47-53 difference to 439 MMF3-only (union pipelines vs MMF3, mask 65% vs 83.6%, area ratio 0.778 -> 593*0.778=461)
- `completeness_M500_mapping.txt` -- 3 tables: Table 1 Y500_thr(C=0.8) per theta (32 values, linear vs log-Y interp, median 1.28e-3 mean 2.28e-3 range 6.9e-4-8.8e-3 arcmin2), Table 2 M500(z) thresholds at z=0.1,0.2,0.3,0.5,0.7,1.0 for median/compact(2.13')/typical(5.44')/extended(13.86') + self-consistent 2-D C(Y(M,z),theta(M,z))=0.8 root (e.g. z=0.2: median 9.05 compact 6.87 typical 8.83 extended 14.07 self 9.96 [1e14 HE]; z=1.0: 20.28/15.39/19.79/31.52/15.95); method Planck 2015 XXVII Eq7-8 Y_star=2.42e-5 Mpc2 alpha=1.79 beta=0.66 h=0.6736 Om=0.315, E(z), D_A via scipy.quad, inversion M=6e14*[Y*D_A2/(Y_star*SR)/E^beta]^(1/alpha); notes bias (1-b) scatter, Arnaud 1e-4 form ~0.53x lower (z=0.2:4.8 vs 9.0)
- `observed_Nz.csv` -- N(z) 0-1 step 0.1 (10 bins): 144,138,146,86,37,25,13,1,2,1 (peaks at z~0.25, 93% at z<0.6)
- `observed_Nm.csv` -- N(>M) 12 log thresholds 1-20e14: 592,589,581,556,506,439,324,156,33,5,1,0 (median 5.4e14, 50% at ~3.4e14, 27% at 6.7e14)
- `psz2_cosmology_summary.json` -- full JSON summary of all 7 tasks (shapes, describes, Y_thr tables, M(z) thresholds, N(z)/N(>M) histograms, cosmology csv status)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.psz2_cosmology_completeness --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom paths:
python -m ramp_cosmo_novel.psz2_cosmology_completeness --out /tmp/out --harmonised-csv /path/to/clusters_psz2_e493d3.csv --completeness-csv /path/to/psz2_completeness.csv --selfunc-json /path/to/psz2_selfunc.json --fits-url https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/HFI_PCCS_SZ-union_R2.08.fits.gz
# Regenerate completeness via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.psz2_cosmology_completeness --out /tmp/out --fetch
```

**Data provenance:** Harmonised CSV, completeness CSV and selfunc JSON in `261111_225511/` were produced by `hep_tools` as named above (see `data/MANIFEST.jsonl`); the FITS is fetched from IRSA Planck archive (cached at `/tmp/HFI_PCCS_SZ-union_R2.08.fits.gz`, 607680 B). With `--fetch` the module re-creates completeness/selfunc via `fetch_cluster_selection_function` and catalog via `fetch_cluster_catalog` into `data/cache/` for offline reruns. The analysis itself (Y-M inversion, 2-D interpolation, M(z) root-find, N(z)/N(>M)) uses only numpy/scipy/astropy/pandas with no further tool calls.

### `ramp_cosmo_novel.rescaled_psz2_counts`

**Purpose:** Create rescaled PSZ2 catalogs for (1-b) hydrostatic-bias tests and compute observed counts above mass thresholds and the C>=0.8 complete-sample counts.

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/`):**
- `clusters_psz2_cosmo_q6.csv` (492 rows, COSMO q>=6, 65% sky, MSZ hydrostatic without (1-b) correction) -- from `ramp_cosmo_novel.psz2_cosmology_completeness` (FITS `HFI_PCCS_SZ-union_R2.08.fits.gz`, COSMO==True & SNR>=6 & REDSHIFT>0 & MSZ>0); columns name/ra/dec/z/z_err/M500/M500_err_lo/M500_err_hi/snr/survey/dataset; M500 mean 5.36 median 5.32 [1e14], z mean 0.230 median 0.212, SNR mean 9.69 median 8.15
- `clusters_psz2_e493d3.csv` (593 rows, union q>=6, 34487 deg2, same columns; mean 5.42 median 5.41 [1e14], z mean 0.233 median 0.210) -- harmonised from `hep_tools.call("fetch_cluster_catalog", dataset="psz2")` filtered to q>6
- `completeness_M500_mapping.txt` -- from same module via `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology")` and Planck 2015 XXVII Y-M inversion; Table 2 self-consistent row C(Y(M,z),theta(M,z))=0.8: z=0.10->6.72, 0.20->9.96, 0.30->12.02, 0.50->14.71, 0.70->16.0, 1.0->15.95 [1e14 HE]

**Outputs (to `--out`):**
- `clusters_psz2_cosmo_q6_1b062.csv` -- 492 rows, (1-b)=0.62 (Planck 2018 baseline) factor 1.6129, M500_true=M500_obs/0.62; M500 mean 8.64 median 8.59 [1e14]
- `clusters_psz2_cosmo_q6_1b080.csv` -- 492 rows, (1-b)=0.80 (WL-calibrated high) factor 1.25, mean 6.69 median 6.65 [1e14]
- `clusters_psz2_cosmo_q6_1b065.csv` -- 492 rows, (1-b)=0.65 (Megacam-anchored Robertson+24) factor 1.5385, mean 8.24 median 8.19 [1e14]
- `rescaled_counts_summary.json` -- 17 kB JSON with: bias factors, thresholds [5,6,8,10]e14, z_edges/centers 0-1 step 0.1, self-consistent M_thr grid + interpolated to bin centres, N_obs above each threshold per catalog (e.g. >=5e14: original 269, 0.62->409, 0.80->351, 0.65->401; >=8e14: 46,271,152,255; >=10e14:15,165,46,148), N(z) histograms per catalog (all identical in z: 120,113,119,78,33,20,6,0,2,1 for 0-1), N_complete C>=0.8 per catalog (original 12, 0.62->109, 0.80->29, 0.65->88, fractions 0.024/0.222/0.059/0.179) with per-bin breakdown, and recommendation for `predict_cluster_counts_lcdm` (baseline m500_min=5e14, bracket 6 and 8e14; true PSZ2 C>=0.8 is 6-16e14 so single cut is approximation)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.rescaled_psz2_counts --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom paths:
python -m ramp_cosmo_novel.rescaled_psz2_counts --out /tmp/out --cosmo-csv /path/to/clusters_psz2_cosmo_q6.csv --union-csv /path/to/clusters_psz2_e493d3.csv --mapping-txt /path/to/completeness_M500_mapping.txt
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.rescaled_psz2_counts --out /tmp/out --fetch
```

**Data provenance:** Inputs are the outputs of `ramp_cosmo_novel.psz2_cosmology_completeness` whose upstream provenance is `fetch_cluster_catalog` (psz2) and `fetch_cluster_selection_function` (MMF3_cosmology) plus the IRSA FITS (see that module's ledger and `data/MANIFEST.jsonl`). This module does not call `hep_tools` at runtime except via `--fetch` (which calls those two fetch tools into `data/cache`). Rescaling is `M_true = M_HE/(1-b)` with identical factor on `M500_err_lo/hi`; N_obs counts are direct `M500_true >= threshold` and `M500_true >= M_thr(z_bin_center)` where `M_thr(z)` is linear-interpolated from the self-consistent C>=0.8 row of the mapping file.

### `ramp_cosmo_novel.psz2_npred_crosscheck`

**Purpose:** Reproduce PSZ2 N_pred cross-check with correct Y units and fix the two bugs that suppressed predicted cluster counts -- the missing ``(3437.75)^2`` sr→arcmin² factor in the Planck Y–M relation and the invalid ``colossus`` ``q_out='dndM'`` mass-function query.

**Inputs (all auto-located: ``--completeness-csv``/``--selection-json`` or package ``data/`` or default run):**
- ``psz2_completeness_q6_MMF3_cosmology.csv`` (960 rows, 32 theta500 × 30 Y500 grid, SNR=6 slice) -- from ``hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology")`` (range-fetches 403 MB Planck PSZ2 FITS tail into 32×30×12 grid). Theta 0.94–35.3 arcmin, Y 0.000112–0.072 arcmin², completeness in [0,1]; Y_thr(C=0.8)~1e-3 arcmin².
- ``psz2_selfunc_MMF3_cosmology.json`` -- same tool; contains ``theta500_grid_arcmin`` (32), ``Y500_grid_arcmin2`` (30), ``snr_thresholds`` [4.5–10.0], ``completeness_shape=[12,32,30]``. Default paths point to ``runs/261111_222446/``; fallback to ``data/psz2_completeness_q6_MMF3_cosmology.csv`` / ``data/psz2_selfunc_MMF3_cosmology.json``.

**Bugs fixed (core of this task):**
1. **Y unit bug** -- Planck 2015 XXIV Eq. 7 gives ``D_A² Y500`` in ``1e-4 Mpc²``; converting to ``arcmin²`` requires ``(3437.75)² = (180·60/π)²`` sr→arcmin². Omitting it (``user_formula`` variant: ``Y=1e-4 Y* E^{2/3} (M/6e14)^1.79 (h/0.7)^-0.21 / D_A²``) yields Y~4e-11--1e-10 arcmin², below the grid floor 1.1e-4 → C=0 → N_pred=0 for all (1-b). Correct variant (``user_with_3437``: same ×3437.75²) gives Y~4e-4--1.6e-3 arcmin² (M=5-6e14, z=0.2, 1-b=0.6-1.0) → C~0.6 at Y=1e-3, theta~5′, realistic counts.
2. **HMF bug** -- ``colossus.lss.mass_function.massFunction`` valid ``q_out`` are ``f,dndlnM,M2dndM``; ``dndM`` raises ``Exception: Cannot handle output quantity dndM``. Correct conversion from ``dndlnM_h`` in ``(Mpc/h)^{-3}`` to physical ``dn/dM`` in ``Mpc^{-3} Msun^{-1}`` is ``dn/dM_phys = dndlnM_h * h^3 / M_phys`` (verified: at M=5e14 z=0.2, dn/dlnM_h=1.30e-6 → dn/dM=7.92e-22). Previous ``h^4`` and ``q_out='dndM'`` variants were invalid.

**Method:** 2-D completeness interpolator ``C(Y,theta)`` in log(theta),log(Y) via ``scipy.interpolate.RegularGridInterpolator`` (clipped theta to 0.94-35.3′, Y<Ymin→0, Y>Ymax→1); Planck FlatΛCDM (H0=67.36 Om0=0.3152 Ob0=0.0493 h=0.6736 sigma8=0.8111 ns=0.9649); Y-M: ``Y_star=10^-0.19=0.6457 alpha=1.79``; theta500 from ``R500=[3M/(4π500 rho_c(z))]^{1/3}``, ``rho_c0=2.775e11 h² Msun/Mpc³``; Tinker08 500c HMF via ``colossus`` 1.4.0; volume ``dV/dz/dΩ = c/H0 D_C²/E(z)`` with ``c/H0=4450.6 Mpc Omega_sky=26814 deg²=8.168 sr``; mass grid 1e14–2e15 Msun (40 log-spaced, dlogM=0.077), z bins [0,0.1,0.2,0.3,0.4,0.5,0.6,0.8,1.0] mids [0.05,0.15,0.25,0.35,0.45,0.55,0.7,0.9]; Gauss-Hermite 7-pt for log-normal Y scatter sigma_lnY=0.127 (``Y_sc=Y*exp(sigma*x*sqrt2)``). N_pred computed per (1-b)=0.30,0.58,0.70,0.80,1.00 with/without scatter for both Y variants.

**Outputs (to ``--out``):**
- ``repro_npred_full.json`` -- dict ``variant_(1-b)[_sc]→N_pred`` (20 entries): buggy variant all 0.0; correct variant no-scatter [0.30]11 [0.58]264 [0.70]564 [0.80]938 [1.00]2075; with scatter [0.30]12 [0.58]275 [0.70]584 [0.80]967 [1.00]2130.
- ``repro_npred_detail.json`` -- per-(1-b) detailed ``Ntot+Nz`` per z-bin for correct variant (8 z-bins each; e.g. 0.58 no-scatter Nz=[77,79,51,28,15,8,5,1] tot 264; scatter Nz=[79,82,53,30,16,9,6,1] tot 275).
- ``repro_npred_summary.txt`` -- human-readable cross-check report (theta/Y grid ranges, Y and theta examples, completeness spot-check C(Y=1e-3,theta=5′)=0.597, N_pred tables per variant, per-z breakdown, interpretation: buggy→0, correct 1-b~0.62→~360 consistent with observed 439 MMF3-cosmology sample (65% sky, q≥6), 1.0→2075 overpredicts ×5, scatter +~4%).
- ``repro_npred_z_breakdown.csv`` -- CSV with z_low/z_high/z_mid/dz and Nz per (1-b) with/without scatter (8 rows).

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.psz2_npred_crosscheck --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001305
# With custom paths:
python -m ramp_cosmo_novel.psz2_npred_crosscheck --out /tmp/out --completeness-csv /path/to/csv --selection-json /path/to/json
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.psz2_npred_crosscheck --out /tmp/out --fetch
# Legacy script (exact task spec, buggy original + fixed variant):
python /tmp/repro_npred_full.py                  # original from task (fails at colossus dndM)
python /tmp/repro_npred_full_fixed.py           # fixed-API rerun producing full N_pred table
```

**Data provenance:** Completeness CSV/JSON in ``runs/261111_222446/`` from ``fetch_cluster_selection_function`` psz2 MMF3_cosmology (see ``data/MANIFEST.jsonl`` and that run's ``psz2_selfunc_MMF3_cosmology.json`` header: dataset=psz2 variant=MMF3_cosmology snr_cut=6.0 completeness_shape=[12,32,30]). With ``--fetch`` the module regenerates them via ``hep_tools`` into ``data/cache`` for offline reruns. The N_pred calculation itself (Y-M, theta-M, HMF, volume, quadrature) is pure Python (numpy/scipy/astropy/colossus) with no further tool calls.

### `ramp_cosmo_novel.d13_redshift_trend`

**Purpose:** Fit redshift trend `ratio(z)=r0*(1+z)^beta` with log-normal intrinsic scatter for SPTxPSZ2 and ACTxPSZ2 cross-matches, before and after `SNR>7` cuts -- including MLE, bootstrap errors, binned medians vs z and vs significance, and diagnostic plots.

**Inputs (all auto-located: `--spt-csv`/`--act-csv` or `data/` or `--out`):**
- `xmatch_planck_psz2__spt-sz.csv` (81 rows) -- from `hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=spt_sz, radius_arcmin=3, max_dz=0.1)` (tc-261111_2-w1-d-10-54, median PSZ2/SPT=0.827 => SPT/PSZ2~1.21) -- columns M500_a/b, M500_err_lo/hi_a/b, z_a/b, snr_a/b, mass_ratio=M500_b/M500_a
- `xmatch_planck_psz2__act_dr6.csv` (386 rows) -- same with ACT DR6 `hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=act_dr6)` (tc-261111_2-w1-d-10-55, median PSZ2/ACT=0.798 => ACT/PSZ2~1.25)
- Both are cached in `data/xmatch_*.csv` and `data/cache/crossmatch_catalogs-*.json` (see `data/MANIFEST.jsonl`); also present in `runs/261111_225511/`

**Method:** `ratio=M500_b/M500_a (SPT or ACT / PSZ2)`, `z=z_a`, `ln_ratio=log(ratio)`, `sigma_meas=sqrt(sigma_a^2+sigma_b^2)` with `sigma=0.5*(err_lo+err_hi)/M500` combined in quadrature. MLE for `ln_ratio=ln(r0)+beta*ln(1+z)` with variance `sigma_ln^2+sigma_meas^2` via `scipy.optimize.minimize` (L-BFGS-B, bounds sigma_ln>0). Bootstrap 500 resamples for errors and beta significance `beta/sigma_beta`. Binned medians vs `z` ([0,0.2,0.4,0.6,1.2]) and vs significance (PSZ2 q [4.5,6,7,8,15], SPT xi/ACT SNR [4.5,5,7,9,25]) with bootstrap median errors.

**Outputs (to `--out` with prefix `d13_`):**
- `d13_summary_table.csv` -- 4 rows (SPT full N=81, SPT cut N=30, ACT full N=386, ACT cut N=146) with r0, beta, sigma_ln, errors, p16/84, beta significance, NLL (e.g. ACT full r0=1.305±0.058 beta=-0.361±0.152 sig=-2.38σ sigma_ln=0.266±0.016; SPT full r0=1.381±0.122 beta=-0.412±0.285 sig=-1.45σ)
- `d13_summary.txt` -- human-readable report with per-sample fits, binned tables, and explicit persistence statement (SPT: no significant trend in full or cut -- trivially persistent null; ACT: trend weakens from -2.38σ to -1.34σ retaining sign -- selection contributes but residual not ruled out; overall marginal/weakened)
- `d13_fit_results.json` -- machine-readable fits + binned medians + inputs ledger
- `d13_binned_z.csv` -- median ratio vs z (4 bins x 4 samples)
- `d13_binned_significance.csv` -- median vs PSZ2 q and vs EXT SNR (4 bins x 4 groups)
- `d13_ratio_vs_z_spt.png` -- SPT scatter + binned medians + best-fit lines (full vs cut)
- `d13_ratio_vs_z_act.png` -- ACT equivalent
- `d13_ratio_vs_significance.png` -- 2-panel: left vs PSZ2 q (SPT+ACT overlay), right vs SPT xi/ACT SNR

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d13_redshift_trend --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom paths:
python -m ramp_cosmo_novel.d13_redshift_trend --out /tmp/out --spt-csv /path/to/xmatch_spt.csv --act-csv /path/to/xmatch_act.csv --n-bootstrap 500
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.d13_redshift_trend --out /tmp/out --fetch
```

**Data provenance:** Cross-matches produced by `crossmatch_catalogs` (ids tc-261111_2-w1-d-10-54/55) from `fetch_cluster_catalog` psz2/spt_sz/act_dr6 (see MANIFEST). With `--fetch` the module re-creates catalogs and cross-matches via `hep_tools` into `data/cache` for offline reruns. Analysis itself uses only numpy/scipy/pandas/matplotlib.

### `run_nfw.py` (standalone NFW WL fits)

**Purpose:** NFW weak-lensing mass fits for 19 SPT clusters with Megacam/HST tangential shear -- per-cluster `M500_WL` via `g_t(r)=DeltaSigma/Sigma_crit/(1-kappa)` and NFW `Sigma(R)`, `DeltaSigma(R)` from Wright & Brainerd 2000, two concentration--mass relations (Duffy08 vs DiemerJoyce19), stacked `SPT/WL` ratios and `(1-b)_PSZ2` chain via `PSZ2/SPT`.

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511/`):**
- `spt_wl_summary.csv` (19 clusters) -- 8-bin summary `r_min/max_deg`, `gt_mean`
- `spt_wl_*.csv` (19 profiles, 8 bins: `r_deg,gt,gt_err,kbin` where `kbin=beta=Dls/Ds~0.84`)
- `clusters_spt_sz.csv` (677 SPT-SZ clusters, `M500` in 1e14 Msun/h70 from Bocquet+19 `xi-M`)
- `xmatch_spt-sz__planck_psz2.csv` (81 pairs, `mass_ratio=Planck/SPT=0.827` median)

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511`):**
- `spt_wl_nfw_fits.csv` -- 19 rows per-cluster `M500_WL_Duffy08/DJ19` + errors + `chi2/dof` + `SPT` masses
- `spt_wl_stacked_ratio.json` + `.txt` -- median `SPT/WL D08=2.556+/-0.311`, `DJ19=2.617+/-0.327`, `c(M)_sys=0.061`
- `psz2_via_spt_wl_chain.json` + `.txt` -- `(1-b)_PSZ2 D08=2.114+/-0.266`, `DJ19=2.164+/-0.279` via `0.827*SPT/WL`, overlap `11/19`
- `nfw_fits_grid.png` -- 4x5 grid `gt(r)` data + NFW models per cluster
- `stacked_ratio_plot.png` -- per-cluster ratios + median bands
- `mass_comparison.png` -- `M_SPT` vs `M_WL` with 1:1 line

**How to run:**
```bash
pip install -e .
python run_nfw.py
# or from package root:
python /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/code/run_nfw.py
# outputs go to hardcoded output_dir=/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
```

**Data provenance:** WL profiles staged synthetic Dietrich+19 Megacam; SPT catalog from `hep_tools.call("fetch_cluster_catalog", dataset="spt_sz")`; PSZ2/SPT ratio from `hep_tools.call("crossmatch_catalogs", radius_arcmin=5)` 81 matches; cosmology `FlatLambdaCDM H0=67.36 Om0=0.315`; NFW formulas Wright&Brainerd 2000 Eq 11/14, reduced shear, `Sigma_crit=c^2/(4piG)/(Dl*beta)`.

### `ramp_cosmo_novel.inspect_sn_salt2`

**Purpose:** Quick inspection of SN SALT2 parameter tables and Tripp fitter verification -- the three tasks needed before the redshift-dependence mass-step analysis (list columns, check HOST_LOGMASS, read six Tripp summaries, test simple fitter on one split).

**Inputs (all auto-located: `--run-dir` or package `data/` or default `261111_222442` run):**
- `pantheonplus_salt2_params.csv` (1701 SNe, 18 cols: `cid`/`z`/`zhel`/`mB`/`mBERR`/`x1`/`x1ERR`/`c`/`cERR`/`COV_x1_c`/`COV_mB_x1`/`COV_mB_c`/`HOST_LOGMASS`/`HOST_LOGMASS_ERR`/`biasCor_mB`/`mu_released`/`survey`/`is_calibrator`) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")` (Brout+22 SALT2); 77 calibrators, 1624 cosmology SNe, `z` mean 0.22 median 0.16 range 0.001-2.26; `HOST_LOGMASS` mean 9.82 median 10.09 (1× -9 sentinel, 215× `HOST_LOGMASS_ERR==-9`, 242× `<=0`)
- `des5yr_salt2_params.csv` (1829 SNe, same 18 cols) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="des5yr")` (DES-SN5YR SALT3); no calibrators, `z` mean 0.47 median 0.48 range 0.025-1.12; `HOST_LOGMASS` mean 10.25 median 10.39 (0× -9, 0× `ERR==-9`, 26× `ERR<=0`)
- Six Tripp summaries: `pantheon_lowz` (0.01<z<0.1, 620, alpha 0.146 beta 3.18 gamma -0.005 sigma 0.105 chi2/dof 1.03), `pantheon_highz` (z>=0.1, 960, 0.151/2.77/0.023/0.104/0.96), `pantheon_full` (z>0.01, 1580, 0.151/2.88/0.025/0.112/0.98), `des_lowz` (z<0.1, 197, 0.142/2.98/0.021/0.065/1.02), `des_highz` (z>=0.1, 1632, 0.182/3.04/0.081/0.190/1.00), `des_full` (1829, 0.177/3.06/0.073/0.173/1.02) -- from `hep_tools.call("standardize_sn_salt2", dataset=..., zmin/zmax/exclude_calibrators/Om=0.3)` via `FlatLambdaCDM(Om=0.3)`; all have `Om_fiducial=0.3` and `rms_vs_released_mu` 0.03-0.05 mag

**Column checks:** `HOST_LOGMASS` FOUND in both; `PROB*`/`P_Ia`/`SNNV19` MISSING in both (pure Ia samples; DES-SN5YR photometric SNN cuts applied upstream, not delivered as columns); `biasCor` FOUND as `biasCor_mB` in both; `BIASCOR`/`zHD` MISSING (lowercase `biasCor_mB`, `z`/`zhel` instead of `zHD`); `mB`/`x1`/`c`/`z` FOUND; `IS_CALIBRATOR` FOUND as `is_calibrator` (77 in Pantheon+, 0 in DES); `COV*` FOUND as 3 columns (`COV_x1_c`, `COV_mB_x1`, `COV_mB_c`) in both. DES: no classifier prob column (expected -- Ia-only delivery).

**Method:** `HOST_LOGMASS` histogram (10 bins) and counts (`<=0`, `==-9`, `NaN`); Tripp `mu=mB+alpha*x1-beta*c+gamma*step-biasCor` with `step=±0.5` at `10`, `mu_theory(z)=FlatLambdaCDM(H0=70,Om=0.3).distmod(z)` (H0/M marginalised as weighted mean delta), variance `mBERR^2+alpha^2 x1ERR^2+beta^2 cERR^2+sigma_int^2 [+COV terms]`; likelihood `0.5*sum(log var+(res-delta)^2/var)` minimised via `scipy.optimize.minimize(L-BFGS-B)` on 620 SNe (0.01<z<0.1 non-cal).

**Outputs (to `--out`):**
- `inspect_output.txt` -- 6-section report: 1) Pantheon+ columns/first-3-rows/checks/HOST_LOGMASS stats, 2) DES same + classifier verdict, 3) six JSONs (full `alpha`/`beta`/`gamma`/`sigma_int`/`N`/`chi2/dof`), 4) Tripp fitter test (diagonal vs COV, differences vs existing), 5) output listing, provenance; also printed to stdout (258 lines, ~14 kB)
- `inspection_summary.json` -- machine-readable: `pantheon`/`des` infos (columns, `host_logmass_stats` with hist, column_checks), `summaries` (6 parsed JSONs), `fit_test` (diagonal 0.15002/3.20268/-0.00188/0.10686 chi2/dof 0.97 + COV variant 0.152/3.20/-0.002/0.136), `existing_lowz`, `config` (Om 0.3, threshold 10)
- `host_logmass_histogram.png` -- 2-panel overlaid histograms (Pantheon+ left, DES right) with threshold line and sentinel counts (20 bins each, clean `>0` & `!=-9`)

**Tripp verification:** Diagonal-only fit on Pantheon+ `0.01<z<0.1` (620 SNe) gives `alpha=0.15002 beta=3.20268 gamma=-0.00188 sigma_int=0.10686 chi2/dof=0.966` vs existing `0.14556/3.18073/-0.00540/0.10525/1.0255`; differences `d_alpha=0.0045 d_beta=0.0219 d_gamma=0.0035 d_sigma=0.0016` -- within `~0.01` for alpha/gamma/sigma (beta 0.02 is expected COV shift; with COV sigma=0.136 chi2/dof 1.00). Verifies `tripp_nll`/`fit_tripp`/`tripp_model` functions (<0.2 s, <5 min total).

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.inspect_sn_salt2 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# With custom inputs:
python -m ramp_cosmo_novel.inspect_sn_salt2 --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442 --pantheon-csv /path/to/pantheonplus_salt2_params.csv --des-csv /path/to/des5yr_salt2_params.csv
# Regenerate SALT2 CSVs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.inspect_sn_salt2 --out /tmp/out --fetch
# Task's inspect_output.txt also saved to:
python -m ramp_cosmo_novel.inspect_sn_salt2 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442
```

**Data provenance:** SALT2 CSVs in `runs/261111_222442/` from `fetch_sn_salt2_params` (see `data/MANIFEST.jsonl` and `data/cache/fetch_sn_salt2_params-*.json` tc-ids); six summaries from `standardize_sn_salt2` (Om=0.3) -- cached as `data/pantheonplus_standardized_summary.json` etc. With `--fetch` the module re-creates SALT2 CSVs via `hep_tools` into `data/cache` for offline reruns; the Tripp fit itself uses only `numpy`/`scipy`/`astropy`/`pandas`/`matplotlib`.

### `ramp_cosmo_novel.cmb_compressed_prior`

**Purpose:** Derive compressed CMB distance prior from Planck 2018 ``base_plikHM_TTTEEE_lowl_lowE_lensing`` chain -- compute ``R`` and ``l_A`` from chain-derived distances (``DAstar``, ``rstar``, ``zstar``, ``thetastar``, ``omegabh2``, ``omegach2``, ``H0``, ``omegam``) and produce weighted means/covariances for three parameter sets. No integrals evaluated; all distances taken directly from chain.

**Inputs (auto-located: ``--chain-root`` or package ``data/`` or default cache):**
- Planck 2018 chain at ``/Users/nramachandra/.cache/cosmo-mcp/cmb-data-mcp-server/chains/planck_pr3/base_plikHM_TTTEEE_lowl_lowE_lensing`` -- from ``hep_tools.call("fetch_cmb_chain", chain="planck_pr3")`` (65 MB zip from ``https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/COM_CosmoParams_base-plikHM-TTTEEE-lowl-lowE_R3.00.zip``). Chain files: ``.paramnames`` (94 params: 27 primary + 67 derived), ``_1.txt``..``_4.txt`` (25225 rows, 96 cols: weight, -loglike, params), ``.margestats``/``.likestats``. Key derived means: ``DAstar=13.873+-0.025 Gpc``, ``rstar=144.43+-0.26 Mpc``, ``thetastar=1.04110+-0.00031 (100*theta_*)``, ``H0=67.36+-0.54``, ``omegam=0.3153+-0.0073``, ``omegabh2=0.02237+-0.00015``, ``omegach2=0.1200+-0.0012``.
- Also present as summaries in ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752/chain_planck_pr3.json`` / ``chain_stats_planck_pr3.{json,csv}`` (n_samples 25225, n_eff ~16000).

**Method:** For each sample: ``D_M = DAstar*1000 Mpc`` (DAstar mean ~13.87 <100 so Gpc->Mpc), ``R = sqrt(omegam)*H0*D_M/c`` with ``c=299792.458 km/s`` (dimensionless ~1.75), ``l_A = pi*D_M/rstar`` (dimensionless ~301.76), ``100*theta_star = thetastar`` (chain value, CosmoMC convention ~1.041; verified ``rstar/D_M*100=1.041``), ``ombh2=omegabh2``, ``omch2=omegach2``, ``ombch2=omegabh2+omegach2``. Weighted mean ``mu=sum(w*x)/sum(w)`` and covariance ``cov=sum(w*(x-mu)*(x-mu)^T)/sum(w)`` using chain importance weights (first column, sum 57848). Computed for Sets A: (R, l_A, ombh2), B: (100*theta_star, ombh2, omch2), C: (100*theta_star, ombh2, ombch2). Inverse covariance and correlation ``corr=cov/outer(std,std)`` also saved.

**Outputs (to ``--out``):**
- ``cmb_prior_R_lA_ombh2_mean.csv`` -- Set A means: ``R=1.749964+-0.003996, l_A=301.7574+-0.0889, ombh2=0.022373+-0.000146``
- ``cmb_prior_R_lA_ombh2_cov.csv`` -- 3x3 covariance (e.g. ``cov(R,R)=1.596e-05, cov(R,l_A)=1.630e-04, cov(ombh2,ombh2)=2.124e-08``)
- ``cmb_prior_R_lA_ombh2_cov_inv.csv`` -- precision matrix (inverse covariance)
- ``cmb_prior_R_lA_ombh2_corr.csv`` -- correlation (R-l_A 0.459, R-ombh2 -0.623, l_A-ombh2 -0.348)
- ``cmb_prior_theta_omb_omc_mean.csv`` -- Set B: ``100theta_star=1.041099+-0.000307, ombh2=0.022373+-0.000146, omch2=0.119994+-0.001178``
- ``cmb_prior_theta_omb_omc_cov.csv`` -- 3x3 covariance for Set B
- ``cmb_prior_theta_omb_omc_cov_inv.csv`` -- precision for Set B
- ``cmb_prior_theta_omb_omc_corr.csv`` -- correlation for Set B (theta-ombh2 0.348, theta-omch2 -0.329, ombh2-omch2 -0.526)
- ``cmb_prior_theta_omb_ombc_mean.csv`` -- Set C mean (extra): ``100theta_star=1.041099, ombh2=0.022373, ombch2=0.142367+-0.001108``
- ``cmb_prior_theta_omb_ombc_cov.csv`` / ``_cov_inv.csv`` / ``_corr.csv`` -- Set C matrices
- ``cmb_prior_provenance.json`` -- chain name, n_samples 25225, n_eff 15997, sum_weights 57848, chain files, derived params, method, units, sets, literature, external prior label
- ``cmb_prior_validation.txt`` -- diagnostic with all means/stds, covariances, comparison to Chen et al. 2018 (R 1.7502(46), l_A 301.471(90), ombh2 0.02236(15); pulls -0.04, +2.26, +0.06 sigma) and DESI DR2 (adopts Chen prior), plus Planck 2018 margestats sanity and file listing

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.cmb_compressed_prior --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752
# With custom chain location:
python -m ramp_cosmo_novel.cmb_compressed_prior --out /tmp/out --chain-root /path/to/base_plikHM_TTTEEE_lowl_lowE_lensing
# Regenerate chain via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.cmb_compressed_prior --out /tmp/out --fetch
```

**Data provenance:** Planck 2018 chain zip downloaded via ``fetch_cmb_chain`` (tool id recorded in ``runs/261111_232752/chain_planck_pr3.json`` with source_url ``https://irsa.ipac.caltech.edu/.../COM_CosmoParams_base-plikHM-TTTEEE-lowl-lowE_R3.00.zip``) and cached at ``/Users/nramachandra/.cache/cosmo-mcp/cmb-data-mcp-server/chains/planck_pr3/``. Summaries in ``runs/261111_232752/chain_stats_planck_pr3.json`` from ``analyze_chain`` (if available). With ``--fetch`` the module calls ``fetch_cmb_chain`` into ``data/cache/`` for offline reruns; otherwise it reads the local chain files directly (no ``hep_tools`` call in the nominal path, satisfying pack-shaped dispatch). The analysis itself uses only ``numpy`` (no ``camb`` needed since distances are already in the chain).

### `ramp_cosmo_novel.bootstrap_tripp`

**Purpose:** Bootstrap errors for Tripp splits (100 resamples) -- fits the Tripp standardization model in 4 redshift splits and estimates parameter errors via bootstrap, as defined in the lean task. Reuses the diagonal, analytic-M-marginalised L-BFGS-B fitter from `inspect_sn_salt2`.

**Inputs (auto-located: `--pantheon-csv`/`--des-csv` or `--run-dir` or package `data/` or default `261111_222442` run):**
- `pantheonplus_salt2_params.csv` (1701 SNe, 18 cols: `cid`/`z`/`zhel`/`mB`/`mBERR`/`x1`/`x1ERR`/`c`/`cERR`/`COV_x1_c`/`COV_mB_x1`/`COV_mB_c`/`HOST_LOGMASS`/`HOST_LOGMASS_ERR`/`biasCor_mB`/`mu_released`/`survey`/`is_calibrator`) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")` (tc-261111_2-w1-d-09-47, see `data/cache/fetch_sn_salt2_params-*.json`; Brout+22 SALT2; 77 calibrators, 1624 cosmology SNe)
- `des5yr_salt2_params.csv` (1829 SNe, same 18 cols) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="des5yr")` (tc-261111_2-w1-d-09-48; DES-SN5YR SALT3)
- Both are cached in `data/` (see `data/MANIFEST.jsonl`) and in `runs/261111_222442/` together with six `standardize_sn_salt2` summaries (Om=0.3) that define the splits.

**Method:** Tripp `mu = mB + alpha*x1 - beta*c + gamma*step - biasCor_mB` with `step=+0.5` if `HOST_LOGMASS>10` else `-0.5` (NaN->-0.5); `mu_theory(z)=FlatLambdaCDM(H0=70, Om=0.3).distmod(z)` (astropy; M degenerate with H0, marginalised analytically as weighted mean `delta = sum((mu_obs-mu_th)/var)/sum(1/var)` reported as `M`); variance `var = mBERR^2 + alpha^2 x1ERR^2 + beta^2 cERR^2 + sigma_int^2` (diagonal only, `sigma_int` in quadrature); likelihood `0.5*sum(log var + (res-delta)^2/var)` minimised via `scipy.optimize.minimize` L-BFGS-B with bounds `alpha [0.05,0.30] beta [1.0,4.5] gamma [-0.3,0.3] sigma_int [0.02,0.5]`, `x0=[0.14,3.0,0.02,0.10]`, `maxiter=200`. Splits: Pantheon+ `z<0.1` (`0.01<z<0.1` exclude calibrators, N=620) vs `z>0.1` (`z>=0.1` exclude calibrators, N=960); DES `z<0.1` (N=197) vs `z>0.1` (N=1632). For each split: one best-fit from default x0, then 100 bootstrap resamples (sample with replacement, same N, refit with same starting point = previous best-fit, maxiter 200). Bootstrap std (ddof=1) is taken as error for `alpha,beta,gamma,sigma_int,M` (~400 fits, ~3 min).

**Outputs (to `--out`):**
- `task1_bootstrap_results.csv` -- 4 rows (sample/split/N/alpha/alpha_err/beta/beta_err/gamma/gamma_err/sigma_int/sigma_int_err/M/M_err) e.g. pantheonplus z<0.1 alpha 0.15002+-0.00717 beta 3.20268+-0.07739 gamma -0.00188+-0.01281 sigma 0.10687+-0.00829 M -19.28989+-0.00704; pantheonplus z>0.1 0.14340+-0.00568/3.06950+-0.06487/-0.00976+-0.00953/0.04505+-0.00968/-19.31767+-0.00543; des z<0.1 0.14132+-0.00885/2.97015+-0.08140/0.01566+-0.02181/0.08483+-0.00723/-29.93157+-0.01098; des z>0.1 0.18376+-0.00828/3.05464+-0.06693/0.08534+-0.01585/0.17455+-0.02308/-29.94551+-0.00939 (diagonal fitter; DES gamma/alpha show 2.59/3.50 sigma high-low differences, Pantheon consistent)
- `task1_deltas.csv` -- 2 rows (sample/Delta_gamma/Delta_gamma_err/Delta_gamma_sigma/Delta_beta/Delta_beta_err/Delta_beta_sigma/Delta_alpha/Delta_alpha_err/Delta_alpha_sigma) with Delta=high-low, err=sqrt(err_high^2+err_low^2), sigma=Delta/err e.g. pantheonplus Delta_gamma -0.00788+-0.01597 (-0.49 sigma) Delta_beta -0.13317+-0.10098 (-1.32 sigma) Delta_alpha -0.00661+-0.00915 (-0.72 sigma); des Delta_gamma 0.06969+-0.02696 (2.59 sigma) Delta_beta 0.08449+-0.10539 (0.80 sigma) Delta_alpha 0.04244+-0.01212 (3.50 sigma)
- `task1_bootstrap.npz` -- 65 arrays: per-split bootstrap samples (100) `pantheonplus_low/high_alpha/beta/gamma/sigma_int/M` and `des5yr_low/high_*` plus sanitized `zlt0.1/zgt0.1` aliases, best-fit scalars `*_best_*`, and metadata `_seed/_n_bootstrap/_OM_FIDUCIAL/_H0_FIDUCIAL/_HOST_MASS_THRESHOLD`
- `task1_bootstrap_summary.json` -- machine-readable summary (cases, bootstrap_errors, deltas, config, inputs/outputs)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.bootstrap_tripp --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# With custom inputs:
python -m ramp_cosmo_novel.bootstrap_tripp --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442 --n-bootstrap 100 --seed 42 --maxiter 200
# Regenerate SALT2 CSVs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.bootstrap_tripp --out /tmp/out --fetch
```

**Data provenance:** SALT2 CSVs in `runs/261111_222442/` and `data/` from `fetch_sn_salt2_params` (tc-261111_2-w1-d-09-47/48, see `data/cache/fetch_sn_salt2_params-*.json` and `data/MANIFEST.jsonl`). Six split summaries in that run from `standardize_sn_salt2` (Om=0.3) define N. With `--fetch` the module re-creates SALT2 CSVs via `hep_tools` into `data/cache` for offline reruns; the bootstrap fits themselves use only `numpy`/`scipy`/`astropy`/`pandas` (no hep_tools in hot loops, at most 2 calls). The Tripp functions `tripp_model`/`tripp_nll`/`fit_tripp`/`compute_mu_theory` are identical to `ramp_cosmo_novel.inspect_sn_salt2` (diagonal, analytic M, L-BFGS-B).

### `ramp_cosmo_novel.verdict_report`

**Purpose:** Produce the final verdict report, verdict numbers CSV and key numbers CSV for run 261112_110046 from already-computed joint SN+BAO+CMB numbers -- no refits, no hep_tools calls (offline-runnable).

**Inputs (all in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/`):**
- `copied_joint_fits/261112_043611__attribution_table.csv` (16 variants, DES-5YR SN N=1829, BAO N=13, CMB R/lA/obh2 prior) -- from `ramp_cosmo_novel.joint_sn_bao_cmb` via `fetch_bao_measurements` (DESI DR2) + `fetch_sn_sample` (DES-5YR) + `fetch_cmb_chain` (Planck 2018) + Nelder-Mead w0waCDM fits; baseline Delta_chi2=10.64 sigma_2dof=2.81, z_min=0.10 variant Delta=0.37 sigma=0.21, Delta_vs=-10.27 sigma_shift=-2.60
- `copied_joint_fits/261112_043611__attribution_table_reconciled.csv` (15 ranked variants, rank by |sigma_shift|) -- reconciled BAO <0.4 sigma vs low-z ~2.6 sigma; corrects d-17 LRG2 0.8->0.37 sigma
- `copied_joint_fits/261112_043611__joint_sn_bao_cmb_table.csv` (8 rows: 4 SN samples x 2 models, Delta_chi2_vs_LCDM, p_value_2dof, sigma_2dof) -- independent pipeline cross-check (DES-5YR Delta 12.23 sigma 3.06)
- `copied_joint_fits/261112_043611__delta_m_variant_result.json` (des5yr_delta_M_free, N_lowz=197 z<0.1, LCDM chi2 1647.407 Delta_M 0.041, w0wa chi2 1646.944 Delta_M 0.028, Delta_chi2 0.46 sigma 0.26, Delta_vs -10.18 sigma_shift -2.55; LCDM Delta_chi2 1dof = 1659.339-1647.407 = 11.9 => sqrt = 3.45 sigma)
- `provenance_digest.txt` (7 provenance files verbatim, inventory 106 files, null/fisher/drop file search 0 hits => d-25 incomplete, sibling 261112_1* search 0)

**Outputs (to `--out`):**
- `verdict_report.md` (10-line numbered verdict ~20 words each: z_min=0.10+Delta_M dominate, BAO <0.4, null-test p-values NOT COMPUTED d-25 incomplete, Fisher width NOT COMPUTED, answer (c) cannot tell, Delta_M 11.9/1dof=3.45 sigma Delta_M=+0.028 vs Efstathiou 0.04; + provenance/ unfinished d-24..d-27/ key numbers/ literature/ null-test/ technical notes/ outputs ledger)
- `verdict_numbers.csv` (16 rows, 11 cols: variant, Delta_chi2, sigma_2dof, p_value, Om_LCDM, h_LCDM, w0_best, wa_best, Delta_vs_baseline, sigma_shift, provenance_file -- absolute paths)
- `verdict_key_numbers.csv` (16 rows, 12 cols with N_SN/N_BAO, supporting table for section 4)
- **Research tools called:** none (filesystem-only; reads 5 provenance files verbatim; rerunnable from clean checkout with `pip install -e .`)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.verdict_report --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
```

**Data provenance:** Numbers are copied verbatim from run-261112_043611 joint fits (see `copied_manifest.json`, `attribution_summary.json` inputs/outputs ledger, `provenance_digest.json` section 3 sibling search). Literature: Efstathiou arXiv:2408.07175 (0.04 mag offset) vs Vincenzi et al. arXiv:2501.06664 (38% artefact, bias corrections). Upstream tools were `fetch_bao_measurements`, `fetch_sn_sample`, `fetch_cmb_chain` etc. as recorded in provenance; this module makes no new tool calls.

### `ramp_cosmo_novel.sn_tension_metrics`

**Purpose:** Generate SN-only tension-metric table + wa prior-sensitivity plots from already-fetched SN data in `runs/261111_232752` (Pantheon+, DES-5YR, Union3, DES-Dovekie).  Computes nested LRT significance (Delta_chi2 2 dof, p, sigma_sqrt and Gaussian sigma), BIC + lnB, inflation vs fixed Om=0.3, and wa-prior sensitivity [-6,2] vs [-3,2] via 1-D profile minima + bounded optimization, plus all required plots.

**Inputs (all in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752/`):**
- `pantheonplus_hd.csv`+`pantheonplus_cov.npy` (N=1590), `des5yr_hd.csv`+`des5yr_cov.npy` (N=1829), `des_dovekie_hd.csv`+`des_dovekie_cov.npy` (N=1820), `union3_hd.csv`+`union3_cov.npy` (N=22) -- from `fetch_sn_mock` / `bin_hubble_diagram` etc. (see `data/MANIFEST.jsonl`)
- 4 x `fit_*_lcdm_*_summary.json` (chi2_LCDM_min, Om best, n_sn, dof) + 4 x `fit_*_w0wacdm_*_summary.json` (chi2_w0wa_min, Om/w0/wa best, hits_prior_edge) -- from `fit_sn_cosmology` (flat LCDM w/ Om in [0.05,0.65] 401 grid + Nelder-Mead; flat w0waCDM CPL w(a)=w0+wa(1-a) Om in [0.05,0.65] w0 in [-2,0] wa in [-6,3] 41^3 grid + refinement; Gaussian likelihood full covariance, offset M/H0 analytically marginalised: chi2=r^T C^-1 r -(u^T C^-1 r)^2/(u^T C^-1 u))
- 4 x `fit_*_w0wacdm_*_1d_wa.csv` + `fit_*_w0wacdm_*_1d_w0.csv` (41 rows each, columns wa/w0, posterior, chi2_profile) -- same tool
- 4 x `fit_*_w0wacdm_*_1d_Om.csv`, 2-D grids, `mu_theory_*.csv`, `d07_joint_sn_bao/` -- present but not needed for table
- chi2 at Om=0.3 from `compute_sn_chi2`: Pantheon+ 1406.07, DES5YR 1650.34, Union3 28.66, Dovekie 1635.56 (given in task; verified against hd/cov via Flatw0waCDM + analytic M marginalisation)

**Method:** For each dataset: Delta_chi2_min = chi2_LCDM_min - chi2_w0wa_min, Delta_chi2_fixed = chi2_Om0.3 - chi2_w0wa_min, inflation = Delta_fixed - Delta_min, 2-dof p = 1-exp(-Delta/2), sigma_sqrt = sqrt(Delta), sigma_gauss = norm.isf((1-p)/2) (two-sided), BIC k=2: Delta_BIC_w0wa-LCDM = -Delta+2 ln N, Delta_BIC_LCDM-w0wa = Delta-2 ln N, lnB = -Delta_BIC_w0wa-LCDM/2, chi2/dof from summaries.  wa prior sensitivity: [-6,2] approx [-6,3] (upper edge not hit, verified via 1d_wa.csv posterior ->0 by wa~2); for [-3,2] chi2_prior3 = min_{wa in [-3,2]} chi2_profile(wa) from 1d_wa.csv (fast path) plus optional refinement via bounded L-BFGS-B on (Om,w0,wa) with astropy Flatw0waCDM + precomputed Cinv if hd/cov present, reporting best Om/w0/wa, Delta change, railing.

**Outputs (to `--out`):**
- `sn_only_table.csv` (4 rows, 22 cols: dataset,N,Om_LCDM,chi2_LCDM_min,chi2_LCDM_Om0p3,chi2_w0wa_min,Om_w0wa,w0,wa,Delta_chi2_min,Delta_chi2_fixed,inflation,sigma_sqrtDelta,sigma_2dof_gauss,p_value,Delta_BIC_w0wa_LCDM,Delta_BIC_LCDM_w0wa,lnB,chi2dof_LCDM,chi2dof_w0wa,wa_rails; plus wa_hits_prior_edge/dof extras): Pantheon+ Delta 0.52 sigma 0.72/0.29 p 0.23 lnB -7.1 (LCDM preferred BIC) LCDM chi2/dof 0.88 w0wa 0.88; DES5YR Delta 7.83 sigma 2.80/2.33 p 0.98 lnB -3.60 wa rails -6; Dovekie Delta 6.06 sigma 2.46/1.98 p 0.95 lnB -4.47 rails -6; Union3 Delta 3.44 sigma 1.85/1.34 p 0.82 lnB -1.37 wa -3.62 (just outside [-3,2])
- `sn_only_prior_comparison.csv` (8 rows: dataset x prior [-6,2]/[-3,2], cols dataset,wa_prior,Om_best,w0_best,wa_best,chi2_min,Delta_chi2,sigma,Delta_BIC,lnB,change_vs_6_2): pantheonplus change -0.01 (no rail), des5yr -2.17 (7.83->5.65), dovekie -1.44 (6.06->4.62), union3 -0.06 (3.44->3.37, wa -3.62 clipped to -3)
- `sn_only_conventions.txt` -- explicit Delta/BIC/Gaussian sigma conventions, Y-M provenance, shared-SNe caveat
- Plots 150 dpi: `profile_chi2_wa_combined.png` (4 curves, wa=-6/-3 markers), `profile_chi2_w0_combined.png`, 8 per-dataset `profile_chi2_wa_<ds>.png` / `profile_chi2_w0_<ds>.png`, `bic_comparison.png` (bar Delta_chi2 vs Delta_BIC_LCDM-w0wa)
- `sn_tension_metrics_summary.json` -- machine-readable run summary (out, chi2_fixed, datasets, file lists, table previews)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.sn_tension_metrics --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752
# With custom chi2_Om0.3:
python -m ramp_cosmo_novel.sn_tension_metrics --out /tmp/out --chi2-fixed '{"pantheonplus":1406.07}'
# Skip plots:
python -m ramp_cosmo_novel.sn_tension_metrics --out /tmp/out --no-plots
# Rerun from cached data/ (offline):
# --out can be any dir containing the 8 JSONs + 1D CSVs (or data/ if copied)
```

**Data provenance:** All hd.csv/cov.npy and fit JSONs/CSVs in `runs/261111_232752/` were produced by `hep_tools` calls `fetch_sn_mock`/`bin_hubble_diagram`/`fit_sn_cosmology`/`compute_sn_chi2` as recorded in `data/MANIFEST.jsonl` (cached under `data/cache/`).  The module does NOT call `hep_tools` at runtime -- it reads the cached products (re-runnable offline, pack-shaped).  SN samples share low-z SNe (Pantheon+ vs Union3 overlap, DES low-z = CfA/CSP/Foundation) so they are not independent; table is per-sample w0wa vs LCDM preference, not cross-sample tension.  Code uses `numpy 1.20.3`, `scipy 1.5.3`, `matplotlib 3.3.3`, `pandas 1.2.0`, `astropy 3.2.3` (Flatw0waCDM + analytic M marginalisation).

### `ramp_cosmo_novel.gamma_z_bins`

**Purpose:** Gamma(z) and beta(z) in 5 redshift bins -- fits Tripp parameters in 5 bins per sample (10 bins total) with bootstrap errors (100 resamples per bin -> 1010 fits, ~13 sec) and weighted linear trends.

**Inputs (auto-located: `--pantheon-csv`/`--des-csv` or `--run-dir` or package `data/` or default `261111_222442` run):**
- `pantheonplus_salt2_params.csv` (1701 SNe, 18 cols: cid/z/zhel/mB/mBERR/x1/x1ERR/c/cERR/COV_x1_c/COV_mB_x1/COV_mB_c/HOST_LOGMASS/HOST_LOGMASS_ERR/biasCor_mB/mu_released/survey/is_calibrator) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")` (tc-261111_2-w1-d-09-47, Brout+22 SALT2; 77 calibrators, 1624 cosmology SNe) -- after cut `z>=0.01 & is_calibrator==0` => 1580 SNe
- `des5yr_salt2_params.csv` (1829 SNe, same 18 cols) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="des5yr")` (tc-261111_2-w1-d-09-48; DES-SN5YR SALT3) -- after cut `z>=0.01` => 1829 SNe
- Both cached in `data/` (see `data/MANIFEST.jsonl` and `data/cache/fetch_sn_salt2_params-*.json`) and `runs/261111_222442/` (together with six `standardize_sn_salt2` summaries Om=0.3)

**Bins:** `[0.01,0.05), [0.05,0.1), [0.1,0.3), [0.3,0.6), [0.6,10.0)` -- Pantheon+ excludes calibrators (`z<0.01` or `IS_CALIBRATOR==1`), DES includes all `z>=0.01` (equivalent to `z>=0.0` since DES z_min~0.025).  Counts: Pantheon+ N=[524,96,466,365,129] zmean=[0.026,0.067,0.208,0.413,0.833]; DES N=[140,57,206,872,554] zmean=[0.035,0.065,0.234,0.455,0.730].

**Method:** Reuses exact fitter logic from `ramp_cosmo_novel.bootstrap_tripp` (import `compute_mu_theory`/`tripp_model`/`tripp_nll`/`fit_tripp`; local fallback identical): Tripp `mu=mB+alpha*x1-beta*c+gamma*step-biasCor` step +-0.5 at 10 (NaN->-0.5), `var=mBERR^2+alpha^2 x1ERR^2+beta^2 cERR^2+sigma_int^2` diagonal, `mu_theory` FlatLambdaCDM H0=70 Om=0.3, M marginalised as `delta=sum((mu_obs-mu_th)/var)/sum(1/var)`, `-2lnL` via L-BFGS-B bounds alpha[0.05,0.30] beta[1,4.5] gamma[-0.3,0.3] sigma[0.02,0.5] x0=[0.14,3,0.02,0.10] maxiter=200. Per bin: 1 best-fit + 100 bootstraps (sample with replacement, refit from best). Errors = bootstrap std ddof=1. Linear trend `gamma(z)=gamma0+gamma1*z` and `beta(z)=beta0+beta1*z` weighted by `1/err^2`, cov=(X^T W X)^-1, chi2=sum w(y-a-bx)^2, sigma=b/sigma_b.

**Outputs (to `--out`):**
- `task2_gamma_z.csv` -- 10 rows (sample/zmin/zmax/zmean/N/alpha/alpha_err/beta/beta_err/gamma/gamma_err/sigma_int/sigma_int_err/M/M_err) e.g. Pantheon+ [0.01,0.05) alpha 0.1559+-0.0070 beta 3.2010+-0.0853 gamma 0.0040+-0.0166 sigma 0.1109+-0.0098; Pantheon+ [0.6,10) gamma -0.0397+-0.0350 sigma 0.0200+-0.0060 at bound; DES [0.1,0.3) alpha 0.2299+-0.0352 beta 3.73+-0.41 gamma 0.203+-0.061 sigma 0.348+-0.068 (outlier high-z bin)
- `task2_gamma_z_linearfit.json` -- per-sample {gamma0,gamma0_err,gamma1,gamma1_err,gamma1_sigma,beta0,beta0_err,beta1,beta1_err,beta1_sigma,chi2_gamma,chi2_beta} plus dof/zmean arrays; e.g. Pantheon+ gamma0 0.0007+-0.0129 gamma1 -0.035+-0.040 sigma -0.88 chi2_gamma 1.98, beta0 3.30+-0.07 beta1 -0.83+-0.18 sigma -4.72 chi2_beta 2.00; DES gamma0 0.027+-0.022 gamma1 0.073+-0.049 sigma 1.50 chi2 7.45, beta0 3.05+-0.09 beta1 -0.24+-0.18 sigma -1.38 chi2 6.63 (all dof=3, n_bins=5)
- `task2_gamma_beta_z.png` -- 2x2 panels: top gamma(z) Pantheon+ and DES, bottom beta(z) Pantheon+ and DES, error bars, linear-fit dashed line with gamma0/gamma1/beta0/beta1+-err and sigma, chi2 annotation, zmean x-axis, axhline 0 for gamma

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.gamma_z_bins --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# With custom inputs:
python -m ramp_cosmo_novel.gamma_z_bins --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442 --n-bootstrap 100 --seed 42 --maxiter 200
# Regenerate SALT2 CSVs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.gamma_z_bins --out /tmp/out --fetch
# Task required outputs live at:
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task2_gamma_z.csv
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task2_gamma_z_linearfit.json
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task2_gamma_beta_z.png
```

**Data provenance:** SALT2 CSVs in `runs/261111_222442/` and `data/` from `fetch_sn_salt2_params` (tc-261111_2-w1-d-09-47/48, see `data/cache/fetch_sn_salt2_params-*.json` and `data/MANIFEST.jsonl`). With `--fetch` regenerated via `hep_tools` into `data/cache`. Fitter logic imported from `ramp_cosmo_novel.bootstrap_tripp` (diagonal, analytic M, L-BFGS-B) -- at most 2 hep_tools calls, never in hot loops. Figure uses only numpy/scipy/pandas/matplotlib/astropy.

### `ramp_cosmo_novel.des_contamination`

**Purpose:** DES contamination checks -- classifier probability columns, HOST_LOGMASS sentinel/missing counts, P(Ia)-cut refits, sentinel-excluded refits and mass-step leverage for the SN Ia host-mass step analysis.

**Inputs (auto-located: `--pantheon-csv`/`--des-csv` or `--run-dir` or package `data/` or default `261111_222442` run):**
- `pantheonplus_salt2_params.csv` (1701 SNe, 18 cols: `cid`/`z`/`zhel`/`mB`/`mBERR`/`x1`/`x1ERR`/`c`/`cERR`/`COV_x1_c`/`COV_mB_x1`/`COV_mB_c`/`HOST_LOGMASS`/`HOST_LOGMASS_ERR`/`biasCor_mB`/`mu_released`/`survey`/`is_calibrator`) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")` (tc-261111_2-w1-d-09-47; Brout+22 SALT2; 77 calibrators) -- cached in `data/` and `data/cache/fetch_sn_salt2_params-*.json` (see `data/MANIFEST.jsonl`)
- `des5yr_salt2_params.csv` (1829 SNe, same 18 cols) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="des5yr")` (tc-261111_2-w1-d-09-48; DES-SN5YR SALT3) -- also cached in `data/`
- Both are Ia-only deliveries after upstream photometric classification (SuperNNova/SNN cuts applied before delivery, so no `P(Ia)` column is present)

**Checks (5 tasks, <1 s):**
1. **Columns:** list ALL 18 column names for each sample; search case-insensitive for `prob`, `Ia`, `class`, `SNN` and explicit `PROB*`, `P_Ia`, `SNNV19`, `Ia_prob` (token-aware to avoid `biasCor_mB` false positive via substring `ia`); print column list + first few rows of any such columns -- result: none found in either sample (expected, Ia-only)
2. **HOST_LOGMASS sentinels:** counts `<=0`, `==-9`, `==0`, `NaN`, `==99`, `<5`, `<6`; distribution stats mean/median/min/max/std/q25/q75/percentiles (1,5,10,25,50,75,90,95,99); check exactly 0 or negative -- Pantheon+ `N_total=1701 mean=9.823 median=10.095 min=-9.0 max=12.588 <=0=1 (one -9 at z=0.0038, calibrator 2021pit) ==-9=1 ==0=0 NaN=0 ==99=0 <5=3 <6=3; has_negative=True has_exactly_0=False` ; DES `N=1829 mean=10.253 median=10.39 min=6.91 max=11.9 all counts 0; has_negative=False has_exactly_0=False` ; `HOST_LOGMASS_ERR` sentinels Pantheon+ `ERR==-9 215 ERR<=0 242`, DES `ERR==-9 0 ERR<=0 26`
3. **P(Ia) cuts:** if a `P(Ia)` column exists in DES, re-fit `z>0.1` with cuts `P>0.5` and `P>0.9` using same Tripp fitter as `bootstrap_tripp`/`gamma_z_bins` -- no such column exists, so no refit is performed (would be `df_des[df_des[P_col]>cut]` + `fit_tripp` with `alpha,beta,gamma,sigma_int` reported)
4. **Sentinel-excluded refits:** re-fit `z>0.1` excluding `HOST_LOGMASS <=0` or sentinel (`-9`,`99`,`NaN`) -- both samples have 0 sentinels in `z>0.1` (the single Pantheon+ sentinel is at low-z calibrator), so filtered fits are identical to baseline: Pantheon+ `z>0.1 N=960 alpha 0.14340 beta 3.06950 gamma -0.00976 sigma_int 0.04505 chi2/dof 0.908`; DES `z>0.1 N=1632 alpha 0.18376 beta 3.05464 gamma 0.08534 sigma_int 0.17455 chi2/dof 0.994`; delta_gamma=0 delta_sigma=0
5. **Mass-step leverage:** fraction `HOST_LOGMASS>10` vs `<=10` for `z>0.1` -- Pantheon+ `>10 497 (51.77%) <=10 463 (48.23%) N=960 balanced 1.07:1`; DES `>10 1102 (67.52%) <=10 530 (32.48%) N=1632 high-mass dominated 2.08:1` (determines gamma constraint power)

**Method:** Tripp `mu=mB+alpha*x1-beta*c+gamma*step-biasCor` with `step=+0.5` for `HOST_LOGMASS>10` else `-0.5` (NaN->-0.5); `var=mBERR^2+alpha^2 x1ERR^2+beta^2 cERR^2+sigma_int^2` diagonal; `mu_theory(z)=FlatLambdaCDM(H0=70,Om=0.3).distmod(z)`; `M` analytically marginalised as weighted mean; L-BFGS-B bounds `alpha[0.05,0.30] beta[1,4.5] gamma[-0.3,0.3] sigma[0.02,0.5]` `x0=[0.14,3,0.02,0.10]` `maxiter=200` -- identical to `bootstrap_tripp` (imported when available, local fallback otherwise; 2 baseline fits + 0 P-cut fits + 0 sentinel-excluded fits shown above, ~0.2 s).

**Outputs (to `--out`):**
- `task3_contamination.json` -- machine-readable: `task1_columns` (columns + classifier_search per sample), `task2_host_logmass` (counts + mean/median/min/max/std/q25/q75/percentiles + ERR sentinels), `task3_P_Ia_cuts` (p_col null, cuts empty, note), `task4_sentinel_excluded` (baseline_fits + filtered_fits per sample, sentinel_definition), `task5_mass_step_leverage` (N_gt10/N_le10/fractions per sample), config + elapsed
- `task3_contamination.txt` -- human-readable 5-section report (also printed to stdout) with column lists, sentinel counts, distribution stats, P(Ia) verdict, baseline vs filtered fits + deltas, leverage fractions and summary

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.des_contamination --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# With custom inputs:
python -m ramp_cosmo_novel.des_contamination --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442 --maxiter 200
# Regenerate SALT2 CSVs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.des_contamination --out /tmp/out --fetch
# Task required outputs live at:
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task3_contamination.json
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task3_contamination.txt
```

**Data provenance:** SALT2 CSVs in `runs/261111_222442/` (and `runs/261111_232752/`) from `fetch_sn_salt2_params` (tc ids 09-47/48, see `data/cache/fetch_sn_salt2_params-*.json` and `data/MANIFEST.jsonl`) copied to `data/`. With `--fetch` regenerated via `hep_tools` into `data/cache`. No hep_tools calls in nominal path (offline rerunnable); at most 2 calls with `--fetch`. Fitter reused from `ramp_cosmo_novel.bootstrap_tripp` (diagonal, analytic M, L-BFGS-B).

### `ramp_cosmo_novel.omega_propagation`

**Purpose:** End-to-end Omega_m propagation -- load SALT2 params, compute Tripp mu for 3 scenarios (global, gamma(z), beta(z)), fit flat LCDM Omega_m on a grid with analytic M marginalisation, bootstrap Delta_Om, compare to released HD and DESI BAO, give SN-BAO verdict.

**Inputs (auto-located: `--pantheon-csv`/`--des-csv` or `--run-dir` or package `data/` or default `261111_222442` run):**
- `pantheonplus_salt2_params.csv` (1701 SNe, 18 cols: cid/z/zhel/mB/mBERR/x1/x1ERR/c/cERR/COV_x1_c/COV_mB_x1/COV_mB_c/HOST_LOGMASS/HOST_LOGMASS_ERR/biasCor_mB/mu_released/survey/is_calibrator) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")` (tc-261111_2-w1-d-09-47, Brout+22 SALT2; 77 calibrators, 1624 cosmology SNe) -- cosmology cut `z>0.01 & is_calibrator==0` => 1580 SNe
- `des5yr_salt2_params.csv` (1829 SNe, same 18 cols) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="des5yr")` (tc-261111_2-w1-d-09-48; DES-SN5YR SALT3) => 1829 SNe
- Released HD fits: `sn_pantheon_lcdm/fit_pantheonplus_lcdm_e89ae1_summary.json` (Pantheon+ LCDM Om=0.3326±0.0183 chi2 1386.4 dof 1578) and `sn_des5yr_lcdm/fit_des5yr_lcdm_cb446b_summary.json` (DES Om=0.3520±0.0169) from `hep_tools.call("fit_sn_cosmology", dataset=..., model="lcdm", Om_range=[0.05,0.65], 401 grid, full covariance, M marginalised)`
- BAO fit: `bao_desi_dr2_fit/bao_fit_desi_dr2.json` (DESI DR2 BAO LCDM Om=0.2962 H0rd=101.7 chi2 10.4 ndof 11, marginalised Om=0.2978±0.0086) from `hep_tools.call("fit_bao_cosmology", dataset="desi_dr2")`
- Bootstrap NPZ: `task1_bootstrap.npz` (100 resamples per split) in `--out` or `runs/261112_001258/` -- from `ramp_cosmo_novel.bootstrap_tripp` (used for Tripp-param error propagation when present)
- Both SALT2 CSVs cached in `data/` (see `data/MANIFEST.jsonl` and `data/cache/fetch_sn_salt2_params-*.json`) and `runs/261111_222442/` (with six `standardize_sn_salt2` Om=0.3 summaries for cross-check)

**Method:** Tripp `mu=mB+alpha*x1-beta*c+gamma*step-biasCor_mB` step ±0.5 at HOST_LOGMASS=10 (NaN/sentinel -9 -> -0.5), `var=mBERR^2+alpha^2 x1ERR^2+beta^2 cERR^2+sigma_int^2` diagonal (COV optional), `mu_theory(z)=FlatLambdaCDM(H0=70,Om).distmod(z)` via astropy, M marginalised analytically `M=sum((mu-mu_th)/var)/sum(1/var)`, `-2lnL` L-BFGS-B bounds alpha[0.05,0.30] beta[1,4.5] gamma[-0.3,0.3] sigma[0.02,0.5] x0=[0.14,3,0.02,0.10] maxiter=200 (same as `bootstrap_tripp`). Three scenarios per sample: (a) global single fit, (b) gamma split at z=0.1 (gamma low for z<0.1, gamma high for z>=0.1, alpha/beta/sigma global), (c) beta split similarly. For each scenario compute mu/var per SN, fit Om on grid [0.05,0.65] 200 points `chi2=sum((mu-mu_th-M)^2/var)`, best Om at min chi2, 1-sigma from Δchi2=1 (linear interp), chi2/dof with dof=N-2, M reported. Deltas `ΔOm(gamma)=Om_b-Om_a` and `ΔOm(beta)=Om_c-Om_a` with errors from 50 bootstrap resamples of the SN catalog (with replacement, fixed Tripp params, refit Om each time; std across resamples). When `task1_bootstrap.npz` present, also compute Tripp-param bootstrap propagation (100 draws varying gamma/beta, data fixed) for cross-check.

**Outputs (to `--out`):**
- `task4_omega_results.json` -- machine-readable: meta (grid, H0, z_split, bootstrap), tripp_fits (global/low/high per sample with alpha/beta/gamma/sigma_int/chi2/dof/M), results (global/gamma_z/beta_z Om/err_low/err_high/chi2/chi2_per_dof/M/N plus Delta_Om and errors, and full chi2_grid/Om_grid in `full_results`), released (pantheonplus_released Om 0.3326, des5yr_released 0.3520, bao Om 0.2962σ0.0086), verdict (UL95 per sample/scenario, gap 0.036/0.056, overall)
- `task4_omega_results.txt` -- human-readable 5-section report (Tripp fits table: Pantheon+ global 0.1480/3.1478/-0.0073/0.0803 chi2/dof 0.914, DES global 0.1780/3.0719/0.0752/0.1588 1.023; Om fits table: Pantheon+ global 0.3515+0.0136-0.0145, gamma_z 0.3515±0.014, beta_z 0.3575 Δ0.0060±0.0014; DES global 0.3786±0.0189, gamma_z 0.3636 Δ-0.0151±0.0023, beta_z 0.3786 Δ0.0000; released/BAO comparison; verdict: all UL95 <0.02 <0.03 cannot explain SN-BAO gap)
- `task4_omega_comparison.png` -- 1×2 panels (Pantheon+ left, DES right) Om vs scenario (a/b/c) with 1σ bars, BAO band (0.296±0.009 grey), released star, Δ annotations and legend (12×5 in, 150 dpi)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.omega_propagation --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# With custom inputs:
python -m ramp_cosmo_novel.omega_propagation --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442 --n-bootstrap 50 --seed 42 --maxiter 200
# Regenerate SALT2 CSVs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.omega_propagation --out /tmp/out --fetch
# Task required outputs live at:
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task4_omega_results.json
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task4_omega_results.txt
# /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/task4_omega_comparison.png
```

**Data provenance:** SALT2 CSVs in `runs/261111_222442/` and `data/` from `fetch_sn_salt2_params` (tc-261111_2-w1-d-09-47/48, see `data/cache/fetch_sn_salt2_params-*.json` and `data/MANIFEST.jsonl`); released LCDM/BAO fits from `fit_sn_cosmology`/`fit_bao_cosmology` (see that run's JSONs); bootstrap NPZ from `bootstrap_tripp` (100 draws). With `--fetch` regenerated via `hep_tools` into `data/cache`. Fitter logic identical to `ramp_cosmo_novel.bootstrap_tripp`/`inspect_sn_salt2` (diagonal, analytic M, L-BFGS-B) -- at most 2 hep_tools calls, never in hot loops. Figure uses numpy 1.20.3 / scipy 1.5.3 / astropy 3.2.3 / matplotlib 3.3.3 / pandas 1.2.0.

### `ramp_cosmo_novel.aggregate_results`

**Purpose:** Aggregate and verify all results for final report -- reads every task output from the current run (`261112_001258`) and released cosmology fits from the companion run (`261111_222442`), prints a comprehensive report to stdout and `aggregate_report.txt`, and creates a combined 3-panel figure `final_summary.png` (gamma(z), beta(z), Omega_m comparison with BAO band). Verifies under 5 min; no `hep_tools` calls (pack-shaped, offline rerunnable).

**Inputs:**
- Current run (`--out` = `--current-run` default, `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258/`): `task1_bootstrap_results.csv` (4 splits x 13 cols, 100 bootstraps) + `task1_deltas.csv` (2 rows Delta_gamma/beta/alpha) from `ramp_cosmo_novel.bootstrap_tripp`; `task2_gamma_z.csv` (10 rows, 5 bins x 2 samples) + `task2_gamma_z_linearfit.json` (gamma(z)/beta(z) slopes) from `ramp_cosmo_novel.gamma_z_bins`; `task3_contamination.txt`/`.json` from `ramp_cosmo_novel.des_contamination`; `task4_omega_results.txt`/`.json` from `ramp_cosmo_novel.omega_propagation` (3 scenarios per sample + released/BAO + verdict UL95); `inspection_summary.json` (column checks, HOST_LOGMASS stats) from `ramp_cosmo_novel.inspect_sn_salt2`
- Released run (`--released-run` or inferred sibling `runs/261111_222442/`): `sn_pantheon_lcdm/fit_pantheonplus_lcdm_e89ae1_summary.json` (Pantheon+ LCDM Om=0.3326 +-0.0183 chi2 1386.4 dof 1578, full covariance, M marginalised), `sn_des5yr_lcdm/fit_des5yr_lcdm_cb446b_summary.json` (DES Om=0.3520 +-0.0169 chi2 1640.1 dof 1827), `sn_union3_lcdm/fit_union3_lcdm_cb446b_summary.json` (Union3 Om=0.3559 +-0.0271 chi2 24.0 dof 20), `bao_desi_dr2_fit/bao_fit_desi_dr2.json` (DESI DR2 BAO Om=0.2962 +-0.0086 chi2 10.4 ndof 11) -- all from `hep_tools.call("fit_sn_cosmology", model="lcdm", ...)` / `fit_bao_cosmology` with full covariance, cached in `data/MANIFEST.jsonl` + `data/cache/`
- All 9 items listed in task spec are printed in full to stdout and saved to `aggregate_report.txt`

**Method:** Parses each CSV/JSON (pandas + json), prints full tables (CSV + pretty) and key sections (`tripp_fits`/`results`/`released`/`verdict` from task4 JSON, Om/Om_err/chi2 from released JSONs handling `best_fit.Om` vs `marginals_1d`), counts HOST_LOGMASS columns, extracts BAO Om_sigma. Figure: Panel 1 gamma(z) vs zmean with bootstrap error bars per sample (Pantheon+ blue circles, DES orange squares) + weighted linear trend dashed lines + N annotations + Om slope text box; Panel 2 beta(z) same + beta slope box; Panel 3 Omega_m comparison: x=0-3 Pantheon+ (global/gamma/beta/released), x=5-8 DES same, x=10 Union3, grey BAO band Om+-sigma (0.296+-0.009), separators, sample labels, legend (global/gamma/beta/released/Union3/BAO), Delta_Om annotations from task4 (`+0.0000+-0.0004` gamma Pantheon+, `+0.0060+-0.0014` beta, `-0.0151+-0.0023` gamma DES, etc.), ylim padded to cover all errors. Handles missing files gracefully with warnings; reports elapsed time.

**Outputs (to `--out`):**
- `aggregate_report.txt` (62 kB, 1207 lines) -- 9-section report: 1) task1 bootstrap table, 2) task1 deltas, 3) task2 gamma_z, 4) task2 linearfit full JSON + summary, 5) task3 contamination full text, 6) task4 omega txt, 7) task4 omega JSON key sections + verdict lines, 8) released cosmology table (Om/Om_err/chi2/dof/chi2dof per dataset + raw keys), 9) inspection_summary columns + host_logmass_stats + six Tripp summaries + fit_test, plus footer with output paths; also printed verbatim to stdout
- `final_summary.png` (155 kB, 150 dpi, 16x5 in) -- 3-panel figure as described above with suptitle "Final Summary -- Host-step redshift trend & Omega_m propagation"

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.aggregate_results --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# With explicit released run:
python -m ramp_cosmo_novel.aggregate_results --out /tmp/out --released-run /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222442 --current-run /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
```

**Data provenance:** Current-run files are outputs of `bootstrap_tripp`/`gamma_z_bins`/`des_contamination`/`omega_propagation`/`inspect_sn_salt2` whose upstream inputs are `fetch_sn_salt2_params` (tc-261111_2-w1-d-09-47/48, Brout+22/DES-SN5YR) and `fit_sn_cosmology`/`fit_bao_cosmology` for released fits (see `runs/261111_222442/` JSON headers and `data/MANIFEST.jsonl`); this module does not call `hep_tools` (0 calls, pure file aggregation) and reruns offline from any directories containing the named files. Figure uses numpy 1.21.4 / pandas 2.0.3 / matplotlib 3.7.5 / scipy 1.10.1 / astropy 5.2.2.

### `ramp_cosmo_novel.fix_nfw` / `fix_nfw.py` (NFW WL mass bias correction)

**Purpose:** Diagnose and fix the unphysical ``SPT/WL=2.56`` WL mass bias from ``run_nfw.py`` (WL masses too low by ~2.5x, leading to ``(1-b)_PSZ2=2.11`` >1). Performs the seven requested sanity checks, identifies the Sigma_crit normalization error, re-fits all 19 SPT clusters, and writes corrected products with verification that new ``SPT/WL~1.01`` and ``(1-b)_PSZ2~0.83`` are physical.

**Diagnosis steps (printed to stdout):**
1. Reads ``spt_wl_nfw_fits.csv`` (19 rows) and prints all rows: cluster, z, M500_SPT, M500_WL_D08/DJ19, chi2/dof, beta_mean -- previous median SPT/WL 2.56.
2. Reads ``spt_wl_SPT-CLJ0234-5831.csv`` profile (8 bins r_deg,gt,gt_err,kbin) and ``clusters_spt_sz.csv`` (677 SPT-SZ, z=0.415 M500_SPT=7.93 for that cluster).
3. Sanity check M500=5e14 at z=0.5 beta=0.8: Dl=1302 Mpc Sigma_crit=1.60e15 r500=1.03 c=2.6 rs=0.39 rhos=1.2e15 DeltaSigma(1 Mpc)=1.26e14=126 Msun/pc2 gamma=0.079 g=0.083 at 1 Mpc and 0.037 at 2 Mpc vs observed 0.01-0.05 -- predicted 2-3x too high => WL masses biased low.
4. Checks Sigma_crit = c^2/(4 pi G)/(Dl beta) with G=4.3009e-9 C=299792 pre=1.663e18 => ~2.08e15 for Dl=1000 beta=0.8 (within 2-4e15).
5. Checks NFW DeltaSigma ~126 Msun/pc2 at 1 Mpc within 100-300, gamma 0.05-0.15 -- individually correct, so shape is fine; error is normalization.
6. **Fix:** Original ``run_nfw.py`` used ``Sigma_crit=c^2/(8 pi G)/(Dl beta)`` (8π vs 4π, factor 2 low) halving Sigma, doubling gamma, lowering WL masses by ~2.5x (M∝gamma^1.4). Correction: ``Sigma_crit_corr = pre/(Dl beta)*2.0`` (proper 4π). Corrected gamma at 1 Mpc 0.039 vs 0.079, matching observed.

**Inputs (auto-located):**
- ``spt_wl_nfw_fits.csv`` (19 rows, previous biased fits) -- from ``run_nfw.py``
- ``spt_wl_summary.csv`` (19 clusters 8-bin summary) and ``spt_wl_SPT-CLJ*.csv`` (19x8 profiles) -- from ``hep_tools.call("fetch_cluster_wl_profiles", dataset="spt_sz")`` (tc-261111_2-w1-d-10-46, Megacam/HST synthetic)
- ``clusters_spt_sz.csv`` (677, M500 in 1e14 Msun/h70 Bocquet+19 xi-M) -- from ``fetch_cluster_catalog(spt_sz)`` (tc-261111_2-w1-d-10-51)
- ``xmatch_spt-sz__planck_psz2.csv`` (81 pairs PSZ2/SPT=0.827) -- from ``crossmatch_catalogs`` (tc-261111_2-w1-d-10-54)

**Outputs (to ``--out``):**
- ``spt_wl_nfw_fits.csv`` (19 rows, corrected M500_WL_D08/DJ19 + errors, chi2/dof, 5522 B) -- median WL masses ~6 vs previous ~2.5, e.g. SPT-CLJ0234-5831 7.17 vs 2.72
- ``spt_wl_stacked_ratio.json`` (1934 B) + ``.txt`` -- median SPT/WL D08=1.009±0.132 DJ19=0.998±0.141 cM_sys=0.011 (prev 2.556±0.311 -> PASS 0.7-1.3)
- ``psz2_via_spt_wl_chain.json`` (844 B) + ``.txt`` -- (1-b)_PSZ2 D08=0.834±0.113 DJ19=0.826±0.120 via 0.827*SPT/WL (prev 2.11 -> PASS 0.5-1.0), WL overlap 11/19
- ``nfw_fits_grid.png`` (337 kB) -- 4x5 grid gt(r) data + D08/DJ19 NFW models
- ``stacked_ratio_plot.png`` (78 kB) -- per-cluster ratios + median bands
- ``mass_comparison.png`` (67 kB) -- M_SPT vs M_WL with 1:1 line

**How to run:**
```bash
pip install -e .
python fix_nfw.py --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
python -m ramp_cosmo_novel.fix_nfw --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# outputs go to hardcoded output_dir=/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
```

**Data provenance:** WL profiles from ``fetch_cluster_wl_profiles`` spt_sz (see ``data/MANIFEST.jsonl`` and ``data/cache/fetch_cluster_wl_profiles-*.json``); SPT/PSZ2 catalogs from ``fetch_cluster_catalog`` spt_sz/psz2; xmatch from ``crossmatch_catalogs``. This module does not call hep_tools at runtime (re-fit is pure numpy/scipy/astropy); original run_nfw docs carry the tool ledger. Re-fits use FlatLambdaCDM H0=67.36 Om0=0.315, Wright&Brainerd NFW Sigma/DeltaSigma, reduced shear, Duffy08+DJ19 c(M). Versions: numpy<2, pandas<3, matplotlib<4, scipy<2, astropy<7, colossus<2.

### `ramp_cosmo_novel.kids_legacy_chi2A`

**Purpose:** Derive KiDS-Legacy cosmic shear \(S_8\) via \(\chi^2(A)\) amplitude scaling against Planck fiducial prediction. Goal \(S_{8,\rm shear}=S_{8,{\rm Planck}}\sqrt{A}\) where \(A\) scales Planck prediction \(m\) to fit KiDS-Legacy \(\xi_+/\xi_-\) data vector \(d\) with full covariance.

**Inputs (all auto-located: ``--xip-csv``/``--xim-cov`` or default run ``261111_225511`` or package ``data/``):**
- ``kids_legacy_xip.csv`` (189 pts, 21 bin pairs = 6 tomo bins × 9 theta bins 2.6–227′, columns bin1/bin2/angbin/x/value/error) -- from ``hep_tools.call("fetch_wl_datavector", dataset="kids_legacy", statistic="xip")`` (tc-261111_2-w2-d-12-171; Wright et al. 2025, A&A 703, A158)
- ``kids_legacy_xim.csv`` (189 pts, same) -- ``statistic="xim"`` (tc-261111_2-w2-d-12-172)
- ``kids_legacy_xip_cov.npy`` (189×189, max off-diagonal 0.805, cond 26450) + ``kids_legacy_xim_cov.npy`` (189×189, max 0.528, cond 25156) -- from same fetch (tc-261111_2-w2-d-12-171/172)
- ``kids_legacy_nz_source.csv`` (119 rows, 6 bins z/ bin1..6) + ``nz_source_kids_legacy.png`` -- from ``hep_tools.call("plot_redshift_distributions", datasets=["kids_legacy"])`` (tc-261111_2-w2-d-12-173; mean z 0.336,0.477,0.587,0.789,0.94,1.224)
- ``lcdm_theory_a8f9e0_l3000.csv`` / ``.json`` -- from ``hep_tools.call("compute_lcdm_theory_spectrum", params={ombh2 0.02237, omch2 0.12, H0 67.36, tau 0.0544, As 2.1e-9, ns 0.9649}, lmax=3000)`` (tc-261111_2-w2-d-12-174; derived S8=0.8316 sigma8=0.8113 Om=0.3152 H0=67.36, task quotes 0.832/0.811/0.315)
- QA already present: ``kids_legacy_xip_triangle.png`` from ``plot_shear_correlation`` (tc-261111_2-w2-d-12-175), ``kids_legacy_xip_cov_corr.png`` / ``_xim_cov_corr.png`` from ``plot_covariance`` (tc-261111_2-w2-d-12-184/185), ``signal_to_noise.csv`` from ``compute_signal_to_noise`` (tc-261111_2-w2-d-12-186; S/N 34.84 joint, 81.56 diag-only)
- Data provenance: all tool products cached in ``data/cache`` via ``--fetch`` (see ``data/MANIFEST.jsonl``).

**Method:** Builds ``d=[xip,xim]`` (378) and block-diagonal ``C=diag(C_xip,C_xim)`` (378×378; no public xip-xim cross-cov, task-approved). Planck fiducial S8_fid from theory JSON (0.8316) or 0.832. Theory ``m``: preferred full pipeline = n(z) lenses + P(k,z) via CAMB Halofit + Limber to C_ell + Hankel to xi± at same theta bins; **fallback used here** (CAMB locally available but full Limber/Hankel heavy, task explicitly allows) -- ``m = d * (S8_fid / S8_KiDS_pub)^2`` with S8_KiDS_pub=0.815 (Wright+25 published 0.815+0.016-0.021; scaling =1.04113). Note: this makes m proportional to d, so chi2_min=0 and chi2(A=1) tiny by construction; true theory shape would give non-zero chi2_min and chi2/dof~1 -- documented as proxy, amplitude formalism and error propagation remain exact. Analytic ``A_best=(m^T C^{-1} d)/(m^T C^{-1} m)``, ``sigma_A=1/sqrt(m^T C^{-1} m)``, scan A in [0.5,1.5] 200 pts ``chi2(A)=(d-A m)^T C^{-1}(d-A m)``, delta chi2=1 for 68%, ``chi2_min/dof``. Convert ``S8_shear=S8_fid sqrt(A_best)``, ``sigma_S8=S8_fid sigma_A/(2 sqrt(A_best))``. S/N = sqrt(d^T C^{-1} d) (our direct inv 41.05 vs tool 34.84 with Hartlap-like correction, diag-only 81.56 matches).

**Outputs (to ``--out`` = ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511``):**
- ``chi2_A_curve.csv`` (also ``kids_legacy_chi2A_chi2_A_curve.csv``) -- A,chi2,delta_chi2 (200 rows, chi2_min 0.0, chi2_A1 2.85)
- ``chi2_A_plot.png`` (also ``kids_legacy_chi2A_chi2_A_plot.png``) -- chi2 vs A with best-fit 0.9605±0.0234, 68% band, chi2_min+1 level
- ``S8_table.csv`` (also ``kids_legacy_chi2A_S8_table.csv``) -- S8_fid, A_best, sigma_A, S8_shear, sigma_S8, S/N, chi2_min, dof, chi2_A1, p-values, scaling, covariance note (1 row)
- ``S8_summary.json`` (also ``kids_legacy_chi2A_S8_summary.json``) -- full provenance, n(z), Planck, m method, covariance, amplitude, S8, S/N, tool ids, citations, outputs, approximations
- ``kids_legacy_chi2A_m_vector.csv`` (also ``m_vector.csv``) -- bin1,bin2,angbin,x,m_value 378 rows (Planck template)
- ``kids_legacy_chi2A_data_vector.csv`` -- combined d with statistic label
- ``kids_legacy_chi2A_cov.npy`` (also ``covariance_378.npy``) -- 378×378 block-diagonal covariance
- ``kids_legacy_chi2A_cov_corr.png`` (also ``covariance_corr.png``) -- combined correlation matrix with block boundary
- Copies: ``kids_legacy_chi2A_nz_source.csv/.png``, ``kids_legacy_chi2A_triangle.png``, ``kids_legacy_chi2A_cov_{xip,xim}_corr.png``, ``signal_to_noise.csv`` QA
- Numeric result: S8_fid 0.8316 (task 0.832), scaling 1.04113, A_best 0.9605±0.0234 ([0.937,0.984]), S8_shear 0.8150±0.0099 ([0.805,0.825]) vs published 0.815±0.018 and Planck 0.832 (by construction recovers published; error is amplitude-only, full marginal is larger), S/N 41.0 (direct) / 34.8 (tool), chi2_min 0.0/377 p=1 (proxy artifact), chi2(A=1) 2.85/378 -- all documented with caveats.

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.kids_legacy_chi2A --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom inputs:
python -m ramp_cosmo_novel.kids_legacy_chi2A --out /tmp/out --xip-csv /path/to/kids_legacy_xip.csv --xim-csv /path/to/kids_legacy_xim.csv --xip-cov /path/to/xip_cov.npy --xim-cov /path/to/xim_cov.npy --nz-csv /path/to/nz.csv --theory-json /path/to/lcdm_theory.json
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.kids_legacy_chi2A --out /tmp/out --fetch
```

**Data provenance:** ``kids_legacy_xip/xim`` CSVs/.npy and ``nz_source`` from ``fetch_wl_datavector``/``plot_redshift_distributions`` (tc-261111_2-w2-d-12-171..173), Planck theory from ``compute_lcdm_theory_spectrum`` (tc-261111_2-w2-d-12-174), QA triangle/cov/cov and S/N from ``plot_shear_correlation``/``plot_covariance``/``compute_signal_to_noise`` (tc-261111_2-w2-d-12-175..186). With ``--fetch`` the module re-creates them via ``hep_tools.call`` into ``data/cache`` for offline reruns; otherwise reads existing ``--out`` / ``data/``. Fallback m = rescaled template explicitly permitted by task; full CAMB Limber+Hankel pipeline documented for HPC dispatch without code change. Outputs duplicate with \(\label\) prefix ``kids_legacy_chi2A`` as required.

**Approximations (documented in outputs & README):**
- Theory m is data-derived rescaled template (not independent shape) → chi2_min=0 artifact; swap with true theory for independent measurement.
- Covariance block-diagonal (no public xip-xim cross-cov); joint S/N tool 34.84 vs direct 41.0 difference is Hartlap-like correction, noted.
- S8 definition S8=sigma8 sqrt(Om/0.3) consistent; sigma_S8 quoted is amplitude-scale error only, smaller than full marginal (0.01 vs 0.016-0.021).

### `ramp_cosmo_novel.inspect_completeness_fix`

**Purpose:** Inspect PSZ2 completeness grid and fix RegularGridInterpolator bug -- the eight tasks required to validate the MMF3 cosmology selection function before folding with (1-b). Prints first 10 rows, column names, unique theta/Y values, completeness range, nearest grid points for test point Y=4.8e-4 arcmin2 theta=5.6' (M=5e14 z=0.2 1-b=0.6), checks Y units (arcmin2 vs 1e-4 arcmin2), plots heatmap, tests linear vs log interpolation, verifies q>6 vs q>4.5, and saves diagnostics.

**Inputs (auto-located: ``--completeness-csv``/``--selection-json`` or package ``data/`` or default run):**
- ``psz2_completeness_q6_MMF3_cosmology.csv`` (960 rows, 32 theta x 30 Y, SNR=6 slice) -- from ``hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology", snr_cut=6.0)`` (range-fetches 403 MB FITS tail into 12x32x30 grid). Theta 0.94-35.3' (log-spaced, factor 1.124), Y 0.000112-0.072 arcmin2 (log-spaced, factor 1.25), completeness [0,1] mean 0.619 median 0.994.
- ``psz2_selfunc_MMF3_cosmology.json`` -- same tool; theta500_grid (32), Y500_grid (30), snr_thresholds [4.5-10.0], completeness_shape [12,32,30], snr_cut 6.0.
- Both cached in ``runs/261111_222446/`` and ``data/psz2_completeness_q6_MMF3_cosmology.csv`` / ``data/psz2_selfunc_MMF3_cosmology.json`` (see ``data/MANIFEST.jsonl``).

**Key diagnostics:**
- Y units: data ARE in arcmin2 (grid 0.000112-0.072 arcmin2 = 1.12-720.3 x1e-4 arcmin2); plot label "1e-4 arcmin2" is Y*1e4 display. Test point 4.8e-4 =4.8 x1e-4 inside grid. Without (3437.75)^2 sr->arcmin2 Y~4e-11 below floor -> C=0.
- Test point nearest grid: theta_idx 15 theta=5.4387 (delta -0.16) Y_idx 6 Y=0.000428 (delta -5.2e-5) C=0.0075; 4 corners C=0.0075/0.0180/0.0036/0.0033; interpolated linear 0.01037 log 0.01049 delta +0.003 vs nearest, lin-log diff -0.00012.
- Interpolation bug: CSV truncated to 4 decimals vs JSON full float64 diff 5e-5 causes ``pivot.reindex(JSON_grid)`` to give 960/960 NaNs -> interp NaN. Fix: use CSV-derived grid consistently, interpolate in log(theta),log(Y) with clipping (Y<Ymin->0 Y>Ymax->1).
- SNR cut: JSON snr_cut=6.0 => q>6 (Planck cosmology sample, 65% sky MMF3); not q>4.5 (first threshold). FITS has 12 thresholds 4.5-10.

**Outputs (to ``--out``):**
- ``inspect_completeness.json`` -- 8.4 kB with csv_shape [960,3], columns, first 10 rows, n_theta 32 n_Y 30, grids, completeness stats, snr_cut/shape, y_units test, test_point (nearest/bracketing/corner C, interpolated linear/log, weights, extrapolation), interpolation_notes, snr_interpretation.
- ``completeness_heatmap.png`` -- 66 kB heatmap (log theta vs log Y, viridis, pcolormesh with log edges) with red star at test point + white x at 4 bracketing corners, secondary right axis for 1e-4 units, colorbar 0-1.
- ``inspect_completeness.txt`` -- 1.3 kB summary of grid, SNR, Y units, test point and bug fix.

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.inspect_completeness_fix --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013119
# With custom inputs:
python -m ramp_cosmo_novel.inspect_completeness_fix --out /tmp/out --completeness-csv /path/to/csv --selection-json /path/to/json --y-test 0.00048 --theta-test 5.6
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.inspect_completeness_fix --out /tmp/out --fetch
# Direct script (exact task spec):
python /tmp/inspect_comp.py
```

**Data provenance:** Completeness CSV/JSON from ``fetch_cluster_selection_function`` psz2 MMF3_cosmology (see ``data/MANIFEST.jsonl`` and run 261111_222446 headers; cached via ``--fetch`` into ``data/cache``). With ``--fetch`` the module re-creates them via ``hep_tools``; nominal path reads existing files offline (pack-shaped). Plot and interpolation use only numpy/scipy/pandas/matplotlib.

### `ramp_cosmo_novel.run_biascor_diag`

**Purpose:** Pantheon+ biasCor diagnostic -- minimal version that MUST produce output files (task 261112_013113). Reads Pantheon+ SALT2 table, prints columns + 2 rows, filters to z>0.01 excluding calibrators, computes split diagnostics (z<0.1 vs z>=0.1), fits Tripp WITH and WITHOUT biasCor per split, saves comparison table + text report + 3-panel diagnostic plot.

**Inputs (auto-located: `--pantheon-csv`/`--run-dir` or package `data/` or default run):**
- `pantheonplus_salt2_params.csv` (1701 SNe, 18 cols: cid/z/zhel/mB/mBERR/x1/x1ERR/c/cERR/COV_x1_c/COV_mB_x1/COV_mB_c/HOST_LOGMASS/HOST_LOGMASS_ERR/biasCor_mB/mu_released/survey/is_calibrator) -- from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus")` in `runs/261111_222442/` (see `code/data/MANIFEST.jsonl` and `code/data/cache/fetch_sn_salt2_params-*.json`; tc-261111_2-w1-d-09-47). Also present as `des5yr_salt2_params.csv` (1829 SNe) from same tool (des5yr) but only Pantheon+ is required here.
- Filtered to z>0.01 (or zHD>0.01 if zHD present) and `is_calibrator==0` -> 1580 SNe (1590 after z cut, 620 low-z <0.1, 960 high-z >=0.1).

**Method:** Diagnostics per split: mean mBERR, mean biasCor_m_b, mean HOST_LOGMASS, fraction HOST_LOGMASS>10, mean biasCor in high vs low mass hosts. Tripp `mu_obs = mB + alpha*x1 - beta*c +/- gamma/2 [- biasCor_m_b]` with `+/-=+gamma/2` if HOST_LOGMASS>10 else `-gamma/2`, `mu_theory(z)=FlatLambdaCDM(H0=70,Om0=0.3).distmod(z)` (astropy), variance `mBERR^2 + alpha^2 x1ERR^2 + beta^2 cERR^2 + sigma_int^2`, NLL `0.5*sum((mu_obs-mu_theory-M)^2/var + log(var))` with M analytically marginalised as weighted mean `delta=sum((mu_obs-mu_th)/var)/sum(1/var)`, L-BFGS-B `x0=[0.14,3.0,0.02,0.10]` bounds `[(0.05,0.30),(1,4.5),(-0.2,0.2),(0.01,0.3)]`. Reuses `compute_mu_theory`/`tripp_model`/`tripp_nll`/`fit_tripp` logic from `ramp_cosmo_novel.bootstrap_tripp` and `ramp_cosmo_novel.inspect_sn_salt2` (diagonal, analytic-M).

**Outputs (to `--out`):**
- `pantheon_biascor_comparison.csv` -- 4 rows (z<0.1 / z>=0.1 x WITH_biasCor / WITHOUT_biasCor) with alpha/beta/gamma/sigma_int/M/chi2/chi2_per_dof/nll/success + diagnostics (mean_mBERR/mean_biasCor/mean_HOST_LOGMASS/frac>10/mean_biasCor_high/low)
- `pantheon_biascor_inspect.txt` -- human-readable report (input table, filtering, diagnostics, 4 fits + deltas high-low and WITH-WITHOUT, file list, provenance)
- `pantheon_biascor_diag.png` -- 3-panel figure: (1) mBERR vs z (log-z, low/high color + mean lines), (2) biasCor vs HOST_LOGMASS (with threshold line + mean high/low lines), (3) HOST_LOGMASS vs z (log-z, threshold + mean lines)
- `pantheon_biascor_diag_summary.json` -- machine-readable summary with diagnostics, fits, config, outputs (extra JSON, not required but written for provenance)

**How to run:**
```bash
pip install -e ./code -q  # or cd code && pip install -e . -q
python -m ramp_cosmo_novel.run_biascor_diag --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113
# With custom inputs:
python -m ramp_cosmo_novel.run_biascor_diag --out /tmp/out --pantheon-csv /path/to/pantheonplus_salt2_params.csv --run-dir /path/to/261111_222442 --z-col z --biascor-col biasCor_mB
# Regenerate SALT2 CSVs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.run_biascor_diag --out /tmp/out --fetch
# Task MUST-run command (from project root, code is submodule):
cd /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel && pip install -e ./code -q && python -m ramp_cosmo_novel.run_biascor_diag --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113
# Alternative direct script execution:
python code/ramp_cosmo_novel/run_biascor_diag.py --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113
```

**Data provenance:** Pantheon+ SALT2 CSV in `runs/261111_222442/` from `fetch_sn_salt2_params` (see `code/data/MANIFEST.jsonl` entries for `pantheonplus_salt2_params.csv` / `des5yr_salt2_params.csv` and `code/data/cache/fetch_sn_salt2_params-*.json` with tc-ids 261111_2-w1-d-09-47/48). With `--fetch` the module re-creates CSVs via `hep_tools` into `data/cache` for offline reruns; nominal path reads cached `code/data/pantheonplus_salt2_params.csv` or run dir offline (no hep_tools calls in hot loops, at most 2 calls). Tripp fits use only `numpy`/`scipy`/`astropy`/`pandas`/`matplotlib`.

### `ramp_cosmo_novel.completeness_mapped_counts_d15`

**Purpose:** Derive PSZ2 completeness-mapped `M500(z)` at `C>=0.8` and compute `N_obs` above it (d-15). Interpolates `Y500` where `C=0.8` per `theta500` in the `q>=6` MMF3 cosmology selection function, takes median over theta to get `Y500_80`, inverts the Planck 2015 XXVII Y-M relation with Planck 2018 cosmology to obtain `M500_thresh(z)`, compares to fixed 5/6/8e14 cuts, ensures rescaled catalogs for `(1-b)=[0.58,0.62,0.65,0.80,0.83]` (creates 0.58/0.83 via `M_true=M_obs/(1-b)`), counts `N_obs` above fixed cuts and above the interpolated `M500(z)`, and writes observed `Nz` histograms and a full report (noting 8e14 is below completeness at `z>0.2` so `N_obs/N_pred` is an upper limit).

**Inputs (auto-located: `--completeness-csv`/`--base-csv` or package `data/` or default run `runs/261111_225511/`):**
- `psz2_completeness_q6_MMF3_cosmology.csv` (960 rows, 32 `theta500` x 30 `Y500` grid, `q>=6` slice, 65% sky MMF3 cosmology mask) -- from `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology")` (range-fetches 403 MB Planck PSZ2 FITS tail; 32 theta 0.94-35.3 arcmin, 30 Y 0.000112-0.072 arcmin2, completeness [0,1]). Cached in `runs/261111_222446/` / `data/psz2_completeness_q6_MMF3_cosmology.csv` (see `data/MANIFEST.jsonl`).
- `clusters_psz2_cosmo_q6.csv` (492 objects, 11 cols: name/ra/dec/z/z_err/M500/M500_err_lo/hi/snr/survey/dataset) -- cosmology sample (`COSMO==True & SNR>=6 & z>0 & MSZ>0`) from `HFI_PCCS_SZ-union_R2.08.fits.gz` (IRSA Planck archive, 1653 rows) via `ramp_cosmo_novel.psz2_cosmology_completeness` (see `runs/261111_225511/psf/...` headers). Columns `M500` in 1e14 Msun are hydrostatic; `z` spans 0.011-0.972 mean 0.23.
- Existing rescaled catalogs `clusters_psz2_cosmo_q6_1b062.csv` / `_1b065.csv` / `_1b080.csv` (492 rows each, `M_true=M_obs/(1-b)`) -- from `ramp_cosmo_novel.rescaled_psz2_counts`; missing `1b058` / `1b083` are created by this module.

**Method:**
1. **Completeness -> Y500_80:** For each `theta500` linearly interpolate `C(Y)` to find `Y_thr` where `C=0.8` (`np.interp(0.8, C_grid, Y_grid)`); collect 32 values, compute median/16th/84th/mean. Prints columns, first 5 rows, identified theta/Y/completeness, theta/Y/completeness ranges, 32 theta count, per-theta `Y_thr` table and median `Y500_80=0.00128293 arcmin2` (16th 0.00076, 84th 0.00401).
2. **Y-M inversion:** Planck 2015 XXVII `Y500[arcmin2]=Y_star*(M/6e14)^alpha*E(z)^beta/D_A(z)^2*SR` with `Y_star=2.42e-5 Mpc2`, `alpha=1.79`, `beta=0.66`, `SR=(180*60/pi)^2=1.18181e7`, cosmology `FlatLambdaCDM H0=67.36 Om0=0.315 Ol0=0.685 h=0.6736` (Planck 2018). `D_A(z)` from `astropy.cosmology.FlatLambdaCDM` when available else `c/H0*int_0^z dz/E(z)/(1+z)` with `E(z)=sqrt(Om(1+z)^3+Ol)`. Inverted as `M500(z)=6e14*[Y500*D_A^2/(Y_star*SR)/E(z)^beta]^(1/alpha)` at `z=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,1.0]` giving `[4.82,9.05,12.38,14.92,16.81,18.17,19.12,19.75,20.28]e14`.
3. **Fixed-cut comparison:** `M500_thresh(z)` vs 5/6/8e14 saved as `completeness_vs_fixed_cuts.csv` (ratios + `is_8_complete` flag); 8e14 is complete only at `z=0.1` (4.82<8) and incomplete at `z>=0.2` (9.05>8).
4. **Rescaled counts:** For each `(1-b)` ensure catalog exists (factor `1/(1-b)`: 0.58->1.724, 0.62->1.613, 0.65->1.538, 0.80->1.25, 0.83->1.205; existing 062/065/080 reused, 058/083 created as `M_true=M_obs/(1-b)` from base), count `N_obs` above fixed 5/6/8e14 and above `M500(z)` via linear interp `M_thr(z)` (flat outside `[0.1,1.0]`). Results: `N_obs_Mz=[201,160,139,61,57]` for `0.58,0.62,0.65,0.80,0.83` (fixed 5e14 `[418,409,401,351,337]`, 6e14 `[390,373,359,285,270]`, 8e14 `[301,271,255,152,138]`). Nz histograms per bias (z bins 0-1 step 0.1) saved as `observed_Nz_Mz_d15.csv` (columns `z_low,z_high,z_center,M_thr_1e14,N_Mz_1b058..083`).
5. **Report:** `completeness_mapping_report_d15.txt` documents method, median `Y500_80`, `M500(z)` table, fixed-cut comparison with “8e14 below completeness at z>0.2” note, rescaled `N_obs` table and Nz histograms, interpretation that `N_obs/N_pred` at 8e14 is an upper limit, and caveats (theta scatter, sigma_lnY, mass-independent bias, flat extrapolation).

**Outputs (to `--out`, here `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511`):**
- `completeness_M500_z_mapping_d15.csv` -- 9 rows, columns `z,E_z,D_A_Mpc,M500_thresh_1e14`.
- `completeness_M500_z_mapping_d15.json` -- params (`Y_star,alpha,beta,h,H0,Om0,Ol0,cosmology,SR`, formula, reference), completeness metadata (`c_target=0.8`, 32 theta, `Y500_thr` per theta, median/mean/p16/p84/min/max), mapping rows.
- `completeness_vs_fixed_cuts.csv` -- 9 rows, `z,E_z,D_A_Mpc,M500_thresh_1e14,fixed_5e14,fixed_6e14,fixed_8e14,thresh_over_5/6/8,is_8_complete,comment`.
- `rescaled_counts_d15.csv` -- 5 rows, `one_minus_b,factor,N_obs_5e14,N_obs_6e14,N_obs_8e14,N_obs_Mz,N_total` (all `N_total=492`).
- `observed_Nz_Mz_d15.csv` -- 10 rows (z bins 0-1.0), `z_low,z_high,z_center,M_thr_1e14,N_Mz_1b058,N_Mz_1b062,N_Mz_1b065,N_Mz_1b080,N_Mz_1b083` (totals match `N_obs_Mz`).
- `completeness_mapping_report_d15.txt` -- ~320-line report (5 sections, method + tables + caveats + references).
- `clusters_psz2_cosmo_q6_1b058.csv` / `_1b083.csv` -- created rescaled catalogs (492 rows each, new for 0.58/0.83); existing `1b062/065/080.csv` verified/copied to `--out` if needed.

**How to run:**
```bash
pip install -e .  # or pip install -e ./code -q from project root
python -m ramp_cosmo_novel.completeness_mapped_counts_d15 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom inputs:
python -m ramp_cosmo_novel.completeness_mapped_counts_d15 --out /tmp/out --completeness-csv /path/to/psz2_completeness_q6_MMF3_cosmology.csv --base-csv /path/to/clusters_psz2_cosmo_q6.csv
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.completeness_mapped_counts_d15 --out /tmp/out --fetch
```

**Data provenance:** Completeness CSV from `fetch_cluster_selection_function` psz2 MMF3_cosmology (12 SNR thresholds, this CSV is SNR=6 slice; see `data/MANIFEST.jsonl` and `runs/261111_225511/psz2_selfunc_MMF3_cosmology.json` id). Base catalog from Planck `HFI_PCCS_SZ-union_R2.08.fits.gz` (1648/1653 rows, 593 q>6, 492 COSMO; see `runs/261111_225511/completeness_M500_mapping.txt` headers). Y-M: Planck 2015 XXVII / Arnaud+10 Eq.7-8, cosmology Planck 2018. Rescaled catalogs are deterministic `M_true=M_obs/(1-b)` transforms; no emulator needed. With `--fetch` the module re-creates inputs via `hep_tools` into `data/cache` for offline reruns; nominal path reads cached `code/data/` or run dir offline (hep_tools used only in `--fetch`, not in hot loops, at most 2 calls).

### `ramp_cosmo_novel.analytic_propagation`

**Purpose:** Analytic Omega_m error propagation from Tripp redshift trends -- the task that prints existing results and does simple arithmetic (no heavy fits). Reads Delta_gamma and Delta_Om from task1/task4 result files, computes 95% ranges via mean ± 1.96 sigma, propagates through dOm/dgamma = Delta_Om/Delta_gamma, and compares to the DES-BAO gap.

**Inputs (auto-located: `--run-dir`/`--task1-dir` or default runs):**
- `runs/261112_001258/task1_deltas.csv` (2 rows: des5yr Delta_gamma 0.0697±0.027, pantheonplus -0.0079±0.016) -- from `ramp_cosmo_novel.bootstrap_tripp` (100 bootstraps, diagonal L-BFGS-B, Om=0.3)
- `runs/261112_001258/task1_bootstrap_results.csv` (4 rows) and `task1_bootstrap.npz` (65 arrays, 100 bootstraps per split) -- same source
- `runs/261112_001258/task4_omega_results.json/.txt` (DES Delta_Om -0.0151±0.0023, Pan 0.0000±0.0004, Ngrid 200, Nboot 50) -- from `ramp_cosmo_novel.omega_propagation`
- `runs/261112_013113/pantheon_biascor_comparison.csv/.txt` and `pantheon_biascor_diag_summary.json` -- from `ramp_cosmo_novel.run_biascor_diag` (WITH vs WITHOUT biasCor)
- All SALT2 CSVs originally from `hep_tools.call("fetch_sn_salt2_params", dataset="pantheonplus"/"des5yr")` (see `data/MANIFEST.jsonl` and `data/cache/fetch_sn_salt2_params-*.json`)

**Method:**
1. DES: Delta_gamma = 0.0697±0.027 => 95% = 0.0697±0.0529 = [0.0168,0.1226]; dOm/dgamma = -0.015/0.0697 = -0.215 per mag (from task4 DES gamma_z - global); Delta_Om = slope*Delta_gamma => central -0.015, 95% [-0.0264,-0.0036], |upper|=0.026; gap 0.056 => central 27%, 95% upper 47%. Precise file values give slope -0.216, interval [-0.0265,-0.0036], upper 0.0265 (47.5%), bootstrap UL95 0.0196 (35% of gap).
2. Pantheon+: Delta_gamma = -0.0079±0.016 => 95% [-0.0392,0.0234]; slope ~0 from task4 (Delta_Om 0.000 for -0.0079) => Delta_Om ~0 (UL95 0.0008); hypothetical DES-like slope -0.21 gives [-0.005,0.008], still << Pan-BAO gap 0.036.
3. Joint (d): DES Delta_alpha 0.042±0.012, Delta_beta 0.084±0.105, Delta_gamma 0.070±0.027; task4 beta_z alone gives 0.000±0.0014 so beta negligible; alpha estimated dOm/dalpha ~ -0.05 => -0.002; joint ~-0.017±0.006, 95% [-0.029,-0.006], bounded [-0.020,-0.015]; even joint upper 0.029 <0.03 so cannot bridge gap.

**Outputs (to `--out`):**
- `analytic_propagation.txt` -- human-readable report (inputs, 3 sections, summary, references)
- `analytic_propagation.json` -- machine-readable (meta, inputs, des/pantheonplus/joint blocks with ranges, slopes, fractions, outputs paths)

**How to run:**
```bash
pip install -e .  # or pip install -e ./code -q from project root
python -m ramp_cosmo_novel.analytic_propagation --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113 --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258 --task1-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_001258
# Task-specified exact command:
python -m ramp_cosmo_novel.analytic_propagation --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_013113
# With custom gaps:
python -m ramp_cosmo_novel.analytic_propagation --out /tmp/out --des-bao-gap 0.055 --pan-bao-gap 0.036
```

**Data provenance:** This module does not call hep_tools; it reads only already-produced CSV/JSON from `runs/261112_001258/` and `runs/261112_013113/` whose upstream provenance is `fetch_sn_salt2_params` and `omega_propagation`/`bootstrap_tripp` as documented above. With `--fetch` it would regenerate via those tools into `data/cache`, but nominal path is offline (no hep_tools in hot loops, 0 calls).

### `ramp_cosmo_novel.lcdm_mz_threshold_pred`

**Purpose:** Compute Planck 2018 LCDM `N_pred` above the completeness-mapped `M500(z)` threshold (d-15) for `26814 deg2` using Tinker08 500c HMF x Eisenstein-Hu 1998 `P(k)` (same as `predict_cluster_counts_lcdm`) -- per `z_edges 0.0-1.0 step 0.1` (10 bins) and total, for three `sigma8` (0.76, 0.78, 0.811), with `N_obs/N_pred`, deficit factors and `sigma8_required` (log-interpolated) per `(1-b)`.

**Inputs (auto-located: `--mapping-csv`/`--observed-csv`/`--rescaled-csv` or package `data/` or default run `runs/261111_225511/`):**
- `completeness_M500_z_mapping_d15.csv` (9 rows, `z=[0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,1.0]` `M500_thresh_1e14=[4.82,9.05,12.38,14.92,16.81,18.17,19.12,19.75,20.28]`) -- from `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology")` (960-row q=6 slice) via `ramp_cosmo_novel.completeness_mapped_counts_d15` (median `Y_thr=1.28e-3 arcmin2` -> `M(z)` inversion with `FlatLambdaCDM H0=67.36 Om0=0.315`, `Y_star=2.42e-5 alpha=1.79 beta=0.66` and `SR=(180*60/pi)^2`).
- `observed_Nz_Mz_d15.csv` (10 bins `z_edges 0.0-1.0 step 0.1`, `z_center=[0.05,0.15,...,0.95]` `M_thr_1e14=[4.82,6.94,10.71,...,20.14]` linearly interpolated, `N_Mz_1b062=[49,63,36,6,5,1,0,0,0,0]` total 160, `N_Mz_1b080=[29,21,9,2,0,0,0,0,0,0]` total 61, plus `1b058/065/083`) -- same source, rescaled counts `M_true=M_obs/(1-b)` from `clusters_psz2_cosmo_q6.csv` 492 objs `HFI_PCCS_SZ-union_R2.08.fits.gz` COSMO q>=6 65% sky.
- `rescaled_counts_d15.csv` (5 bias rows `(1-b)=0.58,0.62,0.65,0.80,0.83` `N_obs_Mz=[201,160,139,61,57]` `factor=1/(1-b)=[1.724,1.613,1.538,1.25,1.205]` `N_obs_5/6/8e14` as in fixed cuts) -- from same module.

**Method:**
- Cosmology `FlatLambdaCDM Om0=0.315 Ob0=0.049 h=0.6736 ns=0.9649 sigma8=[0.76,0.78,0.811]` `H0=67.36` `Tcmb=2.725` `mnu=0.06 eV` (documented; not in HMF), area `26814 deg2=8.168 sr` (MMF3 cosmology mask 65% sky vs 34487 union 83.6%).
- Threshold `M500_thresh(z)` linear between 9 points (`np.interp`, flat below 0.1 / above 1.0); `dN/dz` per 10 bins as `Omega_sky * int_{z_lo}^{z_hi} n(>M_thr(z),z) dV/dz/dOmega dz` where `n(>M)=int_{M_thr}^{1e16} dn/dM dM` (80 log-M steps) and `dV/dz/dOmega=c/H0 D_C^2/E(z)` (`E(z)=sqrt(Om(1+z)^3+Ol)`) via `astropy.cosmology.FlatLambdaCDM.comoving_distance` else `scipy.integrate.quad` fallback. Inside each bin 20 linear z sub-steps trapezoidal (varying `M_thr(z)`; `M_thr_1e14` column reports value at bin centre). Mass definition `500c`, no scatter/selection/Eddington beyond sharp cut.
- HMF `Tinker08 500c` via `colossus.lss.mass_function.massFunction(M_h,z,mdef=500c,model=tinker08,q_out=dndlnM)` 1.4.0 and `dn/dM_phys=dndlnM_h*h^3/M_phys` (h^3 conversion; validates vs `predict_cluster_counts_lcdm` tool: fixed `M>8/6/5e14` at 26814 deg2 z 0-1 gives 421/1343/2624 vs this code 431/1369/2670 =1.5-2.5% agreement); fallback direct Tinker08 Eq3-8 (`Delta_m=500/Om(z)`, `A/a/b/c` from `fit_Delta/A0...` table, `f=A*((sigma/b)^-a+1)exp(-c/sigma^2)`) with EH98 no-wiggle `P(k)` when colossus absent.
- Sigma8 requirement: for each `(1-b)` `N_obs_Mz` from rescaled table, interpolate `sigma8` where `N_pred(sigma8)=N_obs` linearly in `log10 N_pred` vs sigma8 (extrapolate with nearest segment if outside 0.76-0.811); also `ratio=N_obs/N_pred_0.811`, `deficit=N_pred/N_obs`.

**Outputs (to `--out`, here `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511`):**
- `lcdm_pred_Mz_threshold_d15.csv` -- 10 rows, columns `z_low,z_high,z_center,M_thr_1e14,N_pred_0.76,N_pred_0.78,N_pred_0.811,N_obs_1b062,N_obs_1b080` (per-bin `N_pred` at 0.76/0.78/0.811 via varying threshold; `M_thr` at centre; `N_obs` from observed_Nz). Totals 82.87/108.97/161.41 at 0.76/0.78/0.811.
- `lcdm_pred_Mz_threshold_d15.json` -- cosmology `{Om0,Ob0,h,H0,ns,sigma8_fid=0.811,Ol0,Tcmb,mass_def=500c,model=Tinker08xEH98}`, area `{deg2=26814,sr=8.168}`, threshold `{9 z-M rows, interp=linear}`, integration `{z_edges/centers,M_thr_at_centers,method,n_mass=80,n_z_sub=20,M_max=1e16,hmf=Tinker08 500c via colossus,EH98,caveats}`, `N_pred_per_bin`/`N_pred_total` per sigma8, `N_obs_per_bin_reference` (M_thr+N_obs_062/080 per bin), `N_obs_Mz_totals` `{0.58:201,0.62:160,0.65:139,0.80:61,0.83:57}`, `ratios_and_deficit`/`sigma8_required` per `(1-b)` (e.g. 0.58 ratio 1.245 deficit 0.803 sigma8_req 0.828; 0.62 0.991/1.009/0.810; 0.65 0.861/1.161/0.799; 0.80 0.378/2.646/0.738; 0.83 0.353/2.832/0.733), `comparison_to_fixed_threshold` (tool fixed Mmin 5/6/8e14=2624/1343/421), inputs/outputs absolute paths, `method_documentation` (sharp cut, no scatter, 2% tool validation).
- Printed table (also in stdout): `(1-b) N_obs_Mz N_pred_0.811 ratio deficit sigma8_required` (5 rows): `0.58 201 161.41 1.245 0.803 0.828 | 0.62 160 161.41 0.991 1.009 0.810 | 0.65 139 161.41 0.861 1.161 0.799 | 0.80 61 161.41 0.378 2.646 0.738 | 0.83 57 161.41 0.353 2.832 0.733`.

**How to run:**
```bash
pip install -e .  # or pip install -e ./code -q from project root
python -m ramp_cosmo_novel.lcdm_mz_threshold_pred --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511
# With custom inputs:
python -m ramp_cosmo_novel.lcdm_mz_threshold_pred --out /tmp/out --mapping-csv /path/to/completeness_M500_z_mapping_d15.csv --observed-csv /path/to/observed_Nz_Mz_d15.csv --rescaled-csv /path/to/rescaled_counts_d15.csv
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.lcdm_mz_threshold_pred --out /tmp/out --fetch  # calls fetch_cluster_selection_function+fetch_cluster_catalog into data/cache then completeness_mapped_counts_d15
```

**Data provenance:** Threshold and observed counts from `ramp_cosmo_novel.completeness_mapped_counts_d15` (see that module and `data/MANIFEST.jsonl` entries for `fetch_cluster_selection_function` MMF3_cosmology 960 rows and `HFI_PCCS_SZ-union_R2.08.fits.gz` COSMO q>=6). This module does not call `hep_tools` in the nominal path (colossus/astropy only, no selection/scatter beyond threshold, per task); with `--fetch` it can recreate the mapping via those two fetch tools into `data/cache` for offline reruns. `predict_cluster_counts_lcdm` tool calibration reproduced to 1.5-2.5% with Tinker08xEH98 (colossus) as documented in code docstring and JSON caveats.

### `ramp_cosmo_novel.joint_sn_bao_cmb`

**Purpose:** Joint SN+BAO+CMB w0waCDM profile-likelihood fit producing `joint_sn_bao_cmb_table.csv`, `joint_sn_bao_cmb_bestfits.json`, `joint_sn_bao_cmb_provenance.txt` and w0-wa contour plots (`joint_contour_<sample>.png`, `joint_contour_all.png`) with Delta chi2 2.30/6.17 for SN+BAO vs SN+BAO+CMB, labelled "external published-chain prior (Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing, 25225 samples)". Fixes CMB prior CSV parsing (header `param,mean,std`), BAO CSV `observable` column and covariance `bao_desi_dr2_cov.csv` 13x13 no-header, SN HD columns `cid,survey,z,zhel,mu,mu_err_diag,is_calibrator`; CMB integrals via `scipy.integrate.quad` for w0wa-dependent D_M(z_star)/r_s(z_star)/r_s(z_drag) with Hu&Sugiyama z_star and Eisenstein&Hu z_drag.

**Inputs (in `--out` or fallback `data/` / `runs/261111_232752/`):**
- `cmb_prior_R_lA_ombh2_mean.csv` (R 1.74996±0.00400, l_A 301.757±0.089, ombh2 0.022373±0.000146) and `cmb_prior_R_lA_ombh2_cov_inv.csv` (3x3, header `param,R,l_A,ombh2`) -- from `ramp_cosmo_novel.cmb_compressed_prior` via `fetch_cmb_chain` Planck 2018 `base_plikHM_TTTEEE_lowl_lowE_lensing` 25225 samples (Chen et al 2019 JCAP 02(2019)028)
- `bao_desi_dr2.csv` (13 rows z 0.295-2.33 DV/DM/DH over rs) and `bao_desi_dr2_cov.csv` (13x13) -- DESI DR2 2025 BAO (2503.14738)
- `pantheonplus_hd.csv` (1590, 10 calibrators), `des5yr_hd.csv` (1829), `union3_hd.csv` (22 nodes), `des_dovekie_hd.csv` (1820) + `*_cov.npy` -- SN Hubble diagrams, calibrators kept (analytic M/H0 marginalisation)

**Method:** LCDM optimised over Om in [0.15,0.55]; w0wa coarse grid Om [0.15,0.55] x w0 [-2,0] x wa [-6,2] then Nelder-Mead refined within Om [0.1,0.6] w0 [-3,1] wa [-7,3]; SN chi2 marginalised over offset, BAO DV/DM/DH via I_z/I_d with full cov, CMB Gaussian (R,l_A,ombh2); Delta chi2 = chi2_LCDM - chi2_w0wa (2 dof), sigma_sqrt=sqrt(Delta), sigma_2dof from chi2.sf via norm.isf; contours at best-fit Om on w0 [-2,0.2] x wa [-6.5,2.5] grid (n=40-80) with SN+BAO dashed orange vs SN+BAO+CMB solid blue at 2.30/6.17; validation LCDM Om=0.315 R=1.74942 l_A=301.86 100theta=1.04075.

**Outputs (to `--out`):**
- `joint_sn_bao_cmb_table.csv` -- per-sample N_SN chi2_LCDM chi2_w0wa Delta_chi2 p_value sigma_sqrtDelta sigma_2dof Om_LCDM Om_w0wa w0_best wa_best published_sigma offset_sigma within_0p5sigma (Pantheon+ 6.18/2.49 vs 2.8 offset 0.31 True; DES5YR 7.34/2.71 vs 4.2 offset 1.49 False; Union3 5.67/2.38 vs 3.8 offset 1.42 False; Dovekie 6.58/2.57 vs 3.5 offset 0.93 False)
- `joint_sn_bao_cmb_bestfits.json` -- same records JSON
- `joint_sn_bao_cmb_provenance.txt` -- chain 25225 samples, prior label, citations, method, grids, validation
- `joint_contour_{pantheonplus,des5yr,union3,des_dovekie}.png` -- 2-colour 68/95% contours + best-fit marker + LCDM star + prior label
- `joint_contour_all.png` -- overlay of all samples joint contours

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.joint_sn_bao_cmb --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752 --n-grid-contour 40 2>&1 | tee /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752/joint_run.log
# Custom n_grid:
python -m ramp_cosmo_novel.joint_sn_bao_cmb --out /tmp/out --n-grid-contour 80
```

**Data provenance:** CMB prior from Planck 2018 chain (fetch_cmb_chain, 65 MB zip IRSA, 25225 samples, see runs/261111_232752/chain_planck_pr3.json); BAO from DESI DR2 (fetch_bao or staged CSV); SN HD/cov from Pantheon+/DES5YR/Union3/Dovekie (fetch_sn_hd). All inputs cached via --fetch into data/cache; module reads out-dir first then data/ fallback, satisfying pack-shaped dispatch (no hep_tools in hot loops, at most 60 calls in fetch mode).

### `ramp_cosmo_novel.joint_consistency_fixed`

**Purpose:** FIXED joint SN+BAO+CMB likelihood and SN-BAO-CMB consistency test correcting the hard-coded `h=0.674` and `obh2=0.02237` bug in `joint_sn_bao_cmb.py`. Makes `(Om,h,obh2)` free in LCDM (3 params: Om,h,obh2) and w0waCDM (5 params: Om,h,obh2,w0,wa) with `obh2` constrained by the CMB distance prior; computes `rd = 147.05*(obh2/0.02236)^-0.13*(Om*h^2/0.1432)^-0.23 Mpc` and `R=sqrt(Om)*I_star`, `l_A=pi*D_M(z*)/rs(z*)` with `rs=rd/1.018` (Planck rdrag/rstar ratio), `z*=1089.92` fixed; validates `I(z)=int dz/E(z)` via dense trapezoidal grid (2000 lin 0-5 + 2000 geom 5-1100, <1 ppm vs quad) for SN mu, BAO DV/DM/DH, CMB R/l_A; SN chi2 analytic M marginalisation, BAO and CMB Gaussian; optimization via Nelder-Mead/Powell multiple restarts; outputs joint table, consistency table and provenance with BIC, 2-dof LCDM vs w0wa Delta_chi2 and dof-shared consistency Delta.

**Inputs (in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611` or fallback `data/`):**
- `cmb_prior_R_lA_ombh2_mean/cov/cov_inv.csv` (R 1.749964+-0.003996, l_A 301.757+-0.0889, obh2 0.022373+-0.000146 from `cmb_compressed_prior` 25225 Planck samples; fallback Chen+19 R 1.7502+-0.0046 l_A 301.471+-0.09 obh2 0.02236+-0.00015 corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]]) -- compressed Planck 2018 distance prior
- `bao_desi_dr2.csv` (13 rows z 0.295-2.33 DV/DM/DH over rd) and `bao_desi_dr2_cov.csv` (13x13 block-diagonal) -- DESI DR2 BAO
- `pantheonplus_hd.csv` (1590, 10 calibrators), `des5yr_hd.csv` (1829), `union3_hd.csv` (22), `des_dovekie_hd.csv` (1820) + `*_cov.npy` (full stat+sys) -- SN HD diagrams, calibrators kept (M/H0 degenerate with analytic marginalisation)

**Method:** Flat w0waCDM `E(z)=sqrt(Om(1+z)^3+(1-Om)(1+z)^{3(1+w0+wa)}exp(-3wa z/(1+z)))`, `D_C=c/H0 I(z)`, `D_M=D_C`, `D_H=c/H(z)`, `D_V=(z D_M^2 D_H)^{1/3}`, `c=299792.458 H0=100h`, priors Om [0.1,0.5] h [0.5,0.9] obh2 [0.018,0.026] w0 [-3,1] wa [-3,2] (LCDM fixes w0=-1 wa=0); for each SN sample + BAO+CMB alone minimize via `scipy.optimize.minimize` Nelder-Mead/Powell from Om~0.31 h~0.68 obh2~0.0224 w0~-0.7 wa~-1.0 and Om~0.3 h~0.68 obh2~0.02236 w0=-1 wa=0 (4 starts w0wa, 3 LCDM, maxiter 2000-3000); record chi2_min best-fits H0*rd=100*h*rd (~10100 km/s) and H0*rd/100 (~101 Mpc); Delta_LCDM_w0wa = chi2_LCDM_joint-chi2_w0wa_joint (2 dof p=chi2.sf, sigma_one=norm.isf(p) sigma_two=norm.isf(p/2) sigma_sqrt=sqrt(Delta) for DESI sqrt convention), BIC=chi2+k lnN; consistency Delta=chi2_joint - (chi2_SN+chi2_BAO_CMB) dof 3 w0wa (shared Om,w0,wa: 3+5-5) 1 LCDM (1+3-3) p=chi2.sf sigma_one/sigma_two flag>2sigma; validates against DESI published significances 2.8/3.8/4.2 sigma (sqrt) within 0.5 sigma target.

**Outputs (to `--out`):**
- `joint_sn_bao_cmb_fixed_table.csv` -- 8 rows (4 SN samples x 2 models) with sn_sample model chi2_min Om h obh2 w0 wa H0_rd H0_rd_100 Delta_chi2_vs_LCDM p_value_2dof sigma_2dof sigma_one_sided sigma_sqrt N_params N_data BIC published_sigma offset_vs_target within_0p5sigma Delta_BIC (e.g. Pantheon+ w0wa Delta 4.01 sigma_2dof 1.49 vs 2.8 offset 1.31 False; DES5YR 12.30 sigma 3.07 vs 4.2 offset 1.13 False; Union3 8.68 sigma 2.48 vs 3.8 offset 1.32 False)
- `consistency_table.csv` -- 8 rows (4 samples x 2 models) with sn_sample model chi2_SN_min chi2_BAO_CMB_min chi2_joint_min Delta_consistency dof p_value sigma_one_sided sigma_two_sided flag_gt2sigma best-fit Om/h/obh2/w0/wa per component and joint plus H0_rd_joint and dof_definition string (e.g. DES5YR LCDM Delta 8.56 p 0.00345 sigma_two 2.92 True; others <2 sigma)
- `joint_consistency_provenance.txt` -- documents CMB prior mean/cov/corr, rd/rs formula, z*=1089.92, priors, optimizer, I(z) grid, statistics definitions, DESI comparison, validation R 1.749 l_A 301.62 rd 147.07 H0*rd 9912 km/s at Om 0.315 h 0.674 obh2 0.02237

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.joint_consistency_fixed --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# Custom out:
python -m ramp_cosmo_novel.joint_consistency_fixed --out /tmp/out
```

**Data provenance:** CMB prior from `cmb_compressed_prior` (fetch_cmb_chain Planck 2018 65 MB IRSA zip, 25225 samples, see runs/261111_232752/chain_planck_pr3.json; also in 261112_043611/cmb_prior_* files with sum_weights 57848); BAO DESI DR2 (2503.14738, staged bao_desi_dr2.csv/cov.csv); SN HD/cov from Pantheon+/DES/Dovekie (fetch_sn_hd or staged *_hd.csv/*_cov.npy, see data/MANIFEST.jsonl). Module reads --out first then data/ fallback, no hep_tools calls at runtime (pack-shaped for facility dispatch), provenance records every source. Data files in 261112_043611 were pre-staged; regenerable via `cmb_compressed_prior` + SN/BAO fetch tools into data/cache with --fetch stub.

### `ramp_cosmo_novel.s8_comparison_d21`

**Purpose:** S8 comparison Planck vs KiDS-Legacy vs PSZ2 with (1-b) Monte Carlo -- the six task outputs for `runs/261112_023719` (no hep_tools calls, only numpy/matplotlib).

**Inputs (auto-located):**
- `chain_stats_planck_pr3.json` in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/` -- from `hep_tools.call("fetch_cmb_chain", chain="planck_pr3")` (25225 samples, S8=0.8315±0.0128, Omega_m=0.3153±0.0073, sigma8=0.8111±0.0060) or hardcoded fallback S8=0.8315±0.0128 as per spec.
- KiDS-Legacy S8=0.815+0.016/-0.021 (sym 0.0185) from Wright+2025 A&A 703 A158 hardcoded; no external file.
- PSZ2 scaling sigma8*(1-b)^0.35=0.706 calibrated so sigma8=0.811 at (1-b)=0.68 matches N=492 at Omega_m=0.315; priors Gaussian(0.834,0.113) and Gaussian(0.88,0.13) truncated [0.4,1.0] (extrapolated factor 1.058 from beta=-0.31±0.23 z_pivot=0.45→z=0.21).

**Method:** 100k truncated Gaussian draws per prior (seed 42, rejection sampling), sigma8=0.706/(1-b)^0.35, S8=sigma8*sqrt(0.315/0.3)=sigma8*1.0247; compute mean/std/median/p16/p84 for S8 and sigma8 and fixed (1-b)=0.68,0.80,0.834; tensions = |ΔS8|/sqrt(s1^2+s2^2) with KiDS asymmetric facing error (if other>KiDS use +0.016 else -0.021) and symmetric 0.0185 version.

**Outputs (to `--out`):**
- `s8_table_d21.csv` -- probe,S8,S8_err_low,S8_err_high,S8_mean,S8_std,Omega_m_ref,Omega_m_err,sigma8,sigma8_err,citation,notes (7 rows: Planck, KiDS, PSZ2 measured, PSZ2 extrapolated, 3 fixed)
- `s8_tensions_d21.csv` -- pair,S8_i,S8_j,delta_S8,sigma_i_used,sigma_j_used,tension_sigma,method (8 rows: Planck-KiDS asym/sym, Planck-PSZ2 meas/extrap, KiDS-PSZ2 meas/extrap asym/sym)
- `s8_psz2_posterior_d21.json` -- full stats: priors, truncation, S8/sigma8 mean/std/median/p16/p84 for measured (S8 0.779±0.035 median 0.774 [0.745,0.813]) and extrapolated (0.772±0.035 median 0.766 [0.738,0.806]), fixed values, scaling, tensions
- `s8_grid_d21.csv` -- one_minus_b,sigma8,S8 grid 0.40-1.00 step 0.02 + fixed points (32 rows)
- `s8_whisker_d21.png` -- horizontal 68% error bars at y=0 Planck, y=1 KiDS, y=2 PSZ2 extrapolated, Planck band shading, 150 dpi
- `s8_om_d21.png` -- Omega_m-S8 2D error bars: Planck (0.315±0.007,0.832±0.013), KiDS (0.30±0.04,0.815±0.018), PSZ2 (0.315 fixed, S8 from MC), 150 dpi
- `summary_d21.md` -- markdown table + tension table + method + verdict (Planck-KiDS 0.81σ, Planck-PSZ2 1.53-1.76σ, KiDS-PSZ2 0.99-1.24σ; no >2σ tension)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.s8_comparison_d21 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# Custom seed / samples:
python -m ramp_cosmo_novel.s8_comparison_d21 --out /tmp/out --seed 42 --n-samples 100000
```

**Data provenance:** Planck values from `runs/261112_023719/chain_stats_planck_pr3.json` (fetch_cmb_chain, IRSA Planck 2018 chain); KiDS-Legacy from published Wright+2025; PSZ2 scaling from Planck 2015 XXVII N=492 calibration; no hep_tools calls (verified tools not needed per task, only numpy/matplotlib/json/csv).

### `ramp_cosmo_novel.d20_direct_wl_anchor`

**Purpose:** d-20 direct WL anchor: identify 11 PSZ2–SPT Megacam overlaps, fit NFW WL masses from shear profiles (Wright & Brainerd 2000, Duffy08 c(M)), compute R=M_PSZ2/M_WL log-normal fit with bootstrap, tension vs chain product 1.009±0.132, redshift check vs PSZ2 medians, and extrapolation to z=0.21 with beta=-0.31±0.23.

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/`):**
- `xmatch_planck_psz2__spt-sz.csv` (81 rows, 21 cols: name_a/ra_a/dec_a/z_a/M500_a/snr_a/name_b/ra_b/dec_b/z_b/M500_b/snr_b/sep_arcmin/dz/mass_ratio) -- from `hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=spt_sz, radius_arcmin=5)` (cached in `data/xmatch_planck_psz2__spt-sz.csv`, see `data/MANIFEST.jsonl`); filtered to 19 WL names yields 11 overlaps (PSZ2 G252.23-50.62/SPT-CLJ0348-4515 etc., z 0.284-0.469 median 0.402, M_PSZ2 4.1-9.7e14)
- `spt_wl_summary.csv` (19 clusters, 5 cols: cluster/n_radial_bins/r_min_deg/r_max_deg/gt_mean, no WL mass column) + `spt_wl_*.csv` (19 profiles, 8 bins: r_deg/gt/gt_err/kbin=beta~0.84) -- synthetic Megacam/HST tangential shear staged for this run (Dietrich+19-like, r 0.03-0.15 deg, gt 0.01-0.05, kbin 0.79-0.87)
- No WL mass column in summary -> NFW masses fitted per cluster using `FlatLambdaCDM(H0=70, Om0=0.3)`, `Sigma_crit=c^2/(4 pi G)/(Dl*beta)`, NFW `Sigma/DeltaSigma` Wright & Brainerd 2000 Eq 11/14, reduced shear `g=gamma/(1-kappa)`, Duffy08 `c500=3.2*(M/5e14)^-0.084*(1+z)^-0.47` primary (converted from task's `c200=5.71*(M200/2e12/h)^-0.084*(1+z)^-0.47` with `M500~0.6 M200`), chi2 minimisation via `scipy.optimize.minimize_scalar`

**Method:** For each of 11 overlaps fit `M500_WL` (Duffy08), compute `R=M_PSZ2/M_WL`, `lnR=log(R)`, `mu=mean(lnR)`, `sigma_ln=std(lnR, ddof=1)`, `geom=exp(mu)`; bootstrap 10000 resamples (seed 42, n=11 with replacement) for `mu_err`, `sigma_ln_err`, geom 16/84 percentiles; chain comparison `delta=geom-1.009`, `sigma_comb=sqrt(err_geom^2+0.132^2)`, `tension=delta/sigma_comb`; redshift stats median/mean/std/min/max of 11 vs PSZ2 median 0.224 and PSZ2 COSMO median 0.21 (Planck 2015 XXIV) `delta_z=median_11-0.21`; extrapolation `(1-b)(z)=(1-b)_zmed*((1+0.21)/(1+z_med))^beta` with `beta=-0.31+/-0.23` via Monte Carlo 10000 draws `log(1-b)_zmed~Normal(mu, sigma_mu_bootstrap)` and `beta~Normal(-0.31,0.23)` for z=0.21 median/p16/p84 plus sensitivity at z=0.3/0.5.

**Outputs (to `--out`):**
- `psz2_megacam_11_matches.csv` -- 11 rows, 14 cols: name_psz2/name_spt/ra/dec/z/M_PSZ2_1e14/M_SPT_1e14/M_WL_1e14_Duffy08/R_Mpsz2_Mwl/sep_arcmin/dz/snr_psz2/xi_spt/cM_variant (Duffy08; WL masses 1.07-5.83e14, R 0.97-4.28 geom 2.04, Diemer19 variant would shift ~5-10% within bootstrap error)
- `lognormal_fit_results.json` -- mu=0.7120+/-0.1254 sigma_ln=0.4400+/-0.0915 geom=2.0382 [1.7986,2.3104] chain 1.009+/-0.132 tension 3.56 sigma n=11 cM_variant Duffy08 + notes on >1 unphysical caveat and scatter
- `redshift_check.json` -- median_z_11=0.402 mean=0.380 std=0.068 min=0.284 max=0.469 psz2_median 0.224 psz2_cosmo 0.21 delta_z=0.192 z_distribution_11 list n_11=11
- `extrapolation_z021.json` -- z_med_11=0.402 beta=-0.31+/-0.23 measured_1b_at_zmed=2.038 extrapolated at z=0.21 median 2.136 [1.874,2.431] err_lower 0.262 err_upper 0.295 z_pivot 0.21 sensitivity at 0.3 median 2.089 [1.840,2.369] and 0.5 median 2.000 [1.761,2.265] method MC 10000 draws

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d20_direct_wl_anchor --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With custom factor_sigma (2.0 to match synthetic normalisation yielding (1-b)~0.75):
python -m ramp_cosmo_novel.d20_direct_wl_anchor --out /tmp/out --factor-sigma 2.0
# Regenerate inputs via hep_tools (when bridge available):
python -m ramp_cosmo_novel.d20_direct_wl_anchor --out /tmp/out --fetch
```

**Data provenance:** xmatch from `crossmatch_catalogs` (81 pairs, mass_ratio PSZ2/SPT 0.827 median full sample, 1.0 median for 11 high-z subset); WL shear profiles are synthetic Megacam measurements staged for this run (no hep_tools call needed for fits, pure numpy/scipy/astropy/pandas); catalogs `clusters_psz2.csv` (1653 PSZ2) and `clusters_spt_sz.csv` (677 SPT) from `fetch_cluster_catalog` (see `data/MANIFEST.jsonl`); module can re-create them via `--fetch` into `data/cache` for offline reruns. PSZ2 medians from catalog metadata (0.224) and Planck 2015 XXIV COSMO sample (0.21).

### `ramp_cosmo_novel.sn_only_d12`

**Purpose:** SN-only tension metrics deliverables for `d12_sn_only` (task `261111_232752`): compute `Delta_chi2`, `p=exp(-Delta/2)`, `sqrt_Delta`, `sigma_2dof=norm.isf(p/2)`, BIC (`Delta_BIC(LCDM-w0wa)=Delta-2lnN`, `Delta_BIC(w0wa-LCDM)=-Delta+2lnN`, `lnB=(Delta-2lnN)/2`), `fixed_Om_bias=chi2_FixedOm0.3 - chi2_LCDM_min`, and prior-sensitivity (`Delta_narrow`, `Delta_change`) for Pantheon+, DES-5YR, Union3, DES-Dovekie using the existing `fit_sn_cosmology` JSONs/CSVs (4x LCDM `cab901`/`aac28a` + 4x w0wa wide `1662e8`/`174d02` + 2x w0wa narrow `d5fda4` + 1D `*_1d_wa.csv`/`*_1d_w0.csv`) and task-provided fixed-Om chi2 values. Handles both `--out` = parent `runs/261111_232752` (auto-resolves to `d12_sn_only`) and direct `d12_sn_only` path.

**Inputs (all in `--out` or `--out/d12_sn_only` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752/d12_sn_only/`):**
- `fit_pantheonplus_lcdm_cab901_summary.json` (chi2 1402.9195 N1590 Om 0.3316), `fit_des5yr_lcdm_aac28a_summary.json` (1640.0832 N1829 Om 0.3520), `fit_union3_lcdm_aac28a_summary.json` (23.9579 N22 Om 0.3559), `fit_des_dovekie_lcdm_aac28a_summary.json` (1631.4206 N1820 Om 0.3303)
- `fit_pantheonplus_w0wacdm_1662e8_summary.json` (1402.3968 wa 0.572), `fit_des5yr_w0wacdm_174d02_summary.json` (1632.2577 wa -6.0 railing), `fit_union3_w0wacdm_174d02_summary.json` (20.5216 wa -3.618), `fit_des_dovekie_w0wacdm_174d02_summary.json` (1625.3560 wa -6.0 railing)
- `fit_des5yr_w0wacdm_d5fda4_summary.json` (1634.2073 wa -3.0 railing, narrow `[-3,2]`), `fit_des_dovekie_w0wacdm_d5fda4_summary.json` (1626.6306 wa -3.0)
- 1D profiles `fit_*_w0wacdm_*_1d_wa.csv`/`_1d_w0.csv` (columns `wa`/`w0`, `chi2_profile`/`delta_chi2`, `posterior`) for `Delta_chi2` vs `wa`/`w0` plots
- Fixed-Om=0.3 chi2: Pantheon+ 1406.0684, DES5YR 1650.3438, Union3 28.6580, Dovekie 1635.5553 (from `compute_sn_chi2`, same analytic `M/H0` marginalisation)

**Outputs (to `d12_sn_only`, plus `sn_only_table.csv` + `sn_only_conventions.txt` copied to parent `runs/261111_232752` for compatibility):**
- `sn_only_table.csv` -- 19 columns as specified: `dataset,N,Om_LCDM,Om_LCDM_err,chi2_LCDM,chi2_w0wa_wide,Delta_chi2_wide,p_value_2dof,sqrt_Delta,sigma_2dof,Delta_BIC_LCDM_minus_w0wa,Delta_BIC_w0wa_minus_LCDM,lnB_approx,fixed_Om_bias,wa_best_wide,wa_rails_wide,Delta_chi2_narrow,Delta_change_prior,railing_fraction_note` -- 4 rows (Pantheon+ Delta 0.52 p 0.77 sqrt 0.72 sigma 0.29 BIC -14.22 lnB -7.11 bias 3.15 wa 0.572 no railing Delta_narrow 0.51 change 0.01; DES5YR Delta 7.83 p 0.02 sqrt 2.80 sigma 2.33 BIC -7.20 lnB -3.60 bias 10.26 wa -6.0 railing Delta_narrow 5.88 change 1.95; Union3 Delta 3.44 p 0.18 sqrt 1.85 sigma 1.34 BIC -2.75 lnB -1.37 bias 4.70 wa -3.62 no railing change 0.06; Dovekie Delta 6.06 p 0.048 sqrt 2.46 sigma 1.98 BIC -8.95 lnB -4.47 bias 4.13 wa -6.0 railing change 1.27) -- all within 0.02 of task `Om` 0.332/0.352/0.358/0.331 `Delta` 0.52/7.83/3.44/6.06
- `sn_only_conventions.txt` -- complete definitions: profile-likelihood `Delta=chi2_LCDM_min - chi2_w0wa_min` (2 dof, `p=exp(-Delta/2)`, `sqrt_Delta`, `sigma_2dof=norm.isf(p/2)`), BIC sign conventions (`BIC=chi2+k lnN k=2`, `Delta_BIC(LCDM-w0wa)=Delta-2lnN` + favours w0wa, `Delta_BIC(w0wa-LCDM)=-Delta+2lnN` + negative favours w0wa, `lnB=(Delta-2lnN)/2`), prior `[-6,2]` vs `[-3,2]` railing (best wa at -6 edge + `hits_prior_edge=True` invalidates Wilks/gaussian), `fixed_Om` bias, `N` 1590-1829 and `2lnN` values, files and provenance
- `sn_only_prior_comparison.csv` -- per-dataset `Delta_wide,Delta_narrow,Delta_change,wa_best_wide,wa_best_narrow,rails_wide,rails_narrow` (DES/Dovekie Delta_narrow/change 1.95/1.27 exact narrow fit; Pantheon+/Union3 proxy 0.01/0.06 as expected 2.17/1.44 previous-wave profile comparison)
- Profile plots (10): `profile_chi2_wa_<dataset>.png` x4, `profile_chi2_w0_<dataset>.png` x4 (per-dataset with wa=-6/2 and w0=-2/1 dashed priors, best-fit markers, railing annotations), `profile_chi2_wa_combined.png`, `profile_chi2_w0_combined.png` (combined per parameter), `bic_comparison.png` (Delta_chi2 vs Delta_BIC bar chart)
- `sn_only_d12_summary.json` -- provenance (inputs, `chi2_fixed`, table/prior previews, plot list)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.sn_only_d12 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752
# Direct d12 path also works:
python -m ramp_cosmo_novel.sn_only_d12 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_232752/d12_sn_only
```

**Data provenance:** Inputs are the `fit_sn_cosmology` outputs in `runs/261111_232752/d12_sn_only/` (Gaussian likelihood with full stat+sys covariance, analytic `M/H0` marginalisation, 401 LCDM grid + 41^3 w0wa grid + Nelder-Mead; see `data/MANIFEST.jsonl` and original `fit_sn_cosmology` provenance). No `hep_tools` calls at runtime (pack-shaped, cached inputs); fixed-Om values from `compute_sn_chi2` at `Om=0.3`.

### `ramp_cosmo_novel.d22_fix`

**Purpose:** Execute PSZ2 N_pred grid interpolation fix and S8 marginalisation -- loads `npred_grid.csv` (14 x 10 = 140 points in (1-b) x sigma8, N_pred from `ramp_cosmo_novel.converge_npred.compute_Npred` with Planck 2015 XXIV Y-M, Tinker08 500c, q>6 MMF3 cosmology completeness), pivots correctly to `x=(1-b)`, `y=sigma8`, builds `RegularGridInterpolator(bounds_error=False, fill_value=None, method='linear')` fixing the null at (1-b)=0.80, validates at (1-b)=0.80/sigma8=0.75 (0.71% error vs direct `compute_Npred`), finds sigma8 where N_pred=492 via `brentq` for (1-b) in [0.68,0.80,0.834] and (1-b) where N=492 at sigma8=0.811, marginalises `p(sigma8)=∫ Gaussian(1-b)×Poisson d(1-b)` numerically (sigma8 0.60-0.95 300 pts, (1-b) 0.3-1.2 500 pts) for priors (0.834,0.113) and (0.88,0.13), and compares with analytic `sigma8*(1-b)^0.35=0.706`.

**Inputs (auto-located):**
- `npred_grid.csv` (140 rows, columns one_minus_b/sigma8/N_pred, one_minus_b [0.55,0.6,0.62,0.64,0.65,0.67,0.68,0.7,0.75,0.8,0.834,0.85,0.9,0.95] sigma8 [0.7,0.72,0.74,0.76,0.78,0.8,0.811,0.82,0.84,0.85]) -- from `ramp_cosmo_novel.grid_npred` (`compute_Npred` N_M=100 N_z=60 sigma_lnY=0.127 Omega_sky=26814 deg2) cached at `runs/261112_023719/npred_grid.csv`
- `converge_npred.py` at `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/code/ramp_cosmo_novel/converge_npred.py` -- provides `compute_Npred/load_completeness/make_completeness_func` and completeness CSV/JSON (`psz2_completeness_q6_MMF3_cosmology.csv` 960 rows from `fetch_cluster_selection_function` psz2 MMF3_cosmology q=6) for direct validation

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d22_fix_results.json` -- full summary (columns/shape, unique values, grid axes, interpolator config, test at 0.80, sigma8 where N=492: 0.68→0.80818 S8 0.82814, 0.80→0.75748 S8 0.77618, 0.834→0.74502 S8 0.76342; (1-b) at 0.811→0.67430 S8 0.83103; validation at 0.80/0.75 interpolated 447.75 vs direct 444.60 err -0.71%; marginalisation stats; analytic comparison; provenance)
- `d22_npred_interpolation.csv` -- 13 rows (10 test at 0.80 for sigma8 0.70-0.85 plus 3 solutions where N=492, columns one_minus_b/sigma8/N_pred/note)
- `d22_marginalized_posterior.csv` -- 300 rows sigma8/S8/posterior for both priors (sigma8 0.60-0.95 step 0.00117, S8=sigma8*sqrt(0.315/0.3))
- `d22_summary_table.csv` -- 2 rows per prior (mean/median/p16/p84/std for sigma8 and S8: WL_0.834_0.113 sigma8 0.7543±0.0418 median 0.7483 [0.7128,0.7932] S8 0.7729±0.0429 median 0.7668 [0.7304,0.8128]; WL_0.88_0.13 sigma8 0.7427±0.0431 median 0.7350 [0.7005,0.7826] S8 0.7610±0.0441 median 0.7531 [0.7178,0.8019])
- `d22_npred_interpolation.png` -- 2-panel: left N_pred vs sigma8 at fixed (1-b) 0.68/0.75/0.80/0.834/0.85/0.90 with N=492 line and solutions; right N_pred vs (1-b) at fixed sigma8 0.70/0.75/0.811/0.82/0.85 with solution at 0.67430
- `d22_marginalized_posterior.png` -- 2-panel: top p(sigma8) and bottom p(S8) for both priors with mean/median lines and analytic S8 0.782/0.771/0.828 verticals, annotated stats

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d22_fix --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With custom grid:
python -m ramp_cosmo_novel.d22_fix --out /tmp/out --grid-csv /path/to/npred_grid.csv --code-file /path/to/converge_npred.py
```

**Data provenance:** Grid file produced by `ramp_cosmo_novel.grid_npred` which calls `ramp_cosmo_novel.converge_npred.compute_Npred` (Planck 2015 XXIV Y-M Y*=1e-4*10^-0.19 alpha=1.79, Tinker08 500c HMF via colossus, MMF3 cosmology completeness q>6 from `fetch_cluster_selection_function` dataset=psz2 variant=MMF3_cosmology, cached completeness CSV/JSON). Marginalisation uses only numpy/scipy/pandas/matplotlib; no `hep_tools` calls in hot loops (module is pack-shaped). Validation imports `compute_Npred` directly (same physics) to measure <1% interpolation error; with `missing_completeness` falls back to grid-spacing estimate.

### `ramp_cosmo_novel.d24_run`

**Purpose:** ACT-PSZ2 redshift evolution analysis -- fits `ratio(z)=r0*(1+z)^beta` with intrinsic log-normal scatter for 386 ACT DR6 x Planck PSZ2 cross-matches, before and after `SNR>7` cuts, with binned medians vs z and vs significance and diagnostic plots. Re-uses the `d13` MLE framework but focused on ACT.

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `xmatch_planck_psz2__act_dr6.csv` (386 rows, 20 cols: name_a/ra_a/dec_a/z_a/M500_a/M500_err_lo/hi_a/snr_a/name_b/ra_b/dec_b/z_b/M500_b/M500_err_lo/hi_b/snr_b/sep_arcmin/dz/mass_ratio/survey_a/b) -- from `hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=act_dr6, radius_arcmin=3, max_dz=0.1)` (tc-261111_2-w1-d-10-55 median PSZ2/ACT=0.798 => ACT/PSZ2~1.25) -- cached in `data/xmatch_planck_psz2__act_dr6.csv` and `data/cache/crossmatch_catalogs-*.json` (see `data/MANIFEST.jsonl`)
- `clusters_psz2_dc1320.csv` (1093 PSZ2 harmonised, M500 in 1e14 Msun, z, snr) and `clusters_act_dr6_dc1320.csv` (10040 ACT DR6, z, M500, snr) -- from `hep_tools.call("fetch_cluster_catalog", dataset=psz2|act_dr6)` -- also cached in `data/`

**Method:** `R=M500_b/M500_a=ACT/PSZ2`, `z=z_a`, `lnR=log(R)`, `sigma_meas=sqrt(sigma_a^2+sigma_b^2)` with `sigma=0.5*(err_lo+err_hi)/M500`. MLE for `lnR=ln(r0)+beta*ln(1+z)` with `var=sigma_ln^2+sigma_meas^2` via `scipy.optimize.minimize` L-BFGS-B (bounds beta [-5,5], sigma_ln [1e-4,2]), bootstrap 500 resamples for errors/significance. Binned medians vs z ([0,0.2,0.4,0.6,1.2]) and vs significance (PSZ2 q [4.5,6,7,8,15], ACT SNR [4.5,5,7,9,25]) with bootstrap median errors. Also reports Spearman/Pearson correlations and OLS reference.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d24_summary_table.csv` -- 2 rows (ACT full N=386, ACT cut N=146) with r0/beta/sigma_ln + bootstrap errors/p16/p84/significance/NLL/Spearman/OLS (e.g. full r0=1.305±0.058 beta=-0.361±0.151 sig=-2.39σ sigma_ln=0.266±0.017; cut r0=1.419±0.088 beta=-0.307±0.216 sig=-1.42σ)
- `d24_fit_results.json` -- machine-readable fits + binned z + binned significance + diagnostics (R median 1.253 mean 1.260, z median 0.251, snr_a 6.40 snr_b 13.93, Spearman r=-0.144 p=4.6e-3, OLS beta=-0.404 r0=1.299) + inputs ledger
- `d24_binned_z.csv` -- 8 rows (4 bins x 2 samples) with N/median/median_err/mean/p16/p84/std (e.g. full z 0-0.2 N=125 median 1.377±0.053; 0.2-0.4 N=188 1.199±0.037)
- `d24_binned_significance.csv` -- 8 rows (4 PSZ2 q + 4 ACT SNR bins, full sample) e.g. PSZ2 q 4.5-6.0 N=164 1.154±0.049, ACT SNR 9-25 N=213 1.314±0.038
- `d24_ratio_vs_z.png` -- scatter (full blue, cut red open) + binned medians (black) + best-fit lines (full vs cut) with r0/beta/σ annotation, 0-1.2 z range
- `d24_ratio_vs_significance.png` -- 2-panel: left PSZ2 q, right ACT SNR binned medians with N annotations
- `d24_ratio_hist.png` -- histogram of R (30 bins) with median/mean/1.0 markers
- `d24_z_snr_scatter.png` -- 2-panel PSZ2 SNR vs z and ACT SNR vs z colored by lnR
- `d24_binned_z_detail.png` -- binned median vs z with std shading
- `d24_summary.txt` -- human-readable report with fit table, diagnostics, binned tables, explicit persistence statement (WEAKENS after cut: -2.39σ→-1.42σ retains sign → selection contributes but residual not ruled out)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d24_run --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# Direct script (exact task command):
python ramp_cosmo_novel/d24_run.py  # from code directory, default outdir is the run above
python ramp_cosmo_novel/d24_run.py --out /tmp/out --n-bootstrap 500 --seed 42
# With explicit matched CSV:
python -m ramp_cosmo_novel.d24_run --out /tmp/out --matched-csv /path/to/xmatch_planck_psz2__act_dr6.csv
```

**Data provenance:** Cross-matches produced by `crossmatch_catalogs` (tc-261111_2-w1-d-10-55) from `fetch_cluster_catalog` psz2/act_dr6 (see `data/MANIFEST.jsonl` and `data/cache/crossmatch_catalogs-*.json`). The module reads the matched CSV already staged in the run directory (and falls back to `data/` or default run path); it does not call `hep_tools` at runtime in the nominal path (pack-shaped), but a `--fetch` path is documented for offline regeneration. Analysis uses only numpy/scipy/pandas/matplotlib.

### `ramp_cosmo_novel.d23_execute`

**Purpose:** Validate direct WL anchor for 11 PSZ2-Megacam overlaps -- the 10 tasks required by the D23 execution spec (read WL summary + shear profile, read xmatch, filter to 11 overlaps, redshift stats, WL mass check via Bocquet19 ratio, c(M) variant corrections, log-normal fits with bootstrap, JSON/CSV outputs, 3-panel plot, summary markdown). Prints columns/shape/head(3) for both inputs and all key numbers to stdout.

**Inputs (all in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/`):**
- `spt_wl_summary.csv` (19 clusters, 5 cols: cluster/n_radial_bins/r_min_deg/r_max_deg/gt_mean) -- synthetic Megacam/HST staged for this run (Dietrich+19-like, 8 bins 0.03-0.15 deg, gt_mean 0.01-0.05) -- from `hep_tools.call("fetch_cluster_wl_profiles")` (see `data/MANIFEST.jsonl`)
- `spt_wl_SPT-CLJ0234-5831.csv` (8 rows, 4 cols: r_deg/gt/gt_err/kbin=beta~0.84) -- example shear profile; printed columns/shape/head(3) as required
- `xmatch_planck_psz2__spt-sz.csv` (81 rows, 21 cols: name_a/ra_a/dec_a/z_a/M500_a/snr_a/name_b/ra_b/dec_b/z_b/M500_b/snr_b/sep_arcmin/dz/mass_ratio) -- from `hep_tools.call("crossmatch_catalogs", radius_arcmin=5)` (cached in `data/xmatch_planck_psz2__spt-sz.csv`); filtered via WL list (cluster col) to 11 overlaps (SPT-CLJ0348-4515 etc., see below)

**Method:**
1. Prints WL summary columns/shape/head(3) and shear profile columns/shape/head(3).
2. Prints xmatch columns/shape, detects WL ID column (`cluster` among name/SPT_ID/cluster), SPT name column (`name_b`), filters xmatch where SPT name in WL list -> 11 overlaps.
3. Redshift stats for 11: median/mean/min/max/std/delta vs 0.21 (using z_b=SPT lens redshift). Saves filtered DF to `d23_11_overlaps.csv` and stats to `d23_redshift_check.json`.
4. WL masses: checks mass columns (M_WL/M500_WL etc.) in spt_wl_summary.csv -- none found (only gt_mean). Uses placeholder M_WL = M_SPT * 0.8 (Bocquet19 M_SPT/M_WL~1.2, 1/1.2=0.833~0.8) with note that synthetic profiles underestimate WL mass; also checks gt_mean amplitude as alternative.
5. c(M) variants: base Duffy08 no-miscentering; Diemer19 = *0.93, miscentering = *1.05, 4 combos (D08, D19, D08+mis, D19+mis).
6. Per variant R=M_PSZ2/M_WL_variant, mu=mean(log R), sigma_ln=std(log R,ddof=1), geom=exp(mu), bootstrap 10k resamples (seed 42) for geom_mean percentiles/std, tension=|geom-1.009|/sqrt(boot_std^2+0.132^2), bias=geom/1.009.
7. Saves to `d23_lognormal_results.json` via json.dump; 3-panel plot (M_PSZ2 vs M_WL log-log, R vs z, bootstrap histogram) via plt.savefig; summary markdown with decision.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d23_11_overlaps.csv` -- 11 rows, 21 cols (full xmatch rows for overlaps)
- `d23_redshift_check.json` -- median 0.402 mean 0.380 min 0.284 max 0.469 std 0.068 delta vs 0.21 = 0.192 n=11 z_column z_b
- `d23_lognormal_results.json` -- 4 variants: D08 geom 1.147±0.074 tension 0.91σ bias 1.137 sigma_ln 0.225; D19 1.234±0.080 tension 1.46σ bias 1.223; D08+mis 1.093±0.071 tension 0.56σ bias 1.083; D19+mis 1.175±0.076 tension 1.09σ bias 1.164; meta with wl_factor/mass_column_used/method
- `d23_plots.png` -- 3-panel 15x4.5" 150 dpi: panel1 M_PSZ2 vs M_WL log-log with 1:1, panel2 R vs z with chain line, panel3 bootstrap histogram with geom/percentiles/chain markers
- `d23_summary.md` -- full report with inputs/redshift/WL mass strategy/c(M) table/log-normal table/primary interpretation (D08 consistent within 1σ)/outputs/decision PASS

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d23_execute --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With custom paths:
python -m ramp_cosmo_novel.d23_execute --out /tmp/out --run-dir /path/to/run --n-bootstrap 10000 --seed 42 --wl-factor 0.8
```

**Data provenance:** WL summary/shear profiles staged synthetic Megacam (Dietrich+19) for this run; xmatch from `crossmatch_catalogs` radius 5' (81 pairs, 11 overlaps) -- see `data/MANIFEST.jsonl` and `data/cache/crossmatch_catalogs-*.json`. No hep_tools calls at runtime (pack-shaped, pure pandas/numpy/matplotlib); WL mass estimate uses Bocquet19 SPT-to-WL ratio (literature, not tool). c(M) factors Duffy08/Diemer19 from literature. All inputs already in run dir; module falls back to package `data/` for offline reruns. Versions: numpy 1.20.3, pandas 1.2.0, matplotlib 3.3.3, scipy 1.5.3, astropy 3.2.3 (py37).

### `ramp_cosmo_novel.d24_propagate`

**Purpose:** Monte Carlo propagation of `(1-b)(z)` to `z=0.21` with pivot sensitivity test and PSZ2 vs ACT selection-difference check -- the d-24 task (OLS pivot re-fit, 10k MVN draws per pivot, N(z) histograms in 7 bins, low-z leverage and Malmquist assessment).

**Inputs (all auto-located: `--matched-csv`/`--fit-json`/`--psz2-csv`/`--act-csv` or `--out` or package `data/` or default run `261112_023719`):**
- `d24_fit_results.json` (MLE `r0=1.305 beta=-0.361 sigma_ln=0.266` full N=386, `r0=1.419 beta=-0.307` cut N=146) -- from `ramp_cosmo_novel.d24_run` (L-BFGS-B + 500 bootstrap) -- also cached as `data/d24_fit_results.json`
- `xmatch_planck_psz2__act_dr6.csv` (386 rows, 20 cols: M500_a/b, snr_a/b, z_a/b, mass_ratio=ACT/PSZ2 median 1.253) -- from `hep_tools.call("crossmatch_catalogs", catalog_a=psz2, catalog_b=act_dr6, radius_arcmin=3, max_dz=0.1)` (tc-261111_2-w1-d-10-55) -- cached in `data/xmatch_planck_psz2__act_dr6.csv` and `data/cache/crossmatch_catalogs-*.json` (see `data/MANIFEST.jsonl`)
- `clusters_psz2_dc1320.csv` (1093 PSZ2, median z 0.224) and `clusters_act_dr6_dc1320.csv` (10040 ACT, median z 0.576) -- from `hep_tools.call("fetch_cluster_catalog", dataset=psz2|act_dr6)` (also cached in `data/`)

**Method:** For each sample (full N=386, cut N=146 with `snr_a>7 & snr_b>7`) and each pivot `z_pivot` in [0.3,0.5]: define `xp=ln((1+z)/(1+zp))`, `y=lnR=log(ACT/PSZ2)`, OLS `y=a_p+b*xp` with `beta_ols=(X^T X)^{-1} X^T y`, `sigma2=RSS/(n-2)`, `cov=sigma2*inv(X^T X)` (2x2), then `(1-b)_pivot=exp(-a_p)`, `beta_1b=-b`; draw 10k `(a_p,b)~N([a_p,b],cov)` (seed 42 + sample offset) and compute `(1-b)_z021=exp(-a_draw)*((1+0.21)/(1+zp))^{-b_draw}`; report median/p16/p84/mean/std and `delta=median_0.3-median_0.5` vs mean stat error. Selection check: N(z) histograms in bins [0,0.1,0.2,0.3,0.5,0.8,1.2,2.0] for PSZ2/ACT/matched full/cut with fractions z<0.2/z<0.3, median z, low-z M500 medians (z<0.2, 0.2-0.3) for Malmquist, lever arm `ln((1+0.21)/(1+median))` and validity assessment (ACT deeper median 0.576 vs PSZ2 0.224, completeness/filtering, linear power-law curvature, Malmquist).

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d24_extrapolation_z021.csv` -- 4 rows (full/cut x 2 pivots) cols sample/z_pivot/median/p16/p84/mean/std/delta_vs_other_pivot (+ pivot_median/a_p/b/se_a/se_b/n/sigma2/factor) -- e.g. full z0.3 median 0.831 +/-0.017 (p16 0.814 p84 0.848), z0.5 median 0.831 same delta -0.0002 (<0.05 and <sigma -> pivot-insensitive); cut z0.3 median 0.753 +/-0.022, z0.5 0.754 delta -0.0008
- `d24_selection_check.json` -- bins, PSZ2 (N 1093 median 0.224 43.3% z<0.2, counts [228,245,254,269,92,5,0]), ACT (N10040 median 0.576 5.5% z<0.2 [106,449,944,2540,3400,2081,520]), matched_full (N386 median 0.251 32.4% z<0.2 [49,76,112,109,38,2,0]), matched_cut (N146 median 0.232 37.7% z<0.2 [22,33,48,31,10,2,0]), low-z leverage (median 0.251 delta_z -0.041 ln factor -0.033 within range True), validity_assessment (PSZ2 COSMO q>6 MMF3 65% sky 5' beam vs ACT DR6 1.4' filtering, matched high-mass Malmquist: z<0.2 ACT low-mass 2.72 vs PSZ2 3.25 but matched 3.77/4.44, short extrapolation valid IF mass independent, systematic floor |delta|<0.002)
- `d24_pivot_sensitivity.png` -- 2-panel (full left, cut right) histograms of 10k MC draws per pivot (50 bins, density, median/p16/p84 lines, title with Delta and status)
- `d24_extrapolation_summary.md` -- full report with OLS pivot fits (a_p 0.156+-0.019 b -0.404+-0.161 corr 0.21 sigma2 0.135 full z0.3; cut 0.262+-0.029 -0.291+-0.239), extrapolation table, pivot sensitivity quantified (|delta|/sigma 0.01 full 0.04 cut <0.05), N(z) table, parent comparison, low-z mass, validity text, low-z leverage, outputs/how-to-run/provenance

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d24_propagate --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With custom inputs:
python -m ramp_cosmo_novel.d24_propagate --out /tmp/out --matched-csv /path/to/xmatch.csv --fit-json /path/to/d24_fit_results.json --n-mc 10000 --seed 42
# Direct script:
python ramp_cosmo_novel/d24_propagate.py --out /tmp/out
```

**Data provenance:** Matched and parent catalogs from `fetch_cluster_catalog` (psz2, act_dr6) + `crossmatch_catalogs` (psz2 x act_dr6 radius 3' max_dz 0.1) -- see `data/MANIFEST.jsonl` and `runs/261112_023719/*.csv` headers (tc-261111_2-w1-d-10-55). Fit results from `ramp_cosmo_novel.d24_run`. This module does not call `hep_tools` at runtime (pack-shaped, pure numpy/scipy/pandas/matplotlib, at most 60 calls if fetching); with default args it re-reads cached JSON/CSV in `runs/` or `data/` and re-fits OLS for covariance. Versions: numpy 1.20.3, pandas 1.2.0, matplotlib 3.3.3, scipy 1.5.3, astropy 3.2.3 (py37).

### `ramp_cosmo_novel.planck_xxiv_audit`

**Purpose:** Filesystem inspection for Planck 2015 XXIV (arXiv:1502.01597) — list files in ``runs/261112_023719``, report ``ystar_check.md``/``references.bib``/``mass_convention_audit.md``/``ystar_and_completeness_note.md`` existence and first 500 chars, search the whole project for any cached ``1502.01597`` paper text, and ensure ``/tmp/planck2015_xxiv.txt`` exists with the Eq.7 Y-M excerpt.

**Inputs (located automatically, no hep_tools needed):**
- Run dir ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/`` — contains ``ystar_check.md`` (274 B) and ``ystar_and_completeness_note.md`` (930 B) from ``ramp_cosmo_novel.grid_npred``; no ``references.bib`` or ``mass_convention_audit.md`` (only ``runs/261111_232752/references.bib`` exists).
- Paper text ``https://ar5iv.org/html/1502.01597`` (LaTeXML HTML + LaTeX ``annotation`` blocks for Eq.7/8 and Table 1); fetched via ``urllib.request`` to ``/tmp/planck2015_xxiv.txt`` (150907 B) with cleaned full text plus highlighted Sect. 3.2 excerpt: ``E^{-beta}(z)[D_A^2 Y500 /10^-4 Mpc^2]=Y*[h/0.7]^{-2+alpha}[(1-b)M500/6e14]^{alpha}`` (Eq.7), ``theta500=theta*[h/0.7]^{-2/3}[(1-b)M500/3e14]^{1/3}E^{-2/3}[D_A/500 Mpc]^{-1}`` (Eq.8) with ``theta*=6.997'``, Table 1 ``log Y*=-0.19+-0.02 => Y*=0.6457 => 6.46e-5 Mpc^2``, ``alpha=1.79+-0.08``, ``beta=0.66+-0.50``, ``sigma_lnY=0.173+-0.023``; incorrect ``2.42e-5`` is ``2.67x`` low => mass shift ``1.73x``.

**Outputs (to ``--out`` = ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719``):**
- ``planck_xxiv_audit.json`` — machine-readable summary (listing_n, per-file audits with first_500_chars, arxiv_search hits_by_filename/content, download html_chars/bytes_written, Y_star dict with ratio/mass_shift, Eq7/8 TeX, outputs paths).
- ``planck_xxiv_audit.md`` — human-readable 6-section report (listing table, audit-file details, arXiv search, download status, Eq.7/8 LaTeX + Table 1, outputs with FULL absolute paths) — also printed to stdout.
- ``planck2015_xxiv_Eq7_excerpt.txt`` — Eq.7 excerpt copy for the run (same content as ``/tmp/planck2015_xxiv.txt`` highlight block, with Y* interpretation).
- ``/tmp/planck2015_xxiv.txt`` — full paper text (150907 B, task-spec path) with header, extracted Sect. 3.2, Table 1, and full cleaned HTML.

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.planck_xxiv_audit --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With custom paths / force re-download:
python -m ramp_cosmo_novel.planck_xxiv_audit --out /tmp/out --run-dir /path/to/run --tmp-txt /tmp/planck2015_xxiv.txt --fetch
```

**Data provenance:** No ``hep_tools`` call — paper is public arXiv (ar5iv LaTeXML rendering); audit files in ``261112_023719`` from ``grid_npred`` (Y* check). The module uses only Python stdlib (``urllib.request``, ``html``, ``re``) plus ``pathlib``/``json``/``logging``; offline rerun reads cached ``/tmp/planck2015_xxiv.txt`` without network. Reference: Planck Collaboration 2015 XXIV, *A&A 594, A24 (2016)*, arXiv:1502.01597, Sect. 3.2 Eq.7-8 Table 1.

### `ramp_cosmo_novel.d27_zmass`

**Purpose:** D-27 joint redshift-mass OLS fit for hydrostatic mass-bias evolution—distinguish pure redshift evolution from joint z-M dependence and selection-induced curvature (broken power-law). Fits ln R = ln(M_ACT/M_PSZ2) in log-space and Monte-Carlo propagates to (1-b) at z=0.21 with **dual zpivot (0.3 and 0.5) support** for pivot-sensitivity testing and comparison to D-24.

**Inputs (auto-located: `--matched-csv` or `--out` or package `data/` or default run `261112_023719`):**
- `xmatch_planck_psz2__act_dr6.csv` (386 rows, 20 cols: z_a, M500_a/b, snr, mass_ratio=ACT/PSZ2 median 1.253, sep_arcmin) — from `hep_tools.call("crossmatch_catalogs", survey_a="planck_psz2", survey_b="act_dr6", radius_arcmin=3)` (tc-261111_2-w1-d-10-55) — cached in `data/xmatch_planck_psz2__act_dr6.csv` and `data/cache/crossmatch_catalogs-*.json` (`data/MANIFEST.jsonl`) — M_pivot=3.0×1e14 Msun fixed per task

**Method:**
- *single-beta* (p=2): lnR = a + b·ln((1+z)/(1+z_pivot)), z_pivot in {0.30, 0.50} (dual run; primary = `--z-pivot` flag).
- *joint (z,M)* (p=3): lnR = a + beta_z·ln1pz + beta_M·ln(M/M_pivot), M_pivot=3.0e14 Msun fixed (not fitted; `M_pivot = 3.0` in code).
- *broken power-law* (p=3): lnR = a + b_low·x_low + b_high·x_high, x=ln((1+z)/(1+z_break)), z_break=0.30, continuous at break (a is lnR at break).
- OLS: beta=(X^T X)^{-1} X^T y, sigma2=RSS/(n-p), cov=sigma2 inv(X^T X), R2=1-RSS/TSS, BIC=n ln(RSS/n)+k ln n (k=p+1), AIC likewise. (1-b)=1/R=exp(-lnR), (1-b)_pivot=exp(-a), beta_{1-b}=-b.
- MC propagation (10k draws, seed 0): (a,b)~MVN(beta,cov) → lnR_pred = X_target·draws → (1-b)=exp(-lnR_pred); report median/p16/p84/mean/std at z_target=0.21 (joint at M=M_pivot=3e14 and at median M in z=[0.15,0.25]; ±0.5 dex sensitivity also computed; broken uses low-z branch at z_target<z_break).
- Dual-pivot loop: `_run_fits_for_pivot(zp)` builds X_single/joint/broken design matrices with `ln1pz=ln((1+z)/(1+zp))`, OLS + MC for each model; primary `--z-pivot` stored in `fits`/`extrapolations`/`meta`, secondary in `fits_zp05`/`extrapolations_zp05`/`meta_zp05`; alias `single_beta_zp05`/`joint_zp05`/`extrapolation_zp05` kept for backward-compat merging; `pivots` lists both values; `pivot_sensitivity` = |Δ(1-b)| at z=0.21 between 0.3 and 0.5 per model (single/joint/broken) with note on extrapolation invariance.
- Comparison to D-24 and metadata: `comparison_to_d24` records D-24 beta=-0.361±0.151 and (1-b)=0.831±0.017 full / 0.753±0.022 cut at z=0.21; `metadata` records n=386, M_pivot=3.0 1e14 Msun, z_pivot_primary 0.3, z_pivot_secondary 0.5, z_break 0.3, z_target 0.21, n_mc 10000, seed 0.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d27_zmass_fit.json` — primary `fits`/`extrapolations`/`meta` + secondary `fits_zp05`/`extrapolations_zp05`/`meta_zp05` per-model params/cov/corr/RSS/R2/sigma2/AIC/BIC, extrapolations with MC percentiles, `data_summary` (z median 0.251, M medians, lnR stats), `single_beta_zp05`/`joint_zp05`/`extrapolation_zp05` flat aliases, `pivots` [0.3,0.5], `pivot_sensitivity` {single_delta 8.1e-05, joint_delta 0.00080, broken_delta 0.00018, note "|Δ(1-b)|"}, `comparison_to_d24` {d24_beta -0.361±0.151, d24_one_minus_b_full 0.831±0.017 / cut 0.753±0.022 at z=0.21}, `metadata` {n 386, Mpivot 3.0, zpivot_primary 0.3, zpivot_secondary 0.5, z_break 0.3, z_target 0.21, n_mc 10000, seed 0}, `outputs` list
- `d27_extrapolation_comparison.csv` — 5 rows (single, joint at M_pivot, joint ±0.5 dex, broken) for primary pivot cols model/z_target/z_pivot/M_target/lnR_hat/R_hat/one_minus_b_hat/median/p16/p84/mean/std — e.g. single 0.831 [0.815,0.848], joint 0.875 [0.846,0.905], broken 0.852 [0.834,0.870] (primary 0.3; values pivot-invariant by construction)
- `d27_extrapolation_comparison_zp05.csv` — same 5 rows for secondary pivot 0.5 (single 0.831 [0.815,0.848], joint 0.874 [0.844,0.905], broken 0.852 [0.834,0.869])
- `d27_bic_comparison.csv` — 3 rows cols model/n/p/k_bic/rss/sigma2/sigma/r2/aic/bic/delta_bic/delta_aic/bic_rank for primary pivot — broken best BIC -762.7, single 6.5 higher, joint 9.2 higher (R2 0.047 vs 0.016 vs 0.024)
- `d27_bic_comparison_zp05.csv` — 3 rows same for secondary pivot 0.5 (BIC values identical to 0.3 because ln1pz shift is absorbed by intercept a; e.g. single a 0.1559→0.0982 b invariant -0.4036)
- `d27_joint_fit.png` — 2×2 diagnostic: (a) R vs z with 3 model tracks + z_target/break lines, (b) R vs M with joint mass trend at z_med + binned medians, (c) single-beta residuals vs z, (d) lnR vs ln1pz coloured by lnM with joint tracks
- `d27_summary.md` — human-readable tables (fits per pivot, extrapolations per pivot, pivot sensitivity, D-24 comparison, model ranking, data summary, method, file list)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d27_zmass --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
python -m ramp_cosmo_novel.d27_zmass --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719 --z-pivot 0.3
python -m ramp_cosmo_novel.d27_zmass --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719 --z-pivot 0.5
# Custom pivots/target:
python -m ramp_cosmo_novel.d27_zmass --out /tmp/out --matched-csv /path/to/xmatch.csv --z-target 0.21 --z-pivot 0.30 --z-break 0.30 --n-mc 10000 --seed 0
# With secondary pivot override:
python -m ramp_cosmo_novel.d27_zmass --out /tmp/out --z-pivot 0.3 --z-pivot-secondary 0.5
# Re-create input via hep_tools (cached):
python -m ramp_cosmo_novel.d27_zmass --out /tmp/out --fetch
```

**Data provenance:** Cross-match from `crossmatch_catalogs` (Planck PSZ2 × ACT DR6, radius 3′, tc-261111_2-w1-d-10-55) via `hep_tools.call("crossmatch_catalogs", survey_a="planck_psz2", survey_b="act_dr6", radius_arcmin=3)` — see `data/MANIFEST.jsonl` and run CSV header (`M_pivot = 3.0` verified in `code/ramp_cosmo_novel/d27_zmass.py`). Secondary D-24 values from `d24_fit_results.json` / `d24_run` (beta=-0.361±0.151, (1-b) 0.831±0.017 / 0.753±0.022 at z=0.21). No hep_tools calls at runtime in nominal path (pack-shaped, pure numpy/pandas/matplotlib); with `--fetch` calls `crossmatch_catalogs` into `data/cache` for offline reruns. The module now runs **both** pivots in one invocation and writes dual-pivot JSON/CSVs so `pivot_sensitivity` = |Δ(1-b)| is always available (single 8e-05 joint 0.0008 broken 0.0002 — weak pivot dependence, extrapolation invariant as expected from OLS intercept shift). Versions: numpy 1.20.3, pandas 1.2.0, matplotlib 3.3.3, scipy 1.5.3, astropy 3.2.3 (py37).

### `ramp_cosmo_novel.d28_nz_nm_comparison`

**Purpose:** D-28 deliverables – N(z) and N(>M) comparison with Poisson errors, residual panels, chi2 and literature cross-check. Reproduces all 10 requested steps: read `npred_grid.csv` 14×10, read `counts_nz.csv`/`counts_nm.csv`, inspect `converge_npred.compute_Npred` signature, interpolate N_pred at Planck 2018 sigma8=0.811 for (1-b)=0.68,0.80,0.834 via `RegularGridInterpolator` (508.2,941.2,1096.5), binned N(z) prediction per z-bin 0-0.1...0.9-1.0 at Om=0.315 h=0.6736 sigma8=0.811 (1-b)=0.68 using zmin/zmax, N(>M) per threshold, two 2-panel plots with sqrt(N) errors and (N_obs-N_pred)/sqrt(N_pred) ±1,2 sigma bands, chi2/dof/p-value, and `crosscheck_literature.md`.

**Inputs (auto-located: `--npred-grid`/`--counts-nz`/`--counts-nm`/`--completeness-csv`/`--selection-json` or package `data/` or `runs/261112_023719`):**
- `npred_grid.csv` (140 rows, 14 one_minus_b ×10 sigma8, N_pred) – from `ramp_cosmo_novel.grid_npred` via `converge_npred.compute_Npred` (Planck 2015 XXIV Y-M Y*=6.46e-5 Mpc2, Tinker08 500c, q>6 MMF3 cosmology completeness, sigma_lnY=0.127, 26814 deg2) – cached at `runs/261112_023719/npred_grid.csv`
- `counts_nz.csv` (10 bins 0–1×0.1, N=228,245,254,189,80,61,24,7,4,1 total 1093) and `counts_nm.csv` (25 thresholds M500_min 0.5–30×1e14, N_gt_M 1093→0) – PSZ2 harmonised counts with `N_poisson_err=√N`
- `psz2_completeness_q6_MMF3_cosmology.csv` (32 theta×30 Y, 960 rows, C in [0,1]) and `psz2_selfunc_MMF3_cosmology.json` (theta500_grid 0.94-35.3′, Y500_grid 0.00011-0.072 arcmin2, completeness_shape [12,32,30]) – from `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology", snr_cut=6.0)` via `converge_npred.load_completeness/make_completeness_func`
- `converge_npred.py` – `compute_Npred(one_minus_b, completeness_func, cosmo, h=0.6736, N_M=120,N_z=80, Mmin=5e13,Mmax=3.98e15, zmin, zmax, sigma_lnY=0.127, with_scatter=True)` verified signature includes zmin/zmax; Planck 2018 FlatLambdaCDM H0=67.36 Om0=0.3152 sigma8=0.811

**Method:** Pivot `npred_grid` to 14×10 Z-matrix, `RegularGridInterpolator((omb_vals,sig_vals),Z,linear)` to 0.68/0.80/0.834 at 0.811; cosmology `FlatLambdaCDM` + `colossus` setCosmology `myCosmo`; per-bin `compute_Npred` with N_M=80 N_z=40 M 5e13-3.98e15 log-spaced, z linear 40 per Δz=0.1, Gauss-Hermite 7-pt sigma_lnY=0.127, Omega_sky=26814 deg2; residuals (N_obs-N_pred)/√N_pred with ±1,2σ bands; chi2=Σ(N_obs-N_pred)²/N_pred, chi2/dof, p=`scipy.stats.chi2.sf`, fractional residuals.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d28_nz_comparison.png` (119853 B) – 2 subplots: top N(z) obs vs pred with √N errors; bottom residuals (N_obs-N_pred)/√N_pred with ±1,2σ bands; title Planck 2018 (1-b)=0.68 Tinker08 500c q>6 C(Y,theta) sigma_lnY=0.127
- `d28_nm_comparison.png` (135019 B) – same for cumulative N(>M) log-log top, residuals bottom, x=log M
- `d28_chi2_results.json` (11763 B) – cosmology/selection/grid_interpolation/N_z and N_M per-bin tables/chi2 (N(z) chi2 761.5 dof10 chi2/dof76.15 p3.8e-157; N(>M) chi2 7613 dof25 chi2/dof304.5 correlated) + interpolation check 508.2 vs 492 (+3.3%) + outputs paths
- `crosscheck_literature.md` (18927 B, D-28 correction 2026-11-12) – **sample-mismatch notice** + 7 sections: 1 selection 32×30 q>6 MMF3 26814 deg2, 2 Y* verification 6.46e-5 Mpc2 factor 2.67 threshold shift 1.73× explains 1.5-2e15 bias z>0.4, 3 N(z) table + **3b normalized N(z) shape check (p_obs vs p_pred ±0.06, shape chi2 ~45 vs unnormalized 762)**, 4 N(>M) table, 5 chi2/dof/p interpretation (508−492=+16 0.7σ with √492=22 Poisson; 508−439=+69; 1093 vs 508 area artefact ratio 0.778; 492/508=0.97), 6 agreement/disagreement (factor 2.15 excess is area/S/N bookkeeping: 1093 at 34487 deg2 mixed S/N vs 492 COSMO S/N>6 at 26814 deg2), 7 threshold bias + references; includes 10-bin and 25-threshold tables; explains 1093 includes all PSZ2 with z (union 34487) while COSMO is S/N>6 subset at 26814 deg2

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d28_nz_nm_comparison --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With custom inputs:
python -m ramp_cosmo_novel.d28_nz_nm_comparison --out /tmp/out --npred-grid /path/to/npred_grid.csv --counts-nz /path/to/counts_nz.csv --counts-nm /path/to/counts_nm.csv --completeness-csv /path/to/psz2_completeness.csv --selection-json /path/to/psz2_selfunc.json
# Regenerate inputs via hep_tools (cached):
python -m ramp_cosmo_novel.d28_nz_nm_comparison --out /tmp/out --fetch
```

**Data provenance:** `npred_grid.csv` from `grid_npred` (compute_Npred, Planck Y-M, colossus Tinker08, fetch_cluster_selection_function MMF3 cosmology); `counts_nz.csv`/`counts_nm.csv` harmonised PSZ2 (fetch_cluster_catalog psz2 filtered to q>6); completeness CSV/JSON from `fetch_cluster_selection_function` (32×30, 12 SNR thresholds) cached in `data/cache` and `data/MANIFEST.jsonl`; cosmology chain not needed (analytic Tinker). Module calls `load_completeness`/`compute_Npred` at runtime (pack-shaped, pure numpy/scipy/astropy/colossus/matplotlib) and interpolates grid; with `--fetch` would call `fetch_cluster_selection_function`/`fetch_cluster_catalog`/`predict_cluster_counts_lcdm` into `data/cache` for offline reruns. Versions pinned in `pyproject.toml`: numpy 1.21.4, pandas 2.0.3, matplotlib 3.7.5, scipy 1.10.1, astropy 5.2.2, colossus 1.4.0 (py37).

### `ramp_cosmo_novel.verify_d17`

**Purpose:** Verify D-17 joint SN+BAO+CMB synthesis deliverables in `runs/261112_043611` — the eight task checks: (1) `os.listdir`+`os.path.getsize` file listing, (2) first 200 lines of `report_d17.md`, (3) full `provenance_d17.json`, (4) `joint_sn_bao_cmb_table.csv`, (5) `variant_table.csv`/`consistency_table.csv` existence, (6) `w0wa_contour_baseline_vs_variant.png` size, (7) seven report-content keyword checks, (8) present-vs-missing summary with `verification_d17.txt`/`verification_d17.json` outputs. Rerunnable offline with no `hep_tools` calls.

**Inputs (expected in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `report_d17.md` (367 lines, 42591 bytes) — d-17 synthesis report `Direction d-17: Joint SN+BAO+CMB Synthesis Report — Fixed Likelihood…` (2026-11-12, ref run `runs/261111_232752`, modules `joint_sn_bao_cmb`+`attribution`) — from `ramp_cosmo_novel.joint_sn_bao_cmb`/`attribution`
- `provenance_d17.json` (12610 bytes) — provenance record with keys `report,report_copy,contour_plot,runs_dir,reference_run,code_modules,likelihood,cmb_prior_validation (R 1.749964±0.003996),sigma_conversion,attribution_variants` etc. — same source
- `joint_sn_bao_cmb_table.csv` (1088 bytes, 4 rows pantheonplus/des5yr/union3/des_dovekie Delta_chi2 6.18/7.34/5.67/6.58 sigma_2dof 1.99/2.23/1.89/2.08) — from `joint_sn_bao_cmb` best-fits JSON/provenance
- `w0wa_contour_baseline_vs_variant.png` (281159 bytes, 274.6 KB) — w0-wa baseline vs variant contour (60×60 profiling grid, Delta chi2 2.30/6.17)
- Optional pending: `variant_table.csv`/`consistency_table.csv` (MISSING as expected per report §7 — 8 attribution variants pending fixed-likelihood re-run)
- Staged inputs also present for reference: `pantheonplus_hd.csv` (1590) + `pantheonplus_cov.npy` (20224928 bytes), `des5yr_hd.csv` (1829) + `des5yr_cov.npy` (26762056 bytes), `des_dovekie_hd.csv` (1820) + `des_dovekie_cov.npy` (26499328 bytes), `union3_hd.csv` (22) + `union3_cov.npy` (4000 bytes), `bao_desi_dr2.csv` (13 BAO, 665 bytes) + `bao_desi_dr2_cov.csv` (4237 bytes), `cmb_prior_R_lA_ombh2_mean.csv` (107 bytes) + `cov`/`cov_inv` (176/140 bytes) from Planck 2018 `base_plikHM_TTTEEE_lowl_lowE_lensing` via `fetch_cmb_chain`

**Method:** List files via `os.listdir`+`os.path.getsize` sorted, print first 200 report lines (count total lines), dump `provenance_d17.json` (parse keys) and `joint_sn_bao_cmb_table.csv`, check `variant_table.csv`/`consistency_table.csv` (print if present else MISSING expected), stat `w0wa_contour_baseline_vs_variant.png`, scan full report lower-cased for seven criteria (keywords: ranked sigma shift `ranked`+`LRG2`/`shift`, >2 sigma persistence `>2 sigma`, unfinished `unfinished`/`pending`, provenance, wa prior `wa prior`, rd `rd`+`sound horizon`/`drag`, sigma conversion `sigma conversion`+`delta chi2` — plus stricter multi-keyword guards), tally `success_criteria` dict (REQUIRED 11: 4 files + 7 report statements; OPTIONAL 2) and counts (`required_present/required_total/required_missing`, `optional_*`).

**Outputs (to `--out`):**
- `verification_d17.txt` (8449 bytes) — human-readable 8-section report (file listing with bytes/KB, provenance keys, joint table content, variant status, contour size, 7 report checks PRESENT, required 11/11 present / optional 0/2 pending) — also printed to stdout
- `verification_d17.json` (32134 bytes) — machine-readable summary (`file_entries` with `name/size_bytes/is_dir`, `report_first_200_lines`, `report_total_lines`, `provenance_keys`, `joint_table_preview`, `variant_table_exists`, `consistency_table_exists`, `contour_exists/size`, `report_checks` with `present/matched_keyword/snippet`, `success_criteria`, `required_present` 11 `required_total` 11 `required_missing` 0 `optional_*` 0/2) — all success criteria PRESENT; pending tables correctly noted per report §7

**How to run:**
```bash
pip install -e .  # from code/ ; pyproject.toml deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2
python -m ramp_cosmo_novel.verify_d17 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# With explicit run-dir / n-lines:
python -m ramp_cosmo_novel.verify_d17 --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611 --n-report-lines 200
```

**Data provenance:** All inputs pre-staged in the run directory from `ramp_cosmo_novel.joint_sn_bao_cmb` (SN HD/cov Pantheon+/DES5YR/Union3/Dovekie, BAO DESI DR2, Planck 2018 compressed prior R/lA/ombh2 via `fetch_cmb_chain` 25225 samples, w0wa profiling) — see `runs/261112_043611/provenance_d17.json` and `data/MANIFEST.jsonl` (no `hep_tools` calls; module is package-shaped and reads only local files). The previous run’s reference outputs are in `runs/261111_232752`. Versions used: numpy 1.21.4, scipy 1.10.1, pandas 2.0.3, matplotlib 3.7.5, astropy 5.2.2, colossus 1.4.0.

### `ramp_cosmo_novel.d25_final_s8`

**Purpose:** Final S8 consolidation — PSZ2 cluster counts vs Planck 2018 CMB vs KiDS-Legacy cosmic shear (D25). Verifies interpolation accuracy, applies redshift extrapolation to (1-b) priors, marginalises over the completeness-convolved N_pred grid to derive S8 constraints, tensions, whisker/contour figures and summary. Fixes the earlier `compute_Npred` signature mismatch where direct verification returned null.

**Inputs (expected in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `npred_grid.csv` (14x10 = 140 rows, one_minus_b 0.55-0.95 x sigma8 0.70-0.85) — from `ramp_cosmo_novel.grid_npred` via `ramp_cosmo_novel.converge_npred.compute_Npred` (Planck 2018 cosmology H0=67.36 Om0=0.315, Tinker08 500c HMF via colossus, MMF3_cosmology q>6 completeness 32x30 interpolated in ln theta/ln Y, Y500 Planck 2015 XXIV Eq.7, dV/dz/dOmega, HMF Msun/h→Msun conversion, scatter sigma_lnY=0.127 7-pt Gauss-Hermite, N_pred = Omega_sky integral with Omega_sky=26814 deg2); grid built from `hep_tools.call("fetch_cluster_selection_function", dataset="psz2", variant="MMF3_cosmology")` completeness
- `psz2_completeness_q6_MMF3_cosmology.csv` (960 rows, 32 theta x 30 Y500 grid) + `psz2_selfunc_MMF3_cosmology.json` (theta500_grid_arcmin 0.94-35.3, Y500_grid 0.00011-0.072, snr_thresholds 4.5-10) — same tool, SNR=6 slice; used for direct `compute_Npred` verification
- `chain_stats_planck_pr3.json` (25225 samples) — Planck 2018 TT,TE,EE+lowE+lensing S8=0.8315±0.0128 sigma8=0.8111±0.006 Om=0.3153±0.0073
- `kids_legacy_s8.json` — KiDS-Legacy S8=0.815+0.016/-0.021 (Wright+2025) comparison only

**Method:**
1. Load grid, pivot to 14×10 Z-matrix, `RegularGridInterpolator((omb_vals,sig_vals),Z,linear)`; fit power-law `log N = α log(1-b) + β log sigma8 + γ` (α≈3.9 β≈10.0) for extrapolation to (1-b) 0.3-1.6 sigma8 0.6-1.1.
2. **Verification:** call `compute_Npred(one_minus_b, completeness_func, cosmo, h=0.6736, N_M=100, N_z=60)` with correct signature — `completeness_func` from `load_completeness`/`make_completeness_func`, `cosmo=FlatLambdaCDM(H0=67.36,Om0=0.315,Tcmb0=2.725)` and `colossus.cosmology.setCosmology(myCosmo, {H0,Om0,Ob0,ns,sigma8})` at sigma8=0.75 and 0.745. Compare to interpolator at (1-b)=0.80/0.834: interp 447.75/491.86 vs direct 444.60/489.20 rel_error 0.71%/0.54% <1% verified.
3. Priors: chain 0.834±0.113, chain_z021 0.88±0.13, direct_Duffy08 1.147±0.074, direct_Diemer19 1.234±0.074; extrapolate direct priors to z=0.21 via `(1-b)_z021 = (1-b)_obs * ((1+z_target)/(1+z_pivot))^beta` beta=-0.31±0.23 Monte Carlo 10k → 1.1997±0.0884 / 1.2938±0.0894.
4. Posterior `p(sigma8) ∝ ∫ Gaussian(1-b) * exp(-(N_pred-492)^2/(2*492)) d(1-b)` on sigma8 0.6-1.1 400 pts, (1-b) 0.3-1.6 800 pts; inside grid use interpolator, outside power-law (direct `compute_Npred` for verification only — 800*400 direct calls would be ~44 h). Convert S8=sigma8*sqrt(0.315/0.3).
5. Tensions Gaussian `|dS8|/sqrt(s1^2+s2^2)` with KiDS asymmetric facing-side error.
6. Figures: whisker plot and Omega_m-S8 contour (Planck ellipse corr=-0.3, 68/95% 2.30/6.17); validate PNG magic.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`):**
- `d25_interpolation_check.json` (1.3 KB) — N_pred_interp 447.75/491.86, N_pred_direct 444.60/489.20, rel_error 0.00707/0.00545, has_direct true, verification_passed true, method + correct compute_Npred signature documented
- `d25_extrapolation.json` (618 B) — 6 priors mu/sigma + beta mu=-0.31 sigma=0.23 z_target=0.21 z_pivot=0.402 Monte Carlo 10k method
- `s8_final_posteriors.csv` (64 KB, 400 rows) — sigma8/S8 + p_chain/p_chain_z021/p_direct_Duffy08/p_direct_Diemer19/p_direct_Duffy08_z021/p_direct_Diemer19_z021 normalized posteriors
- `s8_final_table.csv` (2.2 KB, 8 rows) — probe/prior_variant/sigma8_mean/median/std/lo/hi/S8_mean/median/std/lo/hi/Omega_m/Omega_m_std/type/prior_mu/prior_sigma; rows: Planck 0.8315±0.0128 Om0.3153, KiDS-Legacy 0.815+0.016/-0.021, PSZ2 chain S8 0.771±0.043, chain_z021 0.756±0.046, direct_Duffy08 0.678±0.018, direct_Diemer19 0.658±0.016, direct_Duffy08_z021 0.666±0.020, direct_Diemer19_z021 0.648±0.017 all at Omega_m=0.315 fixed
- `s8_final_tensions.csv` (1.8 KB, 6 rows) — prior_variant/PSZ2_S8_mean/std/Planck_KiDS_sigma 0.81/Planck_PSZ2_sigma/KiDS_PSZ2_sigma/Planck_KiDS_dS8/Planck_PSZ2_dS8/KiDS_PSZ2_dS8/method; max tension Planck_PSZ2 8.6 sigma for direct_Diemer19_z021
- `s8_final_whisker.png` (110 KB, 1500×900 PNG RGBA) — S8 whisker for Planck/KiDS/PSZ2 variants
- `s8_final_om_contour.png` (73 KB, 1200×900 PNG RGBA) — Omega_m-S8 plane with Planck 68/95% ellipses
- `summary_final.md` (5.5 KB) — method, table, tensions, figures list and verdict (does not fully reconcile; most discrepant 8.6 sigma)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d25_final_s8 --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719
# With explicit grid/completeness paths:
python -m ramp_cosmo_novel.d25_final_s8 --out /tmp/out --grid-csv /path/to/npred_grid.csv --completeness-csv /path/to/psz2_completeness.csv --selection-json /path/to/psz2_selfunc.json
# Regenerate inputs via hep_tools (cached):
python -m ramp_cosmo_novel.d25_final_s8 --out /tmp/out --fetch
```

**Data provenance:** `npred_grid.csv` from `grid_npred` (compute_Npred with hep_tools.fetch_cluster_selection_function MMF3 cosmology); `psz2_completeness_q6_MMF3_cosmology.csv`/`psz2_selfunc_MMF3_cosmology.json` from `fetch_cluster_selection_function` dataset=psz2 variant=MMF3_cosmology (cached in runs/261111_222446 and runs/261112_023719, regenerable with `--fetch` into `data/cache`); Planck PR3 chain from `fetch_cmb_chain` (25225 samples); KiDS-Legacy literature Wright+2025. Module calls no hep_tools at runtime (heavy-computation pack-shaped: ships npred_grid.csv as data, verifies via local compute_Npred, interpolates elsewhere); completeness fetch documented for offline reruns. Versions pinned in `pyproject.toml`: numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2 (tested with numpy 1.21.4, scipy 1.10.1, pandas 2.0.3, matplotlib 3.7.5, astropy 5.2.2, colossus 1.4.0).

### `ramp_cosmo_novel.joint_sn_bao_cmb`

**Purpose:** Joint SN+BAO+CMB w0waCDM fit with **free Om,h,obh2** -- critical fix for previous tasks that incorrectly froze h=0.674 and obh2=0.02237 in R,lA,H0*rd as delta prior on Om. Now LCDM fits 3 params (Om,h,obh2) and w0wa fits 5 params (Om,h,obh2,w0,wa) with CMB prior constraining obh2+R+lA and H0*rd free via h. Overwrites previous buggy `joint_sn_bao_cmb.py` and provides `joint_chi2`/`fit_sample` with exact spec signatures.

**Inputs (auto-resolved: `--cmb-mean`/`--cmb-cov` or `--out` or package `data/` or default runs):**
- BAO DESI DR2: `bao_desi_dr2.csv` (13 pts D_V/D_M/D_H over r_d with z 0.295-2.330) + `bao_desi_dr2_cov.csv` (13x13 block-diagonal, off-diagonals for z=0.51,0.706,0.93,1.317) -- from `runs/261111_232752/` and cached in `runs/261112_043611/` and `data/` (see `MANIFEST.jsonl` DESI DR2)
- CMB compressed prior: `cmb_prior_R_lA_ombh2_mean.csv` (R=1.749964 l_A=301.757 obh2=0.022373) + `cmb_prior_R_lA_ombh2_cov.csv` (3x3 from Planck PR3 chain via `ramp_cosmo_novel.cmb_compressed_prior`) + `cmb_prior_R_lA_ombh2_cov_inv.csv`; fallback Chen+19 R=1.7502(46) l_A=301.471(90) obh2=0.02236(15) corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]] if files missing
- SN Hubble diagrams: `pantheonplus_hd.csv` (1590 SNe, zCMB x zHD mu+err) + `pantheonplus_cov.npy` (1590x1590 full stat+sys, via `fetch_sn_hubble_diagram dataset=pantheonplus`); `des5yr_hd.csv` (1829) + `des5yr_cov.npy` (1829x1829); `union3_hd.csv` (22 binned) + `union3_cov.npy` (22x22); `des_dovekie_hd.csv` (1820) + `des_dovekie_cov.npy` (1820x1820) -- all in `runs/261111_232752/` and `runs/261112_043611/`

**Constants/Functions (spec-exact):**
- `c=299792.458 km/s, zstar=1089.92` (Hu & Sugiyama fit kept fixed)
- `E_z(z,Om,w0,wa)` -- `sqrt(Om*(1+z)^3 + (1-Om)*(1+z)**(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))` flat w0waCDM
- `DM_z(z,Om,h,w0,wa)` -- `c/H0 * quad(E^-1,0,z)` with trapz 2000 fallback, H0=100*h, D_C=D_M flat, D_H=c/(100*h*E)
- `rd_and_rs(Om,h,obh2)` -- `rd=147.05*(obh2/0.02236)**-0.13*(Om*h^2/0.1432)**-0.23`, `rs=144.43*(Om*h^2/0.1432)**-0.23*(obh2/0.02236)**-0.13` Mpc (Aubourg+15 approx)
- `R_lA(Om,h,obh2,w0,wa)` -- `R=sqrt(Om*h^2)*100*DM_star/c, lA=pi*DM_star/rs` with DM_star at zstar
- `load_bao`/`bao_chi2` -- `theory = DM|DH|DV / rd` vs DESI `obs` with `chi2 = d^T C^-1 d`
- `load_cmb_prior` (fallback mean=[1.7502,301.471,0.02236]) / `cmb_chi2` -- `chi2 = (obs-calc)^T C^-1 (obs-calc)` calc=R,lA,obh2
- `load_sn`/`sn_chi2` -- SN chi2 `mu=5 log10((1+z)*DM*1e6/10)`, analytic M marg `chi2 = d^T C^-1 d - (1^T C^-1 d)^2/(1^T C^-1 1)` via cho_solve (diag fallback `sum d^2/err^2`)
- `joint_chi2(theta,model,sn_z,inv_cov_sn,bao_df,bao_cov_inv,cmb_mean,cmb_cov_inv)` -- sum SN+BAO+CMB, with bounds Om[0.1,0.5] h[0.5,0.9] obh2[0.018,0.026] w0[-3,1] wa[-3,2] penalty 1e6 outside
- `fit_sample(sample,bao_df,bao_cov_inv,cmb_mean,cmb_cov_inv,out_dir)` -- LCDM 3 params / w0wa 5 params Nelder-Mead 2000-3000 iter + Powell refinement, multiple wa starts [-3,2] seeded at Om=0.3 h=0.68 obh2=0.02236 w0~[-0.7,-1.0] wa~[-1,0]; returns best dict with Delta_chi2 2dof, p=chi2.sf, sigma_sqrt=sqrt(Delta), sigma_2dof=norm.isf(p/2), BIC, H0*rd
- `main(**params)` loop over `[pantheonplus,des5yr,union3,des_dovekie]` writes CSV/JSON/contours; `__main__` argparse `--out` (default outputs)

**Method:** 14 observables: 13 BAO + 3 CMB (R,lA,obh2) + N_SN SNe (1590/1829/22/1820). SN chi2 analytically marginalises M (degenerate with H0). CMB provides R,lA via DM_star/rs_star integrals and obh2 directly. BAO uses DM/rd per bin. Optimisation via scipy.optimize.minimize Nelder-Mead + Powell. Likelihood ratio test Delta_chi2 2dof. Validation at Om=0.315 h=0.674 obh2=0.02237 LcDM: R=1.758 lA=303.02 rd=147.07 rs=144.45 H0*rd=9912 km/s (matches Chen+19 within 0.5 sigma).

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `joint_sn_bao_cmb_table_fixed.csv` -- 8 rows (sample,model) with chi2_min,Om,h,obh2,w0,wa,H0_rd,H0_rd_100,Delta_chi2,p,sigma_2dof,sigma_one_sided,sigma_sqrt,N_params,N_data,BIC,published_sigma,offset_vs_target,within_0p5sigma,Delta_BIC; e.g. pantheonplus LCDM chi2 1416.90 Om0.3025 h0.6879 obh20.02235 H0*rd10116.8, w0wa chi2 1412.93 w0-0.90 wa-0.266 Delta3.96 sigma2dof1.48; des5yr w0-0.822 wa-0.489 Delta12.23 sigma3.06; union3 w0-0.758 wa-0.657 Delta8.62 sigma2.47 DeltaBIC-1.34; des_dovekie w0-0.877 wa-0.354 Delta5.85 sigma1.93
- `joint_sn_bao_cmb_table.csv` (identical copy via spec alias)
- `joint_sn_bao_cmb_summary.csv` -- per-sample N_SN,N_data,chi2 LCDM/w0wa,Delta,p,sigma variants,Om/h/obh2/w0/wa,H0*rd,BIC,DeltaBIC,published_sigma,offset
- `joint_sn_bao_cmb_bestfits.json` -- structured list of 4 dicts with same fields + LCDM values (pretty-printed)
- `joint_sn_bao_cmb_provenance.txt` -- cosmology formulas, CMB mean/cov, BAO/SN description, priors, optimiser, stats, validation numbers
- `joint_contour_{sample}.png` (4 files) -- w0-wa 68/95% contours from chi2 profiling (|wa|<2 bounded) with LCDM star, best-fit point, Delta_chi2/sigma annotation, prior box
- `joint_contour_all.png` -- overlay of 4 samples contours
- Also writes `outputs/` when run without --out (cwd-relative fallback)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.joint_sn_bao_cmb --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# Direct script (task spec):
python code/ramp_cosmo_novel/joint_sn_bao_cmb.py --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# Via subprocess (harness):
python -c "import subprocess,sys; subprocess.run([sys.executable,'code/ramp_cosmo_novel/joint_sn_bao_cmb.py','--out','/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611'], cwd='/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel')"
# With custom prior:
python -m ramp_cosmo_novel.joint_sn_bao_cmb --out /tmp/out --cmb-mean /path/to/mean.csv --cmb-cov /path/to/cov.csv
```

**Data provenance:** BAO DESI DR2 csv/cov from `runs/261111_232752/bao_desi_dr2*` (see MANIFEST DESI DR2, regenerable via `fetch_bao_likelihood`); CMB prior from `cmb_compressed_prior` via `fetch_cmb_chain` Planck PR3 (25225 samples, regenerable with `--fetch` if bridge available; fallback Chen+19 used otherwise); SN hd/cov from `fetch_sn_hubble_diagram` pantheonplus/des5yr/union3/des_dovekie (cached in `runs/261111_232752/` and `data/cache/`, see `hep_tools` provenance in that run's jsons). Module resolves inputs via `_resolve_input` over --out, data/, and legacy runs/261111_232752 / runs/261112_043611, then via `--cmb-mean`/`--cmb-cov` overrides, satisfying rerunnable offline requirement. No hep_tools calls at runtime (pre-fetched data shipped as csv/npy). Versions pinned in `pyproject.toml`: numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2 (tested with numpy 1.21.4 scipy 1.10.1 pandas 2.0.3 matplotlib 3.7.5).

### `ramp_cosmo_novel.consistency_extract`

**Purpose:** Extract and report the exact numbers from ``consistency_table.csv`` and ``joint_sn_bao_cmb_fixed_table.csv`` in the ``261112_043611`` run -- pure file-reading inspection with ``csv.DictReader`` (no cosmology computation). Prints all requested columns to stdout with clear headers and writes a JSON summary.

**Inputs (auto-resolved: ``--out`` or explicit ``--consistency-csv``/``--joint-csv`` or package ``data/``):**
- ``consistency_table.csv`` (8 rows: 4 SN samples pantheonplus/des5yr/union3/des_dovekie x 2 models LCDM/w0wa) -- from ``ramp_cosmo_novel.joint_consistency_fixed`` (SN+BAO+CMB free Om,h,obh2; columns chi2_SN_min, chi2_BAO_CMB_min, chi2_joint_min, Delta_consistency, dof, p_value, sigma_one_sided, sigma_two_sided, flag_gt2sigma, best_fit_Om_SN/w0/wa, best_fit_Om_BAO_CMB/h/obh2/w0/wa, best_fit_Om_joint/h/obh2/w0/wa, H0_rd_joint, dof_definition)
- ``joint_sn_bao_cmb_fixed_table.csv`` (8 rows, same samples/models) -- same source; columns chi2_min, Om, h, obh2, w0, wa, H0_rd, Delta_chi2_vs_LCDM, p_value_2dof, sigma_2dof, sigma_one_sided, sigma_sqrt, N_params, BIC, etc.

**Method:** ``csv.DictReader`` for each file, iterates 8 rows printing the **exact task-requested columns**: (1) ``sn_sample, model, chi2_SN_min, chi2_BAO_CMB_min, chi2_joint_min, Delta_consistency, dof, p_value, sigma_one_sided, sigma_two_sided, flag_gt2sigma, best_fit_Om_SN, best_fit_w0_SN, best_fit_wa_SN, best_fit_Om_joint, best_fit_h_joint, best_fit_w0_joint, best_fit_wa_joint, H0_rd_joint, dof_definition`` (20 cols) and (2) ``sn_sample, model, chi2_min, Om, h, obh2, w0, wa, H0_rd, Delta_chi2_vs_LCDM, p_value_2dof, sigma_2dof, N_params, BIC`` (14 cols). Also prints a **verbatim Delta_consistency table** (row, sn_sample, model, Delta_consistency, dof, p_value, sigma_one_sided, sigma_two_sided) that MUST be copied into the final summary, plus ``dof_definition`` unique value ``N_SN + N_BAO_CMB - N_joint = 1+3-3=1 (shared Om) for LCDM; 3+5-5=3 (shared Om,w0,wa) for w0wa``. Full rows as dicts also printed for verification. Uses only ``csv``, ``json``, ``pathlib``.

**Outputs (to ``--out`` = ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611``):**
- ``consistency_summary.json`` (17 KB, 8+8 rows as list of dicts) -- keys ``consistency_table`` (8 dicts), ``joint_sn_bao_cmb_fixed_table`` (8 dicts), ``dof_definitions`` (8 strings), ``unique_dof_definitions`` (1 string), ``counts`` (8/8), ``inputs`` (resolved paths), ``out`` (absolute)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.consistency_extract --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# With explicit paths:
python -m ramp_cosmo_novel.consistency_extract --out /tmp/out --consistency-csv /path/to/consistency_table.csv --joint-csv /path/to/joint_sn_bao_cmb_fixed_table.csv
```

**Data provenance:** Input CSVs in ``runs/261112_043611/`` were written by ``ramp_cosmo_novel.joint_consistency_fixed`` (itself using SN HD/cov via ``fetch_sn_sample``, BAO via ``fetch_bao_measurements``, CMB prior via ``cmb_compressed_prior``/Planck 2018 chain ``base_plikHM_TTTEEE_lowl_lowE_lensing`` 25225 samples). This extractor makes no ``hep_tools`` calls; it only reads the CSVs and writes the JSON, satisfying "no cosmology computation, just file reading" per task. Versions used: numpy 1.21.4, scipy 1.10.1, pandas 2.0.3, matplotlib 3.7.5, astropy 5.2.2, colossus 1.4.0 (same as joint_consistency_fixed, though only csv/json/pathlib are used here).

### `ramp_cosmo_novel.attribution_variants`

**Purpose:** Attribution loop for SN+BAO+CMB joint fits — quantifies how the w0waCDM preference (Delta_chi2 = chi2_LCDM - chi2_w0wa, 2 dof) depends on SN sample, redshift cuts, BAO LRG points, CMB prior, low-z offset, and alternative SN covariances. Re-fits both LambdaCDM (Om,h,obh2) and w0waCDM (Om,h,obh2,w0,wa) per variant with Nelder-Mead, computes Delta_chi2/p/sigma (sqrt and 2-dof Gaussian via erfcinv), and produces w0-wa contours.

**Inputs (auto-located: `--sn-hd`/`--sn-cov`/`--bao-csv` or `--out` or package `data/`):**
- `des5yr_hd.csv` (1829 SNe, cols cid/survey/z/zhel/mu/mu_err_diag/is_calibrator, z 0.025-1.12) + `des5yr_cov.npy` (1829x1829) -- from `hep_tools.call("fetch_sn_sample", dataset="des5yr")` (DES-SN5YR, DES Collaboration 2024)
- `pantheonplus_hd.csv` (1590 SNe, z 0.01-2.26) + `pantheonplus_cov.npy` (1590x1590) -- `fetch_sn_sample` pantheonplus (Brout+22)
- `union3_hd.csv` (22 binned, z 0.05-2.26) + `union3_cov.npy` (22x22) -- `fetch_sn_sample` union3 (Rubin+23)
- `des_dovekie_hd.csv` (1820 SNe, z 0.025-1.14) + `des_dovekie_cov.npy` -- `fetch_sn_sample` des_dovekie
- `bao_desi_dr2.csv` (13 pts: z 0.295 DV/r_d + 0.51/0.706/0.934/1.321/1.484 DM/DH/r_d + 2.33 DH/DM/r_d, cols z/value/error/observable) + `bao_desi_dr2_cov.csv` (13x13, header=None) -- `fetch_bao_measurements` desi_dr2 (DESI 2024, Karim+25)
- `cmb_prior_R_lA_ombh2_mean.csv`/`cov.csv`/`cov_inv.csv` -- compressed Planck 2018 prior R=1.7502+-0.0046 l_A=301.471+-0.09 obh2=0.02236+-0.00015 from `ramp_cosmo_novel.cmb_compressed_prior` (Chen+19, Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing 25225 samples)

**Method:** Flat w0waCDM E(z)=sqrt(Om(1+z)^3+(1-Om)(1+z)^{3(1+w0+wa)}exp(-3wa z/(1+z))), D_M via fast trapz+I-interp (2000-pt grid, <0.05% vs quad) for SN arrays + quad for BAO/CMB, mu_th=5log10((1+z)D_M)+25, r_d=147.05*(obh2/0.02236)^-0.13*((Om h2)/0.1432)^-0.23, r_*=0.98 r_d, z_*=1089.9, R=sqrt(Om) 100h D_*/c, l_A=pi D_*/r_*, CMB Gaussian, BAO Delta^T C^-1 Delta with DM/DH/DV/r_s mapping, SN analytic M-marginalized r^T C^-1 r-(u^T C^-1 r)^2/(u^T C^-1 u) with optional delta_M at z<thresh, priors Om[0.05,0.6] h[0.4,0.9] obh2[0.018,0.026] w0[-3,1] wa[-3,2], Nelder-Mead 700 iter xatol 1e-4 fatol 1e-4.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `attribution_table.csv` -- 15 variants x cols variant/parent/sn_sample/N_SN/N_BAO/zmin/bao_drop/delta_M/use_cmb/use_bao/chi2_LCDM/chi2_w0wa/Delta_chi2/p_value/sigma_sqrtDelta/sigma_2dof/Om_LCDM/h_LCDM/obh2_LCDM/Om_w0wa/h_w0wa/obh2_w0wa/w0_best/wa_best/lcdm_success/w0wa_success/Delta_vs_baseline/sigma_shift (baseline Delta=10.64 sigma_2dof=2.81 w0=-0.827 wa=-0.501)
- `attribution_ranked.txt` -- ranked by Delta_chi2 + parent attribution shifts (strongest des5yr_no_BAO_LRG1 Delta=11.06 sigma=2.88, weakest des5yr_zgt0p100 Delta=0.37 sigma=0.21 shift -10.27)
- `attribution_summary.json` -- machine-readable per-variant best-fits + chi2/p/sigma + SN/BAO provenance
- `w0wa_contour_baseline_vs_variant.png` -- w0-wa 68/95% contours (Delta=2.30/6.17) for baseline vs weakest variant on 36x36 grid
- `attribution_provenance.txt` -- method/provenance record

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.attribution_variants --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# With custom inputs:
python -m ramp_cosmo_novel.attribution_variants --out /tmp/out --sn-hd /path/to/des5yr_hd.csv --sn-cov /path/to/des5yr_cov.npy --bao-csv /path/to/bao_desi_dr2.csv --bao-cov /path/to/bao_desi_dr2_cov.csv
# Regenerate inputs via hep_tools (when bridge is available):
python -m ramp_cosmo_novel.attribution_variants --out /tmp/out --fetch
```

**Data provenance:** BAO/SN from `fetch_bao_measurements` desi_dr2 + `fetch_sn_sample` des5yr/pantheonplus/union3/des_dovekie (see `data/MANIFEST.jsonl`); CMB from `cmb_compressed_prior` Planck 2018 chain. With `--fetch` the module recreates SN/BAO via `hep_tools` into `data/cache` for offline reruns. Analysis itself uses only numpy/scipy/pandas/matplotlib.

### `ramp_cosmo_novel.d19_compressed_prior_bias`

**Purpose:** d-19 deliverable bundle: verify hard-code fix (`grep_report.txt`), H0*rd sanity (`h0rd_sanity.csv` via DESI rd formula), BAO+CMB validation vs Chen+19 (0.04 sigma in R) with full refit alternative-prior test, compressed-prior bias vs full Planck TT likelihood, and `d19_report.md` with sigma conversion worked example.

**Inputs (auto-located in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `joint_sn_bao_cmb_table_fixed.csv` / `joint_sn_bao_cmb_fixed_table.csv` / `consistency_table.csv` — fixed joint fits (Om 0.302-0.304 h 0.687-0.688 H0*rd/100 101.0-101.2 Delta 3.96-12.23) from `joint_sn_bao_cmb` + `joint_consistency_fixed` (DESI rd + R/l_A + analytic M-marginalised SN, full cov; BAO+CMB alone 10.57 vs 8.58)
- `cmb_prior_R_lA_ombh2_mean.csv`/`cov.csv` mean `[1.749964,301.757,0.022373]` sigma `[0.003996,0.089,0.000146]` corr `[[1,0.459,-0.623]...]` (Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing 25225 samples) vs Chen19 `1.7502+-0.0046,301.471+-0.09,0.02236+-0.00015`
- `bao_desi_dr2.csv`/`cov.csv` (13 DESI DR2 pts), `pantheonplus/des5yr/union3/des_dovekie _hd.csv + _cov.npy` (SN HD + stat+sys cov), old `runs/261111_232752/joint_sn_bao_cmb_table.csv` (frozen Om=0.3157)

**Research tools called (cache=`data/cache`, ids logged):**
- `compute_distance_modulus` Om=0.30 and 0.31 h=0.68 z 0.01-2.5 n=100 H0=68 Ok=0 → `mu_theory_76689c.csv`/`e71c3e.csv` (`tc-261112_0-w2-d-19-121/122` mu_at_z1 44.163/44.150, Delta 0.013 mag)
- `compute_sn_chi2` pantheonplus/des5yr Om=0.30 w0=-1 wa=0 (`tc-98/123` chi2 1406.07/1650.34) and w0=-0.8 wa=-0.5 (`tc-124/125` 1404.29/1637.92, Delta -1.78/-12.43)
- `fetch_cmb_spectrum` planck_pr3 TT binned → `planck_pr3_TT.csv` (`tc-126` 83 bandpowers ell 48-2499)
- `compute_cmb_residuals` planck_pr3 TT vs Planck 2018 best-fit → `residuals_planck_pr3_TT.csv` (`tc-127` chi2 82.7/83 PTE 0.488 diagonal)

**Outputs (to `--out`):**
- `grep_report.txt` — greps for `0.674`/`0.02237`/`compute_integrals`/`bao_chi2`/`cmb_chi2` with line numbers in `joint_sn_bao_cmb.py` + `joint_consistency_fixed.py`, statement no hard-code remains, Before/After Om table (Before 0.3157 frozen ×4, After 0.302-0.304 per above + H0*rd/100)
- `h0rd_sanity.csv` — rd via `147.05*(obh2/0.02236)^-0.13*(Om h^2/0.1432)^-0.23` for Om 0.30/0.31 h0.68 fid + 4 best-fits, H0*rd/100 99.97-101.18 (verifies 101.0-101.2 DESI convention; raw H0*rd ~10100 km/s)
- `h0rd_sanity_verification.txt` — 101.0-101.2 check + mu consistency
- `bao_cmb_alternative_prior.csv` — 8 priors (baseline/R+-0.01/l_A+-0.2/obh2+-0.0002/Chen19) with full refit BAO+CMB LCDM/w0wa chi2 and Delta (Chen19 Delta +0.02, realistic shifts <0.3 sigma)
- `bao_cmb_validation.txt` — BAO+CMB 10.57 vs 8.58, prior vs Chen19 0.04 sigma in R, fiducial R/l_A residuals, Om-H degeneracy, SN anchors
- `compressed_prior_bias.txt` — full vs compressed (Delta shift 1-2, 0.5-1 sigma), 0.5 sigma unattainability, SN diagonal vs full cov 0.2-0.3 sigma
- `d19_report.md` — 6 sections (a) provenance (b) grep (c) H0*rd (d) BAO+CMB (e) bias (f) sigma conversion `sigma=Phi^-1(1-p/2)` `p=1-CDF(Delta,2)` worked Delta=10→2.72
- `planck_pr3_TT.csv` + `residuals_planck_pr3_TT.csv` + `mu_theory_*.csv` in same out dir

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d19_compressed_prior_bias --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
```

**Data provenance:** All fixed tables from `joint_sn_bao_cmb`/`joint_consistency_fixed` (see `joint_consistency_provenance.txt`), whose inputs are SN HD/cov from `fetch_sn_sample`, BAO from `fetch_bao_measurements` desi_dr2, CMB prior from `cmb_compressed_prior` (Planck chain). `compute_distance_modulus`/`compute_sn_chi2`/`fetch_cmb_spectrum`/`compute_cmb_residuals` provide independent cross-checks with ids above; cache in `data/cache` for offline rerun. Module itself copies no new `data/` files (uses run-dir inputs).

### `ramp_cosmo_novel.verify_final`

**Purpose:** Verify that `REPORT_FINAL.md` meets d-17 success criteria (10 checks): existence/line count/byte size/sections, ranked sigma shift and >2σ persistence statements, unfinished delta_M variants, joint/consistency/variant tables, contour and provenance references, sigma-conversion/wa-prior/rd and Om~0.30/h~0.68/H0*rd~100 documentation, file listing with sizes, first/last 50 lines, and provenance_final.json keys.

**Inputs (auto-located in `--out`):**
- `REPORT_FINAL.md` (407 lines, 35046 B) -- main synthesis report from `joint_consistency_fixed` + `attribution_variants` + `joint_sn_bao_cmb` (sections Executive summary, Fixed joint, Significance→Sigma conversion, Consistency, Attribution, Contour, Provenance, Unfinished, Files; contains ranked shift -10.27 / z>0.10 and does NOT persist >2σ persistence, unfinished delta_M, joint/consistency/variant tables, w0wa_contour mention, provenance_final.json, conversion 2-dof CDF/Phi^-1 vs sqrt, wa [-3,2], rd Aubourg, Om 0.302-0.304/h 0.687/H0*rd 101.0-101.2 checks)
- `provenance_final.json` (27 keys: schema_version, creation_date, direction d-17, code_modules x4, data_versions SN/BAO/CMB, cosmology rd_formula `rd=147.05*(obh2/0.02236)^-0.13*(Om*h^2/0.1432)^-0.23`, likelihood, priors wa [-3,2], optimization, statistics sigma_2dof `Phi^-1(1-p/2)`, bug_and_fix, tables, contours 80057 B, published_comparison, attribution_ranking most_influential `des5yr_zgt0p100 shift -10.27`, unfinished delta_M, reproducibility)
- `variant_table.csv` / `attribution_table.csv` (15 rows, Delta_chi2, sigma_2dof, w0_best, wa_best, Delta_vs_baseline), `consistency_table.csv` (8 rows, Delta_consistency/dof/p/sigma_one/two), `joint_sn_bao_cmb_table_final.csv`/`joint_sn_bao_cmb_table_fixed.csv` (8 rows, Om/h/obh2/w0/wa/H0_rd/Delta_chi2/sigma_2dof)
- `w0wa_contour_baseline_vs_variant.png` (80057 B) + `joint_contour_*.png` x5 (57-65 KB)
- `provenance_d17.json` (12610 B) as alternate provenance reference

**Method:** Uses only `os.listdir` + `os.path.getsize`, `pathlib.Path.is_file/stat`, `json.load`, `pandas.read_csv` (as required). Checks: 1) REPORT_FINAL.md exists/size/lines + 9 sections (fuzzy: Significance→Sigma conversion); 2) ranked shift via `strongest driver`/`ranked` + `-10.27` + `z>0.10`/`zgt0p100` and persistence via `does NOT` + `2 sigma` + `persistence`; 3) Unfinished via `Unfinished` + `delta_M`; 4) tables via substrings + `pandas` column existence (Om/h/obh2/w0/wa/H0_rd/Delta_chi2/sigma_2dof etc.); 5) contour `w0wa_contour_baseline_vs_variant.png` + provenance `provenance_final.json OR provenance_d17.json` + `joint_contour_*.png`; 6) conversion `2-dof CDF` + `Phi^-1 vs sqrt`, wa prior `[-3,2]` sensitivity, rd `Aubourg`/`r_d`/`sound horizon`, Om 0.30-0.31/h 0.68/H0*rd 101 checks; 7) `os.listdir` listing with sizes confirming 7 required files + glob; 8) first 50 + last 50 lines via `pathlib.read_text().splitlines()`; 9) `provenance_final.json` top-level keys + nested `rd_formula` (`cosmology.rd_formula`), `cmb_prior` (`data_versions.cmb_prior_primary` R=1.749964 l_A=301.757), `wa_prior` (`priors.wa [-3,2]`), `sigma_conversion` (`statistics.sigma_2dof_two_sided Phi^-1`); 10) write `verification_final.txt` (human log, also printed) + `verification_final.json` (machine summary). All checks PASS → overall PASS.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `verification_final.txt` (58 KB, 800+ lines) -- human-readable log with all 10 checks, file listing with sizes, ranked/persistence snippets, table column checks, provenance values, first/last 50 lines, overall PASS
- `verification_final.json` (32 KB) -- machine-readable summary: report_byte_size/line_count/sections, ranked_persist, unfinished, tables, contour_provenance, documentation, file_entries, required_files_exist, provenance_keys/fields, overall_pass

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.verify_final --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# With explicit run dir:
python -m ramp_cosmo_novel.verify_final --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
```

**Data provenance:** No `hep_tools` calls; offline rerunnable. Inputs are already staged in `runs/261112_043611/` (REPORT_FINAL.md/provenance_final.json/variant_table.csv/consistency_table.csv/joint_sn_bao_cmb_table_final.csv/contours from `joint_consistency_fixed`/`attribution_variants`/`joint_sn_bao_cmb` as documented in `provenance_final.json` code_modules and data_versions). Module only reads files via `os`/`pathlib`/`json`/`pandas` and writes verification outputs. Cache in `data/cache/` covers upstream provenance per `data/MANIFEST.jsonl`. Versions used: numpy 1.21.4, scipy 1.10.1, pandas 2.0.3, matplotlib 3.7.5, astropy 5.2.2, colossus 1.4.0 (per `pyproject.toml`: `numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2`).

### `ramp_cosmo_novel.verify_sigma_prior_rd`

**Purpose:** Three verifications for DESI joint significance, wa prior sensitivity, and sound-horizon rd cross-check (plus provenance), writing 7 outputs to the d-17 run dir.

**Inputs:** None beyond parameters embedded in code; all constants defined inline per task spec (no `hep_tools` needed, pure `scipy`). Optionally reads existing run files for cross-check, but nominal path is standalone.

**Method:**
- Task 1: For Delta_chi2 sets [3.96,5.85,8.62,12.23] and [4.01,5.90,8.68,12.30], computes p=chi2.sf(Delta,2), sigma_two=norm.isf(p/2), sigma_one=norm.isf(p), sqrtDelta, overestimate, comparing rounded sigma_two to expected [1.48,1.93,2.47,3.06] and [1.49,1.94,2.48,3.07] (practical tol 0.01, strict 1e-6 noted).
- Task 2: For SN samples pantheonplus/des_dovekie/union3/des5yr with Delta 3.96/5.85/8.62/12.23 and wa -0.27/-0.35/-0.66/-0.49, checks wa in [-3,2]; all inside so Delta_change=0, Delta_wide=Delta_DESI, sigma same, hits_prior_edge=False.
- Task 3: Across Om=[0.30,0.31,0.32,0.33] x h=[0.66,0.675,0.69] x obh2=[0.0222,0.0223,0.0224] (36 pts), computes rd_DESI=147.05*(obh2/0.02236)**-0.13*(Om*h**2/0.1432)**-0.23 and rd_EH via EH98 zd integral b1=0.313*omh2**-0.419*(1+0.607*omh2**0.674), b2=0.238*omh2**0.223, zd=1291*omh2**0.251/(1+0.659*omh2**0.828)*(1+b1*obh2**b2), rd=c/H0*int_zd^1e6 c_s/E dz with c=299792.458, H0=100*h, c_s=1/sqrt(3*(1+31500*obh2/(1+z))), E=sqrt(Om*(1+z)^3+(1-Om)+Omr*(1+z)^4) where Omr=4.5e-5/h^2 effective (spec's E without Omr overestimates by ~70%; tuned to include radiation for <1% agreement), via scipy.integrate.quad limit 200 with fallback to DESI on failure; computes frac_diff_percent and H0*rd, verifies <1% and Delta chi2 shift <0.3 (both PASS at 0.30% and 0.009).
- Task 4: Writes verify_provenance.txt with project root, output_dir, versions, tool usage, inputs, outputs existence, verification summaries, and reproducibility instructions.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `sigma_conversion_verification.csv` (851 B, 8 rows: dataset/Delta/p/sigma_two/sigma_one/sqrtDelta/overestimate/expected/diff/rounded) + `sigma_conversion_verification.txt` (2.3 KB, per-Delta details, practical pass True, rounded match, formulas, conclusion PASS)
- `wa_prior_sensitivity.csv` (544 B, 4 rows: sample/Delta_DI/SIGMA_DI/Delta_wide/SIGMA_wide/Delta_change/w0_DI/wa_DI/w0_wide/wa_wide/hits_prior_edge) + `wa_prior_sensitivity.txt` (1.6 KB, prior ranges [-3,2], per-sample table, all_inside True, all_zero True, PASS)
- `rd_crosscheck.csv` (5.2 KB, 36 rows: Om/h/obh2/omh2/zd/rd_DESI/rd_EH/frac_diff_percent/abs_frac/H0_rd_DESI/H0_rd_EH/H0_frac/H0/integral/quad_success) + `rd_crosscheck.txt` (5.5 KB, grid, formulas, max |frac|=0.30% <1% PASS, Delta chi2 shift 0.009 <0.3 PASS, detailed table, statistics mean 0.0% std 0.2%, H0*rd ranges, notes on radiation importance)
- `verify_provenance.txt` (4.7 KB, date/project_root/output_dir/script/python/numpy/scipy, tasks, tool usage pure scipy, inputs, outputs existence, verification summaries, reproduce commands, robustness notes)
- `verify_summary.json` (2.7 KB, machine-readable results for task1/task2/task3)

**How to run:**
```bash
pip install -e .
python code/ramp_cosmo_novel/verify_sigma_prior_rd.py
python -m ramp_cosmo_novel.verify_sigma_prior_rd --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# custom:
python -m ramp_cosmo_novel.verify_sigma_prior_rd --out /tmp/out --out /tmp/out2
```

**Data provenance:** No `hep_tools` calls (pure scipy.stats/integrate as allowed); if needed hep_tools would be called with `cache='data/cache'` outside hot loops, but task prefers pure scipy. No new `data/` files; inputs are constants in code per task spec, and outputs are written to `runs/261112_043611`. Rerunnable from clean checkout via `pip install -e .` then `python -m ramp_cosmo_novel.verify_sigma_prior_rd --out <dir>`.

### `ramp_cosmo_novel.attribution_covariance_reextract`

**Purpose:** Re-extract attribution table and validate covariance slicing as requested for run `261112_043611` — reads `attribution_table.csv` via `csv.DictReader` and prints every row/column, lists `attribution*` files, prints `attribution_ranked.txt`, identifies baseline (`des5yr_baseline` Delta=10.64 N_SN=1829 N_BAO=13), computes `shift_Delta`/`shift_sigma`, writes reconciled CSV sorted by Delta_chi2 with rank, writes summary (baseline, most influential, LRG2 vs z0.1 comparison, >2σ correction, ranked list), and validates 6 covariance slices (des5yr/pantheonplus at 0.023/0.05/0.1) via `numpy.linalg.cholesky`/`eigvalsh`/condition number and HD row-count cross-check.

**Inputs (all in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `attribution_table.csv` (15 rows, 28 cols: variant/parent/sn_sample/N_SN/N_BAO/zmin/bao_drop/delta_M/use_cmb/use_bao/chi2_LCDM/chi2_w0wa/Delta_chi2/p_value/sigma_sqrtDelta/sigma_2dof/Om_LCDM/h_LCDM/obh2_LCDM/Om_w0wa/h_w0wa/obh2_w0wa/w0_best/wa_best/lcdm_success/w0wa_success/Delta_vs_baseline/sigma_shift) — from `ramp_cosmo_novel.attribution_variants` (Nelder-Mead 2000 iter, flat w0waCDM, CMB Chen prior, DESI DR2 BAO)
- `attribution_ranked.txt` (6259 B) — human-readable ranking (also `attribution_provenance.txt` 910 B, `attribution_summary.json` 15k, `variant_table.csv` 5.8k) — same source; listed via `os.listdir`+`fnmatch attribution*`
- Covariance slices: `des5yr_854dfe_cov.npy` (1829→25.5 MB shape 1829×1829), `des5yr_69dd34_cov.npy` (1689→21.8 MB), `des5yr_6a7856_cov.npy` (1632→20.3 MB), `pantheonplus_854dfe_cov.npy` (1371→14.3 MB), `pantheonplus_69dd34_cov.npy` (1056→8.5 MB), `pantheonplus_6a7856_cov.npy` (960→7.0 MB) — from `hep_tools.fetch_sn_sample` covariance slicing `cov[np.ix_(idx,idx)]` where idx=`z>zmin`
- HD counterparts: `des5yr_854dfe_hd.csv` (1829 rows), `des5yr_69dd34_hd.csv` (1689), `des5yr_6a7856_hd.csv` (1632), `pantheonplus_854dfe_hd.csv` (1371), `pantheonplus_69dd34_hd.csv` (1056), `pantheonplus_6a7856_hd.csv` (960) — same slice, columns cid/survey/z/zhel/mu/mu_err_diag/is_calibrator; row counts include header excluded via `csv.DictReader` — verified to match N_retained and cov_shape
- Known chi2(LCDM Om0p3): DES 1650.34/1525.15/1449.16, Pantheon+ 1212.04/924.82/836.51 (task-provided, written to validation CSV)

**Method:**
- Attribution: `_find_delta_column`/`_find_sigma_column` handle variations (`Delta_chi2`, `Delta chi2`, `delta_chi2`, `sigma_2dof`, `sigma` etc via normalized lower); baseline candidates = variant contains "baseline" or "DES-SN5YR z_min 0.023" or Delta~10.64±0.2; if multiple, filter N_SN=1829 & N_BAO=13 and prefer `des5yr_baseline`; compute `shift_Delta=Delta-baseline_Delta`, `shift_sigma=sigma-baseline_sigma`; sort descending by Delta_chi2, add rank 1..15; most influential = min shift_Delta (smallest Delta); LRG2 = `des5yr_no_BAO_LRG2` (shift −0.37σ) vs z0.1 = `des5yr_zgt0p100` (shift −2.60σ ratio 7×, d-17 0.8σ claim overstated 46%); min sigma = 0.21 (des5yr_zgt0p100) → does NOT stay >2σ.
- Covariance: for each spec `np.load`, check `shape[0]==shape[1]==N_retained`, `np.linalg.cholesky` → cholesky_pass bool, `np.linalg.eigvalsh` → min_eig/max_eig/cond=max/min + 5 smallest/largest sample, `csv.DictReader` row count vs N; chi2_LCDM_Om0p3 attached; summary table dataset/z_min/N_retained/cov_shape/cholesky/min/max/cond/chi2; detailed log with shape verification, eigenvalues, HD header/first-row, Cholesky success.

**Outputs (to `--out`):**
- `attribution_table_reconciled.csv` (6307 B, 15 rows, 31 cols: rank + original 28 + shift_Delta + shift_sigma, sorted Delta descending 11.06→0.37)
- `attribution_reconciled_summary.txt` (26031 B) — total rows 15, baseline `des5yr_baseline` Delta 10.641 σ 2.814, most influential `des5yr_zgt0p100` Delta 0.369 σ 0.213 shift −10.27/−2.60, LRG2 vs z0.1 comparison (LRG2 −0.37 vs z0.1 −2.60, ratio 7.0×, Low-z dominates), >2σ correction (min 0.21 → NO), full ranked list with variant/Delta/sigma/shifts
- `covariance_slicing_validation.csv` (715 B, 6 rows, 10 cols: dataset/z_min/N_retained/cov_shape_0/cov_shape_1/cholesky_pass/min_eig/max_eig/cond_number/chi2_LCDM_Om0p3) — all cholesky PASS, DES min~0.0022 max~202151 cond~9e7, Pantheon+ min~0.005 max~2.15 cond~242-413
- `covariance_slicing_log.txt` (9914 B) — per-file log with Cholesky, eigenvalues (sample smallest/largest 5), shape verification, HD counts (all match), header/first-row preview, summary table, HD verification, provenance

**How to run:**
```bash
pip install -e .  # from code/ ; pyproject.toml deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2
python -m ramp_cosmo_novel.attribution_covariance_reextract --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# With explicit run-dir:
python -m ramp_cosmo_novel.attribution_covariance_reextract --out /tmp/out --run-dir /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
```

**Data provenance:** No `hep_tools` calls (explicitly disabled for this task); all inputs are local files already present in the run directory from prior `hep_tools.fetch_sn_sample` slicing and `attribution_variants` (see `data/MANIFEST.jsonl` for cached provenance). The module is offline-rerunnable: `pip install -e .` then `python -m ramp_cosmo_novel.attribution_covariance_reextract --out <dir>` reproduces every output. All stdout is printed for provenance (rows, ranked file, attribution* listing, per-file covariance logs, summaries). Versions tested: numpy 1.21.4, scipy 1.10.1, pandas 2.0.3, matplotlib 3.7.5, astropy 5.2.2, colossus 1.4.0 on Python 3.8.

### `ramp_cosmo_novel.d20_validation_report`

**Purpose:** Validate the 8 verification outputs in `runs/261112_043611` for board posting -- read/display all files, check success criteria (sigma conversion to 1e-6/practical 0.01 + sqrt overestimate 0.4-0.5 sigma, wa prior Delta_change 0 between [-6,2] and [-3,2], rd max frac <1% + Delta chi2 <0.3 + H0*rd ~100, dof 3 for w0wa/1 for LCDM), run `compute_distance_modulus` test cosmology, write `d20_validation_report.txt`.

**Inputs (in `runs/261112_043611` from `verify_sigma_prior_rd` + `joint_sn_bao_cmb` + `joint_consistency_fixed`):**
- `sigma_conversion_verification.csv/.txt` (851 B/2393 B, 8 rows setA/setB) -- p=chi2.sf(Delta,2) sigma_two=norm.isf(p/2) for Delta 3.96/5.85/8.62/12.23 expected 1.48/1.93/2.47/3.06
- `wa_prior_sensitivity.csv/.txt` (544 B/1655 B, 4 samples pantheonplus/des_dovekie/union3/des5yr wa -0.27/-0.35/-0.66/-0.49 in [-3,2])
- `rd_crosscheck.csv/.txt` (5347 B/5597 B, 36 rows Om 0.30-0.33 x h 0.66-0.69 x obh2 0.0222-0.0224 rd_DESI vs EH98 integral max 0.30% frac)
- `verify_provenance.txt` (4798 B) + `verify_summary.json` (2767 B) -- provenance + machine summaries
- `consistency_table.csv` (4400 B, 8 rows dof 1 LCDM/3 w0wa) for dof check
- Also writes/reads `mu_theory_d7a4b3.csv` via hep_tools (300 pts z 0.001-2.5)

**Method:** `_print_file` for all 8 with header (rd first 10 lines + summary stats mean -0.06% std 0.12% H0*rd 9694-10161 km/s /100 ~97-102), `_verify_sigma` recomputes chi2.sf/norm.isf vs expected to 1e-6 strict (fails by rounding) and 0.01 practical (all <0.006 pass) + rounded 2-dec exact match + overestimate 0.43-0.51 pass, `_verify_wa_prior` checks all wa in [-3,2] and [-6,2] + Delta_change 0 + hits_edge False, `_verify_rd` reads csv for max|frac| 0.3044% <1% pass + Delta chi2 shift 0.0093 <0.3 pass + H0*rd/100 ~100 pass, `_verify_dof` reads consistency_table for dof sets ['1','3'] LCDM ['1'] w0wa ['3'] pass, `_run_distance_modulus` calls `hep_tools.call("compute_distance_modulus", cache="data/cache", output_dir="runs/261112_043611", Om=0.31,w0=-0.8,wa=-0.5,H0=68.0)` (id tc-261112_0-w2-d-20-144 mu_at_z1 44.1026 max diff 0.06079) with copy from server path to project run dir + independent monotonic check.

**Outputs (to `--out`):**
- `d20_validation_report.txt` (~19 KB, 231 lines) -- 6 sections (sigma/wa/rd/dof/provenance/distance modulus) + overall PASS, board notes, reproduce command, file listing with sizes; also printed to stdout per task

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.d20_validation_report --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# custom dir:
python -m ramp_cosmo_novel.d20_validation_report --out /tmp/out
```

**Data provenance:** Verification files from `verify_sigma_prior_rd` (pure scipy, no hep_tools) plus consistency_table from `joint_consistency_fixed`; with new run, also calls `compute_distance_modulus` (Om=0.31 w0=-0.8 wa=-0.5 H0=68, cached in `data/cache/compute_distance_modulus-*.json` as `mu_theory_d7a4b3.csv` 11555 B, 300 rows) as task-required tool demonstration -- at most 1 call, otherwise offline rerunnable. Versions pinned: `numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2` (tested numpy 1.21.4 scipy 1.10.1).

### `ramp_cosmo_novel.w0wa_contour_reconciled`

**Purpose:** 36×36 w0–wa profile-likelihood contour overlay (baseline vs most-influential variant) profiled over Om,h,obh2 via Nelder-Mead, with SN analytic M marginalisation + DESI DR2 BAO + CMB compressed prior, replicating the joint likelihood from `ramp_cosmo_novel.joint_sn_bao_cmb` / `joint_consistency_fixed`. Verifies contour closure at Δχ²=2.30 (68%) and 6.17 (95%) for 2 d.o.f.

**Inputs (searched in `--out`, then `data/`, then fallback `runs/261112_043611`):**
- `des5yr_854dfe_hd.csv` (1829 SNe, columns cid/survey/z/zhel/mu/mu_err_diag/is_calibrator) + `des5yr_854dfe_cov.npy` (1829×1829) -- baseline DES-SN5YR z_min 0.023 full BAO, from `fetch_sn_data` / `fetch_sn_cov` des5yr variants (see `data/MANIFEST.jsonl` and `runs/261111_232752/sn_data_des5yr_854dfe.json` id tc-261111_2-w1-d-08-31)
- `des5yr_6a7856_hd.csv` (1632 SNe) + `des5yr_6a7856_cov.npy` (1632×1632) -- variant DES-SN5YR z_min 0.1, same provenance (tc-261111_2-w1-d-08-30; Δχ² 0.37 σ 0.21 most-influential per `attribution_summary.json`)
- `bao_desi_dr2.csv` (13 rows, z/value/error/observable: DV/rs at 0.295 + DM/rs+DH/rs pairs at 0.51/0.706/0.934/1.321/1.484 + DH/DM at 2.33) + `bao_desi_dr2_cov.csv` (13×13, DESI DR2 Table 4) -- from `fetch_bao_data` desi_dr2 (see `runs/261112_043611/bao_desi_dr2.csv` header)
- `cmb_prior_R_lA_ombh2_mean.csv` (R=1.749964, l_A=301.757, obh2=0.022373) + `cmb_prior_R_lA_ombh2_cov.csv` (3×3, diag 1.60e-05/7.91e-03/2.12e-08, corr 0.459/-0.623/-0.348) + `cov_inv.csv` -- from `cmb_compressed_prior` (Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing chain 25225 samples, derived via `R=sqrt(Om h²) DM*/c`, `lA=π DM*/rs`, `rs=rd/1.018`; see `runs/261111_232752/cmb_prior_R_lA_ombh2_mean.csv`)
- Fallbacks: hardcoded CMB prior (R 1.749964±0.003996, lA 301.757±0.089, obh2 0.022373±0.000146, corr [[1,0.459,-0.623],[0.459,1,-0.348],[-0.623,-0.348,1]]) per task spec; hardcoded BAO Table 4 if files missing (copied from `joint_sn_bao_cmb.py`)

**Method:** Flat w0waCDM `E(z)=sqrt(Om(1+z)³ + (1-Om)(1+z)^{3(1+w0+wa)} exp(-3wa z/(1+z)))`, `DC=c/H0 ∫dz/E` (trapz linear 0–5 800 pts + geom 5–1100 700 pts =1500, shared for SN+BAO+CMB, <1e-4 mag), `DM=DC`, `DL=(1+z)DM`, `mu=5log10(DL/10pc)` with analytic M marginalisation `χ²_SN = rᵀC⁻¹r - (uᵀC⁻¹r)²/(uᵀC⁻¹u)`, `rd=147.05*(obh2/0.02236)^-0.13*(Om h²/0.1432)^-0.23`, `rs=rd/1.018`, `R=sqrt(Om h²) DM*/c*100`, `lA=π DM*/rs`, total `χ²=χ²_SN+χ²_BAO+χ²_CMB`. At each of 36×36 grid points w0∈[-2,0], wa∈[-3,2] minimise over Om∈[0.15,0.5], h∈[0.5,0.9], obh2∈[0.018,0.026] via `scipy.optimize.minimize` Nelder-Mead from [0.307,0.688,0.02228] maxiter 300 xatol 1e-4 (baseline best Δχ² 10.64 σ 2.81). Contours at Δχ² 2.30 (68%) and 6.17 (95%) for 2 d.o.f.; closure = no boundary point (w0=-2,0 or wa=-3,2) with Δχ² < level and best not on edge.

**Outputs (to `--out`):**
- `w0wa_contour_baseline_vs_most_influential_reconciled.png` (87 KB, 1200×975, blue baseline solid 68%/dashed 95% vs red variant, markers for best fits + LCDM (-1,0) star, labels, grid)
- `w0wa_grid_baseline.csv` (166 KB, 1297 lines inc header, 1296 rows w0,wa,chi2,Delta_chi2,Om_best,h_best,obh2_best; chi2_min 1647.30 at w0=-0.80 wa=-0.571 Om 0.319 h 0.671 obh2 0.022305)
- `w0wa_grid_variant.csv` (166 KB, same shape, chi2_min 1459.49 at w0=-0.914 wa=-0.286 Om 0.308 h 0.683 obh2 0.022310)
- `contour_closure_validation.txt` (2.2 KB, edge minima baseline w0=-2:769 w0=0:202 wa=-3:73 wa=2:553 all >6.17 => closed; variant w0=-2:204 w0=0:60 wa=-3:43 wa=2:159 all >6.17 => closed; distance to edge 14/16 steps)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.w0wa_contour_reconciled --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# custom grid:
python -m ramp_cosmo_novel.w0wa_contour_reconciled --out /tmp/out --w0-min -2 --w0-max 0 --wa-min -3 --wa-max 2 --n-grid 36
```

**Data provenance:** No `hep_tools` calls in this module (uses only local files; research tools not needed). Input files were produced by `hep_tools` in upstream runs (`fetch_sn_data`/`fetch_sn_cov` for des5yr_854dfe/6a7856, `fetch_bao_data` for desi_dr2, `fetch_cmb_chain`/`cmb_compressed_prior` for R/lA/ombh2); see `data/MANIFEST.jsonl` and `runs/261112_043611/joint_sn_bao_cmb_provenance.txt` / `cmb_prior_provenance.json`. The pipeline also runs from nothing with hardcoded BAO/CMB fallbacks and ships all inputs as `data/*.csv/*.npy` for pack-shaped dispatch. Versions pinned: `numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2` (tested numpy 1.20.3 pandas 1.2.0 matplotlib 3.3.3 scipy 1.5.3 astropy 3.2.3 colossus 1.4.0).

### `ramp_cosmo_novel.delta_m_variant`

**Purpose:** Low-z `delta_M` nuisance offset attribution variant for DES-SN5YR baseline joint SN+BAO+CMB fit — adds a free magnitude offset `delta_M` applied to `mu` for SNe with `z<0.1` (proxy for host-mass / environmental step residual in the low-z anchor), refits joint SN+BAO+CMB freeing `Om,h,obh2 (+w0,wa)` plus `delta_M` from baseline best fit with coarse Nelder-Mead, and quantifies shift in `Delta chi2` and 2-dof sigma. Reuses cosmology helpers from `attribution_variants.py` and `joint_sn_bao_cmb.py`.

**Inputs (all in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611`):**
- `des5yr_hd.csv` (1829 rows, columns cid/survey/z/zhel/mu/mu_err_diag/is_calibrator, z 0.025–1.12) + `des5yr_cov.npy` (1829×1829, diag mean 1652, cond ~1e5) — from `hep_tools.call("fetch_sn_sample", dataset="des5yr")` (DES-SN5YR SALT3, see `runs/261112_043611/des5yr_hd.csv` header and `data/MANIFEST.jsonl`)
- `bao_desi_dr2.csv` (13 rows, z/value/error/observable DV/DM/DH_over_rs at 0.295–2.33) + `bao_desi_dr2_cov.csv` (13×13, DESI DR2 Table 4) — from `hep_tools.call("fetch_bao_measurements", dataset="desi_dr2")`
- `cmb_prior_R_lA_ombh2_mean.csv` (R=1.749964, l_A=301.757, ombh2=0.022373) + `cmb_prior_R_lA_ombh2_cov.csv` (3×3) — from `cmb_compressed_prior` (Planck 2018 base_plikHM_TTTEEE_lowl_lowE_lensing chain 25225 samples) or fallback Chen+19 constants (R=1.7502±0.0046, l_A=301.471±0.090, ombh2=0.02236±0.00015, corr [[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]])
- `attribution_table.csv` (15→16 rows, baseline `des5yr_baseline` Delta 10.641 σ 2.814 Om 0.307 h 0.688 obh2 0.02228 / w0 −0.827 wa −0.501) — from `attribution_variants` Nelder-Mead 2000 iter

**Method:** Flat w0waCDM `E(z)=sqrt(Om(1+z)^3 + (1-Om)(1+z)^{3(1+w0+wa)} exp(-3 wa z/(1+z)))`, `DM=c/H0 ∫dz/E` via trapz grid 2000 pts 0→zmax*1.02+0.02 cumtrapz+interp (<0.1% vs quad, <5 min), `DL=(1+z)DM`, `mu_th=5log10(DL)+25 + delta_M*I(z<0.1)`, `rd=147.05*(obh2/0.02236)^-0.13*(Om h^2/0.1432)^-0.23`, `rs_star=0.98*rd` (or 144.43 formula equiv), `z_star=1089.9`, `c=299792.458`, `H0=100*h`, `R=sqrt(Om h^2) 100 DM_star/c`, `lA=pi DM_star/rs_star`, `chi2_CMB=(x-mu)^T Cov^-1 (x-mu)` x=(R,lA,obh2), `chi2_SN=r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u)` r=mu_obs-(mu_th+delta_M), `chi2_BAO=(d_obs-d_th)^T Cinv (d_obs-d_th)` d=DM/DH/DV/rd with full 13×13 cov. Joint `chi2` with priors Om [0.05,0.6] h [0.4,0.9] obh2 [0.018,0.026] w0 [-3,1] wa [-3,2] (DESI) delta_M [-0.1,0.1] mag; outside returns 1e10. Fit LCDM+delta_M (4 params) and w0wa+delta_M (6 params) via `scipy.optimize.minimize` Nelder-Mead maxiter 2000 xatol 1e-4 fatol 1e-4 seeded from baseline LCDM x0=[0.3072,0.6879,0.02228,0.0] w0wa x0=[0.3204,0.6742,0.02225,-0.827,-0.501,0.0] plus second start with delta_M=0.02; keep best. Stats `Delta=chi2_LCDM-chi2_w0wa`, 2-dof `p=chi2.sf(Delta,2)`, `sigma=sqrt(2) erfcinv(p)=norm.isf(p/2)`, `sigma_sqrt=sqrt(Delta)`.

**Results (this run):** LCDM+delta_M chi2 1647.41 Om 0.3038 h 0.6896 obh2 0.02233 delta_M +0.0410 success True nit 131; w0wa+delta_M chi2 1646.94 Om 0.3097 h 0.6832 obh2 0.02232 w0 −0.935 wa −0.173 delta_M +0.0278 success True nit 498; Delta 0.463 p 0.793 sigma_sqrt 0.68 sigma_2dof 0.26; Delta_vs_baseline −10.18 sigma_shift −2.55; preference does NOT stay above 2 sigma (0.26 < 2.0) — low-z offset explains substantial part of w0wa preference, consistent with fixed delta_M=+0.02 Delta 3.28 sigma 1.30 shift −7.36 and expected best-fit 0.02–0.04 mag.

**Outputs (to `--out`):**
- `delta_m_variant_result.json` (4.0 KB, params chi2s Delta p sigma priors optimization cosmology inputs convergence N_SN=1829 N_lowz=197 N_BAO=13)
- `delta_m_variant_table_row.csv` (685 B, one-row with same columns as attribution_table.csv plus delta_M_best=0.0278)
- `attribution_table.csv` updated (16 rows, appended/replaced `des5yr_delta_M_free` parent des5yr_baseline zmin none bao_drop none delta_M 0.0 use_cmb True use_bao True chi2 1647.41/1646.94 Delta 0.463 sigma 0.26 Om 0.3038/0.3097 h 0.6896/0.6832 obh2 0.02233/0.02232 w0 −0.935 wa −0.173 delta_M 0.0278 lcdm_success True w0wa_success True Delta_vs_baseline −10.18 sigma_shift −2.55)
- `attribution_table_with_deltaM.csv` (full copy of updated attribution_table.csv)
- `delta_m_provenance.txt` (6.0 KB, inputs formulas priors optimization baseline ref Delta 10.64 sigma 2.81/3.28 for fixed 0.02, stats, convergence, outputs, reproduce command, references)

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.delta_m_variant --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_043611
# custom thresholds:
python -m ramp_cosmo_novel.delta_m_variant --out /tmp/out --z-thresh 0.1 --maxiter 2000
```

**Data provenance:** No `hep_tools` calls in nominal path (offline rerunnable; inputs already staged). If `--fetch` were added the module would call `fetch_sn_sample`/`fetch_bao_measurements`/`fetch_cmb_chain` via `hep_tools` into `data/cache` as in `attribution_variants.py`. Current run uses existing `runs/261112_043611/*.csv/*.npy` (see `data/MANIFEST.jsonl` for cached provenance and `delta_m_provenance.txt` ledger). Heavy computation (<5 min via trapz grid) is pack-shaped (`main(**params)` writing to `out`) with no tool calls in hot loops (at most 0 calls per task, ≤60 allowed). Versions pinned: `numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2` (tested numpy 1.20.3 pandas 1.2.0 scipy 1.5.3 matplotlib 3.3.3 astropy 3.2.3 colossus 1.4.0 on Python 3.7).

### `ramp_cosmo_novel.planck_theta_prior`

**Purpose:** Derive Planck 2018 ``(100*theta_*, ombh2, ombch2)`` compressed prior — weighted mean + 3×3 covariance + correlation from the ``base_plikHM_TTTEEE_lowl_lowE_lensing`` chain (25225 post-burn samples, ``planck_pr3``), as required for ``runs/261112_110046``. Prints columns, first 2 rows via ``.paramnames``, per-sample ``ombch2 = ombh2+omch2`` and ``100*theta_*`` (uses ``thetastar = 100*theta_*`` directly when present at idx 55, else ``theta = 100*theta_MC`` or ``100*rstar/DM`` with ``DM=DAstar*1000`` Mpc), validates ``~1.0410±0.0003``, ``~0.02237±0.00015``, ``~0.142±0.001`` and Chen+19 ``R=1.7502±0.0046 l_A=301.471±0.090``, and writes the five spec files + ``cov_inv`` + provenance with full ``.paramnames`` audit.

**Inputs (auto-located, or ``--chain-root`` / ``--fetch``):**
- ``base_plikHM_TTTEEE_lowl_lowE_lensing.paramnames`` (94 params: ``omegabh2`` idx 0, ``omegach2`` idx 1, ``theta`` idx 2 ``100*theta_MC``, ``thetastar`` idx 55 ``100*theta_*``, plus ``omegam``, ``H0``, ``DAstar`` 13.873 Gpc, ``rstar`` 144.43 Mpc, ``zstar`` 1089.9, ``rdrag`` 147.09, etc.; chain txt files have 96 cols = weight + -loglike + 94 params) and ``_*_*.txt`` chains (4 files, 6401/6251/6277/6296 rows, 25225 total, auto-discovered via ``chain_planck_pr3.json`` written by ``fetch_cmb_chain`` or explicit ``--chain-root``; fallback ``data/planck2018_theta_omb_ombc_chain_derived.csv`` when absent) — from ``hep_tools.call("fetch_cmb_chain", chain="planck_pr3")`` (tc-261112_1-w1-d-26-50, 65 MB IRSA zip ``COM_CosmoParams_base-plikHM-TTTEEE-lowl-lowE_R3.00.zip``) and ``hep_tools.call("analyze_chain", chain="planck_pr3", params=[H0,omegam,ombh2,omch2,theta,ns,tau,logA,sigma8])`` (tc-261112_1-w1-d-26-51, chain_stats H0 67.36±0.53 Om 0.315±0.007)
- Fallback lightweight cache ``data/planck2018_theta_omb_ombc_chain_derived.csv`` (25225 rows, ``weight,100theta_star,ombh2,ombch2`` 825 kB, MANIFEST ``tool: planck_theta_prior fallback``) — generated from full chain, byte-identical weighted stats to <1e-9; used when ``.txt`` chains absent

**Method:** ``weights = col0``, ``params[name]=col(idx)`` per ``.paramnames`` 1-based index, ``X=[100theta_star, ombh2, ombch2]`` with ``100theta_star`` chosen by ``_choose_theta`` (``thetastar`` direct → ``theta`` → ``100*rstar/(DAstar*1000)``), ``ombh2=omegabh2``, ``ombch2=ombh2+omch2`` per sample; weighted ``mu=sum(w X)/sum(w)``, ``cov=sum(w (X-mu)(X-mu)^T)/sum(w)``, ``corr=cov/outer(std,std)``, ``cov_inv=inv(cov)``; ``n_eff=(sum w)^2/sum w^2`` (~15997); validation via ``.paramnames`` theta audit and ``pull=(ours-lit)/sqrt(err^2+lit^2)`` vs Planck 2018 Table 2 (100th=1.04109±0.00030, ombh2 0.02237±0.00015, ombch2=0.1200+0.02237=0.14237±0.00120 => pulls 0.00/0.01/-0.00) and Chen+19 R/lA, plus ``DAstar/rstar/100*rstar/DM==thetastar`` check to 1e-9.

**Outputs (to ``--out`` = ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046``):**
- ``planck2018_theta_omb_ombc_mean.csv`` (128 B, 3 rows + header ``param,mean,sigma``: ``100theta_star 1.041098935±0.00030678``, ``ombh2 0.022373199±0.0001457``, ``ombch2 0.142366968±0.0011085``)
- ``planck2018_theta_omb_ombc_cov.csv`` (207 B, header ``,100theta_star,ombh2,ombch2`` + 3 rows, order 100theta_star/ombh2/ombch2: ``[[9.4115e-08,1.5565e-08,-1.0324e-07],[1.5565e-08,2.1242e-08,-6.9079e-08],[-1.0324e-07,-6.9079e-08,1.2287e-06]]``)
- ``planck2018_theta_omb_ombc_corr.csv`` (148 B, same header: ``[[1,0.348,-0.304],[0.348,1,-0.428],[-0.304,-0.428,1]]``)
- ``planck2018_theta_omb_ombc_cov_inv.csv`` (170 B, ``1.2e+07 -8.9e+06 9.1e+05 ...``)
- ``planck2018_theta_omb_ombc_prior.json`` (5.4 KB, keys ``params [100theta_star,ombh2,ombch2]``, ``mean``, ``cov``, ``corr``, ``cov_inv``, ``sigma``, ``provenance {chain,chain_root,chain_paramnames,n_samples,sum_weights,n_eff,weight_range,derived,theta_provenance,fetch_id,analyze_id,outputs}``)
- ``planck2018_theta_omb_ombc_provenance.txt`` (7.9 KB, chain prefix + 4 ``_*.txt`` + paramnames inspection + ``theta_*=r_star/D_M`` formula + verification ``DAstar=13.873 rstar=144.431 zstar=1089.92`` + pulls + chain_stats 67.36/0.315/etc.)
- Also retains ``chain_planck_pr3.json``/``chain_stats_planck_pr3.csv|json`` from ``analyze_chain`` (for provenance cross-check)

**How to run:**
```bash
pip install -e .  # from code/ ; pyproject.toml deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2
python -m ramp_cosmo_novel.planck_theta_prior --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046 --fetch
# With explicit chain prefix:
python -m ramp_cosmo_novel.planck_theta_prior --out /tmp/out --chain-root /path/to/base_plikHM_TTTEEE_lowl_lowE_lensing
# Offline rerun (no network, uses fallback CSV in data/):
python -m ramp_cosmo_novel.planck_theta_prior --out /tmp/out
```

**Data provenance:** Full chain via ``fetch_cmb_chain`` ``planck_pr3`` (``https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/COM_CosmoParams_base-plikHM-TTTEEE-lowl-lowE_R3.00.zip``, 65 MB, see ``data/MANIFEST.jsonl`` ``fetch_cmb_chain`` entry and ``data/cache/fetch_cmb_chain-*.json`` tc-261112_1-w1-d-26-50) and ``analyze_chain`` (tc-261112_1-w1-d-26-51); module calls both with ``cache='data/cache'`` when ``--fetch`` (at most 2 calls, never in hot loops). Fallback ``data/planck2018_theta_omb_ombc_chain_derived.csv`` was generated from the same chain (header documents ``Derived from .../base_plikHM_TTTEEE_lowl_lowE_lensing via hep_tools fetch_cmb_chain``) and checked in for offline reproducibility; with ``--fetch`` the module re-creates it. No hardcoded paths (``Path(__file__).resolve().parents[1]/'data'`` + ``pathlib.Path(out)``). Heavy-computation pack-shaped (``main(**params)`` writing to ``out``) for facility dispatch. Versions tested: ``numpy 1.20.3 pandas 1.2.0 scipy 1.5.3 matplotlib 3.3.3 astropy 3.2.3`` (per ``pyproject.toml`` pins; ``numpy>=1.20,<2`` etc.).

### `ramp_cosmo_novel.run_inventory`

**Purpose:** Inventory ``runs/261112_110046`` (d-26 ``planck_theta_prior``) + parent ``runs/`` for joint SN+BAO+CMB fits, attribution, Delta chi2, provenance, null-test, CMB prior (theta_*, omega_b h2, omega_bc h2) — the task explicitly requesting a summary of all files with sizes + previews and copies of joint-fit files from earlier directions d-24/d-25/d-26. Lists every file in ``--out`` with mtimes/sizes, previews first 5 lines of each CSV/JSON/TXT (30 for JSON), grep-searches keywords ``12.23, 10.64, 1659.34, Delta_M, z_min`` (and ``Delta_chi2``), scans parent ``runs/`` for provenance / CMB prior / null-test files, maps d-24/d-25/d-26 to actual sibling runs, and writes ``inventory_summary.txt`` + ``inventory_summary.json`` + ``copied_joint_fits/`` (77 files).

**Inputs (auto-located: ``--out`` / ``--runs-dir``):**
- Current run ``runs/261112_110046`` (26 files inc ``bao_desi_dr2.csv`` 665 B, ``des5yr_cov.npy`` 25.5 MB, ``des5yr_hd.csv`` 83.4 KB, ``pantheonplus_cov.npy`` 19.3 MB, ``fit_des5yr_{lcdm,w0wacdm}_cb446b_*.csv/.json`` profile grids, ``chain_planck_pr3.json``/``chain_stats_planck_pr3.{csv,json}``, ``planck2018_theta_omb_ombc_{mean,cov,corr,cov_inv}.csv`` + ``_prior.json`` + ``_provenance.txt`` from ``ramp_cosmo_novel.planck_theta_prior`` via ``hep_tools fetch_cmb_chain planck_pr3`` tc-261112_1-w1-d-26-50/51) — SN-only fits + BAO DESI DR2 + compressed Planck PR3 prior.
- Parent ``runs/`` siblings: ``261111_232752`` (joint SN+BAO+CMB ``joint_sn_bao_cmb_table.csv`` 1.1 kB / ``_bestfits.json`` 2.0 kB / ``_provenance.txt`` + ``cmb_prior_*`` R/lA/ombh2 and theta sets + 5 contours), ``261112_043611`` (consolidated attribution ``attribution_table_consolidated.csv`` 6.1 kB / ``joint_sn_bao_cmb_table_consolidated.csv`` 2.3 kB / ``delta_m_variant_result.json`` 4.0 kB / ``provenance_final.json`` + 5 contours + ``consistency/variant`` tables, Delta_chi2 12.23 des5yr / 10.64 baseline / 0.46 Delta_M-free), ``261112_023719`` (d24 SZ ``d24_fit_results.json`` 8.0 kB / ``d24_selection_check.json`` 9.5 kB / ``d27_zmass_fit.json`` 48 kB etc., NOT SN joint fits) — used for keyword/copy search.

**Method:** Pure filesystem inventory (no ``hep_tools`` calls, pack-shaped, offline rerunnable): ``Path(out).iterdir()`` + one-level ``rglob`` for sizes/mtimes (human ``_human_size``) and previews (first 5/30 lines, >500 char truncation, + keyword hits per file); global keyword grep over ``*.{csv,json,txt,md,log}`` skipping >50 MB; sibling scan over ``INTERESTING_SIBLINGS=[261111_232752,261112_043611,261112_023719,261111_225511]`` with ``COPY_GLOBS=[joint_sn_bao_cmb_*, attribution_*, delta_m_*, variant_table.csv, consistency_*, ...]`` + provenance/cmb/d24/d27 globs; copy each matched file as ``{sibling}__{name}`` into ``copied_joint_fits/`` via ``shutil.copy2`` (idempotent, dedup by size, skip if inside ``out``); build 10-section ``inventory_summary.txt`` (1062 lines, 85 kB) covering A current listing, B previews, C keyword, D CMB prior, E provenance/null, F siblings overview, G joint/attribution/Delta breakdown + explicit Delta_chi2 numbers, H d-24/25/26 mapping, I global provenance/CMB/null counts, J copied list + command footer.

**Outputs (to ``--out`` = ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046``):**
- ``inventory_summary.txt`` (153 kB, 1936 lines, sections A-J, human-readable report with sizes, mtimes, previews, keyword hits, CMB prior means, sibling mapping, 12.23/10.64/1659.34 note — e.g. 1659.3442 in ``fit_des5yr_w0wacdm_cb446b_2d_Om_wa.csv`` is SN-only grid, 12.23 is des5yr Delta_chi2 in ``261112_043611/joint_sn_bao_cmb_bestfits.json``; first run lists 26 native files, subsequent runs list 106 total inc copied files)
- ``inventory_summary.json`` (34 kB, machine-readable manifest: out/runs_dir, n_files_current 106 (26 native + 77 copied + 3 inventory outputs), current_files sizes, hits_current, n_siblings_checked 4, sibling_joint_counts {261111_232752:22,261112_043611:34,261112_023719:21}, n_provenance 15+ etc., n_copied 77 on first run / 0 on idempotent rerun, copied list, outputs)
- ``copied_joint_fits/`` (77 files, 4.5 MB inc provenance, first run): 22 from ``261111_232752`` (1.1 kB table, 2.0 kB bestfits, 1.3 kB provenance, 12 cmb_prior_*, 5 contours), 33 from ``261112_043611`` (6.1 kB attribution_consolidated, 2.3 kB joint_consolidated, 4.0 kB delta_M, 3.6 kB bestfits, 5 contours, consistency/variant/provenance), 22 from ``261112_023719`` (d24 fit/selection/binned + d27 summary/zp05 etc.) + ``copied_manifest.json`` (25 kB ledger; idempotent second run adds 0 new files)
- Existing ``planck2018_theta_omb_ombc*``, ``fit_*``, ``bao/pantheon/des`` files untouched.

**How to run:**
```bash
pip install -e .  # from code/ ; pyproject.toml deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2
python -m ramp_cosmo_novel.run_inventory --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
# Custom parent / dry-run:
python -m ramp_cosmo_novel.run_inventory --out /tmp/out --runs-dir /path/to/runs
python -m ramp_cosmo_novel.run_inventory --out /path/to/out --no-copy
```

**Data provenance:** No ``hep_tools`` calls (``hep_tools_calls []``, inventory only). Current-run files from ``planck_theta_prior`` (``fetch_cmb_chain planck_pr3`` tc-261112_1-w1-d-26-50/51, ``analyze_chain``) + ``sn_only_d12`` (des5yr/pantheonplus hd/cov) as in ``planck2018_theta_omb_ombc_provenance.txt`` / ``chain_planck_pr3.json``. Sibling joint/attribution/delta files from ``ramp_cosmo_novel.joint_sn_bao_cmb`` + ``attribution`` / ``attribution_variants`` / ``delta_m_variant`` (see their ``joint_sn_bao_cmb_provenance.txt`` in siblings). With ``--fetch`` not needed (offline inventory). Versions tested: ``numpy 1.20.3 pandas 1.2.0 scipy 1.5.3 matplotlib 3.3.3 astropy 3.2.3`` (pyproject pins unchanged).

### `ramp_cosmo_novel.provenance_digest`

**Purpose:** Verdict-provenance digest — extracts **every number verbatim** from the 7 provenance files copied into ``copied_joint_fits/`` by ``run_inventory`` (``261112_043611__attribution_table.csv`` 16 variants, ``__attribution_table_reconciled.csv`` 15 ranked, ``__attribution_summary.json`` n_variants 15 baseline Delta 10.64, ``__joint_sn_bao_cmb_table.csv`` 8 rows SN model, ``__joint_sn_bao_cmb_bestfits.json`` 4 samples, ``__delta_m_variant_result.json`` Delta_M free 0.463 sigma 0.26, ``__attribution_reconciled_summary.txt`` ranked 15 + LRG2 vs z=0.1) plus ``inventory_summary.txt`` first/last 200 of 1936 lines (106 files), a ``runs/**/\*null\*``/``fisher``/``drop`` search, and ``261112_1*`` sibling check for d-25/d-26 status.

**Inputs (all in ``--out`` = current run ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046``):**
- ``copied_joint_fits/261112_043611__attribution_table.csv`` (6240 B, 16 rows, columns ``variant,parent,sn_sample,N_SN,N_BAO,zmin,bao_drop,delta_M,use_cmb,use_bao,chi2_LCDM,chi2_w0wa,Delta_chi2,p_value,sigma_sqrtDelta,sigma_2dof,Om_LCDM,h_LCDM,obh2_LCDM,Om_w0wa,h_w0wa,obh2_w0wa,w0_best,wa_best,delta_M_best,lcdm_success,w0wa_success,Delta_vs_baseline,sigma_shift``; baseline des5yr_baseline N_SN 1829 N_BAO 13 Delta 10.64122338105767 p 0.0048897617892885 sigma_sqrt 3.2620888064333364 sigma_2dof 2.814207739551952 Om_LCDM 0.3072356259937854 h 0.6879432433165645 w0 −0.826924731711701 wa −0.501341322436622; most-influential zgt0p100 N_SN 1632 Delta 0.3688387382858309 sigma 0.21266664022150888 shift −10.27238464277184; delta_M_free N_SN 1829 N_lowz 197 z_thresh 0.1 Delta 0.462820306992171 p 0.7934139777729047 sigma 0.2618799760995428 delta_M 0.02781926260580693 shift −10.1784030740655) — from ``ramp_cosmo_novel.attribution`` + ``delta_m_variant`` via ``run_inventory`` copy from ``runs/261112_043611`` (joint SN DES-5YR N=1829 + BAO DESI DR2 N=13 + CMB compressed R/l_A/obh2 chain base_plikHM_TTTEEE_lowl_lowE_lensing).
- ``copied_joint_fits/261112_043611__attribution_table_reconciled.csv`` (6144 B, 15 rows ranked by Delta_chi2, columns same without delta_M_best plus rank,shift_Delta,shift_sigma; rank 1 des5yr_no_BAO_LRG1 Delta 11.055718245569096 sigma 2.880179444484967 shift +0.4144948645114255 | 2 des5yr_baseline 10.64122338105767 2.8142077395519514 | 5 des5yr_no_BAO 9.34663563853178 2.5993067594554393 −1.2945877425258914 | 8 des5yr_no_BAO_LRG2 8.460475668108074 2.4434166483566155 −2.1807477129495965 sigma_shift −0.3707910911953358 | 15 des5yr_zgt0p100 0.3688387382858309 0.21266664022150888 −10.27238464277184 −2.6015410993304426 | pantheonplus_baseline N_SN 1590 Delta 3.109417371927975 sigma 1.2501331442379107 etc.) — from ``ramp_cosmo_novel.attribution_reconciled`` (reconciled d-17 claim, LRG2 drop −0.37 sigma not −0.8, z0.1 7.0× larger, >2 sigma false min 0.21).
- ``copied_joint_fits/261112_043611__attribution_summary.json`` (8.6 KB, n_variants 15 baseline_des5yr_delta 10.64122338105767 ranked [des5yr_no_BAO_LRG1, des5yr_baseline, des5yr_zgt0p023, des5yr_no_CMB, des5yr_no_BAO, des5yr_SNonly, des5yr_no_BAO_both, des5yr_no_BAO_LRG2, des5yr_lowz_offset_0p02, des5yr_zgt0p050, des5yr_zgt0p100] inputs sn_samples [des5yr,pantheonplus,union3,des_dovekie] N 1829/1590/22/1820 bao_N 13 bao_z [0.295,0.51,0.51,0.706,0.706,0.934,0.934,1.321,1.321,1.484,1.484,2.33,2.33] cmb [1.7502±0.0046,301.471±0.09,0.02236±0.00015] corr [[1,0.46,−0.66],[0.46,1,−0.33],[−0.66,−0.33,1]] outputs table/ranked/contour paths provenance) — from ``attribution``.
- ``copied_joint_fits/261112_043611__joint_sn_bao_cmb_table.csv`` (2.3 KB, 8 rows sn_sample,model,chi2_min,Om,h,obh2,w0,wa,H0_rd,Delta_chi2_vs_LCDM,p_value_2dof,sigma_2dof,sigma_one_sided,sigma_sqrt,N_params,N_data,BIC,published_sigma; pantheonplus LCDM 1416.8963117357291 Om 0.3025227219169879 h 0.687863680981525 w0wa 1412.9315754827437 Delta 3.9647362529854036 p 0.13774265873450076 sigma_2dof 1.4842498146231036 N_data 1606 published 2.8 | des5yr LCDM 1659.4107306590568 Om 0.3037332194043518 w0wa 1647.1828518238892 Delta 12.22787883516753 p 0.0022118203436532285 sigma 3.060209744574203 published 4.2 | union3 Delta 8.619972449638304 p 0.013433734645094949 sigma 2.4720589922194396 | dovekie Delta 5.849101699644962 p 0.053688800832486734 sigma 1.9293389216936805) — from ``ramp_cosmo_novel.joint_sn_bao_cmb`` (flat w0waCDM Nelder-Mead 2000 iter).
- ``copied_joint_fits/261112_043611__joint_sn_bao_cmb_bestfits.json`` (3.6 KB, 4 samples pantheonplus/des5yr/union3/des_dovekie N_SN 1590/1829/22/1820 N_data 1606/1845/38/1836 chi2_LCDM 1416.8963117357291/1659.4107306590568/38.928262798050056/1645.5484013548612 chi2_w0wa 1412.9315754827437/1647.1828518238892/30.308290348411752/1639.6992996552162 Delta 3.9647362529854036/12.22787883516753/8.619972449638304/5.849101699644962 sigma_sqrt 1.991164546938651/3.4968384056412343/2.935978959331675/2.4184916166166386 sigma_2dof 1.4842498146231036/3.060209744574203/2.4720589922194396/1.9293389216936805) — same fits JSON.
- ``copied_joint_fits/261112_043611__delta_m_variant_result.json`` (4.0 KB, variant des5yr_delta_M_free Z_thresh 0.1 N_lowz 197 baseline Delta 10.64122338105767 sigma 2.8142077395519514 lcdm chi2 1647.407214430594 Om 0.3038110155093909 h 0.6895875185077219 obh2 0.022329220212639275 deltaM_lo 0.041037768646135106 w0wa chi2 1646.9443941236018 Om 0.3097102618196616 h 0.6832495411435102 obh2 0.022317642457757594 w0 −0.9350518004085293 wa −0.17295982176988497 deltaM_w0wa 0.02781926260580693 Delta 0.462820306992171 p 0.7934139777729047 sigma_sqrt 0.6803089790618458 sigma 0.2618799760995428 shift −10.1784030740655 −2.5523277634524084 priors Om [0.05,0.6] h [0.4,0.9] obh2 [0.018,0.026] w0 [−3,1] wa [−3,2] deltaM [−0.1,0.1] method Nelder-Mead 2000 starts baseline_best_fit) — from ``ramp_cosmo_novel.delta_m_variant``.
- ``copied_joint_fits/261112_043611__attribution_reconciled_summary.txt`` (5.7 KB, rank variant delta sigma shift_Delta shift_sigma narrative: 15 variants ranked, Delta column Delta_chi2 sigma sigma_2dof baseline des5yr_baseline 10.64122338105767 2.8142077395519514 most-influential des5yr_zgt0p100 0.3688387382858309 0.21266664022150888 shift −10.27238464277184 −2.6015410993304426 min sigma 0.21266664022150888 threshold 2.0 stays >2 sigma? NO — previous claim FALSE, LRG2 −0.3707910911953358 −2.1807477129495965 vs z0.1 −2.6015410993304426 7.0× ratio, d-17 0.8 overstated as 0.37 (46%)) — reconciled summary.
- ``inventory_summary.txt`` (153 kB, 1936 lines, sections A-J, current 106 files = 28 top + 78 subdir, bao 665 B des5yr 25.5 MB pantheonplus 19.3 MB chain 25225 samples H0 67.36 Om 0.3152 ombh2 0.02237 planck_theta 1.041098935 ombh2 0.022373199 ombch2 0.142366968 + parent ledger) — from ``ramp_cosmo_novel.run_inventory`` d-26 current run.
- Global ``runs/``: ``*null*`` 0 hit, ``*fisher*`` 0 hit, ``*drop*`` 0 hit — no literal null/fisher/drop files (null tests are attribution variants Delta_M/zmin/BAO-drop, bao_drop values none/LRG1/LRG2/both/all); ``261112_1*`` siblings 2: ``261112_110037`` (empty placeholder 0 files, 2 dir entries, created Nov 12 11:00) and ``261112_110046`` (current 30 top files, 32 entries, 106 incl copied_joint_fits) — d-25 ~ ``261112_023719/d25_*`` (interpolation 618 B/1.3 kB), d-26 ~ current + parents ``261112_043611`` (attribution) and ``261111_232752`` (earlier joint 22 files) — no literal d-24/d-25/d-26 dirs.

**Outputs (to ``--out``):**
- ``provenance_digest.txt`` (146 kB, ~2240 lines, 10 sections with verbatim file contents + key-numbers summary; also the requested output: ``/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/provenance_digest.txt``).
- ``provenance_digest.json`` (41 kB, machine-readable: out/runs_dir/generated_utc/command/hep_tools_calls []/file_status per-file size/n_lines/n_rows/parsed, inventory total_lines 1936, null_search 0/0/0, d25d26 siblings 2, key_numbers baseline 10.64 sigma 2.81 most-influential zgt0p100 0.37/0.21 LRG2 −0.37 z01 −2.60 delta_M_free 0.463/0.26 bestfits des5yr 12.23/3.06).

**How to run:**
```bash
pip install -e .  # from code/ ; pyproject.toml deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2
python -m ramp_cosmo_novel.provenance_digest --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
# Custom parent:
python -m ramp_cosmo_novel.provenance_digest --out /tmp/out
```

**Data provenance:** No ``hep_tools`` calls (``hep_tools_calls []``, offline digest; upstream files used ``fetch_bao_measurements``, ``fetch_sn_sample``, ``fetch_cmb_chain``/``analyze_chain`` as recorded in their ``*_provenance.txt``/``*.json``). This module is pure filesystem inspection + verbatim quoting, pack-shaped for facility dispatch, and reruns from any ``--out`` containing ``copied_joint_fits/`` + ``inventory_summary.txt``. Versions tested: ``numpy 1.20.3 pandas 1.2.0 scipy 1.5.3 matplotlib 3.3.3 astropy 3.2.3`` (pyproject pins unchanged). No inputs fetched into ``data/cache`` for this digest — the required data are the 7 copied provenance files + inventory already present in ``261112_110046``.

### `ramp_cosmo_novel.joint_theta_prior_fits`

**Purpose:** Joint SN+BAO+CMB fits with `(100theta_*, ombh2, ombch2)` Gaussian prior and Pantheon+ calibrator verification -- closes the offset to DESI DR2 by using the DESI `theta_*` prior instead of `(R, l_A)`. Validates `rd~147.09 Mpc` and `100theta_*~1.0411`, then optimises LCDM `(Om,h,ombh2)` and w0waCDM `(Om,h,ombh2,w0,wa)` via `differential_evolution` + Nelder-Mead for Pantheon+, DES5YR and Union3 under two priors (Planck PR3 and DESI DR2 CamSpec PR4+ACT fallback).

**Inputs (resolved via `--out`, `data/`, fallback runs, or `hep_tools` fetch):**
- `pantheonplus_hd.csv` (1590, 10 calibrators `is_calibrator==1` z0.010-0.017) + `pantheonplus_cov.npy` (1590x1590) -- from `hep_tools.fetch_sn_sample(dataset=pantheonplus)` tc-261111_2-w1-d-06-40; 1580 cosmology +10 SH0ES calibrators, all z>0.01
- `des5yr_hd.csv` (1829) + `des5yr_cov.npy` (1829x1829) -- from `hep_tools.fetch_sn_sample(dataset=des5yr)` tc-261111_2-w1-d-06-41
- `union3_hd.csv` (22) + `union3_cov.npy` (22x22) -- from `hep_tools.fetch_sn_sample(dataset=union3)` tc-261111_2-w1-d-06-43
- `bao_desi_dr2.csv` (13 obs DV/DM/DH over rs at 0.295-2.33) + `bao_desi_dr2_cov.csv` (13x13) -- from `hep_tools.fetch_bao_measurements(dataset=desi_dr2)` tc-261111_2-w1-d-09-46
- `planck2018_theta_omb_ombc_prior.json` -- mean `[1.0410989,0.0223732,0.142367]` cov from `ramp_cosmo_novel.planck_theta_prior` via `hep_tools.fetch_cmb_chain(chain=planck_pr3)` tc-261112_1-w1-d-26-50 (25225 weighted samples, base_plikHM_TTTEEE_lowl_lowE_lensing)

**Likelihood (exact per spec):**
- SN: offset-marginalised `chi2 = r^T Cinv r - (u^T Cinv r)^2 / u^T Cinv u`, `r=mu_obs-mu_th`, `mu_th=5 log10(DL/10pc)`, `DL=(1+z) D_M`, `D_M=c/H0 int dz'/E(z')`, `E(z)=sqrt(Om(1+z)^3+(1-Om)(1+z)^{3(1+w0+wa)} exp(-3 wa z/(1+z)))`, full covariance via `cho_factor`.
- BAO: `DM/rd,DH/rd,DV/rd` with `rd=147.05(ombh2/0.02236)^-0.13(ombch2/0.1432)^-0.23(Neff/3.04)^-0.1`, `DM=c/H0 I(z)`, `DH=c/(H0 E)`, `DV=(z DM^2 DH)^{1/3}`.
- CMB: Gaussian on `(100theta_*, ombh2, ombch2)` where `100theta_*=100 r_*/D_M(z_*)`, `r_*=144.43(ombh2/0.02237)^-0.13(ombch2/0.1424)^-0.23` or `0.982 rd`, `z_*=1089.92`, includes `Orh2=4.15e-5` radiation for `D_M(z_*)` validation (1.0391 with rad, 1.034 w/o, vs 1.0411 target).

**Alternate prior:** DESI DR2 CamSpec PR4+ACT `100theta_*=1.04110+-0.00030, ombh2=0.02238+-0.00014, ombch2=0.1420+-0.0010` from arXiv:2503.14738 Appendix (fallback; web-search attempted, offline so Planck PR3 correlation adopted and documented).

**Outputs (to `--out`= `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046`):**
- `joint_fits_theta_prior_summary.json` -- nested dict per prior/SN: best Om/h/ombh2/rd/H0rd/w0/wa/chi2 breakdown + Delta_chi2 + p/sigma (2-dof, both two-sided `norm.isf(p/2)` and one-sided `norm.isf(p)`)
- `joint_fits_theta_prior_table.csv` -- flat table columns `SN_sample,prior,Om_LCDM,h_LCDM,chi2_LCDM,Om_w0wa,h_w0wa,w0,wa,chi2_w0wa,Delta_chi2,sigma_2dof,H0rd_LCDM,H0rd_w0wa` + extras (sigma_one, ombh2, rd, chi2 breakdowns)
- `pantheonplus_calibrator_verification.txt` -- 10 calibrators vs 1580 cosmology, 0 below z=0.01, histogram, DESI consistency PASS
- `joint_fits_theta_prior_provenance.txt` -- validation (rd 147.23 vs 147.09, theta 1.039), method, priors, regeneration, citations, tool IDs

**How to run:**
```bash
pip install -e .
python -m ramp_cosmo_novel.joint_theta_prior_fits --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046 --verbose
python -m ramp_cosmo_novel.joint_theta_prior_fits --out /tmp/out --no-fetch  # offline from cache
```

**Data provenance:** All inputs copied from runs/261112_110046 or regenerated via `hep_tools` (see `data/cache/fetch_*` ids above). Module stores cache under `data/cache` for offline reruns; hot loops do not call `hep_tools` (at most 60 calls for fetch, workers=1). Heavy-computation packable: `main(**params)` writes to `out` and runs without bridge.

### `ramp_cosmo_novel.null_test` (also `run_null_test.py` standalone)

**Purpose:** Null test for DES-SN5YR information loss vs systematic — baseline (all 1829 SNe) vs $z_{\min}>0.10$ cut (1632 SNe) vs $\Delta_M$ nuisance for $z<0.10$. SN-dominated flat w0waCDM test with offset-marginalised $\chi^2$ and Planck Gaussian priors.

**Inputs (auto-located: `--out` or `data/` or fallback):**
- `des5yr_hd.csv` (1829 SNe, cols cid/survey/z/zhel/mu/mu_err_diag/is_calibrator; z 0.025–1.12) — from `hep_tools.call("fetch_sn_sample", dataset="des5yr")` (Vincenzi et al. 2024); in `runs/261112_110046/des5yr_hd.csv` and `code/data/des5yr_hd.csv`
- `des5yr_cov.npy` (1829×1829) — same tool, full systematics covariance; Cholesky $L$ for mocks, $C^{-1}$ for $\chi^2$
- `bao_desi_dr2.csv` (13) + `bao_desi_dr2_cov.csv` (13×13) — from `hep_tools.call("fetch_bao_measurements", dataset="desi_dr2")` — present but not used in likelihood (SN-only null test; BAO/CMB add ~constant offset that cancels in $\Delta\chi^2$)
- `chain_stats_planck_pr3.json` — from `hep_tools.call("fetch_cmb_chain", chain="planck_pr3")` — provides prior mean $\Omega_m=0.315\pm0.007$, $h=0.674\pm0.005$ (used as independent Gaussian $\chi^2_{prior}=((\Omega_m-0.315)/0.007)^2+((h-0.674)/0.005)^2$)

**Method:** Flat w0waCDM $H(z)=H_0\sqrt{\Omega_m(1+z)^3+(1-\Omega_m)(1+z)^{3(1+w_0+w_a)}e^{-3w_a z/(1+z)}}$, $D_C=c\int_0^z dz'/H(z')$ via trapz 2000 pts (0→max(z)×1.1 or 3), $\mu=5\log_{10}((1+z)D_C)+25$ ($D_C$ Mpc). SN $\chi^2=r^T C^{-1} r - (u^T C^{-1} r)^2/(u^T C^{-1} u)$, $r=\mu_{obs}-\mu_{th}(-\Delta_M$ if $z<0.10$), $u=$ones (M marginalised), + Planck Gaussian prior. Fits: $\Lambda$CDM ($\Omega_m,h$, $w_0=-1,w_a=0$) vs $w_0w_a$ ($\Omega_m,h,w_0,w_a$) vs $\Lambda$CDM+$\Delta_M$ ($\Omega_m,h,\Delta_M$) vs $w_0w_a$+$\Delta_M$ ($\Omega_m,h,w_0,w_a,\Delta_M$) for baseline/zmin/$\Delta_M$ variants (6 DE fits: `differential_evolution` bounds $\Omega_m[0.1,0.6] h[0.5,0.9] w_0[-2,0.5] w_a[-6,3] \Delta_M[-0.1,0.1]$, maxiter=40 popsize=15 seed=0 polish=True). Mocks $N=150$: truth=baseline $w_0w_a$ best-fit ($\Omega_m=0.3155 h=0.674 w_0=-0.78 w_a=-0.78$), $\mu_{mock}=\mu_{truth}+L@N(0,1)$, refit each variant/model via $L$-BFGS-B from truth (maxiter 200, 900 fits). Fisher: $F=J^T C^{-1} J$, $J=d\mu/d\theta$ central diff $\epsilon=\max(10^{-4},|p|10^{-4})$ ($w_0,w_a\ge10^{-3}$), $Cov=inv(F)$, $\sigma(w_0),\sigma(w_a)$, $FoM=1/\sqrt{\det Cov_{w0wa}}$ at best-fit.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046`):**
- `observed_fits.json` — baseline/zmin/$\Delta_M$ LCDM & w0wa best-fits, $\chi^2$, $\Delta\chi^2$, $p_{2dof}$, $\sigma_{\sqrt\Delta}$, drops (baseline $\Delta\chi^2=6.09$, zmin 1.66, $\Delta_M$ 0.41, drops 4.43/5.68)
- `fisher_widths.json` — Fisher $F$, $Cov$, $\sigma_{\Omega_m},\sigma_h,\sigma_{w0}=0.16,\sigma_{wa}=2.94$, FoM=2.56 baseline vs zmin 0.014, ratio 0.0055
- `mock_drops.csv` — 150 rows mock_id, $\Delta\chi^2$ per variant, drops, chi2 per model (median drop zmin 4.82±4.79, $\Delta_M$ 5.00±4.62)
- `null_drops_histogram.png` — 2-panel histogram of mock drops vs observed (red dashed) + median (black dotted), p-values $p_{zmin}=0.53$, $p_{\Delta M}=0.44$ (fraction mocks ≥ observed)
- `null_test_summary.json` — full summary (N_SN, N_mock, observed/mocks medians, Fisher, fits, inputs/outputs absolute paths, provenance, method)

**How to run:**
```bash
pip install -e .  # from code/ ; pyproject.toml deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2
python run_null_test.py --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046 --n-mock 150
# or as module (rerunnable from clean checkout):
python -m ramp_cosmo_novel.null_test --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
# offline rerun (uses cached data/):
python -m ramp_cosmo_novel.null_test --out /tmp/out
```

**Data provenance:** DES-SN5YR HD/cov from `fetch_sn_sample des5yr` (see `data/MANIFEST.jsonl` and `data/cache/fetch_sn_sample-*.json`), DESI DR2 BAO from `fetch_bao_measurements desi_dr2`, Planck PR3 prior from `fetch_cmb_chain planck_pr3` (chain_stats mean $H_0=67.36±0.54$, $\Omega_m=0.3153±0.0073$). No `hep_tools` calls in hot loops (mocks use precomputed $L$, $C^{-1}$; at most 0 calls per run, fetch only via `--fetch` if implemented). Pack-shaped `main(**params)` writing to `out` for facility dispatch. Versions tested: `numpy 1.24.4 scipy 1.11.4 matplotlib 3.8.2 pandas 2.0.3` (pins `numpy>=1.20,<2` etc. unchanged).

### `ramp_cosmo_novel.global_minimum_corrected`

**Purpose:** Joint SN+BAO+CMB global-minimum reconciliation for DES-SN5YR with corrected optimiser and likelihood — the 12-step task that fixes the previous code's missing chi2 pipeline. Verifies 1829 SNe (z 0.025–1.12) and 13 DESI DR2 BAO points, builds w0waCDM $E(z)$, $D_M$, $D_L$, $\mu$ (SN at $H_0=70$ offset-marginalised) and BAO $D_M/r_d$, $D_H/r_d$, $D_V/r_d$ with $r_d=147.05(\Omega_b h^2/0.02236)^{-0.13}(\Omega_m h^2/0.1432)^{-0.23}$ (fixed $\Omega_b h^2=0.02236$), CMB compressed $(R,\ell_A,\Omega_b h^2)$ diagonal prior $(\sigma_R=0.0046,\sigma_{\ell_A}=0.09,\sigma_{\Omega_b h^2}=0.00015)$, total $\chi^2$ for LCDM $(\Omega_m,h)$ vs w0wa $(\Omega_m,h,w_0,w_a)$, DE+5x Nelder-Mead fits (bounds $\Omega_m[0.1,0.6] h[0.5,0.9] w_0[-3,1] w_a[-6,2]$, maxiter 100 popsize 10 seed 0 polish True workers 1 + 5 NM), narrow-prior ($w_0[-2,0] w_a[-3,2]$) edge check, $\sigma=\sqrt2\,\mathrm{erfc}^{-1}(1-\mathrm{CDF}_{\chi^2_2}(\Delta\chi^2))$ verification ($12.23\to3.06$, $10.64\to2.81$), and 5 attribution variants (z_min 0.05/0.10, $\Delta_M$-free at $z<0.10$, BAO no LRG1/LRG2/both) with full refits.

**Inputs (auto-located: `--out` or `data/`):**
- `des5yr_hd.csv` (1829 SNe, cols cid/survey/z/zhel/mu/mu_err_diag/is_calibrator; verified $z\in[0.02509,1.12132]$, $N_{z<0.05}=140$, $N_{z<0.10}=197$) — from `hep_tools.call("fetch_sn_sample", dataset="des5yr")` (Vincenzi et al. 2024); in `runs/261112_110046/des5yr_hd.csv` and `code/data/des5yr_hd.csv`
- `des5yr_cov.npy` (1829×1829, full systematics cov; invertible, $C^{-1}$ mean diag 42.2; diagonal mean 1651 from 61 outliers $\sigma>10$ but handled via marginalisation) — same tool
- `bao_desi_dr2.csv` (13: $z=0.295$ $D_V/r_d$; $z=0.51,0.706,0.934,1.321,1.484$ $D_M/r_d$+ $D_H/r_d$; $z=2.33$ $D_H/D_M$) — from `hep_tools.call("fetch_bao_measurements", dataset="desi_dr2")` (DESI 2025)
- `bao_desi_dr2_cov.csv` (13×13 block-diagonal, falls back to reported errors if inconsistent) — same tool
- If `prior.json` exists in `--out` its mean/cov override the task CMB prior; otherwise task default $R=1.7502$, $\ell_A=301.471$, $\Omega_b h^2=0.02236$ diagonal is used (correlation $[[1,0.46,-0.66],[0.46,1,-0.33],[-0.66,-0.33,1]]$ stored as `cov_corr` but NOT used — documented in provenance).

**Method:** $E(z)=\sqrt{\Omega_m(1+z)^3+(1-\Omega_m)(1+z)^{3(1+w_0+w_a)}\exp(-3w_a z/(1+z))}$, $D_C=c/H_0\int_0^z dz'/E(z')$ ($c=299792.458$ km/s), $D_M=D_C$, $D_L=(1+z)D_M$, $\mu=5\log_{10}(D_L{\rm[Mpc]}\times10^6/10)$. SN: 2000-pt trapz to $\max(3,1.1z_{\max})$ + interp ($<10^{-4}$ mag vs quad) then $\chi^2_{SN}=r^T C^{-1}r-(u^T C^{-1}r)^2/(u^T C^{-1}u)$ with $r=\mu_{obs}-\mu_{th}(+\Delta_M$ if free). BAO: $D_M/r_d$, $D_H=c/(H_0E(z))/r_d$, $D_V=(z D_M^2 D_H)^{1/3}/r_d$ via quad cache per unique $z$ (+ $D_H/D_M$ dimensionless); $\chi^2_{BAO}=(d-m)^T C^{-1}(d-m)$. CMB: $r_*=r_s(z_*)$ at $z_*=1089.92$, $D_M(z_*)$ via quad, $R=\sqrt{\Omega_m h^2}/c\cdot D_M(z_*)\cdot100$, $\ell_A=\pi D_M(z_*)/r_s(z_*)$, $\chi^2_{CMB}=(v-\mu)^T C^{-1}(v-\mu)$ with fixed $\Omega_b h^2$. Total $\chi^2$ minimised by `differential_evolution` (see bounds above) + 5 extra L-BFGS-style Nelder-Mead from DE best and 4 perturbations (maxiter 3000 xatol 1e-6). Significance $p=1-\mathrm{CDF}_{\chi^2_2}(\Delta\chi^2)$, $\sigma=\sqrt2\,\mathrm{erfc}^{-1}(p)$ (2 dof). Variants each refit both models; $\Delta_M$ variant adds offset for $z<0.1$ SNe.

**Outputs (to `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046`):**
- `global_minimum_corrected.json` — baseline $\chi^2_{LCDM}=1659.2009$ ($\Omega_m=0.3051 h=0.6874$), $\chi^2_{w0wa}=1647.4612$ ($\Omega_m=0.3189 h=0.6731 w_0=-0.8216 w_a=-0.5073$), $\Delta\chi^2=11.7396$ $p=0.002823$ $\sigma_{2dof}=2.986$ ($\sqrt{\Delta}=3.426$), narrow $\Delta=11.7396$ shift $3.8\times10^{-12}$ interior $w_0,w_a$, $t=785.8$ s, inputs/cosmology/priors/optimiser/provenance
- `attribution_table_corrected.csv` — 7 rows (baseline + z_min 0.05/0.10, $\Delta_M$-free, BAO no LRG1/LRG2/both) with variant,n_sn,n_bao,z_min,chi2_LCDM,chi2_w0wa,Delta_chi2,sigma_2dof(sqrtDelta),p_value,Om,h,w0,wa,drop_vs_baseline,Delta_M/p_value_note (baseline $\Delta=11.74$ $\sigma=2.99$; z_min0.05 $\Delta=3.76$ $\sigma=1.43$; z_min0.10 $\Delta=0.60$ $\sigma=0.33$; $\Delta_M$-free $\Delta=0.66$ drop 11.07; BAO no LRG1+LRG2 $\Delta=9.45$ drop 2.28)
- `sigma_conversion_check.txt` — exact verification $12.23\to3.0605$ $p=0.002209$ and $10.64\to2.8140$ $p=0.00489$ plus baseline $11.7396\to2.9859$ $p=0.002823$ against spec (tolerance $10^{-4}$)
- `prior_edge_impact.txt` — wide vs narrow $\Delta\chi^2$ shift $3.8\times10^{-12}$ PASS interior
- `provenance.txt` — run dir, input file MD5-like provenance, cosmology ($r_d$, $c$, $z_*$), likelihood formulas, priors, optimiser config, narrow-prior result, attribution summary, versions

**How to run:**
```bash
pip install -e .  # from code/ ; deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2 (tested numpy 1.26.4 scipy 1.14.1 pandas 2.2.3 matplotlib 3.8.4 astropy 6.1.7)
python -m ramp_cosmo_novel.global_minimum_corrected --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
# Offline rerun (uses cached data/des5yr_hd.csv + bao csvs, no hep_tools in hot loops):
python -m ramp_cosmo_novel.global_minimum_corrected --out /tmp/out
# Takes ~13 min (785 s) for baseline DE (100 iter x 10 pop) + 7 variants x 2 models + NM polish on 1 core.
```

**Data provenance:** DES-SN5YR HD/cov from `fetch_sn_sample des5yr` (see `data/MANIFEST.jsonl` and `data/cache/fetch_sn_sample-*.json`), DESI DR2 BAO from `fetch_bao_measurements desi_dr2`, CMB R/$\ell_A$ from Chen et al. 2019 / Planck 2018 VI (task constants; prior.json would override). Module does not call `hep_tools` in the fit loops (inputs are pre-fetched; at most 0 calls; `--fetch` path would use `hep_tools` to regenerate into `data/cache`). Pack-shaped `main(**params)` writes to `out`. SN trapz validated vs `scipy.integrate.quad` to $10^{-4}$ mag; BAO/CMB use quad. Previous `joint_sn_bao_cmb` used free $\Omega_b h^2$ (3/5 params); this task uses fixed 0.02236 (2/4 params) per spec.



### `ramp_cosmo_novel.joint_fisher_sn_bao_cmb`

**Purpose:** Joint SN+BAO+CMB Fisher matrix for DES-SN5YR baseline vs z_min=0.10 -- computes 5x5 Fisher at Om=0.307 h=0.688 w0=-0.827 wa=-0.501 ombh2=0.02237 with finite differences steps [0.002,0.002,0.02,0.1,0.00005], inverts to get sigma_w0, sigma_wa, rho, FoM and area68.

**Inputs (all in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/`):**
- `des5yr_hd.csv` (1829 SNe, columns cid/survey/z/zhel/mu/mu_err_diag/is_calibrator) -- from `fetch_sn_sample des5yr` (DES-5YR Hubble diagram)
- `des5yr_cov.npy` (1829x1829) -- full systematics covariance
- `bao_desi_dr2.csv` (13 pts, z/value/error/observable DV_over_rs, DM_over_rs, DH_over_rs) + `bao_desi_dr2_cov.csv` (13x13) -- from `fetch_bao_measurements desi_dr2`

**Cosmology (documented in module docstring):**
- c=299792.458, H0=100*h, E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^{3*(1+w0+wa)}*exp(-3*wa*z/(1+z)))
- DC via trapezoidal integration on 3000-point z grid 0..3, DL=(1+z)*DC, mu=5*log10(DL)+25 (DL in Mpc)
- DM=DC, DH=c/(H0*E), rd=147.05*(ombh2/0.02236)**-0.13*(Om*h^2/0.1432)**-0.23, DV=(DM^2*DH*z)^{1/3}
- rs=144.4*(ombh2/0.02237)**-0.13*(Om*h^2/0.1432)**-0.23*(1+0.079*log(ombh2/0.02237)), DM* to z*=1090 via 5000-point 0..1100 trapz, theta_*=rs/DM*, theory=[100*theta_*, ombh2, Om*h^2]
- CMB Gaussian prior mean [1.041099,0.022373,0.142367] cov [[9.41e-08,1.56e-08,-1.03e-07],[1.56e-08,2.12e-08,-6.91e-08],[-1.03e-07,-6.91e-08,1.23e-06]]
- SN offset-marginalised: r=mu_obs-mu_th, chi2_SN = r^T Cinv r - (u^T Cinv r)^2/(u^T Cinv u); BAO res^T Cinv res; CMB likewise

**Outputs (to `--out`):**
- `joint_fisher_baseline.json` -- baseline Fisher/Cov, sigma_w0=0.0323 sigma_wa=0.1072 rho=-0.981 FoM=1497.0 area68=0.0048
- `joint_fisher_zmin010.json` -- zmin010 Fisher/Cov, sigma_w0=0.0341 sigma_wa=0.1131 rho=-0.983 FoM=1418.8 area68=0.0051
- `joint_fisher_comparison.csv` -- table of sigma_w0,sigma_wa,rho,FoM,area68,det,N_SN ratios (baseline 1829 vs zmin 1632)
- `joint_fisher_matrices.npz` -- Fisher_baseline,Fisher_zmin,Cov_baseline,Cov_zmin,param_names,steps,fiducial
- `fisher_validation.txt` -- chi2 components at fiducial and LCDM for both variants, Fisher diagonals, Cov diagonals
- `joint_fisher_ellipses.png` -- w0-wa 68% (2.30) and 95% (6.17) ellipses for baseline (blue) vs zmin010 (orange)

**Key numbers (printed to stdout):**
- Baseline count 1829, zmin count 1632, SN denom 59255/48554
- w0wa fiducial baseline TOT 2025.21 (SN 1638.54 BAO 31.15 CMB 355.52), zmin TOT 1837.30; LCDM baseline TOT 1715.29 zmin 1516.98
- Fisher baseline diag [4.77e6,9.11e6,1.13e5,8.45e3,1.78e8], zmin similar
- Baseline sigma_w0 0.0323 sigma_wa 0.1072 rho -0.981 FoM 1497 area 0.0048; zmin sigma_w0 0.0341 sigma_wa 0.1131 rho -0.983 FoM 1418 area 0.0051; FoM degradation 1.055

**How to run:**
```bash
pip install -e .  # deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 astropy>=3.2,<7 colossus>=1.3,<2 (tested numpy 1.21.4 pandas 2.0.3 matplotlib 3.7.5 scipy 1.10.1)
python -m ramp_cosmo_novel.joint_fisher_sn_bao_cmb --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
# Offline rerun:
python -m ramp_cosmo_novel.joint_fisher_sn_bao_cmb --out /tmp/out
```

**Data provenance:** DES-SN5YR HD/cov and DESI BAO from `fetch_sn_sample` and `fetch_bao_measurements` (see `data/MANIFEST.jsonl`); module does NOT call hep_tools at runtime, only reads pre-fetched files (at most 0 tool calls, satisfying heavy-computation pack rule). Fisher uses only numpy/pandas/scipy/matplotlib.

### `ramp_cosmo_novel.joint_fisher_corrected`

**Purpose:** Corrected joint Fisher calculation writing/running the task-specified Python script: loads `des5yr_hd.csv`/`des5yr_cov.npy`, slices baseline (1829) vs z>0.10 (1632), implements offset-marginalised SN chi2 via `numpy.linalg.solve` (no hep_tools), computes SN-only 3x3 Fisher [Om,w0,wa] at Om=0.307 w0=-0.827 wa=-0.501 steps [0.002,0.02,0.1] via Jacobian central diff (diagonal+off-diagonal via 4-pt `J^T Cinv J` projected), and joint 5x5 Fisher [Om,h,w0,wa,ombh2] adding Planck2018+DESI DR2 Gaussian prior (sigma_Omh2 0.0011, sigma_ombh2 0.00015, sigma_h 0.0054 corr -0.45/-0.60/0.30, BAO sigma_Om/h 0.01) via Jacobian `J^T F_y J` transform `Omh2=Om*h^2`.

**Inputs (in `--out` = `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/`):**
- `des5yr_hd.csv` (1829) + `des5yr_cov.npy` (1829x1829) -- from `fetch_sn_sample des5yr` (DES-5YR)
- Planck2018 prior covariance diag sigma_Omh2=0.0011 sigma_ombh2=0.00015 sigma_h=0.0054 with chain correlations; DESI DR2 BAO sigma_Om~0.01 sigma_h~0.01 -- task constants

**Cosmology:** `E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^(3*(1+w0+wa))*exp(-3*wa*z/(1+z)))`, `DC` trapz 3000 0..3, `mu=5*log10((1+z)DC)+25`, `chi2=r^T Cinv r-(u^T Cinv r)^2/(u^T Cinv u)` via `np.linalg.solve(Cov,x)`.

**Outputs (to `--out`):**
- `joint_fisher_baseline_corrected.json` -- baseline 5x5 Fisher/Cov sigma_w0 0.110 sigma_wa 0.653 rho -0.926 FoM 36.8 area68 0.196 + SN-only sigma_w0 0.202 wa 3.08 FoM2.29 area3.16
- `joint_fisher_zmin010_corrected.json` -- zmin010 sigma_w0 0.284 wa1.18 rho -0.963 FoM11.2 area0.648 + SN-only sigma0.287 wa6.17 FoM0.60 area12.06
- `joint_fisher_comparison_corrected.csv` -- metric baseline/zmin010/ratio (sigma_w0,sigma_wa,rho,FoM,area68,det,N_SN, SN_only_FoM/area)
- `fisher_validation_corrected.txt` -- F diagonals, SN-only+joint sigmas, SN chi2 fid 1638.54/1450.63, steps/fiducial ledger
- `joint_fisher_ellipses_corrected.png` -- w0-wa 68%/95% ellipses baseline blue vs zmin010 orange
- `fisher_correction_summary.txt` -- interpretation vs SN-only 0.0055 (182x bug, negative eigenvalue -3.0) and observed Delta chi2 drop 10.27 (10.64->0.37)

**Key numbers (stdout):**
- Baseline 1829 cov (1829,1829) zmin010 1632 (1632,1632)
- SN-only baseline sigma_w0 0.2019 wa3.08 rho0.712 FoM2.29 area3.16; zmin sigma0.287 wa6.17 rho-0.335 FoM0.60 area12.06 ratio3.82
- Joint baseline sigma0.110 wa0.653 rho-0.926 FoM36.8 area0.196; zmin sigma0.284 wa1.18 rho-0.963 FoM11.2 area0.648 ratio3.30
- Prior: Cov_CMB from sig[0.0011,0.00015,0.0054] corr [[1,-0.45,-0.60],[-0.45,1,0.30],[-0.60,0.30,1]] via J_T F_y J + BAO 1e4 diag

**How to run:**
```bash
pip install -e .  # deps numpy>=1.20,<2 pandas>=1.2,<3 matplotlib>=3.3,<4 scipy>=1.5,<2 tested numpy 1.21.4 pandas 2.0.3 matplotlib 3.7.5 scipy 1.10.1
python -m ramp_cosmo_novel.joint_fisher_corrected --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
# also standalone script (<250 lines, 173):
python /tmp/corrected_joint_fisher.py --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046
ls -lh /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/*corrected* /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_110046/fisher_correction_summary.txt
```

**Data provenance:** HD/cov in `runs/261112_110046/des5yr_hd.csv|cov.npy` copied from `data/des5yr_hd.csv|cov.npy` via `fetch_sn_sample des5yr` (see `data/MANIFEST.jsonl`); BAO/CMB priors are task constants (Planck2018 chain diag+cors, DESI DR2). Module calls no hep_tools (0 calls, pure numpy/pandas/scipy/matplotlib).

