# HEP-Genesis-Agent test session — 2026-12-21-auto-research-deep

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research-deep
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 6 total, 2 pass, 4 flagged
- Storage: test tree 5.67 GB (free 38.0 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1a-cluster-counts | research | 🚩 FLAG | 58.8s | nonzero exit rc=1 |
| 2 | R1b-cluster-counts-followup | research | 🚩 FLAG | 51.1s | nonzero exit rc=1 |
| 3 | R1c-report | cli | ✅ PASS | 18.3s | exit 0, output present |
| 4 | R2a-primordial-bbn | research | 🚩 FLAG | 49.7s | nonzero exit rc=1 |
| 5 | R2b-primordial-bbn-followup | research | 🚩 FLAG | 47.2s | nonzero exit rc=1 |
| 6 | R2c-report | cli | ✅ PASS | 21.4s | exit 0, output present |

## Flagged issues

### R1a-cluster-counts — Research deep 1a: SZ and X-ray cluster counts vs LCDM
- rc=1, duration=58.8s
- note: nonzero exit rc=1
- transcript: cases/R1a-cluster-counts.out

### R1b-cluster-counts-followup — Research deep 1b follow-up: SZ and X-ray cluster counts vs LCDM
- rc=1, duration=51.1s
- note: nonzero exit rc=1
- transcript: cases/R1b-cluster-counts-followup.out

### R2a-primordial-bbn — Research deep 2a: Primordial BBN yields across Neff, eta, tau_n
- rc=1, duration=49.7s
- note: nonzero exit rc=1
- transcript: cases/R2a-primordial-bbn.out

### R2b-primordial-bbn-followup — Research deep 2b follow-up: Primordial BBN yields across Neff, eta, tau_n
- rc=1, duration=47.2s
- note: nonzero exit rc=1
- transcript: cases/R2b-primordial-bbn-followup.out
