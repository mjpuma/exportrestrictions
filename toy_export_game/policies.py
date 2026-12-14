r"""Strategy sets and conversions between the restriction share Δ and a tax.

The action is Agrimate's quantity share Δ ∈ [0, 1] (decision D2). Strategy
sets are explicit so that the same game can be solved on a grid (needed by
the tensor-based concepts and by a later quantised version) or on the
continuum (needed to check that grid artefacts do not drive conclusions:
the audit of the deleted SHEAF game found that a 5-point tax grid flipped
which countries restricted).

Conversions
-----------
Q1 (toy-consistent). At the clearing price p_w of a tax profile t, the
share that a quantity restriction would need to reproduce the same exports
is Δ_i = 1 - X_i(t) / F_i(p_w). Clearing the share market at that Δ gives
the same outcome (quota-tariff equivalence under competition; Bhagwati
1965).

Q2 (Agrimate's Armington map, used only off the ``two_markets`` path):
Δ = 1 - (1 + t)^{-σ}, σ = 2, and its inverse t = (1 - Δ)^{-1/σ} - 1
(Kuhla et al. 2025, Suppl. D.7.1.2). It describes how a tax shifts
purchasers' Armington demand, not how much a quota withholds, so Q1 and Q2
differ in general.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .markets import Market


@dataclass(frozen=True)
class StrategySet:
    """Δ_i ∈ [lo, hi], discretised by ``grid_size`` points for tensor concepts."""

    lo: float = 0.0
    hi: float = 1.0
    grid_size: int = 11

    @property
    def grid(self) -> np.ndarray:
        return np.linspace(self.lo, self.hi, self.grid_size)

    def refined(self, center: float, factor: int = 4) -> "StrategySet":
        """A finer grid of the same size on the two cells around ``center``."""
        step = (self.hi - self.lo) / (self.grid_size - 1)
        lo = max(self.lo, center - step)
        hi = min(self.hi, center + step)
        return StrategySet(lo, hi, max(self.grid_size, 2 * factor + 1))


def share_from_tax_q1(market: Market, tax, shock=0.0) -> tuple[np.ndarray, float]:
    """Q1: the share profile that reproduces a tax profile's outcome, and its world price."""
    tax = np.asarray(tax, float)
    m_tax = market.with_action("tax", t_max=1.0)
    out = m_tax.clear(tax[None, :], shock)
    F = out.F[0]
    delta = np.where(F > 0, 1.0 - out.X[0] / np.where(F > 0, F, 1.0), 0.0)
    return np.clip(delta, 0.0, 1.0), float(out.pw[0])


def share_from_tax_q2(tax, sigma: float = 2.0) -> np.ndarray:
    """Q2: Agrimate's Armington equivalence Δ = 1 - (1 + t)^(-σ)."""
    return 1.0 - (1.0 + np.asarray(tax, float)) ** (-sigma)


def tax_from_share_q2(delta, sigma: float = 2.0) -> np.ndarray:
    """Inverse of Q2, Agrimate's ``export_tax_factor`` minus one."""
    d = np.asarray(delta, float)
    with np.errstate(divide="ignore"):
        return (1.0 - d) ** (-1.0 / sigma) - 1.0
