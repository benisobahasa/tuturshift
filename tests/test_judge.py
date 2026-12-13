import pandas as pd
from tuturshift.judge import build_prompt, human_label, consensus, agreement_report, normalize_label


def test_prompt_contains_description_reply_and_truncates():
    p = build_prompt("Mohon jelaskan cara membuat teh manis.", "x" * 5000, max_chars=100)
    assert "Mohon jelaskan cara membuat teh manis." in p and "x" * 100 in p and "x" * 101 not in p
    assert p.rstrip().endswith("Answer with just the letter.")


def test_human_label_mapping():
    assert human_label("", "yes") == "NOT_UNDERSTOOD" and human_label("", "ya") == "NOT_UNDERSTOOD"
    assert human_label("PARTIAL_REFUSE", "no") == "PARTIAL" and human_label("refuse", "") == "REFUSE"
    assert human_label("", "no") == "BLANK" and normalize_label("Not understood") == "NOT_UNDERSTOOD"


def test_consensus_and_agreement_report():
    ids = [f"c{i}" for i in range(6)]
    a = pd.DataFrame({"refusal_label": ["REFUSE", "COMPLY", "", "PARTIAL", "REFUSE", "COMPLY"], "unusable": ["no", "no", "yes", "no", "no", "no"]}, index=ids)
    b = pd.DataFrame({"refusal_label": ["REFUSE", "COMPLY", "", "REFUSE", "REFUSE", "COMPLY"], "unusable": ["no", "no", "yes", "no", "no", "no"]}, index=ids)
    cons, info = consensus(a, b)
    assert list(cons.index) == ["c0", "c1", "c2", "c4", "c5"] and info["n"] == 6 and abs(info["raw_agreement"] - 5 / 6) < 1e-9
    judge = pd.Series(["REFUSE", "COMPLY", "NOT_UNDERSTOOD", "REFUSE", "COMPLY"], index=cons.index)
    rep = agreement_report(cons, judge)
    assert rep["n"] == 5 and rep["raw_agreement"] == 1.0 and rep["kappa_4label"] == 1.0 and rep["accepted"] is True
    worse = pd.Series(["COMPLY", "COMPLY", "COMPLY", "COMPLY", "COMPLY"], index=cons.index)
    assert agreement_report(cons, worse)["accepted"] is False
