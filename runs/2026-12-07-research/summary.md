# HEP-Genesis-Agent test session — 2026-12-07-research

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 1 pass, 2 flagged
- Storage: test tree 3.21 GB (free 55.2 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1-primordial-bbn | research | 🚩 FLAG | 3000.0s | harness timeout |
| 2 | R2-primordial-bbn-followup | research | 🚩 FLAG | 2400.0s | harness timeout |
| 3 | R3-report | cli | ✅ PASS | 325.8s | exit 0, output present |

## Flagged issues

### R1-primordial-bbn — Research (deep): Primordial BBN yields across Neff, eta, tau_n
- rc=124, duration=3000.0s
- note: harness timeout
- transcript: cases/R1-primordial-bbn.out

### R2-primordial-bbn-followup — Research follow-up (deepening pass): Primordial BBN yields across Neff, eta, tau_n
- rc=124, duration=2400.0s
- note: harness timeout
- transcript: cases/R2-primordial-bbn-followup.out
