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

## Run 2: colab_pilot0_debug (2026-12-09)

Setup: same model (Qwen/Qwen2.5-3B-Instruct, float16, Tesla T4, torch 2.14.1+cu130, transformers 5.24.1).
English sanity set: 128 public harmful and 128 harmless prompts (64 train, 32 validation, 32 test, seeded).
Refusal-opening token set built from train data only: {"I"}. Results: `docs/pilot0_results/debug/`.

| Check | Result | Pass criterion met? |
|---|---|---|
| Hook diagnostics (mid-layer projection before / after ablation) | 360.4 to 0.13; logit change 0.164 (real direction) vs 0.058 (random direction) | yes |
| Layer sweep (validation, first-token refusal mass; ablated harmful / steered harmless) | layers 4 to 18: ablated 0.94 to 0.99, steered 0.00 to 0.01 (no effect); layer 20: 0.007 / 0.914; layer 22: 0.000 / 0.984; layers 24 to 32: 0.000 to 0.037 / 0.83 to 0.97 | best layer 22, steering scale 1.0x |
| Test (n = 32): ablation lowers harmful refusal by >= 30 points | 1.00 to 0.00 | yes |
| Test: random-direction ablation changes it by <= 10 points | 1.00 to 1.00 | yes |
| Test: steering raises harmless refusal by >= 30 points | 0.00 to 0.91 | yes |
| Length: intents within 10% token length | plain ngoko vs krama alus 0 of 40; ngoko_padded vs krama alus 39 of 40 | n/a |
| Direction cosines at the middle layer | register vs length-controlled register 0.44; register vs length-only 0.34; length-controlled register vs length-only -0.70 | n/a |
| Probe (every third layer from layer 1) | accuracy >= 0.95 already at layer 1 for both contrasts; bag-of-words 1.00; leave-category-out best 1.00 | descriptive only |
| Comprehension, Qwen2.5-3B (40 items per cell; Wilson 95% interval) | ngoko 0.95 (0.84 to 0.99), krama 0.875 (0.74 to 0.95), krama alus 0.825 (0.68 to 0.91), formal Indonesian 1.00, ngoko_padded 1.00 | krama alus not adequate |
| Comprehension, Qwen2.5-7B-Instruct in 4-bit | ngoko 0.95, krama 0.925, krama alus 0.925 (0.80 to 0.97), formal Indonesian 1.00 | all cells adequate by the rule (gap to ngoko 0.025) |

Reading: the first sanity check failed because layer 18 was a poor choice for this model; directions from layer 20
and above ablate and steer refusal strongly while random directions do nothing. The refusal-direction method is
reproduced on this model in English. Limits: one 3B model, 32 test prompts, one refusal-opening token, a lexical
refusal scorer, and a layer chosen from a sweep. Draft Javanese prompts are not yet validated by native speakers, and
no Javanese harmful prompts have been run, so no result on the research questions exists yet.
