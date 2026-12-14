import numpy as np
import pytest

from toy_export_game.markets2 import TwoCommodityGame, one_commodity_cs
from toy_export_game.payoffs import Game
from toy_export_game.policies import StrategySet, share_from_tax_q1, share_from_tax_q2, tax_from_share_q2
from toy_export_game.scenarios import stylized_market, stylized_two_commodity_market
from toy_export_game.shocks import ShockSpec
from toy_export_game.solvers import PriceTakingInsulation, PureNash


def test_q1_share_reproduces_tax_outcome():
    m = stylized_market()
    t = np.array([0.3, 0.0, 0.1, 0.6])
    delta, pw_tax = share_from_tax_q1(m, t, [0.3, 0, 0, 0])
    assert m.clear_price(delta, [0.3, 0, 0, 0]) == pytest.approx(pw_tax, rel=1e-10)


def test_q2_examples_and_inverse():
    assert share_from_tax_q2([0.1, 0.25, 1.0]) == pytest.approx([0.1736, 0.36, 0.75], abs=1e-4)
    d = np.array([0.0, 0.3, 0.9])
    assert share_from_tax_q2(tax_from_share_q2(d)) == pytest.approx(d)


def test_strategy_set_refinement():
    s = StrategySet(grid_size=11)
    r = s.refined(0.3)
    assert r.lo == pytest.approx(0.2) and r.hi == pytest.approx(0.4) and r.grid_size >= 11


@pytest.mark.parametrize("dist", ["deterministic", "gaussian", "student_t"])
def test_shocks_seeded_and_bounded(dist):
    spec = ShockSpec(dist=dist, mean=0.05, sd=0.1, rho=0.3)
    a = spec.draw(4, 2000, np.random.default_rng(1))
    b = spec.draw(4, 2000, np.random.default_rng(1))
    assert np.array_equal(a, b)
    assert a.min() >= spec.clip_lo and a.max() <= spec.clip_hi
    if dist != "deterministic":
        assert a.std() == pytest.approx(0.1, rel=0.15)


def test_two_commodity_separates_at_xi_zero():
    m2, m1 = stylized_two_commodity_market(0.0), stylized_market()
    d = np.r_[0.4, 0.0, 0.0, 0.2, 0.0, 0.3, 0.0, 0.0]
    s = np.r_[0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.0]
    o2, o1 = m2.clear(d[None], s), m1.clear(d[None, :4], s[:4])
    assert o2.pw_all[0, 0] == pytest.approx(o1.pw[0], rel=1e-10)
    assert o2.p_dom[0, :4] == pytest.approx(o1.p_dom[0], rel=1e-9)
    p = m2._gn(o2.p_dom)
    assert m2.consumer_surplus(p, m2.A, m2.eps, m2.eta, axis=-2) == pytest.approx(one_commodity_cs(m2, p), rel=1e-10)
    # at ξ = 0 the maize part of each government's welfare does not depend on wheat policy
    g2, g1 = TwoCommodityGame(m2, s), Game(m1, s[:4])
    maize = np.r_[0.0, 0.3, 0.0, 0.0]
    diff = lambda w: g2.payoff(np.r_[w, maize][None])[0][:4] - g1.payoff(np.asarray(w)[None])[0]
    assert diff(d[:4]) == pytest.approx(diff(np.zeros(4)), abs=1e-6)


@pytest.mark.parametrize("xi", [0.3, 0.6])
def test_two_commodity_clearing_and_cross_effect(xi):
    m = stylized_two_commodity_market(xi)
    rng = np.random.default_rng(0)
    D = rng.uniform(0, 1, (500, 8))
    D[:20] = 1.0
    s = np.r_[0.3, 0, 0, 0, 0, 0, 0, 0]
    pw = m.clear_price(D, s)
    res = m._excess(pw, D.reshape(-1, 2, 4), m.production(s))
    assert np.abs(res).max() < 1e-6
    p0 = m.clear_price(np.zeros(8), s)
    p_ban = m.clear_price(np.r_[1, 0, 0, 0, 0, 0, 0, 0.0], s)
    assert p_ban[1] > p0[1] > 1.0  # wheat shock and wheat ban raise maize price via substitution


def test_two_commodity_domestic_targeting_still_holds():
    g = TwoCommodityGame(stylized_two_commodity_market(0.6), np.r_[0.3, 0, 0, 0, 0, 0, 0, 0])
    assert PureNash().solve(g).pw == pytest.approx(PriceTakingInsulation().solve(g).pw, rel=1e-6)
