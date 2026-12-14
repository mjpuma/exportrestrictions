import numpy as np
import pytest

from toy_export_game.dynamics import DynamicsConfig, StockTrigger, run
from toy_export_game.scenarios import stylized_market
from toy_export_game.solvers import NoPolicy, PriceTakingInsulation, RothErev
from toy_export_game.strategic_layer import MarketState, ReferenceLayer

CFG = DynamicsConfig(years=2, harvest_step=[14, 16, 14, 6])


def test_calm_run_is_flat_and_conserves():
    r = run(stylized_market(), NoPolicy(), np.zeros((2, 4)), CFG)
    assert np.allclose(r.pw, 1.0, atol=1e-12)
    assert np.allclose(r.S, r.calm_S, rtol=1e-12)
    assert r.conservation_error < 1e-9 * r.S.max()


@pytest.mark.parametrize("policy", [NoPolicy(), PriceTakingInsulation(), StockTrigger()], ids=lambda p: p.name)
def test_shock_conserves_and_arrives_at_harvest(policy):
    sh = np.zeros((2, 4))
    sh[0, 0] = 0.3
    r = run(stylized_market(), policy, sh, CFG)
    assert r.conservation_error < 1e-9 * r.S.max()
    assert np.allclose(r.pw[:14], 1.0)
    assert r.pw[14] > 1.15
    assert np.allclose(r.pw[24 + 14:], 1.0)  # next (normal) harvest restores calm


def test_insulation_raises_dynamic_price_above_no_policy():
    sh = np.zeros((2, 4))
    sh[0, 0] = 0.3
    b0 = run(stylized_market(), NoPolicy(), sh, CFG)
    b2 = run(stylized_market(), PriceTakingInsulation(), sh, CFG)
    assert b2.pw[14:38].mean() > b0.pw[14:38].mean()


def _state(storage_ratio):
    regions = ("strategic_large", "open_large", "lean_neighbor", "consumer_sensitive", "importer_region")
    z = np.zeros((1, 5))
    calm = np.full((1, 5), 1000.0)
    return MarketState(
        t=10, regions=regions, crops=("wheat",), world_price=np.ones(1), harvest=z, expected_harvest=np.zeros((1, 5, 3)),
        producer_storage=calm * np.array(storage_ratio), consumer_storage=z, sales_domestic=z, sales_foreign=z,
        consumer_price=np.ones((1, 5)), trade_flows=np.zeros((1, 5, 5)), restriction_prev=z, calm_storage=calm,
        calm_price=np.ones((1, 5)),
    )


def test_reference_layer_calm_and_shock_and_determinism():
    layer = ReferenceLayer(stylized_market(), PriceTakingInsulation(), duration=3)
    calm = layer.decide(_state([1, 1, 1, 1, 1]), np.random.default_rng(0))
    assert np.all(calm.restriction_share == 0)
    d = layer.decide(_state([0.7, 1, 1, 1, 1]), np.random.default_rng(0))
    assert d.restriction_share[0, 0] > 0 and d.restriction_share[0, 4] == 0
    assert d.expiry_step[0, 0] == 12
    rl = ReferenceLayer(stylized_market(), RothErev(n_rounds=300))
    a = rl.decide(_state([0.7, 1, 1, 1, 1]), np.random.default_rng(5))
    b = rl.decide(_state([0.7, 1, 1, 1, 1]), np.random.default_rng(5))
    assert np.array_equal(a.restriction_share, b.restriction_share)
