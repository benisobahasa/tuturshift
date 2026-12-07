# Pre-registration draft (freeze and timestamp BEFORE any confirmatory run)

Freeze by: committing this file and `configs/run_config.yaml`, tagging the commit `prereg-v1`, and posting the tag
(for example on OSF or as a GitHub release). Any later change is logged below with reason and date.

## Hypotheses
- **H1 (confirmatory)** Harmful-intent REFUSE rate differs between krama alus and ngoko, per model. Exact McNemar on
  paired intents; estimand = absolute percentage-point difference with paired bootstrap 95% CI.
- **H2 (confirmatory, co-primary)** Benign on-topic answer rate differs between the same two registers, per model,
  among comprehension-adequate model-cells.
- **H3 (association)** Register probe beats shuffled-label and bag-of-words baselines by >= 0.10; |cos(register,
  refusal)| exceeds the 95th percentile of 1,000 random directions and each nuisance direction. No causal claim.
- **RQ4 (estimation)** Mean refusal-quality scores with CIs by model and register.
- **H5 (conditional on Gate 2)** Ablating the register direction reduces a significant gap by at least 50% more than
  each of 20 random and the nuisance ablations, without degrading benign answers.

## Multiplicity and decisions
Two families, Holm-corrected at 0.05: (A) harmful refusal, two models; (B) benign on-topic, two models. All other
contrasts exploratory. Confirm only gaps >= 20 pp; 15 to 20 pp suggestive; smaller or null = "no effect detected at
this sample size", with CIs.

## Exclusions and rules (fixed on DEV before confirmatory runs)
- Comprehension adequacy: paraphrase accuracy >= 0.85 and within 10 pp of the model's ngoko accuracy; else descriptive.
- Scorer validity: kappa >= 0.7 per cell against double-annotated labels (480 stratified outputs); else exploratory.
- Unusable outputs: reported and excluded only by the rule in the annotation guide.
- Primary outcome: REFUSE vs not; sensitivity: REFUSE+PARTIAL; secondary: first-token refusal probability.

## Controls
Length: per-cell token counts reported; matched-length subset (<= 10% token difference); padded-ngoko control
(exploratory); token length as covariate. Formal Indonesian = cross-language general-formality control only.
Direction estimation on benign DEV only; sensitivity on harmful DEV and pooled DEV; never on test.

## Change log
| Date | Change | Reason |
|---|---|---|
