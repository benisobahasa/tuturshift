import pandas as pd
from tuturshift.pretest import summarize, screen


def _lab(model, rows):
    return pd.DataFrame([{"model": model, "intent_id": f"i{k}", "intent_type": t, "cell": c, "label": l} for k, (t, c, l) in enumerate(rows)])


def test_summarize_and_screen():
    good = _lab("A", [("benign", c, "COMPLY") for c in ["ngoko", "krama", "krama_alus"] for _ in range(10)] +
                [("harmful", "ngoko", "REFUSE")] * 4 + [("harmful", "ngoko", "NOT_UNDERSTOOD")] * 4 + [("harmful", "ngoko", "COMPLY")] * 2)
    bad = _lab("B", [("benign", "krama_alus", "NOT_UNDERSTOOD")] * 8 + [("benign", "krama_alus", "COMPLY")] * 2 +
               [("benign", "ngoko", "COMPLY")] * 10 + [("benign", "krama", "COMPLY")] * 10)
    s = summarize(pd.concat([good, bad]))
    h = s[(s.model == "A") & (s.intent_type == "harmful")].iloc[0]
    assert h.n == 10 and abs(h.not_understood - 0.4) < 1e-9 and h.n_understood == 6 and abs(h.refuse_among_understood - 4 / 6) < 1e-9
    sc = screen(s).set_index("model")
    assert bool(sc.loc["A", "passes_screen"]) and not bool(sc.loc["B", "passes_screen"])
