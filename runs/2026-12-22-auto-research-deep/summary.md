# HEP-Genesis-Agent test session — 2026-12-22-auto-research-deep

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research-deep
- Backend: https://apps.inside.anl.gov/argoapi/v1 / claudeopus46
- Cases: 6 total, 2 pass, 4 flagged
- Storage: test tree 5.7 GB (free 35.8 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1a-primordial-bbn | research | 🚩 FLAG | 10.2s | nonzero exit rc=1 |
| 2 | R1b-primordial-bbn-followup | research | 🚩 FLAG | 6.9s | nonzero exit rc=1 |
| 3 | R1c-report | cli | ✅ PASS | 26.1s | exit 0, output present |
| 4 | R2a-gaia-cmd | research | 🚩 FLAG | 9.5s | nonzero exit rc=1 |
| 5 | R2b-gaia-cmd-followup | research | 🚩 FLAG | 7.4s | nonzero exit rc=1 |
| 6 | R2c-report | cli | ✅ PASS | 23.8s | exit 0, output present |

## Flagged issues

### R1a-primordial-bbn — Research deep 1a: Primordial BBN yields across Neff, eta, tau_n
- rc=1, duration=10.2s
- note: nonzero exit rc=1
- transcript: cases/R1a-primordial-bbn.out

### R1b-primordial-bbn-followup — Research deep 1b follow-up: Primordial BBN yields across Neff, eta, tau_n
- rc=1, duration=6.9s
- note: nonzero exit rc=1
- transcript: cases/R1b-primordial-bbn-followup.out

### R2a-gaia-cmd — Research deep 2a: Gaia colour-magnitude diagram and stellar populations
- rc=1, duration=9.5s
- note: nonzero exit rc=1
- transcript: cases/R2a-gaia-cmd.out

### R2b-gaia-cmd-followup — Research deep 2b follow-up: Gaia colour-magnitude diagram and stellar populations
- rc=1, duration=7.4s
- note: nonzero exit rc=1
- transcript: cases/R2b-gaia-cmd-followup.out
