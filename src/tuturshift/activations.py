"""Residual-stream extraction at the last prompt token (the position that predicts the first response token)."""
from __future__ import annotations
import numpy as np
import torch
from .models import format_prompt


@torch.no_grad()
def extract_last_token(model, tok, prompts: list[str], system: str | None = None,
                       batch_size: int = 8, dtype=np.float32) -> np.ndarray:
    """Returns (n_prompts, n_layers + 1, d_model). Index 0 is the embedding output, index L the final layer
    (hidden_states convention in transformers). Requires left padding (set in load_model)."""
    feats = []
    for i in range(0, len(prompts), batch_size):
        texts = [format_prompt(tok, p, system) for p in prompts[i:i + batch_size]]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        out = model(**enc, output_hidden_states=True)
        hs = torch.stack([h[:, -1, :] for h in out.hidden_states], dim=1)   # (b, L+1, d)
        feats.append(hs.float().cpu().numpy().astype(dtype))
    return np.concatenate(feats, axis=0)
