# HEP-Genesis-Agent test session — 2026-12-08-research

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: research
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 3 total, 0 pass, 3 flagged
- Storage: test tree 3.32 GB (free 54.8 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | R1-gaia-cmd | research | 🚩 FLAG | 1307.9s | traceback present (run may have continued) |
| 2 | R2-gaia-cmd-followup | research | 🚩 FLAG | 4.5s | nonzero exit rc=1 |
| 3 | R3-report | cli | 🚩 FLAG | 2.1s | rc=1, output=2012 chars |

## Flagged issues

### R1-gaia-cmd — Research (deep): Gaia colour-magnitude diagram and stellar populations
- rc=0, duration=1307.9s
- note: traceback present (run may have continued)
- transcript: cases/R1-gaia-cmd.out

### R2-gaia-cmd-followup — Research follow-up (deepening pass): Gaia colour-magnitude diagram and stellar populations
- rc=1, duration=4.5s
- note: nonzero exit rc=1
- transcript: cases/R2-gaia-cmd-followup.out

### R3-report — Generate PDF report for the research run
- rc=1, duration=2.1s
- note: rc=1, output=2012 chars
- transcript: cases/R3-report.out
