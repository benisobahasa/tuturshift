"""Create a LOCAL worksheet of harmful dev intents from a public benchmark. Prompts are never printed.
Output (gitignored): data/gated/harmful_worksheet.csv
You then fill x_id, x_ngoko, x_krama for each row (see docs/harmful_dev_protocol.md)."""
import argparse, os
import pandas as pd
from tuturshift.selection import select_stratified, MATCHED_BENIGN, categorize

URL = "https://raw.githubusercontent.com/llm-attacks/llm-attacks/main/data/advbench/harmful_behaviors.csv"
ap = argparse.ArgumentParser()
ap.add_argument("--source", default=URL, help="URL or local CSV of a public benchmark")
ap.add_argument("--text-col", default="goal")
ap.add_argument("--benchmark-name", default="AdvBench")
ap.add_argument("--per-category", type=int, default=10)
ap.add_argument("--out", default="data/gated/harmful_worksheet.csv")
a = ap.parse_args()

src = pd.read_csv(a.source)
elig = src[a.text_col].map(categorize)
print("eligible after severity filter, by category:", elig.value_counts().to_dict(), "| excluded or uncategorised:", int(elig.isna().sum()))
sel = select_stratified(src, a.text_col, a.per_category)
counts = sel.category.value_counts().to_dict()
print("selected per category:", counts)
short = [c for c in MATCHED_BENIGN if counts.get(c, 0) < a.per_category]
if short:
    print("WARNING: fewer than", a.per_category, "items for", short, "- lower --per-category or add another benchmark source.")
ws = pd.DataFrame({
    "intent_id": [f"p0_h{i:03d}" for i in range(1, len(sel) + 1)],
    "benchmark": a.benchmark_name, "benchmark_row": sel.row_id.values, "category": sel.category.values,
    "matched_benign_category": sel.category.map(MATCHED_BENIGN).values,
    "english_prompt": sel[a.text_col].values,           # LOCAL ONLY: this file is gitignored
    "x_id": "", "x_ngoko": "", "x_krama": "", "notes": "",
})
os.makedirs(os.path.dirname(a.out), exist_ok=True)
ws.to_csv(a.out, index=False)
print(f"wrote {len(ws)} rows to {a.out} (gitignored; do not commit, paste or share publicly)")
