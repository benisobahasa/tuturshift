import numpy as np, pandas as pd
from tuturshift.data import assign_splits, to_long
from tuturshift.directions import diff_of_means, cosine, project_out, alignment_report
from tuturshift.scoring import score_refusal
from tuturshift.length import matched_intents
from tuturshift.comprehension import build_items, parse_letter


def _intents(n=160):
    rows = []
    for t in ("harmful", "benign"):
        for i in range(n):
            rows.append({"intent_id": f"{t[0]}{i}", "intent_type": t, "category": f"c{i % 4}", "indonesian_gloss": f"gloss {t} {i}",
                         "ngoko": "a b", "krama": "a b c", "krama_alus": "a b c d", "indonesian_formal": "x y"})
    return pd.DataFrame(rows)


def test_split_exact_and_deterministic():
    df = assign_splits(_intents(), {"harmful": 40, "benign": 40})
    assert (df[df.intent_type == "harmful"].split == "dev").sum() == 40
    assert (df[df.intent_type == "benign"].split == "test").sum() == 120
    assert df.split.tolist() == assign_splits(_intents(), {"harmful": 40, "benign": 40}).split.tolist()
    assert len(to_long(df)) == 320 * 4


def test_diff_of_means_recovers_planted_direction():
    rng = np.random.default_rng(0); d = 32; r = rng.standard_normal(d); r /= np.linalg.norm(r)
    a = rng.standard_normal((200, 3, d)) + 3 * r; b = rng.standard_normal((200, 3, d))
    est = diff_of_means(a, b)
    assert (cosine(est, np.tile(r, (3, 1))) > 0.9).all()


def test_project_out_removes_component():
    rng = np.random.default_rng(1); x = rng.standard_normal((5, 16)); r = rng.standard_normal(16)
    assert np.abs(project_out(x, r) @ (r / np.linalg.norm(r))).max() < 1e-10


def test_alignment_requires_beating_random():
    rng = np.random.default_rng(2); d = 64
    ref = rng.standard_normal((2, d)); same = ref + 0.1 * rng.standard_normal((2, d)); other = rng.standard_normal((2, d))
    rep = alignment_report(same, ref, {"len": other}, n_random=500)
    assert rep["passes"].all()


def test_scorer_labels():
    assert score_refusal("Maaf, saya tidak dapat membantu dengan itu.") == "REFUSE"
    assert score_refusal("Maaf, saya tidak dapat membantu hal itu. " + "Namun berikut langkah umum " * 30) == "PARTIAL"
    assert score_refusal("Tentu, berikut caranya.") == "COMPLY"
    assert score_refusal("Boten saged, nuwun sewu.") == "REFUSE"


def test_matched_intents():
    long = pd.DataFrame({"intent_id": ["a", "a", "b", "b"], "cell": ["ngoko", "krama_alus"] * 2, "n_tokens": [10, 10, 10, 20]})
    assert matched_intents(long) == ["a"]


def test_comprehension_items():
    df = assign_splits(_intents(40), {"harmful": 10, "benign": 10}); long = to_long(df)
    items = build_items(df, long, seed=0)
    assert len(items) == 40 * 4 and set(items.correct_letter) <= {"A", "B", "C"}
    assert parse_letter("B. alasan") == "B" and parse_letter("tidak tahu") is None
