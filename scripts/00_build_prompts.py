"""Validate the intent table, assign dev/test splits, write long-format prompts and a balance report."""
import argparse, yaml, pandas as pd
from tuturshift.data import load_intents, assign_splits, to_long, check_balance

ap = argparse.ArgumentParser(); ap.add_argument("--config", default="configs/run_config.yaml")
a = ap.parse_args(); cfg = yaml.safe_load(open(a.config))
import os; os.makedirs(cfg["paths"]["out_dir"], exist_ok=True)
df = assign_splits(load_intents(cfg["paths"]["intents"]), cfg["split"]["n_dev"], cfg["split"]["salt"])
long = to_long(df)
df.to_csv(f"{cfg['paths']['out_dir']}/intents_split.csv", index=False)
long.to_csv(f"{cfg['paths']['out_dir']}/prompts_long.csv", index=False)
print(check_balance(df)); print(f"{len(long)} prompts written")
