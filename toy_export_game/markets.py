r"""One-commodity world market with quantity export restrictions.

Exporter i (reference output Q̄_i, reference exports X̄_i, domestic demand
elasticity ε_i) faces a production shortfall s_i < 1 (negative for a bumper harvest):

.. math::

    Q_i = \bar Q_i (1 - s_i), \qquad D_i(p) = A_i p^{-\varepsilon_i},
    \qquad A_i = \bar Q_i - \bar X_i .

At world price p_w its free-trade exports are
F_i(p_w) = max{0, Q_i - D_i(p_w)}. The government's action is the
restricted share Δ_i ∈ [0, 1] of those exports, the analogue of Agrimate's
quantity restriction (Kuhla et al. 2025, Eq. 4a-b: the restricted share of
planned international sales is moved to the domestic market):

.. math::

    X_i = (1 - \Delta_i) F_i(p_w), \qquad
    D_i(p_i) = Q_i - X_i \;\Rightarrow\; p_i = ((Q_i - X_i)/A_i)^{-1/\varepsilon_i}.

Δ_i = 1 is a ban (autarky). The tax-equivalent is t_i = p_w / p_i - 1
(tariff-quota equivalence under competition, Bhagwati 1965).

Importers j (typed, passive by default; an aggregate rest of world is one
importer) have net import demand M_j(p_w) = A_j p_w^{-ε_j} - Q_j, with
M = Σ_j M_j, and the world price clears

.. math::

    \sum_i (1 - \Delta_i) F_i(p_w) = M(p_w).

The left side is non-decreasing and the right side strictly decreasing in
p_w, so the clearing price is unique; it is found by vectorised bisection
in log p_w. Reference prices are 1 (Agrimate's world-price index scale).

For comparison the market also supports an ad valorem export tax as the
action (``action="tax"``, t_i = a_i t_max, p_i = p_w/(1 + t_i)). At a fixed
instrument level the two differ in how other governments' restrictions
reach i's domestic price: under a fixed share they move p_i through
F_i(p_w); under a fixed tax they pass through one-for-one in proportion.
This matters for rule-based and noisy concepts that hold instruments
fixed (contagion, QRE, learning paths); cf. the non-equivalence of tariffs
and quotas under retaliation (Rodriguez 1974). Equilibrium outcomes can
coincide: see :mod:`toy_export_game.analysis`.

This is a reduced form. Agrimate itself has no Walrasian clearing: its
suppliers post offer prices and ration requests, and its world price is an
export-weighted index of transaction prices.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from .types import Exporter, Importer

LOG_P_LO = np.log(1e-4)
LOG_P_HI = np.log(1e4)
N_BISECT = 64


@dataclass
class Outcome:
    """Market outcome for a batch of restriction profiles.

    Arrays have shape ``batch`` (pw, M) or ``batch + (N,)`` (per exporter).
    """

    pw: np.ndarray
    Q: np.ndarray
    F: np.ndarray
    X: np.ndarray
    D: np.ndarray
    p_dom: np.ndarray
    M: np.ndarray

    @property
    def tax_equivalent(self) -> np.ndarray:
        """Ad valorem export-tax equivalent t_i = p_w / p_i - 1 (inf for a ban with p_i < p_w)."""
        return self.pw[..., None] / self.p_dom - 1.0


class Market:
    """World market for one commodity: N exporters plus one or more passive importers."""

    def __init__(
        self,
        exporters: Sequence[Exporter],
        importer: Importer | Sequence[Importer],
        action: str = "share",
        t_max: float = 1.0,
    ):
        if action not in ("share", "tax"):
            raise ValueError("action must be 'share' (Agrimate quantity share) or 'tax'")
        self.action = action
        self.t_max = float(t_max)
        self.exporters = tuple(exporters)
        inst = [e.instrument or action for e in self.exporters]
        self.is_tax = np.array([x == "tax" for x in inst])
        self.can_act = np.array([x != "none" for x in inst], float)
        self.importers = (importer,) if isinstance(importer, Importer) else tuple(importer)
        if any(m.active for m in self.importers):
            raise NotImplementedError(
                "active importers (insulating tariff cuts, Giordani et al. 2016) are not in the stage game yet"
            )
        self.names = tuple(e.name for e in self.exporters)
        self.Qbar = np.array([e.production for e in self.exporters], float)
        self.Xbar = np.array([e.exports for e in self.exporters], float)
        self.A = self.Qbar - self.Xbar
        self.eps = np.array([e.eps_d for e in self.exporters], float)
        self.A_R = np.array([m.consumption for m in self.importers], float)
        self.Q_R = np.array([m.production for m in self.importers], float)
        self.eps_R = np.array([m.eps_d for m in self.importers], float)
        if np.any(self.A <= 0) or np.any(self.Xbar < 0):
            raise ValueError("need 0 <= exports < production for every exporter")
        if self.A_R.sum() <= self.Q_R.sum():
            raise ValueError("importers together must import at p = 1")

    @property
    def n(self) -> int:
        return len(self.exporters)

    def production(self, shock) -> np.ndarray:
        s = np.broadcast_to(np.asarray(shock, float), (self.n,))
        if np.any(s >= 1):
            raise ValueError("shock must be < 1 (negative values are bumper harvests)")
        return self.Qbar * (1.0 - s)

    def free_exports(self, pw, Q) -> np.ndarray:
        pw = np.asarray(pw, float)[..., None]
        return np.maximum(0.0, Q - self.A * pw ** (-self.eps))

    def import_demand(self, pw) -> np.ndarray:
        return self.import_demand_by_importer(pw).sum(-1)

    def import_demand_by_importer(self, pw) -> np.ndarray:
        pw = np.asarray(pw, float)[..., None]
        return self.A_R * pw ** (-self.eps_R) - self.Q_R

    @property
    def importer(self) -> Importer:
        if len(self.importers) != 1:
            raise AttributeError("market has several importers; use .importers")
        return self.importers[0]

    def with_action(self, action: str, t_max: float | None = None) -> "Market":
        """Same market with every exporter using ``action`` (per-type instruments are overridden)."""
        from dataclasses import replace

        ex = [replace(e, instrument=None if e.instrument != "none" else "none") for e in self.exporters]
        return Market(ex, self.importers, action, self.t_max if t_max is None else t_max)

    def exports(self, pw, a, Q) -> np.ndarray:
        """Exports for actions ``a`` in [0, 1], per exporter instrument.

        share: X = (1 - a) F(p_w), Agrimate's quantity restriction.
        tax:   t = a t_max, X = max{0, Q - D(p_w / (1 + t))}.
        none:  the action is ignored (a is zeroed in ``_check_delta``).
        """
        share = (1.0 - a) * self.free_exports(pw, Q)
        if not self.is_tax.any():
            return share
        p = np.asarray(pw, float)[..., None]
        tax = np.maximum(0.0, Q - self.A * (p / (1.0 + a * self.t_max)) ** (-self.eps))
        return np.where(self.is_tax, tax, share)

    def excess_supply(self, pw, delta, Q) -> np.ndarray:
        return self.exports(pw, delta, Q).sum(-1) - self.import_demand(pw)

    def clear_price(self, delta, shock=0.0) -> np.ndarray:
        """Unique world price for each profile in ``delta`` (shape batch + (N,))."""
        delta = self._check_delta(delta)
        Q = self.production(shock)
        lo = np.full(delta.shape[:-1], LOG_P_LO)
        hi = np.full(delta.shape[:-1], LOG_P_HI)
        if np.any(self.excess_supply(np.exp(lo), delta, Q) > 0) or np.any(
            self.excess_supply(np.exp(hi), delta, Q) < 0
        ):
            raise RuntimeError("world price not bracketed in [1e-4, 1e4]")
        for _ in range(N_BISECT):
            mid = 0.5 * (lo + hi)
            pos = self.excess_supply(np.exp(mid), delta, Q) > 0
            hi = np.where(pos, mid, hi)
            lo = np.where(pos, lo, mid)
        return np.exp(0.5 * (lo + hi))

    def outcome_at(self, pw, delta, shock=0.0) -> Outcome:
        """Outcome at a given world price (used by price-taking governments)."""
        delta = self._check_delta(delta)
        pw = np.asarray(pw, float)
        Q = np.broadcast_to(self.production(shock), delta.shape)
        F = self.free_exports(pw, Q)
        X = self.exports(pw, delta, Q)
        D = Q - X
        p_dom = (D / self.A) ** (-1.0 / self.eps)
        return Outcome(pw=pw, Q=Q, F=F, X=X, D=D, p_dom=p_dom, M=self.import_demand(pw))

    def clear(self, delta, shock=0.0) -> Outcome:
        delta = self._check_delta(delta)
        return self.outcome_at(self.clear_price(delta, shock), delta, shock)

    def _check_delta(self, delta) -> np.ndarray:
        delta = np.asarray(delta, float)
        if delta.shape[-1:] != (self.n,):
            raise ValueError(f"delta must end in axis of length {self.n}, got {delta.shape}")
        if np.any(delta < -1e-12) or np.any(delta > 1 + 1e-12):
            raise ValueError("restriction shares must lie in [0, 1]")
        return np.clip(delta, 0.0, 1.0) * self.can_act
