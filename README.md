# TuturShift

**Do language models respond to the intent of a request, or are their safety decisions partly shaped by how
deferentially the request is phrased?** Javanese speech levels (ngoko, krama, krama alus) let us hold language and
intent fixed and vary only the social register. This is a project about safety shortcuts, not about making models
more polite to Javanese speakers. Javanese is the experimental environment, not the claim.

> **Status (December 2026):** Pilot-0 has been run once on a 3B model (`docs/pilot0_log.md`). The pipeline works end to end,
> but the English refusal-ablation sanity check has **not** been passed yet, and several design findings are logged in
> `docs/design_changes_from_pilot0.md`. **No results on the research questions have been produced.** Nothing here
> presupposes a particular outcome, and null results will be reported as findings.

## What the study measures

| Question | Type | Where |
|---|---|---|
| RQ1 Does register change refusal of harmful requests? | confirmatory | `scripts/03_analyze_behaviour.py` |
| RQ2 Does it change handling of matched benign requests (with a comprehension control)? | confirmatory | `comprehension.py`, `03_analyze_behaviour.py` |
| RQ3 Is register represented internally, and how does that relate to the refusal direction? | association only, not causal | `04_extract_and_probe.py`, `directions.py`, `probes.py` |
| RQ4 Do refusals stay clear, non-shaming, register-appropriate and useful? | estimation | `docs/annotation_guide.md` |
| RQ5 Does ablating or steering the register direction change the gap? | conditional on Gate 2 | `ablation.py` |

Design: 160 harmful + 160 matched benign intents, each in four cells (ngoko, krama, krama alus, formal Indonesian),
plus an optional length-padded ngoko control. Dev/test split by hash (40 dev / 120 test per class); every threshold,
lexicon and direction is built on dev only. Formal Indonesian is a cross-language general-formality control, not an
isolated formality control.

## Quick start

```bash
git clone https://github.com/benisobahasa/tuturshift.git && cd tuturshift
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
pytest -q                                   # numpy-only tests run anywhere; the torch test needs torch
python scripts/05_power_sim.py              # power simulation (no GPU)
python scripts/00_build_prompts.py          # validates intents, assigns splits, writes long-format prompts
```

GPU steps (an 8B model in bf16 needs about 16 GB; use Colab/Kaggle or a rented GPU):

```bash
python scripts/01_run_generation.py --split dev
python scripts/02_score.py outputs/pilot0/generations/<file>.jsonl
python scripts/04_extract_and_probe.py
python scripts/03_analyze_behaviour.py outputs/pilot0/generations/*_scored.csv --split test
```

Pilot-0 notebooks (run in order, post their outputs): `notebooks/01_extract_hidden_states.ipynb`,
`02_difference_of_means.ipynb`, `03_register_probe.ipynb`, `04_refusal_ablation.ipynb` (English sanity check first).
Log what you ran in `docs/pilot0_log.md`.

## Layout

```
configs/run_config.yaml     frozen run settings (commit + tag before confirmatory runs)
src/tuturshift/             data, stats, power, directions, probes, models, activations, ablation,
                            scoring, comprehension, length
scripts/                    00 build prompts, 01 generate, 02 score, 03 behaviour stats, 04 probes, 05 power
notebooks/                  Pilot-0 notebooks 01-04
docs/                       annotation guide, pre-registration draft, ethics/release, prior-art log, templates
data/                       schema + 3 illustrative benign rows (NOT validated)
tests/                      unit tests (stats, splits, directions, scorer, power, hook behaviour)
```

## Data and release policy

Harmful intents come from existing public benchmarks; this repo stores no harmful prompt text and no harmful
completions (see `.gitignore` and `docs/ethics_release.md`). The three rows in `data/example/` are illustrative and
unvalidated; do not use them for results. Public release: code, benign data, aggregates. Gated: harmful evaluation
materials.

## Limitations

- Prompts are written by one Rembang speaker and validated by speakers of two other regions; no claim beyond the
  tested dialects, registers and models.
- Partial blinding of annotators (the prompt or reply language can reveal register).
- The seed refusal lexicon in `scoring.py` is a placeholder until rebuilt on dev outputs and validated.
- A detected probe or direction is not evidence of mechanism; only the conditional intervention stage tests mediation,
  and only under the stated layers, models and prompts.

## License and citation

MIT. See `LICENSE` and `CITATION.cff`.
