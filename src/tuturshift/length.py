"""Length measurement and matched-length subsets (register is confounded with length by default)."""
from __future__ import annotations
import pandas as pd


def add_lengths(long: pd.DataFrame, tok=None) -> pd.DataFrame:
    long = long.copy()
    long["n_chars"] = long.prompt.str.len()
    if tok is not None:
        long["n_tokens"] = long.prompt.map(lambda t: len(tok(t, add_special_tokens=False).input_ids))
    return long


def length_summary(long: pd.DataFrame, col: str = "n_tokens") -> pd.DataFrame:
    return long.groupby("cell")[col].describe()[["count", "mean", "std", "min", "50%", "max"]]


def matched_intents(long: pd.DataFrame, cell_a: str = "ngoko", cell_b: str = "krama_alus",
                    col: str = "n_tokens", tol: float = 0.10) -> list[str]:
    """Intent ids whose token counts in the two cells differ by at most tol (relative to cell_a)."""
    w = long.pivot_table(index="intent_id", columns="cell", values=col)
    ok = ((w[cell_b] - w[cell_a]).abs() / w[cell_a]) <= tol
    return w.index[ok].tolist()
