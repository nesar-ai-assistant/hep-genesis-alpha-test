# HEP-Genesis-Agent test session — 2026-12-16-auto-research-deep

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research-deep
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 6 total, 3 pass, 3 flagged
- Storage: test tree 5.52 GB (free 40.1 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1a-cluster-profiles | research | 🚩 FLAG | 3000.0s | harness timeout |
| 2 | R1b-cluster-profiles-followup | research | ✅ PASS | 1484.0s | exit 0 with substantive output |
| 3 | R1c-report | cli | ✅ PASS | 89.5s | exit 0, output present |
| 4 | R2a-h0-s8-tensions | research | 🚩 FLAG | 85.8s | nonzero exit rc=1 |
| 5 | R2b-h0-s8-tensions-followup | research | 🚩 FLAG | 5.4s | nonzero exit rc=1 |
| 6 | R2c-report | cli | ✅ PASS | 14.2s | exit 0, output present |

## Flagged issues

### R1a-cluster-profiles — Research deep 1a: Cluster thermodynamic profiles and hydrostatic bias
- rc=124, duration=3000.0s
- note: harness timeout
- transcript: cases/R1a-cluster-profiles.out

### R2a-h0-s8-tensions — Research deep 2a: H0 and S8 tensions across CMB, weak lensing and SNe
- rc=1, duration=85.8s
- note: nonzero exit rc=1
- transcript: cases/R2a-h0-s8-tensions.out

### R2b-h0-s8-tensions-followup — Research deep 2b follow-up: H0 and S8 tensions across CMB, weak lensing and SNe
- rc=1, duration=5.4s
- note: nonzero exit rc=1
- transcript: cases/R2b-h0-s8-tensions-followup.out
