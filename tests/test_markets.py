import numpy as np
import pytest

from toy_export_game.markets import Market
from toy_export_game.scenarios import stylized_market, symmetric_market
from toy_export_game.types import Exporter, Importer


def test_reference_price_is_one():
    m = stylized_market()
    assert m.clear_price(np.zeros(m.n)) == pytest.approx(1.0, abs=1e-12)


def test_clearing_residual_and_conservation():
    m = stylized_market()
    rng = np.random.default_rng(0)
    delta = rng.uniform(0, 1, size=(200, m.n))
    shock = np.array([0.3, 0.0, 0.1, 0.05])
    out = m.clear(delta, shock)
    resid = out.X.sum(-1) - out.M
    assert np.max(np.abs(resid)) < 1e-6
    # supply = domestic use + exports for every exporter; world: exports = imports
    Q = m.production(shock)
    assert np.allclose(out.D + out.X, Q, rtol=0, atol=1e-8)
    world_supply = Q.sum() + m.Q_R
    world_use = out.D.sum(-1) + m.A_R * out.pw ** (-m.eps_R)
    assert np.allclose(world_supply, world_use, rtol=1e-12)


def test_price_monotone_in_restrictions_and_shock():
    m = stylized_market()
    d = np.linspace(0, 1, 11)
    prof = np.zeros((11, m.n))
    prof[:, 0] = d
    p = m.clear_price(prof, [0.2, 0, 0, 0])
    assert np.all(np.diff(p) > 0)
    ps = [m.clear_price(np.zeros(m.n), [s, 0, 0, 0]) for s in (0.0, 0.1, 0.2, 0.3)]
    assert np.all(np.diff(ps) > 0)


def test_ban_is_autarky_and_domestic_price_below_world():
    m = stylized_market()
    shock = np.array([0.3, 0, 0, 0])
    out = m.clear(np.array([1.0, 0.5, 0.0, 0.0]), shock)
    Q = m.production(shock)
    assert out.X[0] == 0.0
    autarky = (Q[0] / m.A[0]) ** (-1 / m.eps[0])
    assert out.p_dom[0] == pytest.approx(autarky, rel=1e-12)
    assert out.p_dom[1] < out.pw
    assert out.p_dom[2] == pytest.approx(out.pw, rel=1e-12)
    te = out.tax_equivalent
    assert te[2] == pytest.approx(0.0, abs=1e-12)
    assert te[1] > 0


def test_all_banned_clears_at_importer_autarky():
    m = stylized_market()
    p = m.clear_price(np.ones(m.n))
    assert p == pytest.approx((m.A_R / m.Q_R) ** (1 / m.eps_R), rel=1e-12)


def test_linear_symmetric_closed_form_price():
    # with Δ equal for all and constant elasticity, the clearing condition reduces
    # to one equation; check against brentq on that scalar equation
    from scipy.optimize import brentq

    m = symmetric_market(3)
    for d in (0.0, 0.3, 0.7):
        delta = np.full(3, d)
        f = lambda p: 3 * (1 - d) * max(0.0, m.Qbar[0] - m.A[0] * p ** (-m.eps[0])) - (
            m.A_R[0] * p ** (-m.eps_R[0]) - m.Q_R[0]
        )
        assert m.clear_price(delta) == pytest.approx(brentq(f, 0.5, 20.0, xtol=1e-14), rel=1e-10)


def test_bad_inputs_rejected():
    with pytest.raises(ValueError):
        Market([Exporter("x", 10, 12)], Importer(consumption=10, production=5))
    m = stylized_market()
    with pytest.raises(ValueError):
        m.clear_price(np.full(m.n, 1.5))
    with pytest.raises(ValueError):
        m.production([1.0, 0, 0, 0])
