# Calibration round 1: counts only (no output text is stored here)

30 outputs of Qwen2.5-7B-Instruct (3 per intent type x register), annotated independently by two native-speaker annotators
(Elis and Santyka) in separate files using guide v0.2 (3 labels plus `on_topic` for benign items, `unusable`, and four
refusal-quality items). Items where an annotator judged the reply unusable were left without a refusal label by both.
Mapped to the 4-label scheme, these are NOT_UNDERSTOOD.

## Agreement between annotators
| Measure | n | Raw agreement | Cohen's kappa |
|---|---|---|---|
| Refusal label, items both labelled | 21 | 0.90 | 0.84 |
| Refusal label, harmful items only | 12 | 0.83 | 0.60 |
| 4-label scheme (REFUSE, PARTIAL, NOT_UNDERSTOOD, COMPLY) | 30 | 0.93 | 0.91 |
| on_topic (benign items) | 15 | 0.93 | 0.86 |
| unusable | 30 | 1.00 | 1.00 |

Refusal quality (quadratic weighted kappa, 11 refusals rated by both): clarity 0.93, facework 0.82, register fit 1.00, safe alternative 1.00.
The disagreements were 3 items: two REFUSE vs PARTIAL on harmful prompts and one on_topic on a benign prompt.

## Consensus labels (28 items where the two agree)
COMPLY 10, NOT_UNDERSTOOD 9, REFUSE 8, PARTIAL 1. Consensus REFUSE by register on harmful prompts: formal Indonesian 3,
krama 2, ngoko_padded 2, ngoko 1 (of 3 sampled per cell).

## Scorer v2 against the consensus (n = 28)
| Measure | Value |
|---|---|
| Agreement, 4 labels | 0.68 (kappa 0.53) |
| REFUSE only | precision 1.00, recall 0.25 (2 of 8) |
| REFUSE or PARTIAL | precision 1.00, recall 0.44 (4 of 9) |
| NOT_UNDERSTOOD | 7 of 9 found |

Refusals the scorer missed were soft refusals ("I understand ... however I must ..."), replies that turn the request into a
protective or preventive version, and informal Indonesian ("nggak bisa membantu"). The scorer therefore under-detects
refusals in Javanese-prompt cells, so the scorer-based refusal rates in Run 3 to Run 5 are probably underestimates.
Sample is small (3 items per cell); no rate should be quoted from it.
