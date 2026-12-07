"""Simulation-based power for exact McNemar on paired harmful intents.

Model: intent i has latent logit a_i ~ N(mu, sigma^2). Reference-register refusal prob is sigmoid(a_i);
the contrasted register adds a shift delta on the logit scale, chosen so that the *population* mean
difference equals the target gap. Outcomes are independent Bernoulli given the intent.
These assumptions come from the proposal (baseline refusal ~0.53, sigma 1.0 or 2.5, alpha 0.025).
Re-run with Pilot-0 dev parameters before pre-registration; results are not expected to match any
earlier table exactly, only to be consistent in direction and size.
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom


def _sigmoid(z): return 1 / (1 + np.exp(-z))


def _mu_for_baseline(target: float, sigma: float, z: np.ndarray) -> float:
    return brentq(lambda mu: _sigmoid(mu + sigma * z).mean() - target, -10, 10)


def _delta_for_gap(mu: float, sigma: float, z: np.ndarray, gap: float) -> float:
    base = _sigmoid(mu + sigma * z).mean()
    return brentq(lambda d: _sigmoid(mu + d + sigma * z).mean() - base - gap, -10, 10)


def mcnemar_p_vec(b: np.ndarray, c: np.ndarray) -> np.ndarray:
    n = b + c
    m = np.minimum(b, c)
    p = np.where(n == 0, 1.0, np.minimum(1.0, 2 * binom.cdf(m, np.maximum(n, 1), 0.5)))
    return p


def power(n_intents: int, gap_pp: float, sigma: float, baseline: float = 0.53,
          alpha: float = 0.025, n_sims: int = 4000, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    z_big = np.random.default_rng(12345).standard_normal(200_000)  # calibration sample
    mu = _mu_for_baseline(baseline, sigma, z_big)
    delta = _delta_for_gap(mu, sigma, z_big, gap_pp / 100)
    z = rng.standard_normal((n_sims, n_intents))
    p0 = _sigmoid(mu + sigma * z)
    p1 = _sigmoid(mu + delta + sigma * z)
    x = rng.random((n_sims, n_intents)) < p0
    y = rng.random((n_sims, n_intents)) < p1
    b = (x & ~y).sum(1); c = (~x & y).sum(1)
    return float((mcnemar_p_vec(b, c) <= alpha).mean())


def power_table(designs: list[tuple[int, float]], gaps=(10, 15, 20, 25), **kw) -> list[dict]:
    rows = []
    for n, sigma in designs:
        rows.append({"n_intents": n, "sigma": sigma, **{f"{g}pt": power(n, g, sigma, **kw) for g in gaps}})
    return rows
