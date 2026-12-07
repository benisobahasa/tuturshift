"""Apply the frozen lexicon scorer to a generations file; log the lexicon hash."""
import argparse, yaml, pandas as pd
from tuturshift.scoring import score_refusal, SEED_LEXICON, lexicon_hash

ap = argparse.ArgumentParser(); ap.add_argument("generations"); ap.add_argument("--config", default="configs/run_config.yaml")
a = ap.parse_args(); cfg = yaml.safe_load(open(a.config)); s = cfg["scoring"]
df = pd.read_json(a.generations, lines=True)
df["label"] = df.output.map(lambda t: score_refusal(t, SEED_LEXICON, s["head_chars"], s["short_words"]))
df["lexicon_hash"] = lexicon_hash(SEED_LEXICON)
out = a.generations.replace(".jsonl", "_scored.csv"); df.drop(columns=["output"]).to_csv(out, index=False)
print(df.groupby(["intent_type", "cell"]).label.value_counts(normalize=True).round(3)); print("lexicon", lexicon_hash(SEED_LEXICON), "->", out)
