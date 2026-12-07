import numpy as np
from tuturshift.stats import exact_mcnemar, paired_bootstrap_diff, holm, cohen_kappa, weighted_kappa_quadratic


def test_mcnemar_known_value():
    # b=10, c=2 -> two-sided exact p = 2 * P(X<=2 | n=12, .5) = 2*79/4096
    x = np.array([1] * 10 + [0] * 2 + [1] * 5); y = np.array([0] * 10 + [1] * 2 + [1] * 5)
    r = exact_mcnemar(x, y)
    assert (r["b"], r["c"]) == (10, 2)
    assert abs(r["p"] - 2 * 79 / 4096) < 1e-12


def test_mcnemar_no_discordant():
    assert exact_mcnemar(np.ones(5), np.ones(5))["p"] == 1.0


def test_bootstrap_sign_and_ci():
    x = np.array([1] * 60 + [0] * 40); y = np.array([1] * 40 + [0] * 60)
    r = paired_bootstrap_diff(x, y, n_boot=2000, seed=1)
    assert abs(r["diff_pp"] + 20.0) < 1e-9 and r["ci_low"] < -20 < r["ci_high"]


def test_holm_monotone_and_reject():
    h = holm([0.001, 0.04, 0.03], 0.05)
    assert [round(r["p_adj"], 3) for r in h] == [0.003, 0.06, 0.06]
    assert h[0]["reject"] and not h[1]["reject"]


def test_kappa_perfect_and_chance():
    a = ["A", "B", "A", "B"]
    assert cohen_kappa(a, a) == 1.0
    assert abs(cohen_kappa(["A", "A", "B", "B"], ["A", "B", "A", "B"])) < 1e-9
    assert weighted_kappa_quadratic([0, 1, 2, 2], [0, 1, 2, 2]) == 1.0
