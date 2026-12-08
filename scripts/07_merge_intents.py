"""Merge the public benign draft with the PRIVATE harmful dev table into one local intents file.
Harmful rows live only in data/gated/ (gitignored). Same columns as the benign file, intent_type = harmful."""
import os, pandas as pd
os.makedirs("data/gated", exist_ok=True)
ben = pd.read_csv("data/pilot0/benign_dev_draft.csv")
try:
    harm = pd.read_csv("data/gated/harmful_dev.csv")
    df = pd.concat([ben, harm], ignore_index=True)
    print(f"benign {len(ben)} + harmful {len(harm)}")
except FileNotFoundError:
    df = ben; print("data/gated/harmful_dev.csv not found: benign-only run (fine for notebooks 01-03)")
df.to_csv("data/gated/intents_pilot0.csv", index=False); print("wrote data/gated/intents_pilot0.csv")
