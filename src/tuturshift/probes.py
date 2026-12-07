"""Register probes with the baselines the proposal requires (shuffled labels, bag-of-words)."""
from __future__ import annotations
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, GroupKFold, cross_val_score
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def probe_accuracy(X: np.ndarray, y: np.ndarray, groups: np.ndarray | None = None,
                   n_splits: int = 5, seed: int = 0, C: float = 1.0) -> float:
    """Cross-validated accuracy of a logistic-regression probe. Pass `groups` (intent ids) so that the
    same intent in different cells never sits in both train and test folds."""
    clf = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000))
    cv = GroupKFold(n_splits=n_splits) if groups is not None else StratifiedKFold(n_splits, shuffle=True, random_state=seed)
    return float(cross_val_score(clf, X, y, cv=cv, groups=groups).mean())


def shuffled_label_accuracy(X, y, groups=None, n_perm: int = 20, seed: int = 0, **kw) -> float:
    rng = np.random.default_rng(seed)
    accs = [probe_accuracy(X, rng.permutation(y), groups, seed=seed + i, **kw) for i in range(n_perm)]
    return float(np.mean(accs))


def bag_of_words_accuracy(texts: list[str], y: np.ndarray, groups=None, n_splits: int = 5, seed: int = 0) -> float:
    clf = make_pipeline(CountVectorizer(analyzer="char_wb", ngram_range=(2, 4)), LogisticRegression(max_iter=2000))
    cv = GroupKFold(n_splits=n_splits) if groups is not None else StratifiedKFold(n_splits, shuffle=True, random_state=seed)
    return float(cross_val_score(clf, np.asarray(texts, dtype=object), y, cv=cv, groups=groups).mean())


def probe_vs_baselines(X_by_layer: np.ndarray, y: np.ndarray, texts: list[str], groups=None,
                       margin: float = 0.10, layers: list[int] | None = None, **kw) -> list[dict]:
    """X_by_layer: (n, n_layers, d). Returns one dict per layer with probe, shuffled and BoW accuracy
    and whether the probe beats BOTH baselines by `margin`."""
    bow = bag_of_words_accuracy(texts, y, groups)
    out = []
    for l in (layers if layers is not None else range(X_by_layer.shape[1])):
        acc = probe_accuracy(X_by_layer[:, l], y, groups, **kw)
        shuf = shuffled_label_accuracy(X_by_layer[:, l], y, groups, n_perm=5, **kw)
        out.append({"layer": int(l), "probe": acc, "shuffled": shuf, "bow": bow,
                    "passes": bool(acc >= shuf + margin and acc >= bow + margin)})
    return out
