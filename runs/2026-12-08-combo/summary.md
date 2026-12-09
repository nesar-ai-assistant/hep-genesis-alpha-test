# HEP-Genesis-Agent test session — 2026-12-08-combo

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: combo
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 1 pass, 2 flagged
- Storage: test tree 3.58 GB (free 54.3 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | C1-multi-server-research | research | 🚩 FLAG | 3.3s | nonzero exit rc=1 |
| 2 | C2-report | cli | 🚩 FLAG | 2.0s | rc=1, output=2012 chars |
| 3 | C3-skills | cli | ✅ PASS | 0.2s | exit 0, output present |

## Flagged issues

### C1-multi-server-research — Research with 4 servers: Gaia colour-magnitude diagram and stellar populations
- rc=1, duration=3.3s
- note: nonzero exit rc=1
- transcript: cases/C1-multi-server-research.out

### C2-report — Report for combo research run
- rc=1, duration=2.0s
- note: rc=1, output=2012 chars
- transcript: cases/C2-report.out
