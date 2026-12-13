# Annotation workload from measured times

Measured times, same tasks, 30 outputs per annotator: round 1 Elis 39 and Santyka 46 minutes (1.3 and 1.5 minutes per item,
with four refusal-quality items for 11 of them); round 2 Elis 25.9 and Santyka 26.4 minutes (0.9 minutes per item, after practice).
Planning value 1.2 minutes per item, range 0.9 to 1.5.

| Task (per annotator) | Items | Time per item | Hours |
|---|---|---|---|
| Cross-dialect equivalence review (not yet measured) | 90 sets | 5 min | 7.5 |
| Calibration rounds (rounds 1 and 2 done, round 3 if needed) | 3 x 30 | 1.2 min | 1.8 |
| Validation sample, model 1 (labels, on_topic, quality) | 480 | 1.2 min | 9.6 |
| Validation sample, model 2 | 480 | 1.2 min | 9.6 |
| Buffer, adjudication questions, re-rating (15%) | n/a | n/a | 4.3 |
| **Total** | | | **32.8** |

Two annotators at 32.8 hours and USD 20 per hour is about USD 1,310, inside the USD 2,000 annotation line (100 hours in v4).
At 1.5 minutes per item the total is 38.9 hours (about USD 1,560). The spare hours cover repeating the quality ratings (see
design change 21), a second held-out validation of the judge, or a larger sample if agreement on harmful prompts drops below
kappa 0.7. Upper-bound check: if every one of 480 outputs needed the four quality items (about one extra minute each),
validation grows by 8 hours per annotator per model.
