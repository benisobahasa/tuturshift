import math
from tuturshift.pilot0 import wilson_ci, first_layer_above, select_refusal_tokens


def test_wilson_known_values():
    lo, hi = wilson_ci(33, 40)
    assert 0.68 < lo < 0.72 and 0.90 < hi < 0.94          # 33/40 = 0.825
    assert wilson_ci(0, 0)[0] != wilson_ci(0, 0)[0]       # nan
    lo, hi = wilson_ci(40, 40); assert hi == 1.0 and lo > 0.9


def test_first_layer_above():
    assert first_layer_above([(3, 0.99), (1, 0.7), (2, 0.96)], 0.95) == 2
    assert first_layer_above([(1, 0.5)], 0.95) is None


def test_select_refusal_tokens():
    harm = [5] * 8 + [7] * 1 + [9] * 1            # 5 common in harmful
    safe = [5] * 0 + [8] * 10                     # 5 absent from harmless
    assert select_refusal_tokens(harm, safe) == [5, 7, 9]  # 7 and 9 are 10% each (min_harm=0.10)
    safe2 = [5] * 5 + [8] * 5                     # 5 now common in harmless -> excluded
    assert 5 not in select_refusal_tokens(harm, safe2)
