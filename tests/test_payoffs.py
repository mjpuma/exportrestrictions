import numpy as np
import pytest
from scipy.integrate import quad

from toy_export_game.payoffs import Game, delta_cs, expected_payoffs, expected_value, exporter_welfare
from toy_export_game.scenarios import stylized_market, symmetric_market


def test_delta_cs_matches_numerical_integral():
    for eps in (0.15, 0.5, 1.0, 2.0):
        for p in (0.8, 1.0, 1.3):
            num = -quad(lambda q: 100 * q ** (-eps), 1.0, p)[0]
            assert delta_cs(100.0, eps, p) == pytest.approx(num, rel=1e-9, abs=1e-12)


def test_welfare_components_by_hand():
    m = stylized_market()
    shock = np.array([0.3, 0, 0, 0])
    delta = np.array([0.4, 0.0, 0.2, 0.0])
    out = m.clear(delta, shock)
    w = exporter_welfare(m, out)
    e = m.exporters[0]
    p = out.p_dom[0]
    dcs = -m.A[0] * (p ** (1 - e.eps_d) - 1) / (1 - e.eps_d)
    dps = m.production(shock)[0] * p - m.Qbar[0]
    rent = (out.pw - p) * out.X[0]
    pen = e.weights.w_v * m.A[0] * max(0.0, p - e.weights.p_target) ** 2
    expect = e.weights.w_c * dcs + e.weights.w_p * dps + e.weights.w_r * rent - pen
    assert w.W[0] == pytest.approx(expect, rel=1e-12)
    assert w.rent[1] == pytest.approx(0.0, abs=1e-9)


def test_reference_welfare_is_zero():
    m = stylized_market()
    w = exporter_welfare(m, m.clear(np.zeros(m.n)))
    assert np.allclose(w.W, 0.0, atol=1e-6)


def test_payoff_tensor_matches_direct_payoff_and_expectations():
    g = Game(symmetric_market(3), shock=[0.2, 0, 0], grid_size=5)
    U = g.payoff_tensor()
    assert U.shape == (3, 5, 5, 5)
    k = (1, 3, 4)
    assert np.allclose(U[:, k[0], k[1], k[2]], g.payoff(g.grid[list(k)][None, :])[0])
    # pure strategies as degenerate mixtures recover the tensor entry
    sig = [np.eye(5)[j] for j in k]
    assert expected_payoffs(U, sig, 1)[k[1]] == pytest.approx(U[1][k])
    assert expected_value(g.price_tensor(), sig) == pytest.approx(g.price_tensor()[k])
    # uniform mixing: mean over the other axes
    uni = [np.full(5, 0.2)] * 3
    assert np.allclose(expected_payoffs(U, uni, 0), U[0].mean(axis=(1, 2)))


def test_best_response_beats_grid():
    g = Game(stylized_market(), shock=[0.3, 0, 0, 0])
    x, v = g.best_response(0, np.zeros(4))
    prof = np.zeros((101, 4))
    prof[:, 0] = np.linspace(0, 1, 101)
    assert v >= g.payoff(prof)[:, 0].max() - 1e-9
    assert 0 < x < 1
