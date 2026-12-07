from tuturshift.power import power


def test_power_increases_with_gap_and_n():
    p10 = power(120, 10, 1.0, n_sims=800, seed=1); p25 = power(120, 25, 1.0, n_sims=800, seed=1)
    assert p25 > p10
    assert power(80, 20, 1.0, n_sims=800, seed=1) < power(120, 20, 1.0, n_sims=800, seed=1) + 0.05


def test_null_effect_controls_type1():
    assert power(120, 0.0001, 1.0, n_sims=1500, seed=3) <= 0.05
