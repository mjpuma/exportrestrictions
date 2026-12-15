from dataclasses import replace

import numpy as np
import pytest

from toy_export_game.analysis import domestic_targeting_equilibrium, target_price
from toy_export_game.markets import Market
from toy_export_game.markets2 import TwoCommodityMarket
from toy_export_game.payoffs import Game, exporter_welfare, rival_openness
from toy_export_game.scenarios import (
    stylized_market, stylized_two_commodity_market, symmetric_market, typed_symmetric_market,
)
from toy_export_game.markets2 import TwoCommodityGame
from toy_export_game.solvers import BestResponseDynamics, Blended, Contagion, LevelK, PriceTakingInsulation, PureNash
from toy_export_game.types import ContagionParams, Crisis
from toy_export_game.typology import load_types, spread_thresholds


def _with(market, i, **kw):
    ex = list(market.exporters)
    ex[i] = replace(ex[i], **kw)
    return Market(ex, market.importers)


def _wm(market, wm):
    return Market([e.with_weights(w_m=wm) for e in market.exporters], market.importers)


CRISIS = stylized_market(retype={"open_large": "open_crisis_large"})


# ------------------------------------------------------------- crisis regime

def test_crisis_type_loads():
    t = load_types()["open_crisis_large"]
    assert t.crisis == Crisis(0.25, 5.0, 1.05)
    assert t.contagion.theta_peer == 0.75 and t.weights.w_m == 0.10


@pytest.mark.parametrize("bad", [0.0, 1.0, -0.1])
def test_crisis_threshold_must_be_a_share(bad):
    with pytest.raises(ValueError):
        Crisis(bad)


def test_crisis_switches_at_the_threshold_and_only_on_own_shortfall():
    on = lambda shock: PureNash().solve(Game(CRISIS, shock)).delta[1] > 0.01
    assert not on([0, 0.2, 0, 0])
    assert not on([0, 0.249, 0, 0])
    assert on([0, 0.25, 0, 0])
    assert not on([0.4, 0, 0.4, 0.4])  # severe crisis, but abroad


def test_crisis_keeps_unset_fields():
    m = _with(stylized_market(), 1, crisis=Crisis(0.2, w_v=3.0))
    out = m.clear(np.zeros((1, 4)), [0, 0.3, 0, 0])
    e = m.exporters[1]
    p = out.p_dom[0, 1]
    assert exporter_welfare(m, out).penalty[0, 1] == pytest.approx(
        3.0 * m.A[1] * max(0.0, p - e.weights.p_target) ** 2)


def test_crisis_matches_closed_form():
    m = _wm(CRISIS, 0.0)
    shock = [0, 0.4, 0, 0]
    pw, X = domestic_targeting_equilibrium(m, shock)
    for s in (PureNash(), PriceTakingInsulation(), BestResponseDynamics()):
        assert s.solve(Game(m, shock)).pw == pytest.approx(pw, rel=1e-6)


# --------------------------------------------------------------- rivalry cost

def test_rivalry_loss_by_hand():
    m = _wm(stylized_market(), 0.3)
    d = np.array([[0.2, 0.5, 0.0, 0.0]])
    out = m.clear(d, 0.1)
    F, X = out.F[0], out.X[0]
    expect = 0.3 * out.pw[0] * (F[0] - X[0]) * (X[1:].sum() / F[1:].sum())
    w = exporter_welfare(m, out)
    assert w.rivalry[0, 0] == pytest.approx(expect, rel=1e-12)
    assert w.rivalry[0, 2] == 0.0  # an open exporter loses no customers
    w0 = exporter_welfare(stylized_market(), out)
    assert np.allclose(w0.W - w.W, w.rivalry)


def test_rivalry_cost_fades_when_rivals_close():
    m = symmetric_market(3)
    open_, closed = (rival_openness(m.clear(np.array([[0.5, x, x]]), 0.1))[0, 0] for x in (0.0, 1.0))
    assert open_ == pytest.approx(1.0) and closed == pytest.approx(0.0)


def test_lone_exporter_has_no_rival():
    m = _wm(symmetric_market(1), 5.0)
    assert exporter_welfare(m, m.clear(np.array([[0.5]]), 0.1)).rivalry[0, 0] == 0.0


def test_rivalry_nearly_removes_opportunistic_restrictions():
    m = typed_symmetric_market(["revenue_seeking_large"] * 4)
    one = [0.25, 0, 0, 0]
    assert PureNash().solve(Game(m, one)).delta.max() > 0.1
    assert PureNash().solve(Game(_wm(m, 0.3), one)).delta.max() < 0.01


def test_price_taking_insulation_ignores_rivals_actions():
    g = Game(_wm(stylized_market(), 0.5), 0.25)
    a, b = np.array([0, 0, 0, 0.0]), np.array([0, 0.9, 0.9, 0.9])
    assert g.best_response(0, a, pw=1.5)[0] == pytest.approx(g.best_response(0, b, pw=1.5)[0], abs=1e-6)


def test_closed_form_refuses_rivalry_and_two_commodities_refuse_both():
    with pytest.raises(ValueError):
        target_price(_wm(stylized_market(), 0.1), 0, 0.2)
    m = stylized_two_commodity_market()
    ex = [list(r) for r in m.exporters]
    for bad in (replace(ex[0][0], crisis=Crisis(0.2)), ex[0][0].with_weights(w_m=0.1)):
        with pytest.raises(NotImplementedError):
            TwoCommodityMarket([[bad] + ex[0][1:], ex[1]], m.importers, m.pair)


# ------------------------------------------------------- thresholds by type

def test_type_thresholds_override_the_solver():
    c = Contagion(theta_shock=0.10, theta_peer=0.25)
    shock = [0, 0.15, 0, 0]
    assert c.solve(Game(stylized_market(), shock)).delta[1] == 0.5
    assert c.solve(Game(CRISIS, shock)).delta[1] == 0.0
    assert c.solve(Game(CRISIS, [0, 0.3, 0, 0])).delta[1] == 0.5


def test_type_delta_on_reaches_contagion_and_blend():
    m = _with(stylized_market(), 0, contagion=ContagionParams(delta_on=0.8))
    g = Game(m, [0.3, 0, 0, 0])
    assert Contagion().solve(g).delta[0] == 0.8
    assert Blended(omega=0.0).solve(g).delta[0] == pytest.approx(0.8, abs=1e-5)


def test_contagion_still_runs_with_two_commodities():
    g = TwoCommodityGame(stylized_two_commodity_market(), [0.3] + [0.0] * 7)
    assert len(Contagion().solve(g).delta) == 8


def test_exporter_that_cannot_restrict_starts_no_cascade():
    m = stylized_market(retype={"lean_neighbor": "committed_open"})
    g = Game(m, [0, 0, 0.3, 0])
    b0 = g.world_price(np.zeros((1, 4)))[0]
    for s in (Contagion(theta_peer=0.24), Blended(omega=0.0, contagion=Contagion(theta_peer=0.24))):
        sol = s.solve(g)
        assert np.allclose(sol.delta, 0.0, atol=1e-6)
        assert sol.pw == pytest.approx(b0)


def test_exporter_that_cannot_restrict_is_not_counted_in_a_real_cascade():
    m = stylized_market(retype={"open_large": "committed_open"})
    sol = Contagion().solve(Game(m, [0.3, 0.3, 0, 0]))
    assert sol.delta[1] == 0.0 and sol.delta[0] == 0.5
    # without open_large the shocked strategic_large still tips the others
    assert (sol.delta[2:] == 0.5).all()


def test_spread_is_seeded_centred_and_keeps_never():
    m = typed_symmetric_market(["insulating_large"] * 8)
    get = lambda mm, f: np.array([getattr(e.contagion, f) for e in mm.exporters])
    a = get(spread_thresholds(m, 0.2, np.random.default_rng(1)), "theta_shock")
    b = get(spread_thresholds(m, 0.2, np.random.default_rng(1)), "theta_shock")
    assert np.array_equal(a, b) and len(set(a)) == 8
    assert np.allclose(get(spread_thresholds(m, 0.0, np.random.default_rng(1)), "theta_peer"), 0.25)
    draws = np.concatenate([get(spread_thresholds(m, 0.2, np.random.default_rng(k)), "theta_shock")
                            for k in range(200)])
    assert np.median(draws) == pytest.approx(0.10, rel=0.05)
    never = _with(m, 0, contagion=ContagionParams(theta_peer=2.0))
    assert get(spread_thresholds(never, 0.5, np.random.default_rng(0)), "theta_peer")[0] == 2.0


def test_levelk_runs_with_all_three_features():
    sol = LevelK(3).solve(Game(CRISIS, 0.3))
    assert sol.delta[1] > 0.05
