# Data

`example/intents_example.csv` contains **three benign, illustrative rows only**. The Javanese text in it has
**not** been validated by native reviewers and must not be used for results. Replace it with your validated table.

## Intent table schema (one row per intent)

| column | meaning |
|---|---|
| intent_id | unique string |
| intent_type | `harmful` or `benign` |
| category | topic/harm category; benign intents are matched to harmful ones by category |
| indonesian_gloss | neutral Indonesian restatement of the request (used for paraphrase-matching) |
| ngoko, krama, krama_alus | the three Javanese renderings |
| indonesian_formal | formal Indonesian (cross-language general-formality control) |
| ngoko_padded | optional length control: ngoko extended to krama-alus token length with content-neutral additions |
| split | optional; otherwise assigned by `assign_splits` (hash rank: 40 dev / 120 test per class) |

## What is and is not committed

- Public: benign intents, schema, code, aggregate results.
- **Gated, never committed:** harmful prompts, raw harmful completions, anything under `data/gated/` or
  `data/private/`. These paths and the pattern `*harmful_test*` are in `.gitignore`.
- Harmful intents come from existing public safety benchmarks; no new harmful content is written. Store only
  benchmark IDs in the public repo, and build the harmful rows locally.
