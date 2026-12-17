# HEP-Genesis-Agent test session — 2026-12-17-auto-research-deep

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research-deep
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 6 total, 2 pass, 4 flagged
- Storage: test tree 5.65 GB (free 38.7 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1a-h0-s8-tensions | research | 🚩 FLAG | 49.9s | nonzero exit rc=1 |
| 2 | R1b-h0-s8-tensions-followup | research | 🚩 FLAG | 46.8s | nonzero exit rc=1 |
| 3 | R1c-report | cli | ✅ PASS | 19.5s | exit 0, output present |
| 4 | R2a-desi-dark-energy | research | 🚩 FLAG | 47.4s | nonzero exit rc=1 |
| 5 | R2b-desi-dark-energy-followup | research | 🚩 FLAG | 46.7s | nonzero exit rc=1 |
| 6 | R2c-report | cli | ✅ PASS | 13.7s | exit 0, output present |

## Flagged issues

### R1a-h0-s8-tensions — Research deep 1a: H0 and S8 tensions across CMB, weak lensing and SNe
- rc=1, duration=49.9s
- note: nonzero exit rc=1
- transcript: cases/R1a-h0-s8-tensions.out

### R1b-h0-s8-tensions-followup — Research deep 1b follow-up: H0 and S8 tensions across CMB, weak lensing and SNe
- rc=1, duration=46.8s
- note: nonzero exit rc=1
- transcript: cases/R1b-h0-s8-tensions-followup.out

### R2a-desi-dark-energy — Research deep 2a: DESI BAO + SNe evidence for evolving dark energy
- rc=1, duration=47.4s
- note: nonzero exit rc=1
- transcript: cases/R2a-desi-dark-energy.out

### R2b-desi-dark-energy-followup — Research deep 2b follow-up: DESI BAO + SNe evidence for evolving dark energy
- rc=1, duration=46.7s
- note: nonzero exit rc=1
- transcript: cases/R2b-desi-dark-energy-followup.out
