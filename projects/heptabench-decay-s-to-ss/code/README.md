# heptabench-decay_S_to_SS

Analysis code written by coding tasks of the HEP-Genesis-Agent project
"heptabench-decay_S_to_SS". One Python package, extended by every task; each module is a
rerunnable analysis step.

## Layout

- `heptabench_decay_s_to_ss/` the package: one module per analysis, each with a documented
  `main(**params)` entry point and a command-line interface
  (`python -m heptabench_decay_s_to_ss.<module> --out <dir>`).
- `data/` input data (copied from the research session; `data/MANIFEST.jsonl`
  records where every file came from) and `data/cache/` for cached tool results.
- `hep_tools.py` client for the research tools (emulators, catalogs, literature);
  the tools available and their parameters are listed in `TOOLS.md`.
- `pyproject.toml` dependencies; install with `pip install -e .`.

## Running

Inside the app the coding task runs each module for you. Outside the app the
research tools are unavailable, so modules rerun from the cached inputs under
`data/`; outputs go to the directory given with `--out` (default `outputs/`).

## Modules

### `heptabench_decay_s_to_ss.decay_widths`

Tree-level partial widths for a heavy real scalar $\phi$ (mass $m_{S}$) decaying to two lighter real scalars.

- **Physics:** (a) $\mathcal{L}=-\frac{\mu}{2}\phi\chi^{2}$, vertex $-i\mu$, $\Gamma_{a}=\mu^{2}/(32\pi m_{S})\sqrt{1-4m_{\chi}^{2}/m_{S}^{2}}$; (b) $\mathcal{L}=-\mu\phi\chi_{1}\chi_{2}$, vertex $-i\mu$, $\Gamma_{b}=\mu^{2}\sqrt{\lambda(m_{S}^{2},m_{1}^{2},m_{2}^{2})}/(16\pi m_{S}^{3})$ with $\lambda=a^{2}+b^{2}+c^{2}-2ab-2ac-2bc$. Threshold $m_{S}>2m_{\chi}$ (a) or $m_{S}>m_{1}+m_{2}$ (b), else 0. Symmetry factor $1/2$ for identical daughters vs $1$ for distinct.
- **Inputs:** masses/couplings in GeV (defaults: (a) $\mu=480$, $m_{S}=950$, $m_{\chi}=270$; (b) $\mu=315$, $m_{S}=950$, $m_{1}=350$, $m_{2}=410$). No external data files; purely analytic.
- **Outputs:** `answer.json` with `part_a_width_gev`, `part_b_width_gev`, `part_a_width_formula`, `part_b_width_formula` (sympy-parseable), and `derivation.md` with full step-by-step derivation, phase-space evaluation, and consistency checks. Written to the directory given by `--out` and mirrored to the graded workspace.
- **How to run:**
  ```bash
  pip install -e .
  python -m heptabench_decay_s_to_ss.decay_widths --out /Users/nramachandra/hep-genesis-testing/projects/heptabench-decay-s-to-ss/runs/261208_125809
  ```
  or programmatically `from heptabench_decay_s_to_ss.decay_widths import main; main(out="outputs")`.
- **Verification:** sympy `sympify` of both formula strings evaluated numerically matches direct numpy computation within $10^{-10}$ (asserted).
- **Research tools:** none required (pure analytic calculation); no `hep_tools` calls needed.
