import numpy as np
import pytest

from toy_export_game.markets import Market
from toy_export_game.metrics import baselines, summarize
from toy_export_game.payoffs import Game
from toy_export_game.scenarios import default_importer, stylized_exporters, stylized_market, typed_symmetric_market
from toy_export_game.solvers import LogitQRE, PriceTakingInsulation, PureNash
from toy_export_game.types import Importer
from toy_export_game.typology import build_market, load_types, type_mix

STYLIZED_CFG = dict(
    exporters=[
        dict(name="strategic_large", type="insulating_large", production=60_000, exports=20_000),
        dict(name="open_large", type="open_large", production=55_000, exports=27_000),
        dict(name="lean_neighbor", type="lean_neighbor", production=17_000, exports=8_000),
        dict(name="consumer_sensitive", type="consumer_protective", production=85_000, exports=4_000, eps_d=0.15),
    ],
    importers=[dict(name="rest_of_world", type="passive_importer", consumption=400_000, production="auto")],
)


def test_default_types_load_and_importers_passive():
    t = load_types()
    assert {"insulating_large", "revenue_seeking_large", "committed_open", "passive_importer"} <= set(t)
    assert not t["passive_importer"].active
    assert all(x.active for x in t.values() if x.role == "exporter")


def test_config_market_matches_stylized():
    m1, m2 = build_market(STYLIZED_CFG), stylized_market()
    d = np.array([0.2, 0.0, 0.1, 0.5])
    assert m1.clear_price(d, [0.3, 0, 0, 0]) == pytest.approx(m2.clear_price(d, [0.3, 0, 0, 0]), rel=1e-14)
    assert type_mix(m1)["insulating_large"] == pytest.approx(20 / 59)
    g = Game(m2, [0.3, 0, 0, 0])
    assert PriceTakingInsulation().solve(g).pw == pytest.approx(1.2116457, rel=1e-6)


def test_split_importers_equal_aggregate():
    ex = stylized_exporters()
    agg = default_importer(sum(e.exports for e in ex))
    halves = [Importer("a", agg.consumption * 0.3, agg.production * 0.3, agg.eps_d),
              Importer("b", agg.consumption * 0.7, agg.production * 0.7, agg.eps_d)]
    d = np.array([0.5, 0, 0, 0])
    assert Market(ex, halves).clear_price(d, 0.2) == pytest.approx(Market(ex, agg).clear_price(d, 0.2), rel=1e-13)


def test_active_importer_not_yet_solvable():
    t = load_types()["insulating_importer"]
    with pytest.raises(NotImplementedError):
        Market(stylized_exporters(), Importer("x", 400_000, 341_000, 0.2, t.name, t.active))


def test_committed_open_player_never_restricts():
    m = stylized_market(retype={"consumer_sensitive": "committed_open"})
    g = Game(m, [0.3, 0, 0, 0.3], grid_size=5)
    assert m.clear_price(np.ones(4), 0.0) == pytest.approx(m.clear_price([1, 1, 1, 0], 0.0))
    for s in (PureNash(), PriceTakingInsulation()):
        assert s.solve(g).delta[3] == 0.0
    r = summarize(g, LogitQRE(lam=20).solve(g), baselines(g, with_unilateral=False))
    assert r["cascade_n"] <= 3.0 + 1e-12


def test_strategic_part_grows_with_revenue_seeking_types():
    parts = []
    for k in range(4):
        g = Game(typed_symmetric_market(["revenue_seeking_large"] * k + ["insulating_large"] * (4 - k)),
                 [0.25, 0, 0, 0])
        parts.append(summarize(g, PureNash().solve(g), baselines(g, with_unilateral=False))["strategic_part"])
    assert abs(parts[0]) < 1e-6
    assert all(b > a + 1e-3 for a, b in zip(parts, parts[1:]))
