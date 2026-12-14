r"""Repeated version: 24 steps per year with stocks (decision D5).

Agrimate's clock is 24 steps per year with region-specific harvest dates
(Kuhla et al. 2025). Here exporter i harvests H_i = Q̄_i (1 - s_{i,y}) at
step h_i of each year and releases from stock

.. math::

    Z_{i,\tau} = \frac{S_{i,\tau} - c\,\bar Q_i}{r_{i,\tau}},

where r_{i,τ} is the number of steps up to and including the one before the
next harvest and c the carry-over share. In calm years this releases Q̄_i/24
every step, so the calm world price is exactly 1 at every step. A shortfall
lowers releases until the next harvest, so shocks arrive at different steps
in different regions.

Each step the stage game of :mod:`.payoffs` is played on annualised supply
24 Z_{i,τ} (shock 1 - 24 Z / Q̄), and the step's quantities are one 24th of
the annual flows. Stocks follow

.. math::

    S_{i,\tau+1} = S_{i,\tau} + H_{i,\tau} - D_{i,\tau} - X_{i,\tau},

with D + X = Z, conserved to machine precision. Governments are myopic: a
restriction changes where released grain goes, not how much is stored, and
decisions are retaken every step (fast actions, slow types: the Headey
clock). The calm-relative stock trigger of the retired Gate 2 beta
(restrict at Δ_on when S/S_calm < θ) is provided as a rule-based policy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Sequence

import numpy as np

from .markets import Market
from .payoffs import Game
from .solvers.base import Solver

STEPS = 24


@dataclass(frozen=True)
class DynamicsConfig:
    years: int = 2
    harvest_step: Sequence[int] | None = None  # per exporter, 0-based; default 0 for all
    carryover: float = 0.15
    grid_size: int = 11


@dataclass
class StockTrigger:
    """Restrict at ``delta_on`` while S_i / S_i^calm < ``threshold`` (Gate 2 beta rule)."""

    threshold: float = 0.85
    delta_on: float = 0.5
    name: str = "Stock trigger"

    def __call__(self, stocks: np.ndarray, calm: np.ndarray) -> np.ndarray:
        return np.where(stocks / calm < self.threshold, self.delta_on, 0.0)


@dataclass
class DynamicResult:
    pw: np.ndarray
    delta: np.ndarray
    X: np.ndarray
    D: np.ndarray
    S: np.ndarray
    Z: np.ndarray
    H: np.ndarray
    calm_S: np.ndarray
    converged: np.ndarray
    names: tuple[str, ...] = field(default=())

    @property
    def conservation_error(self) -> float:
        lhs = self.S[1:] - self.S[:-1]
        rhs = self.H - self.D - self.X
        return float(np.max(np.abs(lhs - rhs)))


def _remaining(t: int, h: np.ndarray) -> np.ndarray:
    """Steps from t to the step before the next harvest, inclusive."""
    k = (t - h) % STEPS
    return STEPS - k


def calm_stocks(market: Market, cfg: DynamicsConfig, n_steps: int) -> np.ndarray:
    """Stocks at the start of each step (before harvest) in the undisturbed run."""
    h = np.asarray(cfg.harvest_step if cfg.harvest_step is not None else [0] * market.n)
    S = np.empty((n_steps + 1, market.n))
    for t in range(n_steps + 1):
        k = (t - h) % STEPS
        S[t] = cfg.carryover * market.Qbar + np.where(k == 0, 0.0, market.Qbar * (STEPS - k) / STEPS)
    return S


def run(
    market: Market,
    policy: Solver | Callable[[np.ndarray, np.ndarray], np.ndarray],
    shocks: np.ndarray,
    cfg: DynamicsConfig = DynamicsConfig(),
    rng: np.random.Generator | None = None,
) -> DynamicResult:
    """Simulate ``cfg.years`` years. ``shocks[y, i]`` is exporter i's harvest shortfall in year y."""
    rng = rng or np.random.default_rng(0)
    shocks = np.asarray(shocks, float).reshape(cfg.years, market.n)
    h = np.asarray(cfg.harvest_step if cfg.harvest_step is not None else [0] * market.n)
    T = cfg.years * STEPS
    calm = calm_stocks(market, cfg, T)
    S = np.empty((T + 1, market.n))
    S[0] = calm[0]
    out = {k: np.zeros((T, market.n)) for k in ("delta", "X", "D", "Z", "H")}
    pw = np.zeros(T)
    conv = np.zeros(T, bool)
    for t in range(T):
        y = t // STEPS
        harvest = np.where((t % STEPS) == h, market.Qbar * (1.0 - shocks[y]), 0.0)
        avail = S[t] + harvest
        Z = np.maximum(0.0, avail - cfg.carryover * market.Qbar) / _remaining(t, h)
        Z = np.minimum(Z, avail)
        shock_eff = 1.0 - STEPS * Z / market.Qbar
        game = Game(market, shock_eff, cfg.grid_size)
        if isinstance(policy, StockTrigger) or not hasattr(policy, "solve"):
            delta = np.asarray(policy(avail, calm[t] + np.where((t % STEPS) == h, market.Qbar, 0.0)), float)
            ok = True
        else:
            sol = policy.solve(game, rng)
            delta, ok = sol.delta, sol.converged
        o = market.clear(delta[None, :], shock_eff)
        X, D = o.X[0] / STEPS, o.D[0] / STEPS
        D = Z - X  # exact split of the step's release
        S[t + 1] = avail - X - D
        pw[t], conv[t] = o.pw[0], ok
        for k, v in (("delta", delta), ("X", X), ("D", D), ("Z", Z), ("H", harvest)):
            out[k][t] = v
    return DynamicResult(pw, out["delta"], out["X"], out["D"], S, out["Z"], out["H"], calm, conv, market.names)
