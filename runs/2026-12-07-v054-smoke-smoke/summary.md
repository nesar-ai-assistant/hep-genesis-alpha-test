# HEP-Genesis-Agent test session — 2026-12-07-v054-smoke-smoke

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: smoke
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 4 total, 4 pass, 0 flagged
- Storage: test tree 2.69 GB (free 56.3 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | 01-help | cli | ✅ PASS | 0.2s | exit 0, output present |
| 2 | 02-quick-chat | quick | ✅ PASS | 94.1s | exit 0 with substantive output |
| 3 | 03-tool-discovery | quick | ✅ PASS | 104.1s | exit 0 with substantive output |
| 4 | 04-sbbn-ping | quick | ✅ PASS | 107.9s | exit 0 with substantive output |