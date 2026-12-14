"""StrategicLayer: the interface a SHEAF/Agrimate host would call each step.

The layer reads end-of-step state and returns restriction shares Δ in
Agrimate's units (see ``INTEGRATION.md``). The host would write
``export_restriction_dict[(t + n, region)] = Δ`` for n = 0 … expiry - t
before ``export_restriction_step!``. No global state: the caller passes a
seeded ``numpy.random.Generator``.

:class:`ReferenceLayer` wraps any stage-game solver. It maps each region's
availability shortfall relative to the calm run, 1 - S/S^calm, onto the
stage game's production shock, which is the calm-relative signal of the
retired Gate 2 beta. This mapping is a modelling assumption to be agreed
with the Agrimate authors (question 2 in ``INTEGRATION.md``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np

from .markets import Market
from .payoffs import Game
from .solvers.base import Solver


@dataclass(frozen=True)
class MarketState:
    t: int  # Agrimate step, 1-based, 24 per year
    regions: tuple[str, ...]
    crops: tuple[str, ...]
    world_price: np.ndarray  # [crop], index around 1
    harvest: np.ndarray  # [crop, region], 1000 t per step
    expected_harvest: np.ndarray  # [crop, region, horizon]
    producer_storage: np.ndarray  # [crop, region]
    consumer_storage: np.ndarray  # [crop, region]
    sales_domestic: np.ndarray  # [crop, region]
    sales_foreign: np.ndarray  # [crop, region]
    consumer_price: np.ndarray  # [crop, region]
    trade_flows: np.ndarray  # [crop, region, region]
    restriction_prev: np.ndarray  # [crop, region], Agrimate Δ in [0, 1]
    calm_storage: np.ndarray  # [crop, region], undisturbed run, same step
    calm_price: np.ndarray  # [crop, region]


@dataclass(frozen=True)
class PolicyDecision:
    restriction_share: np.ndarray  # [crop, region], Δ in [0, 1]
    tax_equivalent: np.ndarray  # [crop, region], for reporting
    expiry_step: np.ndarray  # [crop, region], last step the restriction applies
    diagnostics: dict


class StrategicLayer(Protocol):
    def decide(self, state: MarketState, rng: np.random.Generator) -> PolicyDecision: ...


@dataclass
class ReferenceLayer:
    """Stage-game layer for one crop; regions not in ``market`` never restrict."""

    market: Market
    solver: Solver
    crop: str = "wheat"
    duration: int = 1
    grid_size: int = 11
    max_shock: float = 0.95

    def decide(self, state: MarketState, rng: np.random.Generator) -> PolicyDecision:
        c = state.crops.index(self.crop)
        idx = [state.regions.index(n) for n in self.market.names]
        avail = state.producer_storage[c, idx]
        calm = state.calm_storage[c, idx]
        shock = np.clip(1.0 - avail / np.where(calm > 0, calm, 1.0), -0.5, self.max_shock)
        game = Game(self.market, shock, self.grid_size)
        sol = self.solver.solve(game, rng)
        out = game.outcome(sol.delta[None, :])
        shape = state.producer_storage.shape
        delta = np.zeros(shape)
        tax = np.zeros(shape)
        delta[c, idx] = sol.delta
        tax[c, idx] = out.tax_equivalent[0]
        expiry = np.where(delta > 0, state.t + self.duration - 1, state.t - 1)
        return PolicyDecision(delta, tax, expiry, dict(concept=sol.concept, pw=sol.pw, converged=sol.converged,
                                                       shock=dict(zip(self.market.names, shock.tolist()))))
