# HEP-Genesis-Agent test session — 2026-12-16-combo

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: combo
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 2 pass, 1 flagged
- Storage: test tree 5.64 GB (free 39.8 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | C1-multi-server-research | research | 🚩 FLAG | 61.2s | nonzero exit rc=1 |
| 2 | C2-report | cli | ✅ PASS | 17.9s | exit 0, output present |
| 3 | C3-skills | cli | ✅ PASS | 0.2s | exit 0, output present |

## Flagged issues

### C1-multi-server-research — Research with 4 servers: Cluster thermodynamic profiles and hydrostatic bias
- rc=1, duration=61.2s
- note: nonzero exit rc=1
- transcript: cases/C1-multi-server-research.out
