# HEP-Genesis-Agent test session — 2026-12-20-research

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 1 pass, 2 flagged
- Storage: test tree 5.67 GB (free 38.3 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1-wl-s8 | research | 🚩 FLAG | 53.2s | nonzero exit rc=1 |
| 2 | R2-wl-s8-followup | research | 🚩 FLAG | 47.9s | nonzero exit rc=1 |
| 3 | R3-report | cli | ✅ PASS | 16.9s | exit 0, output present |

## Flagged issues

### R1-wl-s8 — Research (deep): Cosmic shear S8 across DES, KiDS, HSC
- rc=1, duration=53.2s
- note: nonzero exit rc=1
- transcript: cases/R1-wl-s8.out

### R2-wl-s8-followup — Research follow-up (deepening pass): Cosmic shear S8 across DES, KiDS, HSC
- rc=1, duration=47.9s
- note: nonzero exit rc=1
- transcript: cases/R2-wl-s8-followup.out
