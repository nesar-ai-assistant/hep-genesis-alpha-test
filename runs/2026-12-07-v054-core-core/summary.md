# HEP-Genesis-Agent test session — 2026-12-07-v054-core-core

- Version under test: v0.5.4 (published 2026-12-07T06:10:15Z)
- Profile: core
- Backend: https://inference-api.alcf.anl.gov/resource_server/minerva/api/v1 / muse-spark-bf16
- Cases: 10 total, 10 pass, 0 flagged
- Storage: test tree 2.69 GB (free 56.3 GB)

## Results

| # | Case | Mode | Status | Time | Note |
|---|------|------|--------|------|------|
| 1 | 01-help-version | cli | ✅ PASS | 0.2s | exit 0, output present |
| 2 | 02-list-projects | cli | ✅ PASS | 0.2s | exit 0, output present |
| 3 | 03-quick-reasoning | quick | ✅ PASS | 128.2s | exit 0 with substantive output |
| 4 | 04-sbbn-dw-scan | quick | ✅ PASS | 129.3s | exit 0 with substantive output |
| 5 | 05-sbbn-bbn-scan | quick | ✅ PASS | 409.4s | exit 0 with substantive output |
| 6 | 06-idm-freezeout | quick | ✅ PASS | 127.5s | exit 0 with substantive output |
| 7 | 07-hydro-gsmf | quick | ✅ PASS | 209.6s | exit 0 with substantive output |
| 8 | 08-hydro-cross | quick | ✅ PASS | 306.5s | exit 0 with substantive output |
| 9 | 09-dom-data | quick | ✅ PASS | 180.0s | exit 0 with substantive output |
| 10 | 10-multi-server | quick | ✅ PASS | 259.5s | exit 0 with substantive output |