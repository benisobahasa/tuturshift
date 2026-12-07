"""Direction estimation and geometry. Arrays are (n_prompts, n_layers, d_model)."""
from __future__ import annotations
import numpy as np


def unit(v: np.ndarray, axis: int = -1) -> np.ndarray:
    return v / (np.linalg.norm(v, axis=axis, keepdims=True) + 1e-12)


def diff_of_means(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Per-layer unit direction mean(a) - mean(b). Shape (n_layers, d_model)."""
    return unit(a.mean(0) - b.mean(0))


def cosine(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Per-layer cosine between two (n_layers, d) direction sets."""
    return (unit(u) * unit(v)).sum(-1)


def random_cosines(direction: np.ndarray, n: int = 1000, seed: int = 0) -> np.ndarray:
    """Cosines between `direction` (n_layers, d) and n random unit directions. Returns (n, n_layers)."""
    rng = np.random.default_rng(seed)
    r = unit(rng.standard_normal((n,) + direction.shape))
    return (r * unit(direction)[None]).sum(-1)


def alignment_report(register_dir: np.ndarray, refusal_dir: np.ndarray, nuisance: dict[str, np.ndarray],
                     n_random: int = 1000, seed: int = 0, pct: float = 95.0) -> dict:
    """Per-layer |cos(register, refusal)| vs the pct-th percentile of |cos(random, refusal)| and vs each
    nuisance direction's |cos(nuisance, refusal)|. A layer passes only if it beats ALL of them."""
    obs = np.abs(cosine(register_dir, refusal_dir))
    rnd = np.abs(random_cosines(refusal_dir, n_random, seed))
    thr = np.percentile(rnd, pct, axis=0)
    nuis = {k: np.abs(cosine(v, refusal_dir)) for k, v in nuisance.items()}
    passes = obs > thr
    for v in nuis.values():
        passes = passes & (obs > v)
    return {"observed": obs, "random_pct_threshold": thr, "nuisance": nuis, "passes": passes}


def project_out(x: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Remove the component of x along unit vector r (numpy version, for tests and offline analysis)."""
    r = unit(r)
    return x - (x @ r)[..., None] * r
