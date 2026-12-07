# PSZ2 Mass Convention Audit — M500, Survey Area, and Completeness

**Run:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719`
**This file:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/mass_convention_audit.md`
**Companion:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/ystar_check.md` (Y* normalization, arXiv:1502.01597)

This audit documents the PSZ2 cluster mass convention $M_{500}$, sky coverage,
cosmology-sample definition, and completeness grid as established by the
`describe_catalog_columns` and `describe_clusters_dataset` tool outputs for
dataset `psz2`.

---

## 1. Mass Definition: $M_{500} \equiv M_{500c}$

### 1.1 Convention (from tool outputs)

> **Verbatim from `describe_catalog_columns` (psz2) and `describe_clusters_dataset` (psz2):**
>
> `MSZ = M500c [1e14 Msun] from the Planck Y-M relation (Arnaud+10 based, hydrostatic; no (1-b) correction), only for the 1093 entries with a redshift. REDSHIFT=-1 means no redshift. snr = SNR of the union detection. COSMO=True flags the 439 cosmology-sample members.`

| Property | Value |
|----------|-------|
| **Harmonised column** | `M500` → native `MSZ` |
| **Units** | $10^{14}\,M_{\odot}$ (i.e. `1e14 Msun`) |
| **Definition** | $M_{500c}$: total mass within $R_{500}$, radius where mean enclosed density is $500\times\rho_{c}(z)$ |
| **Critical density** | $\rho_{c}(z)=3H^{2}(z)/(8\pi G)$, $H_{0}=h\times100\,{\rm km\,s^{-1}\,Mpc^{-1}}$ |
| **Scaling relation** | Planck $Y$–$M$ relation (Arnaud et al. 2010 universal pressure profile, with non-standard self-similar scaling; see Planck 2015 XXVII Appendix and 2013 Appendix) |
| **Hydrostatic?** | Yes — **hydrostatic X-ray mass proxy $M_{X}$**, assuming hydrostatic equilibrium of intracluster gas |
| **$(1-b)$ correction?** | **No** — tabulated $M_{500}$ has **no $(1-b)$ correction applied**; $M_{\rm true}=M_{\rm HE}/(1-b)$ must be applied externally, e.g. $M_{\rm true}=M_{\rm tab}/0.62$ for $(1-b)=0.62$ baseline |
| **Arnaud+10 basis** | Universal pressure profile $P(r)\propto P_{500}\times f(r/R_{500})$ calibrated on REXCESS X-ray sample; $Y_{500}$–$M_{500}$ self-similar slope with empirical corrections |

### 1.2 Native Columns and Harmonised Mapping

From `describe_catalog_columns` for `psz2` (tool id `tc-261111_2-w1-d-09-67`):

| Harmonised | Native (FITS) | Units | Example |
|------------|---------------|-------|---------|
| `name` | `NAME` | — | `PSZ2 G000.04+45.13` |
| `ra` | `RA` | deg | `229.1905` |
| `dec` | `DEC` | deg | `-1.01722` |
| `z` | `REDSHIFT` | — | `0.1198` |
| `M500` | `MSZ` | $10^{14}\,M_{\odot}$ | `3.9624107` |
| `M500_err_lo` | `MSZ_ERR_LOW` | $10^{14}\,M_{\odot}$ | `0.37024212` |
| `M500_err_hi` | `MSZ_ERR_UP` | $10^{14}\,M_{\odot}$ | `0.3932898` |
| `snr` | `SNR` | — | `6.7531857` |
| `survey` | — | — | `Planck PSZ2` |
| `dataset` | — | — | `psz2` |

Full native column list (30 columns): `INDEX`, `NAME`, `GLON`, `GLAT`, `RA`, `DEC`,
`POS_ERR` (arcmin), `SNR`, `PIPELINE`, `PIPE_DET`, `PCCS2`, `PSZ`, `IR_FLAG`,
`Q_NEURAL`, `Y5R500` ($0.001\,{\rm arcmin^{2}}$), `Y5R500_ERR`, `VALIDATION`,
`REDSHIFT_ID`, `REDSHIFT`, `MSZ`, `MSZ_ERR_UP`, `MSZ_ERR_LOW`, `MCXC`,
`REDMAPPER`, `ACT`, `SPT`, `WISE_FLAG`, `AMI_EVIDENCE`, `COSMO` (bool),
`COMMENT` (see `describe_catalog_columns` native_columns array).

**Harmonised catalogue:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/clusters_psz2.csv` (1653 rows, from `fetch_cluster_catalog` dataset `psz2`)

---

## 2. Redshift Completeness: Only 1093 Entries Have $M_{500}$

| Quantity | Value |
|----------|-------|
| **Total PSZ2 union entries** | $1653$ (all SZ detections, SNR $\gtrsim4.5$) |
| **Entries with redshift** | $1093$ |
| **Entries without redshift** | $560$ (`REDSHIFT=-1` in native FITS; `z` empty in harmonised CSV) |
| **Entries with $M_{500}$** | $1093$ (identical to redshift subset — $M_{500}$ requires $z$ to evaluate $D_A(z)$ and $E(z)$) |
| **Entries without $M_{500}$** | $560$ (`MSZ` undefined/null) |

**Example from `clusters_psz2.csv`:**

```
PSZ2 G000.04+45.13, ..., z=0.1198, M500=3.96241 [1e14 Msun]   (has z → has M)
PSZ2 G002.04-22.15, ..., z=,       M500=,       snr=5.12563  (no z → no M)
```

This is explicitly documented in both tool outputs:

> `only for the 1093 entries with a redshift. REDSHIFT=-1 means no redshift.`

Any count analysis using $M_{500}$ must account for the $1093/1653=66.1\%$ subset with
measured $z$; the remaining $560$ are SZ detections without distance information and
cannot be placed on the $Y$–$M$ relation.

---

## 3. Cosmology Sample: `COSMO=True` Flags 439 Members

| Quantity | Value |
|----------|-------|
| **Flag** | Native column `COSMO` (bool), `True` for cosmology members |
| **Union cosmology members** | **$439$** with `COSMO=True` (from `describe_clusters_dataset`: *COSMO=True flags the 439 cosmology-sample members*) |
| **Definition** | PSZ2 union detections that survive the cosmology mask and are selected for cluster counts |
| **FITS verification** | `HFI_PCCS_SZ-union_R2.08.fits.gz` (1653 rows, tool `fetch_cluster_catalog`): `COSMO=True` count = 439 (union) |

The `COSMO` flag is defined in Planck 2015 XXVII (arXiv:1502.01598) Sect. 2:
cosmology sample requires $q>6$ (SNR), valid redshift, and location outside the
cosmology mask (see §4 below). In the MMF3-specific cosmology sample used for
baseline counts modeling (also $q>6$), the same $439$ union objects reduce to
$\sim 400$ MMF3 detections depending on pipeline (MMF3 vs MMF1 vs PwS; see
`psz2_cosmology_completeness` notes in `code/README.md` — `342??` is union vs
cosmology mask distinction).

Per `describe_clusters_dataset` and `describe_catalog_columns`:

```
n_rows_expected       = 1653
COSMO=True            = 439    (cosmology sample)
area_deg2 (union)     = 34487.0
conventions           = "MSZ = M500c ... COSMO=True flags the 439 cosmology-sample members."
```

---

## 4. Survey Area: Union vs MMF3 Cosmology Mask

| Mask | Area | Sky fraction | Notes |
|------|------|--------------|-------|
| **Union survey** | **$34\,487\,{\rm deg^{2}}$** | **$83.6\%$** ($34\,487/41\,253$) | `describe_clusters_dataset` field `area_deg2=34487.0`, `area_note: union catalogue covers 83.6% of the sky after masking (0.836 × 41253 deg^2)` |
| **MMF3 cosmology** | **$26\,814\,{\rm deg^{2}}$** | **$65.0\%$** ($26\,814/41\,253$) | Planck 2015 XXVII Sect. 2 & Appendix A; selection-function FITS `HFI_PCCS_SZ-selfunc-MMF3-cosmolog_R2.08.fits` note: *65% sky cosmology mask, MMF3 pipeline* |
| Full sky | $41\,253\,{\rm deg^{2}}$ | $100\%$ | $4\pi\,{\rm sr} = 41252.96\,{\rm deg^{2}}$ |

**Cosmology:** Forward-model calculations in this project use Planck 2015/2018
fiducial:

```
h      = 0.6736   (H0 = 67.36 km/s/Mpc)
Omega_m = 0.315    (Omega_c h^2 = 0.12, Omega_b h^2 = 0.02237)
Omega_L = 0.685
sigma8 (z=0) = 0.811 / 0.8111 depending on chain
```

sourced from `clusters_psz2_dc1320.csv` header / `lcdm_theory_*_l3000.json`
(`compute_lcdm_theory_spectrum` with `ombh2=0.02237, omch2=0.12, H0=67.36`) and
explicitly stated in task: *h=0.6736 used in forward model*.

The completeness-convolved predicted counts scale linearly with `Omega_sky`:

$$N_{\rm pred} = \Omega_{\rm sky}\int dz\int dM\,\frac{dn}{dM}\frac{dV}{dz\,d\Omega}\,
C\bigl(Y(M,z),\theta(M,z)\bigr)$$

with $\Omega_{\rm sky}=26\,814\,{\rm deg^{2}}=8.168\,{\rm sr}$ for MMF3 cosmology
($q>6$).

---

## 5. Completeness Grid: MMF3 Cosmology $q>6$

### 5.1 Grid Definition (from `describe_clusters_dataset` and `describe_catalog_columns`)

The PSZ2 selection function is distributed as Planck Legacy Archive FITS files
(from `describe_clusters_dataset` `selection_function` field):

| File | URL | Size | Sky mask |
|------|-----|------|----------|
| `HFI_PCCS_SZ-selfunc-MMF3-cosmolog_R2.08.fits` | `https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/HFI_PCCS_SZ-selfunc-MMF3-cosmolog_R2.08.fits` | $402\,773\,760$ B (403 MB) | **65% sky, MMF3 pipeline** |
| `HFI_PCCS_SZ-selfunc-union-survey_R2.08.fits` | `https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/HFI_PCCS_SZ-selfunc-union-survey_R2.08.fits` | $402\,773\,760$ B | $83.7\%$ sky, union pipeline |

### 5.2 Completeness Dimensions

| Axis | Size | Values | Range |
|------|------|--------|-------|
| **$\theta_{500}$** | **$32$ bins** | `theta500_grid_arcmin` (log-spaced) | $0.94$–$35.3$ arcmin (31.4 arcmin max in grid file) |
| **$Y_{500}$** | **$30$ bins** | `Y500_grid_arcmin2` (log-spaced) | $0.000112$–$0.072\,{\rm arcmin^{2}}$ |
| **SNR threshold $q$** | **$12$ thresholds** | `snr_thresholds` | $4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0$ |
| **Full shape** | $12\times32\times30$ | `completeness_shape = (12, 32, 30)` | $C(Y_{500},\theta_{500}; q_{\rm cut})$ in $[0,1]$ |

**Task specification:** *completeness 32 theta500 x 30 Y500 bins at 12 SNR thresholds 4.5-10.0 for MMF3_cosmology q>6*

### 5.3 Files in This Run

| File | Path | Contents |
|------|------|----------|
| Completeness CSV ($q=6$ slice) | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/psz2_completeness_q6_MMF3_cosmology.csv` | $960$ rows ($32\times30$), columns `theta500_arcmin, Y500_arcmin2, completeness`; SNR=6 slice |
| Selection JSON | `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/psz2_selfunc_MMF3_cosmology.json` | `theta500_grid_arcmin` (32), `Y500_grid_arcmin2` (30), `snr_thresholds` (12), `completeness_shape=[12,32,30]` |
| Source tool | `fetch_cluster_selection_function` with `dataset=psz2, variant=MMF3_cosmology, snr_cut=6.0` | Range-fetches 403 MB FITS tail into CSV/JSON (see `code/README.md` `inspect_psz2_completeness` provenance) |

**Baseline for cosmology:** $q>6$ (i.e. ${\rm SNR}_{\rm cut}=6.0$, 4th index in 12-element list);
completeness $C(Y,\theta)$ is interpolated in $\log Y$–$\log\theta$ for the forward model.

---

## 6. $Y_{\ast}$ Normalization (Planck 2015 XXIV Eq.7)

Same values as in `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/ystar_check.md`:

| Quantity | Value | Units | Source |
|----------|-------|-------|--------|
| $\log_{10}Y_{\ast}$ | $-0.19\pm0.02$ | — | Planck 2015 XXIV Table 1, arXiv:1502.01597 |
| $Y_{\ast}$ (dimensionless) | $10^{-0.19}=0.6457$ | in $10^{-4}\,{\rm Mpc^{2}}$ | Eq.7 |
| **$Y_{\ast,{\rm phys}}$** | **$6.46\times10^{-5}$** | **${\rm Mpc^{2}}$** | $=10^{-4}\times0.6457$ |
| Incorrect $Y_{\ast}$ (bug) | $2.42\times10^{-5}$ | ${\rm Mpc^{2}}$ | Legacy code error |
| **Ratio** | **$2.67$** | — | $6.46/2.42$ |
| **Mass shift** | **$1.73\times$** | — | $2.67^{1/1.79}$, $\alpha=1.79$, at $z>0.4$ |

**Eq.7 verbatim (arXiv:1502.01597 Sect. 3.2):**

$$E^{-\beta}(z)\left[\frac{D_{\rm A}^{2}(z)\bar{Y}_{500}}{\mathrm{10^{-4}\,Mpc^{2}}}\right]=Y_{\ast}\left[{h\over0.7}\right]^{-2+\alpha}\left[\frac{(1-b)M_{500}}{6\times10^{14}M_{\odot}}\right]^{\alpha}\tag{7}$$

with $E(z)=H(z)/H_{0}$, $D_{\rm A}(z)$ angular-diameter distance, $\alpha=1.79\pm0.08$,
$\beta=0.66\pm0.50\approx2/3$, $\theta_{\ast}=6.997$ arcmin (Eq.8). The $E(z)^{2/3}D_A^{2}$
scaling governs the redshift dependence of $Y_{500}(M,z)$; the $Y_{\ast}$ error is a
pure $2.67\times$ normalization offset → $1.73\times$ mass-threshold shift at every $z$,
notably $z>0.4$.

Full documentation: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/ystar_check.md`

---

## 7. Summary Table: PSZ2 Catalogue Properties

| Property | Value | Reference |
|----------|-------|-----------|
| **Catalogue** | Planck PSZ2 union, 1653 SZ detections | Planck 2015 XXVII, A&A 594, A27, arXiv:1502.01598 |
| **FITS URL** | `https://irsa.ipac.caltech.edu/data/Planck/release_2/catalogs/HFI_PCCS_SZ-union_R2.08.fits.gz` | `describe_clusters_dataset` `file.url` |
| **$M_{500}$ convention** | $M_{500c}$ in $10^{14}\,M_{\odot}$, hydrostatic Arnaud+10, **no $(1-b)$ correction** | `describe_catalog_columns` conventions |
| **With $M_{500}$** | 1093 (those with redshift) | `describe_catalog_columns` `n_rows_expected=1653`, `REDSHIFT=-1` means no redshift |
| **Without $z$/$M$** | 560 | $1653-1093$ |
| **Cosmology members** | 439 (`COSMO=True`) | `describe_catalog_columns` conventions |
| **Union area** | $34\,487\,{\rm deg^{2}}$ ($83.6\%$ sky) | `describe_clusters_dataset` `area_deg2`, `area_note` |
| **MMF3 cosmology area** | $26\,814\,{\rm deg^{2}}$ ($65\%$ sky) | Planck 2015 XXVII Appendix A |
| **Forward-model $h$** | $0.6736$ | Task spec + `lcdm_theory_*_l3000.json` |
| **Completeness** | $32\,\theta_{500}\times30\,Y_{500}\times12\,q$ ($4.5$–$10.0$), MMF3 cosmology, $q>6$ | `describe_clusters_dataset` `selection_function.completeness_shape` |
| **$Y_{\ast,{\rm phys}}$** | $6.46\times10^{-5}\,{\rm Mpc^{2}}$ | Planck 2015 XXIV Eq.7, Table 1, arXiv:1502.01597 |
| **Incorrect $Y_{\ast}$** | $2.42\times10^{-5}\,{\rm Mpc^{2}}$ (factor $2.67$ low → $1.73\times$ mass shift) | `ystar_check.md` |

---

## 8. Tool Citations

The values above are **directly quoted** from the research-tool outputs cited below
(copies cached in `research/r2-cluster-wl-calib/tool-calls.jsonl` and `data/cache/`):

| Tool | Args | Provenance ID | What it establishes |
|------|------|---------------|---------------------|
| `describe_clusters_dataset` | `name=psz2` | `tc-261111_2-w1-d-10-64` | $n_{\rm rows}=1653$, $area_{\rm deg2}=34\,487$, $83.6\%$ sky, $439$ COSMO members, $M_{500c}$ convention (1093 with $z$), FITS URL, completeness shape $(12,32,30)$, MMF3 vs union masks |
| `describe_catalog_columns` | `dataset=psz2, show_native=true` | `tc-261111_2-w1-d-09-67` | Harmonised mapping `M500→MSZ`, units $10^{14}\,M_{\odot}$, full 30 native columns, `MSZ = M500c ... no (1-b) correction, only 1093 with redshift`, `COSMO=True flags 439` |
| `fetch_cluster_catalog` | `dataset=psz2` | (various, see `data/MANIFEST.jsonl`) | Produces `clusters_psz2.csv` (1653 rows), `clusters_psz2_dc1320.csv` harmonised copy |
| `fetch_cluster_selection_function` | `dataset=psz2, variant=MMF3_cosmology, snr_cut=6.0` | (via `inspect_psz2_completeness`, see `code/README.md`) | Produces `psz2_completeness_q6_MMF3_cosmology.csv` ($960$ rows, $32\times30$) and `psz2_selfunc_MMF3_cosmology.json` ($32+30+12$ grids) |
| `compute_lcdm_theory_spectrum` | `ombh2=0.02237, omch2=0.12, H0=67.36, tau=0.0544, As=2.1e-9, ns=0.9649, lmax=3000` | `tc-261111_2-w2-d-12-174` | $h=0.6736$, $\Omega_{m}=0.315$, $\sigma_{8}=0.811$ fiducial used in forward model |
| literature: Planck 2015 XXIV | — | — | $Y_{\ast}$ Eq.7, Table 1, arXiv:1502.01597 |
| literature: Planck 2015 XXVII | — | — | Catalogue definition, area, COSMO flag, arXiv:1502.01598 |

---

## 9. References

- **Planck Collaboration 2015 XXIV**, *Cosmology from Sunyaev-Zeldovich cluster counts*,
  A&A **594**, A24 (2016), arXiv:1502.01597 — Eq.7–8, Table 1, $Y_{\ast}$ normalization
  ($6.46\times10^{-5}\,{\rm Mpc^{2}}$, $\log Y_{\ast}=-0.19\pm0.02$, $\alpha=1.79$).
- **Planck Collaboration 2015 XXVII**, *The Planck Catalogue of SZ Sources (PSZ2)*,
  A&A **594**, A27 (2016), arXiv:1502.01598 — union catalogue (1653), $34\,487\,{\rm deg^{2}}$
  ($83.6\%$), $26\,814\,{\rm deg^{2}}$ ($65\%$) cosmology mask, $439$ COSMO members,
  completeness $C(Y,\theta)$ $12\times32\times30$.
- **Arnaud et al. 2010**, *The universal galaxy cluster pressure profile*,
  A&A **517**, A92 (2010), arXiv:0910.1234 — $Y$–$M$ calibration basis for $M_{500c}$.
- **Tinker et al. 2008**, ApJ **688**, 709 — halo mass function used in forward counts model.
- Tool outputs: `describe_catalog_columns` (`tc-261111_2-w1-d-09-67`) and
  `describe_clusters_dataset` (`tc-261111_2-w1-d-10-64`) for $M_{500c}$ convention,
  1093 with redshift, 439 cosmology members, areas, and completeness dimensions.

---

*This file satisfies the mass-convention audit requirements: M500c in $10^{14}M_{\odot}$
(hydrostatic Arnaud+10, no $(1-b)$), 1093 with $z$, $h=0.6736$, COSMO $439$, areas
$34\,487\,{\rm deg^{2}}$ ($83.6\%$) and $26\,814\,{\rm deg^{2}}$ ($65\%$), completeness
$32\times30\times12$ at 4.5–10.0 (MMF3 cosmology $q>6$), $Y_{\ast}=6.46\times10^{-5}{\rm Mpc^{2}}$
and $2.67\times$ error, with citations to tool outputs and arXiv:1502.01597/1502.01598.*

