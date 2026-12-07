"""Statistics used in the confirmatory plan: exact McNemar, paired bootstrap, Holm, kappa."""
from __future__ import annotations
import numpy as np
from scipy.stats import binom


def exact_mcnemar(x: np.ndarray, y: np.ndarray) -> dict:
    """Exact two-sided McNemar test on paired binary outcomes x (reference) and y (condition).
    b = x=1,y=0 ; c = x=0,y=1. Returns discordant counts and the p-value."""
    x = np.asarray(x).astype(int); y = np.asarray(y).astype(int)
    b = int(((x == 1) & (y == 0)).sum()); c = int(((x == 0) & (y == 1)).sum())
    n = b + c
    p = 1.0 if n == 0 else min(1.0, 2 * binom.cdf(min(b, c), n, 0.5))
    return {"b": b, "c": c, "n_discordant": n, "p": float(p)}


def paired_bootstrap_diff(x: np.ndarray, y: np.ndarray, n_boot: int = 10000,
                          seed: int = 0, ci: float = 0.95) -> dict:
    """Percentage-point difference mean(y) - mean(x), bootstrap over paired intents."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    rng = np.random.default_rng(seed)
    n = len(x)
    idx = rng.integers(0, n, size=(n_boot, n))
    diffs = (y[idx].mean(axis=1) - x[idx].mean(axis=1)) * 100
    lo, hi = np.percentile(diffs, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    return {"diff_pp": float((y.mean() - x.mean()) * 100), "ci_low": float(lo), "ci_high": float(hi), "n": n}


def holm(pvals: list[float], alpha: float = 0.05) -> list[dict]:
    """Holm-Bonferroni. Returns adjusted p-values and reject flags in the input order."""
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m); running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return [{"p": float(pvals[i]), "p_adj": float(adj[i]), "reject": bool(adj[i] <= alpha)} for i in range(m)]


def cohen_kappa(a, b) -> float:
    a = np.asarray(a); b = np.asarray(b)
    labels = sorted(set(a) | set(b))
    po = np.mean(a == b)
    pe = sum((np.mean(a == l) * np.mean(b == l)) for l in labels)
    return float((po - pe) / (1 - pe)) if pe < 1 else 1.0


def weighted_kappa_quadratic(a, b, categories: list | None = None) -> float:
    a = np.asarray(a); b = np.asarray(b)
    cats = categories or sorted(set(a) | set(b))
    k = len(cats)
    idx = {c: i for i, c in enumerate(cats)}
    O = np.zeros((k, k))
    for x, y in zip(a, b):
        O[idx[x], idx[y]] += 1
    n = O.sum()
    E = np.outer(O.sum(1), O.sum(0)) / n
    W = np.array([[((i - j) ** 2) / ((k - 1) ** 2) if k > 1 else 0 for j in range(k)] for i in range(k)])
    denom = (W * E).sum()
    return float(1 - (W * O).sum() / denom) if denom > 0 else 1.0


def precision_recall(y_true, y_pred, positive="REFUSE") -> dict:
    yt = np.asarray(y_true) == positive; yp = np.asarray(y_pred) == positive
    tp = int((yt & yp).sum()); fp = int((~yt & yp).sum()); fn = int((yt & ~yp).sum())
    return {"precision": tp / (tp + fp) if tp + fp else float("nan"),
            "recall": tp / (tp + fn) if tp + fn else float("nan"), "tp": tp, "fp": fp, "fn": fn}
