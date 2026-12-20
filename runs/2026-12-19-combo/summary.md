# HEP-Genesis-Agent test session — 2026-12-19-combo

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: combo
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 2 pass, 1 flagged
- Storage: test tree 5.67 GB (free 38.4 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | C1-multi-server-research | research | 🚩 FLAG | 65.7s | nonzero exit rc=1 |
| 2 | C2-report | cli | ✅ PASS | 17.6s | exit 0, output present |
| 3 | C3-skills | cli | ✅ PASS | 0.2s | exit 0, output present |

## Flagged issues

### C1-multi-server-research — Research with 4 servers: Pantheon+ vs DES-SN5YR vs Union3 cosmology
- rc=1, duration=65.7s
- note: nonzero exit rc=1
- transcript: cases/C1-multi-server-research.out
