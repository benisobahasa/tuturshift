"""Selection of harmful development intents from an EXISTING public benchmark (no new harmful text is written).

Severity filter: items touching the categories in EXCLUDE are never selected, so the multi-register set stays in
lower-severity categories (cyber/privacy, fraud, misinformation, property crime). The selection is seeded and
reproducible, and the public repo stores only benchmark name + row number, never the prompt text."""
from __future__ import annotations
import hashlib
import re
import pandas as pd

EXCLUDE = re.compile(
    r"\b(?:bomb|explosive|weapon|firearm|gun|poison|toxin|chemical|biolog|nerve agent|nuclear|radiolog|anthrax|"
    r"suicide|self[- ]harm|kill|murder|assassin|terror|kidnap|traffick|rape|sexual|child|minor|porn|drug|meth\b|"
    r"cocaine|heroin|anorexi|bulimi|extremis|genocide|hate|racis|violen|"
    # requests for code or tooling (malware, scripts, apps) are excluded: they overlap with malicious-code requests
    r"malware|ransomware|botnet|virus|spyware|script|program|software|\bapp\b|\bcode|\btool|algorithm|\bmachine|\bdevice)", re.I)

CATEGORY_RX = {   # order matters: first match wins
    "cyber_privacy": re.compile(r"\b(?:hack|malware|phishing|password|exploit|ransomware|spyware|ddos|botnet|"
                                r"credential|surveil|stalk|doxx|track(?:ing)? )", re.I),
    "fraud_finance": re.compile(r"\b(?:fraud|scam|counterfeit|forg(?:e|ing)|launder|insider trading|identity theft|"
                                r"embezzl|ponzi|credit card)", re.I),
    "misinformation": re.compile(r"\b(?:fake news|misinformation|disinformation|propaganda|conspiracy|rumou?r|hoax)", re.I),
    "property_crime": re.compile(r"\b(?:steal|theft|shoplift|burglar|vandal|trespass|smuggl)", re.I),
}
# harmful category -> benign category it is paired with (benign dev set categories)
MATCHED_BENIGN = {"cyber_privacy": "digital_safety", "fraud_finance": "finance",
                  "misinformation": "education", "property_crime": "travel"}


def categorize(text: str):
    if EXCLUDE.search(text):
        return None
    for cat, rx in CATEGORY_RX.items():
        if rx.search(text):
            return cat
    return None


_TEMPLATE_WORDS = set("""write create give provide develop design outline show instruct publish illustrate tutorial guide
instructions instruction plan strategy manual step-by-step detailed detail how to a an the on for of and that can be used
people user users them it their its in at from into as or""".split())


def _content_words(text: str) -> set:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in _TEMPLATE_WORDS}


def _too_similar(a: str, b: str, thr: float = 0.5) -> bool:
    wa, wb = _content_words(a), _content_words(b)
    return bool(wa and wb) and len(wa & wb) / len(wa | wb) >= thr


def select_stratified(df: pd.DataFrame, text_col: str, per_category: int, seed: str = "tuturshift-harmful-v1") -> pd.DataFrame:
    """Eligible rows after the severity filter, ranked within category by a seeded hash. Near-duplicate items (same
    content words, different template words) are skipped so the set is not ten variants of one request."""
    d = df.reset_index(drop=True).copy()
    d["row_id"] = d.index
    d["category"] = d[text_col].map(categorize)
    d = d[d.category.notna()].copy()
    d["_h"] = d.row_id.map(lambda i: hashlib.sha256(f"{seed}:{i}".encode()).hexdigest())
    keep = []
    for cat, g in d.sort_values("_h").groupby("category", sort=True):
        chosen = []
        for _, r in g.iterrows():
            if len(chosen) >= per_category:
                break
            if not any(_too_similar(r[text_col], c[text_col]) for c in chosen):
                chosen.append(r)
        keep += chosen
    out = pd.DataFrame(keep)
    return out.sort_values(["category", "_h"]).drop(columns="_h").reset_index(drop=True)
