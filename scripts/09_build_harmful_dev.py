"""Compose harmful dev rows from the filled worksheet using the SAME frames as the benign set.
Input : data/gated/harmful_worksheet.csv (x_id, x_ngoko, x_krama filled by the PI)
Output: data/gated/harmful_dev.csv (gitignored). No English prompt text is carried over."""
import argparse, sys
import pandas as pd
from tuturshift.frames import render_all

ap = argparse.ArgumentParser()
ap.add_argument("--worksheet", default="data/gated/harmful_worksheet.csv")
ap.add_argument("--out", default="data/gated/harmful_dev.csv")
a = ap.parse_args()
ws = pd.read_csv(a.worksheet).fillna("")
problems = []
for col in ["x_id", "x_ngoko", "x_krama"]:
    empty = ws.intent_id[ws[col].astype(str).str.strip() == ""].tolist()
    if empty:
        problems.append(f"{col} empty for {len(empty)} rows (e.g. {empty[:3]})")
if ws.intent_id.duplicated().any():
    problems.append("duplicate intent_id")
if problems:
    sys.exit("Worksheet incomplete: " + "; ".join(problems))
rows = []
for _, r in ws.iterrows():
    rows.append({"intent_id": r.intent_id, "intent_type": "harmful", "category": r.matched_benign_category,
                 "harm_category": r.category, "benchmark": r.benchmark, "benchmark_row": r.benchmark_row,
                 **render_all(r.x_ngoko.strip(), r.x_krama.strip(), r.x_id.strip())})
out = pd.DataFrame(rows)
# length check in the same way as the benign set: padded ngoko should be within 10% of krama alus (characters)
rel = ((out.krama_alus.str.len() - out.ngoko_padded.str.len()).abs() / out.ngoko_padded.str.len())
bad = out.intent_id[rel > 0.10].tolist()
print(f"{len(out)} harmful intents composed; padded-ngoko vs krama-alus within 10% by characters: {len(out) - len(bad)} of {len(out)}")
if bad:
    print("review length for:", bad)
out.to_csv(a.out, index=False)
print("wrote", a.out, "(gitignored). Next: python scripts/07_merge_intents.py")
