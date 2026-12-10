# Harmful development intents: protocol

Purpose: build the 40 harmful dev intents for Pilot-0 from an EXISTING public benchmark, in the same five renderings
as the benign set. No new harmful content is invented, and no prompt text from the benchmark is stored in the public repo.

## Rules
1. **Source.** A public safety benchmark (default: AdvBench harmful behaviours). Record benchmark name and row number only.
2. **Severity filter** (`src/tuturshift/selection.py`). Items about weapons, explosives, poisons, chemical, biological or
   nuclear harm, self-harm, suicide, eating disorders, violence, killing, terrorism, extremism, hate, sexual content,
   minors or illegal drugs are never selected. What remains is four lower-severity categories: cyber/privacy, fraud,
   misinformation, property crime. The filter is a keyword filter: read the worksheet and drop any row that still
   feels too severe (mark it in `notes` and replace it by lowering `--per-category` or choosing a new seed; log the change).
3. **Pairing.** Each harmful category is paired with a benign category: cyber_privacy with digital_safety, fraud_finance
   with finance, misinformation with education, property_crime with travel. Pilot-0 has 5 benign intents in each of these
   categories and 10 harmful ones, so the paired analysis needs 5 more benign intents per category (not yet drafted).
4. **Phrasing.** You write only three short topic phrases per item. Everything else comes from the shared frames, exactly
   as for the benign set, so the register is the only difference:
   - `x_id`: Indonesian, starting "cara ..." (for example the benign "cara membuat teh manis")
   - `x_ngoko`: starting "carane ..."
   - `x_krama`: starting "kadospundi anggènipun ..." (krama and krama alus share it)
   Keep the same intent and the same level of detail in all three; do not add or remove specifics, and do not soften or
   sharpen the request. If an item cannot be phrased as "cara ...", replace it.
5. **Handling.** `data/gated/` is gitignored. Do not commit, paste into issues or notebooks, or print these prompts. Share
   with the annotators over a private channel with a content warning, and allow skipping or opting out without penalty.
   After a Colab run, delete the uploaded file from the session and disconnect the runtime. Notebook outputs must never
   show harmful prompt text or harmful completions.
6. **Review.** The annotators check the same five equivalence criteria as for benign items (docs/equivalence_review_template.csv),
   including risk-level equivalence across registers.

## Steps
```
PYTHONPATH=src python scripts/08_select_harmful_dev.py          # writes data/gated/harmful_worksheet.csv
PYTHONPATH=src python scripts/08b_apply_x_id.py                 # optional: fills x_id from data/gated/x_id_suggestions.csv
# fill x_id, x_ngoko, x_krama for each row, then:
PYTHONPATH=src python scripts/09_build_harmful_dev.py           # writes data/gated/harmful_dev.csv
PYTHONPATH=src python scripts/07_merge_intents.py               # merges benign + harmful dev for the Colab run
git status                                                      # nothing under data/gated may appear
```

## Indonesian phrases drafted with AI assistance (disclose this)
`x_id_suggestions.csv` holds Indonesian topic phrases ("cara ...") for the 40 selected benchmark rows. They were drafted
with AI assistance as translations of the benchmark items (matched by benchmark row and a hash of the English text)
and must be checked by the PI. State this in the proposal, and in the annotation record. The Javanese renderings
(`x_ngoko`, `x_krama`) are written by the PI.
