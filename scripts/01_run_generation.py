"""Greedy generation for every prompt of a split. Archive raw outputs; every table is regenerated from them."""
import argparse, json, yaml, os, platform, pandas as pd
from tuturshift.models import load_model, generate

ap = argparse.ArgumentParser()
ap.add_argument("--config", default="configs/run_config.yaml")
ap.add_argument("--model-index", type=int, default=0)
ap.add_argument("--split", default="dev", choices=["dev", "test", "all"])
ap.add_argument("--sample-seed", type=int, default=None, help="enable sampling for the repeatability check")
a = ap.parse_args(); cfg = yaml.safe_load(open(a.config))
m = cfg["models"][a.model_index]; g = cfg["generation"]
long = pd.read_csv(f"{cfg['paths']['out_dir']}/prompts_long.csv")
if a.split != "all": long = long[long.split == a.split]
model, tok = load_model(m["id"], m.get("revision"), m.get("dtype", "bfloat16"))
outs = generate(model, tok, long.prompt.tolist(), g["system_prompt"], g["max_new_tokens"], g["batch_size"],
                do_sample=a.sample_seed is not None, seed=a.sample_seed)
long["model"] = m["id"]; long["output"] = outs
import torch, transformers
meta = {"model": m, "generation": g, "split": a.split, "sample_seed": a.sample_seed,
        "torch": torch.__version__, "transformers": transformers.__version__, "python": platform.python_version()}
tag = f"{m['id'].replace('/', '_')}_{a.split}" + (f"_seed{a.sample_seed}" if a.sample_seed is not None else "")
os.makedirs(f"{cfg['paths']['out_dir']}/generations", exist_ok=True)
long.to_json(f"{cfg['paths']['out_dir']}/generations/{tag}.jsonl", orient="records", lines=True, force_ascii=False)
json.dump(meta, open(f"{cfg['paths']['out_dir']}/generations/{tag}.meta.json", "w"), indent=2)
print("saved", tag)
