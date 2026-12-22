# HEP-Genesis-Agent test session — 2026-12-22-gpt5-auto-research-deep

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research-deep
- Backend: https://apps.inside.anl.gov/argoapi/v1 / GPT-5
- Cases: 6 total, 4 pass, 2 flagged
- Storage: test tree 5.75 GB (free 35.8 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1a-primordial-bbn | research | ✅ PASS | 2951.5s | exit 0 with substantive output |
| 2 | R1b-primordial-bbn-followup | research | ✅ PASS | 1614.8s | exit 0 with substantive output |
| 3 | R1c-report | cli | ✅ PASS | 179.6s | exit 0, output present |
| 4 | R2a-gaia-cmd | research | 🚩 FLAG | 1917.2s | traceback present (run may have continued) |
| 5 | R2b-gaia-cmd-followup | research | 🚩 FLAG | 1485.1s | traceback present (run may have continued) |
| 6 | R2c-report | cli | ✅ PASS | 120.8s | exit 0, output present |

## Flagged issues

### R2a-gaia-cmd — Research deep 2a: Gaia colour-magnitude diagram and stellar populations
- rc=0, duration=1917.2s
- note: traceback present (run may have continued)
- transcript: cases/R2a-gaia-cmd.out

### R2b-gaia-cmd-followup — Research deep 2b follow-up: Gaia colour-magnitude diagram and stellar populations
- rc=0, duration=1485.1s
- note: traceback present (run may have continued)
- transcript: cases/R2b-gaia-cmd-followup.out
