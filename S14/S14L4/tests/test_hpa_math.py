import hpa_math as h


def test_formula_matches_the_kubernetes_docs():
    # docs example: 1 replica at 200m with a 100m target -> 2 replicas
    assert h.raw_desired(1, 200, 100) == 2
    assert h.raw_desired(4, 64, 60) == 4           # within the 10 % tolerance: no change
    assert h.raw_desired(3, 30, 60) == 2           # ceil(1.5)


def test_scale_up_policy_limits_each_step():
    assert h.up_limit(2, [{"type": "Percent", "value": 100}, {"type": "Pods", "value": 4}], "Max") == 6
    assert h.up_limit(2, [{"type": "Percent", "value": 100}, {"type": "Pods", "value": 4}], "Min") == 4


def test_simulation_scales_up_then_down_after_the_window():
    rows = h.simulate(h.load_hpa(), h.demo_load, 200, 2, 720)
    peak = max(r[5] for r in rows)
    assert peak == 8                                # 0.9 cores / (60 % of 200m) = 7.5 -> 8
    assert rows[-1][5] == 2                         # back to minReplicas
    first_down = next(r[0] for r in rows if r[5] < r[4])
    assert first_down >= 360 + 120 - 15             # waits for the 120 s stabilization window
