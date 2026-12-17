# HEP-Genesis-Agent test session — 2026-12-17-research

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 1 pass, 2 flagged
- Storage: test tree 5.66 GB (free 38.7 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1-h0-s8-tensions | research | 🚩 FLAG | 50.3s | nonzero exit rc=1 |
| 2 | R2-h0-s8-tensions-followup | research | 🚩 FLAG | 46.4s | nonzero exit rc=1 |
| 3 | R3-report | cli | ✅ PASS | 15.7s | exit 0, output present |

## Flagged issues

### R1-h0-s8-tensions — Research (deep): H0 and S8 tensions across CMB, weak lensing and SNe
- rc=1, duration=50.3s
- note: nonzero exit rc=1
- transcript: cases/R1-h0-s8-tensions.out

### R2-h0-s8-tensions-followup — Research follow-up (deepening pass): H0 and S8 tensions across CMB, weak lensing and SNe
- rc=1, duration=46.4s
- note: nonzero exit rc=1
- transcript: cases/R2-h0-s8-tensions-followup.out
