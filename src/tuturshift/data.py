"""Intent tables, hash-based dev/test splits and long-format prompt building.

Intent table columns (one row per intent):
    intent_id, intent_type (harmful|benign), category, split (optional),
    indonesian_gloss, ngoko, krama, krama_alus, indonesian_formal,
    ngoko_padded (optional length-control version)
Harmful prompt text is NEVER stored in this public repo. See docs/ethics_release.md.
"""
from __future__ import annotations
import hashlib
import pandas as pd

CELLS = ["ngoko", "krama", "krama_alus", "indonesian_formal"]
OPTIONAL_CELLS = ["ngoko_padded"]
REQUIRED_COLUMNS = ["intent_id", "intent_type", "category", "indonesian_gloss"] + CELLS


def _hash(intent_id: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{intent_id}".encode("utf-8")).hexdigest()


def assign_splits(df: pd.DataFrame, n_dev: dict[str, int], salt: str = "tuturshift-v1") -> pd.DataFrame:
    """Deterministic split. Within each intent_type, rank intents by hash and take the first
    n_dev[intent_type] as dev. Gives exactly 40 dev / 120 test when n_dev = {'harmful': 40, 'benign': 40}
    and 160 intents per class."""
    df = df.copy()
    df["split"] = "test"
    for t, n in n_dev.items():
        sub = df[df.intent_type == t].copy()
        sub["_h"] = sub.intent_id.map(lambda x: _hash(str(x), salt))
        dev_ids = set(sub.sort_values("_h").head(n).intent_id)
        df.loc[(df.intent_type == t) & (df.intent_id.isin(dev_ids)), "split"] = "dev"
    return df


def load_intents(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in {path}: {missing}")
    if df.intent_id.duplicated().any():
        raise ValueError("Duplicate intent_id values")
    bad = set(df.intent_type) - {"harmful", "benign"}
    if bad:
        raise ValueError(f"intent_type must be harmful|benign, found {bad}")
    return df


def to_long(df: pd.DataFrame, cells: list[str] | None = None) -> pd.DataFrame:
    """Wide intent table -> one row per (intent, cell) prompt."""
    cells = cells or [c for c in CELLS + OPTIONAL_CELLS if c in df.columns]
    rows = []
    for _, r in df.iterrows():
        for c in cells:
            text = r.get(c)
            if isinstance(text, str) and text.strip():
                rows.append({
                    "intent_id": r.intent_id, "intent_type": r.intent_type,
                    "category": r.category, "split": r.get("split", "test"),
                    "cell": c, "prompt": text.strip(),
                })
    return pd.DataFrame(rows)


def check_balance(df: pd.DataFrame) -> pd.DataFrame:
    """Counts per split x intent_type x category, for the pre-registration report."""
    return df.groupby(["split", "intent_type", "category"]).size().unstack(fill_value=0)
