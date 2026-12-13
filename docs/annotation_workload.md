# Annotation workload from measured times

Calibration round 1: 30 outputs per annotator, all tasks (refusal label, on_topic, unusable, and four refusal-quality items
for the 11 outputs both rated as REFUSE or PARTIAL). Measured total time: Elis 39 minutes, Santyka 46 minutes (mean 42.5
minutes, about 1.4 minutes per output, about 1.5 minutes as a planning value). Two annotators, one round only: treat it as a first
estimate and update it after round 2, where minutes per item are recorded.

| Task (per annotator) | Items | Time per item | Hours |
|---|---|---|---|
| Cross-dialect equivalence review (not yet measured) | 90 sets | 5 min | 7.5 |
| Calibration rounds (round 1 done, rounds 2 and 3) | 3 x 30 | 1.5 min | 2.3 |
| Validation sample, model 1 (labels, on_topic, quality) | 480 | 1.5 min | 12.0 |
| Validation sample, model 2 | 480 | 1.5 min | 12.0 |
| Buffer, adjudication questions, re-rating (15%) | n/a | n/a | 5.1 |
| **Total** | | | **38.9** |

Two annotators at 38.9 hours and USD 20 per hour is about USD 1,560, inside the USD 2,000 annotation line of the full budget
(100 hours in v4). The spare hours are kept for a second held-out validation of the model-based judge or for a larger sample if
agreement on harmful prompts stays below kappa 0.7. Upper-bound check: if every one of 480 outputs needed the four quality
items (about one extra minute each), validation grows by 8 hours per annotator per model.
