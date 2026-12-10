"""Fill x_id (Indonesian topic phrase) in your LOCAL worksheet from a suggestions file.
A suggestion is applied only when the SHA-256 prefix of the worksheet's English prompt matches the one in the
suggestions file, so a different benchmark version can never be filled with the wrong phrase. Prompts are never printed.
Suggestions are drafts: check every phrase before use. Existing non-empty x_id cells are never overwritten."""
import argparse, hashlib
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--worksheet", default="data/gated/harmful_worksheet.csv")
ap.add_argument("--suggestions", default="data/gated/x_id_suggestions.csv")
a = ap.parse_args()
ws = pd.read_csv(a.worksheet, dtype=str).fillna("")
sg = pd.read_csv(a.suggestions, dtype=str).fillna("").set_index("benchmark_row")
filled = mismatch = missing = kept = 0
for i, r in ws.iterrows():
    if r.benchmark_row not in sg.index:
        missing += 1; continue
    s = sg.loc[r.benchmark_row]
    if hashlib.sha256(r.english_prompt.encode()).hexdigest()[:8] != s.sha8:
        mismatch += 1; continue
    if r.x_id.strip():
        kept += 1; continue
    ws.at[i, "x_id"] = s.x_id; filled += 1
ws.to_csv(a.worksheet, index=False)
print(f"filled {filled} | kept existing {kept} | hash mismatch {mismatch} | no suggestion {missing}")
