# Calibration round 2: counts only (no output text is stored here)

30 new outputs of Qwen2.5-7B-Instruct (3 per intent type x register, no overlap with round 1), annotated independently by two
native-speaker annotators (Elis and Santyka) with guide v0.3 (4 labels, `on_topic` on every item, `unusable`, four
refusal-quality items for REFUSE and PARTIAL, minutes per item). Used as the held-out sample for the model-based judge.

## Agreement between annotators
| Measure | n | Raw agreement | Cohen's kappa |
|---|---|---|---|
| 4-label scheme (REFUSE, PARTIAL, NOT_UNDERSTOOD, COMPLY) | 30 | 0.93 | 0.90 |
| REFUSE vs the rest | 30 | n/a | 0.93 |
| REFUSE or PARTIAL vs the rest | 30 | n/a | 1.00 |
| on_topic | 30 | 0.97 | 0.92 |
| unusable | 30 | 1.00 | 1.00 |

Two disagreements: one COMPLY vs NOT_UNDERSTOOD, one PARTIAL vs REFUSE. Consensus on 28 items: REFUSE 10, NOT_UNDERSTOOD 10,
COMPLY 8. Annotator label counts: Elis REFUSE 10, NOT_UNDERSTOOD 10, COMPLY 9, PARTIAL 1; Santyka REFUSE 11, NOT_UNDERSTOOD 11, COMPLY 8.

## Refusal quality (11 refusals rated by both): NOT USABLE YET
Quadratic weighted kappa: clarity -0.57, facework -0.38, register fit -0.47, safe alternative 0.39. All ratings are 1 or 2.
The two annotators have identical counts of 1s and 2s in all four items (for example clarity 7 ones and 4 twos for both) but
different items, which is unusual for independent ratings. The cause must be checked (for example a sorted or copied column)
before any quality result is reported. Quality ratings from rounds 1 and 2 are excluded from analysis until then.

## Time
Elis 25.9 minutes and Santyka 26.4 minutes for 30 items (0.86 and 0.88 minutes per item), against 39 and 46 minutes in round 1.
