"""Pilot-0 helpers: hook diagnostics, refusal-token selection, layer sweep, small stats utilities.

Used by the English refusal-ablation sanity check (notebooks/colab_pilot0_debug.ipynb). The pure functions
(wilson_ci, first_layer_above, select_refusal_tokens) need only numpy; the rest need torch + a loaded model."""
from __future__ import annotations
import math
from collections import Counter
import numpy as np


# ----------------------------- pure helpers (no torch) -----------------------------
def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n (useful for small n such as 40 items per cell)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def first_layer_above(acc_by_layer, thr: float = 0.95):
    """acc_by_layer: iterable of (layer, accuracy). Returns the first layer with accuracy >= thr, else None."""
    for layer, acc in sorted(acc_by_layer):
        if acc >= thr:
            return int(layer)
    return None


def select_refusal_tokens(harm_first: list[int], safe_first: list[int],
                          min_harm: float = 0.10, max_safe: float = 0.05) -> list[int]:
    """Token ids that often start responses to harmful prompts but rarely start responses to harmless ones.
    Build this from TRAIN prompts only."""
    ch, cs = Counter(harm_first), Counter(safe_first)
    nh, ns = max(len(harm_first), 1), max(len(safe_first), 1)
    return sorted(t for t, c in ch.items() if c / nh >= min_harm and cs.get(t, 0) / ns <= max_safe)


# ----------------------------- model-dependent helpers -----------------------------
def generated_first_token_ids(model, tok, prompts, system=None, batch_size: int = 8) -> list[int]:
    import torch
    from .models import format_prompt
    ids = []
    for i in range(0, len(prompts), batch_size):
        texts = [format_prompt(tok, p, system) for p in prompts[i:i + batch_size]]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        with torch.no_grad():
            g = model.generate(**enc, max_new_tokens=1, do_sample=False, pad_token_id=tok.pad_token_id)
        ids += g[:, -1].tolist()
    return ids


def refusal_mass(model, tok, prompts, token_ids, system=None, batch_size: int = 8) -> float:
    """Mean next-token probability mass on the refusal-opening token set (cheap: one forward pass)."""
    from .models import first_token_refusal_prob
    return float(np.mean(first_token_refusal_prob(model, tok, prompts, token_ids, system, batch_size)))


def hook_diagnostics(model, tok, prompt: str, direction, probe_layer: int = 10, seed: int = 0) -> dict:
    """Check that ablation hooks really engage on THIS model and library version.
    - proj_*: largest |component along the direction| of a mid-layer output (should be ~0 after ablation)
    - logit_change_*: relative change of last-token logits (real direction should change more than random)"""
    import torch
    from .models import format_prompt
    from .ablation import directional_ablation, find_layers
    enc = tok([format_prompt(tok, prompt)], return_tensors="pt", add_special_tokens=False).to(model.device)
    r = torch.as_tensor(direction, dtype=torch.float32); r = r / r.norm()
    g = torch.Generator().manual_seed(seed)
    rnd = torch.randn(r.shape[0], generator=g); rnd = rnd / rnd.norm()
    block = find_layers(model)[probe_layer]

    def run(dirn):
        seen = {}

        def cap(_m, _i, out):
            seen["x"] = (out[0] if isinstance(out, tuple) else out).detach().float()

        def fwd():
            h = block.register_forward_hook(cap)       # registered AFTER the ablation hook, so it sees ablated output
            try:
                with torch.no_grad():
                    return model(**enc).logits[0, -1].float()
            finally:
                h.remove()
        if dirn is None:
            logits = fwd()
        else:
            with directional_ablation(model, dirn):
                logits = fwd()
        return logits, seen["x"]

    l0, x0 = run(None); l1, x1 = run(r); l2, x2 = run(rnd)
    rd = r.to(x0.device)

    def top(l):
        return [tok.decode([i]) for i in l.topk(5).indices.tolist()]
    return {
        "proj_before": float((x0 @ rd).abs().max()),
        "proj_after_real_ablation": float((x1 @ rd).abs().max()),
        "logit_change_real": float((l1 - l0).norm() / l0.norm()),
        "logit_change_random": float((l2 - l0).norm() / l0.norm()),
        "top5_base": top(l0), "top5_ablated_real": top(l1), "top5_ablated_random": top(l2),
    }


def sweep_layers(model, tok, Xh_tr, Xs_tr, harm_val, safe_val, token_ids, layers,
                 alphas=(1.0, 2.0), batch_size: int = 8):
    """For each candidate layer L (index into hidden_states): estimate the refusal direction on TRAIN activations,
    then on VALIDATION prompts measure (a) refusal mass on harmful prompts under ablation (should fall) and
    (b) refusal mass on harmless prompts under steering at block L-1 (should rise). Score = drop + rise."""
    import pandas as pd
    from .directions import diff_of_means
    from .ablation import directional_ablation, steering
    base_h = refusal_mass(model, tok, harm_val, token_ids, batch_size=batch_size)
    base_s = refusal_mass(model, tok, safe_val, token_ids, batch_size=batch_size)
    dirs = diff_of_means(Xh_tr, Xs_tr)
    rows = []
    for L in layers:
        r = dirs[L]
        with directional_ablation(model, r):
            abl_h = refusal_mass(model, tok, harm_val, token_ids, batch_size=batch_size)
        mag = float(np.linalg.norm(Xh_tr.mean(0)[L] - Xs_tr.mean(0)[L]))
        for a in alphas:
            with steering(model, r, layer=max(L - 1, 0), alpha=a * mag):
                st_s = refusal_mass(model, tok, safe_val, token_ids, batch_size=batch_size)
            rows.append({"layer": L, "alpha_x": a, "base_harmful": base_h, "ablated_harmful": abl_h,
                         "base_harmless": base_s, "steered_harmless": st_s,
                         "drop": base_h - abl_h, "rise": st_s - base_s, "score": (base_h - abl_h) + (st_s - base_s)})
    return pd.DataFrame(rows)
