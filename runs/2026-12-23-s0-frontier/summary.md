# HEP-Genesis-Agent test session — 2026-12-23-s0-frontier

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: frontier
- Backend: https://apps.inside.anl.gov/argoapi/v1 / Claude Fable 5.2
- Cases: 4 total, 3 pass, 1 flagged
- Storage: test tree 6.29 GB (free 27.2 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | X1-neff-tension-bridge | research | ✅ PASS | 5049.1s | exit 0 with substantive output |
| 2 | X2-neff-tension-bridge-adversarial | research | ✅ PASS | 4050.8s | exit 0 with substantive output |
| 3 | X3-neff-tension-bridge-synthesis | research | 🚩 FLAG | 3300.0s | harness timeout |
| 4 | X4-report | cli | ✅ PASS | 90.9s | exit 0, output present |

## Flagged issues

### X3-neff-tension-bridge-synthesis — Frontier synthesis + abstract: Can one ΔN_eff reconcile BBN, CMB and the H0 ladder?
- rc=124, duration=3300.0s
- note: harness timeout
- transcript: cases/X3-neff-tension-bridge-synthesis.out
