# HEP-Genesis-Agent test session — 2026-12-07-v054-cosmo-cosmo

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: cosmo
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 12 total, 11 pass, 1 flagged
- Storage: test tree 2.69 GB (free 56.2 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | K1-sn | quick | ✅ PASS | 213.0s | exit 0 with substantive output |
| 2 | K2-bao | quick | ✅ PASS | 108.4s | exit 0 with substantive output |
| 3 | K3-gswlc | quick | ✅ PASS | 234.5s | exit 0 with substantive output |
| 4 | K4-cmb | quick | ✅ PASS | 117.9s | exit 0 with substantive output |
| 5 | K5-wl | quick | ✅ PASS | 130.0s | exit 0 with substantive output |
| 6 | K6-clusters | quick | ✅ PASS | 142.7s | exit 0 with substantive output |
| 7 | K7-dispatch | quick | ✅ PASS | 289.4s | exit 0 with substantive output |
| 8 | K8-multi | quick | ✅ PASS | 193.7s | exit 0 with substantive output |
| 9 | K9-bbn | quick | ✅ PASS | 344.2s | exit 0 with substantive output |
| 10 | K10-gaia | quick | 🚩 FLAG | 245.5s | traceback present (run may have continued) |
| 11 | K11-spectra | quick | ✅ PASS | 243.7s | exit 0 with substantive output |
| 12 | K12-lattice | quick | ✅ PASS | 427.0s | exit 0 with substantive output |

## Flagged issues

### K10-gaia — Gaia: CMD + tool discovery
- rc=0, duration=245.5s
- note: traceback present (run may have continued)
- transcript: cases/K10-gaia.out
