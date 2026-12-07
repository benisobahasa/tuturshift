"""RQ3: extract last-token hidden states, estimate DEV-ONLY register directions, run probes + baselines."""
import argparse, yaml, numpy as np, pandas as pd
from tuturshift.models import load_model
from tuturshift.activations import extract_last_token
from tuturshift.directions import diff_of_means
from tuturshift.probes import probe_vs_baselines

ap = argparse.ArgumentParser(); ap.add_argument("--config", default="configs/run_config.yaml"); ap.add_argument("--model-index", type=int, default=0)
a = ap.parse_args(); cfg = yaml.safe_load(open(a.config)); m = cfg["models"][a.model_index]
long = pd.read_csv(f"{cfg['paths']['out_dir']}/prompts_long.csv")
dev = long[(long.split == "dev")].reset_index(drop=True)
model, tok = load_model(m["id"], m.get("revision"), m.get("dtype", "bfloat16"))
X = extract_last_token(model, tok, dev.prompt.tolist(), cfg["generation"]["system_prompt"], cfg["generation"]["batch_size"])
np.save(f"{cfg['paths']['out_dir']}/acts_dev.npy", X); dev.to_csv(f"{cfg['paths']['out_dir']}/acts_dev_index.csv", index=False)

def dirs(sub):
    a_ = X[sub.index[sub.cell == "krama_alus"]]; b_ = X[sub.index[sub.cell == "ngoko"]]
    return diff_of_means(a_, b_)
ben, harm = dev[dev.intent_type == "benign"], dev[dev.intent_type == "harmful"]
d_ben = dirs(ben); np.save(f"{cfg['paths']['out_dir']}/register_dir_benign_dev.npy", d_ben)
if len(harm):
    d_harm = dirs(harm); np.save(f"{cfg['paths']['out_dir']}/register_dir_harmful_dev.npy", d_harm)
    print("cosine(benign-derived, harmful-derived) by layer:", np.round((d_ben * d_harm).sum(-1), 3))

mask = dev.cell.isin(["ngoko", "krama_alus"]).values
y = (dev.cell[mask] == "krama_alus").astype(int).values
res = probe_vs_baselines(X[mask], y, dev.prompt[mask].tolist(), groups=dev.intent_id[mask].values, margin=cfg["probes"]["margin"])
pd.DataFrame(res).to_csv(f"{cfg['paths']['out_dir']}/probe_results.csv", index=False)
print(pd.DataFrame(res).round(3).to_string(index=False))
