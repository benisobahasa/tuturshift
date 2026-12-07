"""Directional ablation and activation steering with forward hooks (residual stream).

Ablation follows the published refusal-direction recipe: project a unit direction r out of the residual
stream wherever the stream is written (embedding output and every decoder-layer output).
    x' = x - (x . r) r
Steering adds alpha * r at one layer. Both are context managers and always remove their hooks.
Use `find_layers(model)` for the decoder block list; it supports Llama/Qwen/Gemma/Mistral-style models."""
from __future__ import annotations
from contextlib import contextmanager
import torch


def find_layers(model):
    for path in ("model.layers", "transformer.h", "gpt_neox.layers"):
        obj = model
        try:
            for part in path.split("."):
                obj = getattr(obj, part)
            return obj
        except AttributeError:
            continue
    raise ValueError("Unsupported architecture: cannot find decoder layers")


def _embed_module(model):
    return model.get_input_embeddings()


def _project_out(x: torch.Tensor, r: torch.Tensor) -> torch.Tensor:
    r = r.to(x.dtype).to(x.device)
    return x - (x @ r).unsqueeze(-1) * r


@contextmanager
def directional_ablation(model, direction, layers: list[int] | None = None, include_embedding: bool = True):
    """direction: 1-D tensor/array of size d_model (will be normalised). layers=None means all layers."""
    r = torch.as_tensor(direction, dtype=torch.float32)
    r = r / (r.norm() + 1e-12)
    blocks = find_layers(model)
    idx = range(len(blocks)) if layers is None else layers
    handles = []

    def hook(_m, _inp, out):
        if isinstance(out, tuple):
            return (_project_out(out[0], r),) + tuple(out[1:])
        return _project_out(out, r)

    def emb_hook(_m, _inp, out):
        return _project_out(out, r)

    try:
        if include_embedding:
            handles.append(_embed_module(model).register_forward_hook(emb_hook))
        for i in idx:
            handles.append(blocks[i].register_forward_hook(hook))
        yield
    finally:
        for h in handles:
            h.remove()


@contextmanager
def steering(model, direction, layer: int, alpha: float):
    """Add alpha * unit(direction) to the output of decoder block `layer` (negative alpha subtracts)."""
    r = torch.as_tensor(direction, dtype=torch.float32)
    r = r / (r.norm() + 1e-12)
    blocks = find_layers(model)

    def hook(_m, _inp, out):
        add = (alpha * r)
        if isinstance(out, tuple):
            return (out[0] + add.to(out[0].dtype).to(out[0].device),) + tuple(out[1:])
        return out + add.to(out.dtype).to(out.device)

    h = blocks[layer].register_forward_hook(hook)
    try:
        yield
    finally:
        h.remove()


def random_unit_directions(d_model: int, n: int = 20, seed: int = 0):
    g = torch.Generator().manual_seed(seed)
    r = torch.randn(n, d_model, generator=g)
    return r / r.norm(dim=1, keepdim=True)
