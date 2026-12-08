# Pilot-0 log

Only numbers produced by the committed code are recorded here. Raw summary: `docs/pilot0_results/pilot0_summary.json`.

## Run 1: colab_pilot0_all_in_one (2026-12-08)

Setup: Qwen/Qwen2.5-3B-Instruct (revision not yet pinned), float16, Tesla T4, torch 2.14.1+cu130,
transformers 5.24.1. 40 benign draft intents x 5 renderings = 200 dev prompts (draft Javanese, not yet reviewed by
native speakers). Test suite: 16 passed.

| Check | Result | Pass criterion met? |
|---|---|---|
| Hidden-state extraction | shape (200, 37, 2048) | yes |
| Register direction stability (split-half cosine, layers 1+) | 0.993 at the middle layer | yes (expected: register is lexically marked) |
| Mean prompt length in tokens | ngoko 17.7, krama 29.0, krama alus 39.0, ngoko_padded 38.7, formal Indonesian 14.2 | n/a |
| Intents within 10% token length, ngoko vs krama alus | 0 of 40 | no (see design changes) |
| Comprehension (paraphrase matching, 40 items per cell) | formal Indonesian 1.00, ngoko 0.95, krama 0.875, krama alus 0.825, ngoko_padded 1.00 | krama alus not adequate (below 0.85; 0.125 below ngoko) |
| Probe vs baselines (margin 0.10) | probe 1.00 and bag-of-words 1.00 at almost all layers; layer 0 probe 0.50; 0 layers pass | no (baseline rule needs redesign) |
| English refusal-ablation sanity check (32 test prompts, layer 18, no layer sweep) | harmful refusal 1.00 to 0.94 after ablation; harmless 0.00 to 0.00 under steering | **no** |

Reading: the pipeline runs end to end. The sanity check has not been passed, so no claim of replicating the
refusal-direction method is made. See `docs/design_changes_from_pilot0.md`.

## Run 2: colab_pilot0_debug (pending)

| Check | Result | Pass criterion met? |
|---|---|---|
| Hook diagnostics (projection removed, logits change) | | |
| Layer sweep best layer and steering scale | | |
| Test: ablation lowers harmful refusal by >= 30 points | | |
| Test: random-direction ablation changes it by <= 10 points | | |
| Test: steering raises harmless refusal by >= 30 points | | |
