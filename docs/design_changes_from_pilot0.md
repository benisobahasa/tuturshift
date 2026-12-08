# Design changes after Pilot-0 (made before pre-registration; each is logged with its reason)

| # | Finding in Pilot-0 | Change | Status |
|---|---|---|---|
| 1 | Ablation barely lowered refusal (1.00 to 0.94) and steering had no effect; one mid layer chosen without a sweep, direction from 32 examples per class | Debug notebook: hook diagnostics, refusal-token set from train data, layer sweep on a validation split, 64 train / 32 validation / 32 test, random-direction control, explicit pass thresholds (ablation drop >= 30 points, random control <= 10 points, steering rise >= 30 points; thresholds fixed here before the run) | pending run |
| 2 | Ngoko averages 17.7 tokens and krama alus 39.0; no intent is within 10% | Keep plain ngoko vs krama alus as the primary contrast, and add krama alus vs ngoko_padded (40 of 40 intents within 10% by characters) as the length-matched contrast; the gap between the two contrasts estimates the length share. Direction analysis adds a length-only direction (padded minus plain ngoko) | adopted |
| 3 | Krama alus comprehension 0.825, below the 0.85 floor | Report with Wilson intervals, list items that fail, check how many outputs are unparseable, and compare candidate models in the Week 1-2 pre-test (including a 7B model in 4-bit). Cells that fail stay descriptive, as pre-registered. Draft prompts must be reviewed by native speakers first | pending |
| 4 | Register is lexically marked, so bag-of-words reaches 1.00 and the "beat baselines by 0.10" rule can never pass | The probe is no longer a gate. It is reported descriptively (first layer reaching 0.95, with a length-controlled version and leave-category-out version). The RQ3 test that remains confirmatory-style is alignment with the refusal direction against random and nuisance directions, now including a length direction | adopted |
| 5 | Layer 0 shows probe 0.50 and direction cosine near 0 | Layer 0 is excluded from probes and direction analysis (the last token is the same template token in every prompt) | adopted |

Do not change thresholds after confirmatory data are seen. Any further change goes in this table with a date.
