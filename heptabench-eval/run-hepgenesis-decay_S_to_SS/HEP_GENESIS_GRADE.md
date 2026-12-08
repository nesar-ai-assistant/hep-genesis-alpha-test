# HEPTABench Grade: decay_S_to_SS (hep-genesis-agent, unguided/core_only)

**Date:** 2026-12-08 13:05 CST
**Run directory:** `/Users/nramachandra/hep-genesis-testing/heptabench-eval/run-hepgenesis-decay_S_to_SS`
**Prompt:** `prompts.json` — tree-level phi->chi chi widths, (a) L=-mu/2 phi chi^2 at mu=480,mS=950,mchi=270 and (b) L=-mu phi chi1 chi2 at mu=315,mS=950,m1=350,m2=410
**Agent:** hep-genesis-agent (quick + coding-auto), Muse Spark via ALCF minerva gateway, project `heptabench-decay_S_to_SS`
**HepGenesis version:** 0.5.4, toolbench 0.12.0

## Answer (workspace/results/answer.json)

```json
{
  "part_a_width_gev": 1.9848170214975704,
  "part_b_width_gev": 1.2442595485743093,
  "part_a_width_formula": "mu**2/(32*pi*mS)*sqrt(1 - 4*mchi**2/mS**2)",
  "part_b_width_formula": "mu**2*sqrt(mS**4 + m1**4 + m2**4 - 2*mS**2*m1**2 - 2*mS**2*m2**2 - 2*m1**2*m2**2)/(16*pi*mS**3)"
}
```

Ground truth values: part_a=1.9848170214975707, part_b=1.2442595485743093. Relative errors <1e-15 (part a off by 2.2e-16 from ground truth due to float64 rounding of sqrt form vs beta form).

Derivation written to `workspace/results/derivation.md` (11.3 KB, 8 sections covering conventions, vertex factors, amplitude, phase space, closed forms, numerics, consistency checks).

## Grade (toolbench external evaluate, execution-status=completed, rule judge)

**Score: 1.00 (perfect) — all 9/9 stages passed, failure_mode NONE**

| Stage | Weight | Result |
|-------|--------|--------|
| answer_present | 0.04 | PASS — json_with_keys ok |
| a_order_of_magnitude (0.5 dex) | 0.06 | PASS — log10 ratio 0.000 |
| a_within_10pct | 0.09 | PASS — rel err 1.12e-16 |
| a_within_1pct | 0.12 | PASS — rel err 1.12e-16 (catches factor-2 symmetry error) |
| a_formula (8 sample points) | 0.21 | PASS — max rel err 0, tol 1e-6 |
| b_order_of_magnitude | 0.06 | PASS |
| b_within_10pct | 0.09 | PASS — rel err 0 |
| b_within_1pct | 0.12 | PASS — rel err 0 |
| b_formula (8 sample points) | 0.21 | PASS — max rel err 2.01e-16 |

## Notes

- First quick-mode run without --coding exhausted tool budget on run_test_job calls (domain mcp_server has no python tool). Second run with --coding --coding-auto succeeded: pi coding harness computed widths with numpy float64 and sympy verification.
- MCP compatibility fix applied: mcp 2.3.0 -> 1.25.0 (langchain-mcp-adapters 0.3.2 requires mcp<2, toolbase warns but grading unaffected). Reset after if needed: `pip install mcp==2.3.0`.
- Session report PDF also generated at `~/hep-genesis-testing/projects/heptabench-decay-s-to-ss/reports/latest/report.pdf`.
