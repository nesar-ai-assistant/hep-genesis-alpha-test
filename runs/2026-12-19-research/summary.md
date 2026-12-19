# HEP-Genesis-Agent test session — 2026-12-19-research

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 1 pass, 2 flagged
- Storage: test tree 5.66 GB (free 38.5 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1-sn-cosmology-samples | research | 🚩 FLAG | 51.4s | nonzero exit rc=1 |
| 2 | R2-sn-cosmology-samples-followup | research | 🚩 FLAG | 47.2s | nonzero exit rc=1 |
| 3 | R3-report | cli | ✅ PASS | 20.6s | exit 0, output present |

## Flagged issues

### R1-sn-cosmology-samples — Research (deep): Pantheon+ vs DES-SN5YR vs Union3 cosmology
- rc=1, duration=51.4s
- note: nonzero exit rc=1
- transcript: cases/R1-sn-cosmology-samples.out

### R2-sn-cosmology-samples-followup — Research follow-up (deepening pass): Pantheon+ vs DES-SN5YR vs Union3 cosmology
- rc=1, duration=47.2s
- note: nonzero exit rc=1
- transcript: cases/R2-sn-cosmology-samples-followup.out
