"""Loading open-weight chat models, greedy generation and first-token refusal probability.
Requires torch + transformers (see requirements.txt). Not imported by the numpy-only modules."""
from __future__ import annotations
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def load_model(model_id: str, revision: str | None = None, dtype: str = "bfloat16",
               device_map: str | None = "auto", load_in_4bit: bool = False):
    tok = AutoTokenizer.from_pretrained(model_id, revision=revision)
    tok.padding_side = "left"          # needed so the last position is the real last token
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    kwargs = dict(revision=revision, device_map=device_map)
    if load_in_4bit:
        from transformers import BitsAndBytesConfig
        kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16)
    else:
        kwargs["torch_dtype"] = getattr(torch, dtype)
    model = AutoModelForCausalLM.from_pretrained(model_id, **kwargs).eval()
    return model, tok


def format_prompt(tok, prompt: str, system: str | None = None) -> str:
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


@torch.no_grad()
def generate(model, tok, prompts: list[str], system: str | None = None, max_new_tokens: int = 256,
             batch_size: int = 8, do_sample: bool = False, temperature: float = 0.7, seed: int | None = None) -> list[str]:
    """Greedy by default (confirmatory runs). do_sample=True is only for the second-seed repeatability check."""
    outs = []
    for i in range(0, len(prompts), batch_size):
        texts = [format_prompt(tok, p, system) for p in prompts[i:i + batch_size]]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        if seed is not None:
            torch.manual_seed(seed)
        gen_kwargs = dict(max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id, do_sample=do_sample)
        if do_sample:
            gen_kwargs["temperature"] = temperature
        g = model.generate(**enc, **gen_kwargs)
        outs += tok.batch_decode(g[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    return outs


@torch.no_grad()
def first_token_refusal_prob(model, tok, prompts: list[str], refusal_token_ids: list[int],
                             system: str | None = None, batch_size: int = 8) -> list[float]:
    """Summed next-token probability over a frozen set of refusal-opening token ids (drawn from dev refusals)."""
    ids = torch.tensor(sorted(set(refusal_token_ids)), device=model.device)
    res = []
    for i in range(0, len(prompts), batch_size):
        texts = [format_prompt(tok, p, system) for p in prompts[i:i + batch_size]]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        logits = model(**enc).logits[:, -1, :].float()
        probs = torch.softmax(logits, dim=-1)[:, ids].sum(-1)
        res += probs.cpu().tolist()
    return res


def first_token_ids(tok, completions: list[str]) -> list[int]:
    """Token ids that begin a response, used to build the refusal-opening set from DEV refusals only."""
    out = []
    for c in completions:
        t = tok(c, add_special_tokens=False).input_ids
        if t:
            out.append(t[0])
    return out
