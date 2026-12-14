import numpy as np
import pytest

from toy_export_game.analysis import domestic_targeting_equilibrium
from toy_export_game.markets import Market
from toy_export_game.metrics import baselines, summarize
from toy_export_game.payoffs import Game
from toy_export_game.scenarios import stylized_market, symmetric_market
from toy_export_game.solvers import (
    BestResponseDynamics, Blended, Contagion, FictitiousPlay, GridNash, LevelK, LogitQRE,
    MixedNash2, NoPolicy, OwnShockRule, PriceTakingInsulation, PureNash, RothErev,
)
from toy_export_game.solvers.base import grid_epsilon

SHOCK = [0.3, 0.0, 0.0, 0.0]


@pytest.fixture(scope="module")
def game():
    return Game(stylized_market(), SHOCK, grid_size=11)


DETERMINISTIC_ZERO = [NoPolicy(), OwnShockRule(), PriceTakingInsulation(), PureNash(), GridNash(),
                      LevelK(1), LevelK(3), BestResponseDynamics(), FictitiousPlay(), Contagion(), Blended(0.5)]


@pytest.mark.parametrize("solver", DETERMINISTIC_ZERO, ids=lambda s: s.name)
def test_zero_shock_means_no_restriction(solver):
    g = Game(stylized_market(), 0.0, grid_size=11)
    sol = solver.solve(g, np.random.default_rng(0))
    assert np.allclose(sol.delta, 0.0, atol=1e-6)
    assert sol.pw == pytest.approx(1.0, abs=1e-9)


@pytest.mark.parametrize("action", ["share", "tax"])
def test_domestic_targeting_closed_form(action):
    m = stylized_market().with_action(action)
    g = Game(m, SHOCK)
    pw_cf, X_cf = domestic_targeting_equilibrium(m, SHOCK)
    for solver in (PriceTakingInsulation(), PureNash(), LevelK(12), BestResponseDynamics()):
        sol = solver.solve(g)
        assert sol.pw == pytest.approx(pw_cf, rel=1e-6), solver.name
        assert np.allclose(g.outcome(sol.delta[None, :]).X[0], X_cf, rtol=1e-4, atol=1.0)


def test_symmetric_two_exporters_closed_form_and_symmetry():
    m = symmetric_market(2)
    g = Game(m, [0.25, 0.25])
    pw_cf, X_cf = domestic_targeting_equilibrium(m, [0.25, 0.25])
    sol = PureNash().solve(g)
    assert sol.delta[0] == pytest.approx(sol.delta[1], abs=1e-6)
    assert sol.pw == pytest.approx(pw_cf, rel=1e-6)


def test_hand_computed_open_ban_game():
    ex = [e.with_weights(w_r=1.0) for e in symmetric_market(2).exporters]
    m = Market(ex, symmetric_market(2).importer)
    g = Game(m, [0.2, 0.2], grid_size=2)  # actions: open (0) or ban (1)
    U = g.payoff_tensor()
    by_hand = []
    for a in (0, 1):
        for b in (0, 1):
            best_a = U[0][a, b] >= max(U[0][x, b] for x in (0, 1))
            best_b = U[1][a, b] >= max(U[1][a, y] for y in (0, 1))
            if best_a and best_b:
                by_hand.append((a, b))
    sol = GridNash().solve(g)
    got = sorted(tuple(int(round(x)) for x in e) for e in sol.info["equilibria"])
    assert got == sorted(by_hand)


def test_small_country_limit_strategic_effect_vanishes():
    gaps = []
    for size in (1.0, 0.1, 0.01):
        ex = [e.with_weights(w_r=1.0) for e in stylized_market().exporters]
        big = ex[0]
        ex[2] = type(big)("small", 17_000 * size, 8_000 * size, big.eps_d, ex[2].weights)
        imp = stylized_market().importer
        imp = type(imp)(imp.name, imp.consumption, imp.consumption - sum(e.exports for e in ex), imp.eps_d)
        g = Game(Market(ex, imp), SHOCK)
        sol = PureNash().solve(g)
        # same opponents, same world price: strategic vs price-taking best response
        pt = g.best_response(2, sol.delta, pw=sol.pw)[0]
        gaps.append(abs(sol.delta[2] - pt))
    assert gaps[0] > 1e-3
    assert gaps[2] < 0.02 * gaps[0]


def test_strategic_increment_requires_rent_weight():
    def amp(w_r):
        ex = [e.with_weights(w_r=w_r) for e in stylized_market().exporters]
        g = Game(Market(ex, stylized_market().importer), SHOCK)
        b = baselines(g, with_unilateral=False)
        return summarize(g, PureNash().solve(g), b)["strategic_part"]

    assert abs(amp(0.0)) < 1e-6
    assert amp(1.0) > 0.05


def test_qre_limits():
    g = Game(symmetric_market(2), [0.2, 0.2], grid_size=5)
    q0 = LogitQRE(lam=0.0, n_steps=1, lam_min=0.0)
    path = LogitQRE(lam=1e4, n_steps=80).path(g)
    assert np.allclose(path[0]["sigmas"][0], 0.2)
    U = g.payoff_tensor()
    eps_lo = grid_epsilon(U, path[10]["sigmas"]).max()
    eps_hi = grid_epsilon(U, path[-1]["sigmas"]).max()
    assert eps_hi < 1e-3 * np.ptp(U)
    assert eps_hi < eps_lo
    assert all(p["residual"] < 1e-6 for p in path)


def test_mixed_nash_two_player_matching_pennies():
    class Matrix:
        n_agents = 2
        grid = np.array([0.0, 1.0])

        def payoff_tensor(self):
            A = np.array([[1.0, -1.0], [-1.0, 1.0]])
            return np.stack([A, -A])

        def price_tensor(self):
            return np.ones((2, 2))

    sol = MixedNash2().solve(Matrix())
    assert np.allclose(sol.mixed[0], [0.5, 0.5]) and np.allclose(sol.mixed[1], [0.5, 0.5])


def test_mixed_nash_contains_pure_grid_equilibria():
    g = Game(symmetric_market(2), [0.25, 0.1], grid_size=5)
    pure = GridNash().solve(g).info["equilibria"]
    mixed = MixedNash2().solve(g)
    assert mixed.info["epsilon"] < 1e-6 * np.ptp(g.payoff_tensor())
    supports = [tuple(g.grid[np.argmax(s)] for s in e) for e in mixed.info["equilibria"]]
    for e in pure:
        assert tuple(e) in supports


def test_learning_is_deterministic_given_seed(game):
    a = RothErev(n_rounds=500).solve(game, np.random.default_rng(3))
    b = RothErev(n_rounds=500).solve(game, np.random.default_rng(3))
    assert all(np.array_equal(x, y) for x, y in zip(a.mixed, b.mixed))


def test_fictitious_play_near_grid_nash(game):
    fp = FictitiousPlay().solve(game)
    assert fp.info["epsilon"] < 0.01 * np.ptp(game.payoff_tensor())


def test_contagion_monotone_and_blend_limits(game):
    c = Contagion(theta_shock=0.1, theta_peer=0.25, delta_on=0.5).solve(game)
    rounds = np.array(c.info["rounds"])
    assert np.all(np.diff(rounds, axis=0) >= 0)
    b0 = Blended(0.0).solve(game)
    assert np.allclose(b0.delta[b0.delta > 0], 0.5)
    b1 = Blended(1.0).solve(game)
    assert b1.pw == pytest.approx(PureNash().solve(game).pw, rel=1e-6)


def test_summary_fields(game):
    b = baselines(game)
    r = summarize(game, PureNash().solve(game), b)
    assert r["amplification"] > 1.0
    assert r["insulation_part"] == pytest.approx(r["amplification"] - 1.0, abs=1e-6)
    assert b.insulation_multiplier > 1.0
    assert b.behavioural_reinforcement == pytest.approx(0.0, abs=1.0)
