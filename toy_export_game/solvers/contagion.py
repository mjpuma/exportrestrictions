r"""Contagion (threshold) rule and the blended reactive-strategic rule.

Contagion follows the threshold model of collective behaviour (Granovetter
1978; on networks Watts 2002) and the empirical finding that a restriction
by one exporter raises the probability that others restrict (Giordani,
Rocha and Ruta 2016). Agent i restricts at intensity Δ^on when any trigger
holds:

* its own shock s_i ≥ θ_s;
* the export-weighted share of other exporters restricting in the previous
  round is ≥ θ_peer;
* optionally, its domestic price in the previous round is ≥ θ_p.

Once on, a restriction stays on (rounds model escalation within one crisis
period), so the iteration is monotone and terminates.

The blended rule is the decision rule in sheaf-model
``diagnostics/GATE2_FOUNDATIONS.md``:
Δ_i = (1 - ω_i) Δ_i^contagion + ω_i BR_i(Δ_{-i}), iterated (damped) to a
fixed point. ω = 0 is the pure cascade, ω = 1 best-response dynamics.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..payoffs import Game
from .base import Solution, pure_solution


@dataclass
class Contagion:
    theta_shock: float = 0.10
    theta_peer: float = 0.25
    theta_price: float | None = None
    delta_on: float = 0.5
    delta_min: float = 0.01
    max_rounds: int = 100
    name: str = "Contagion (threshold)"

    def triggers(self, game: Game, delta: np.ndarray) -> np.ndarray:
        n = game.n_agents
        on = game.shock >= self.theta_shock
        w = game.export_weights
        restricting = delta > self.delta_min
        for i in range(n):
            others = np.arange(n) != i
            share = (w[others] * restricting[others]).sum() / max(w[others].sum(), 1e-300)
            if share >= self.theta_peer:
                on[i] = True
        if self.theta_price is not None:
            p = game.outcome(delta[None, :]).p_dom[0]
            on |= p >= self.theta_price
        return on

    def solve(self, game: Game, rng=None) -> Solution:
        d = np.zeros(game.n_agents)
        rounds = []
        for r in range(1, self.max_rounds + 1):
            on = self.triggers(game, d) | (d > self.delta_min)
            new = np.where(on, np.maximum(d, self.delta_on), d)
            rounds.append(new.copy())
            if np.array_equal(new, d):
                return pure_solution(self.name, game, d, True, r, rounds=[x.tolist() for x in rounds])
            d = new
        return pure_solution(self.name, game, d, False, self.max_rounds)


@dataclass
class Blended:
    omega: float = 0.5
    contagion: Contagion = None  # type: ignore[assignment]
    damping: float = 0.5
    tol: float = 1e-7
    max_iter: int = 500
    name: str = "Blended (ω)"

    def __post_init__(self):
        if self.contagion is None:
            self.contagion = Contagion()

    def solve(self, game: Game, rng=None) -> Solution:
        n = game.n_agents
        c = self.contagion
        d = np.zeros(n)
        for it in range(1, self.max_iter + 1):
            reactive = np.where(c.triggers(game, d), c.delta_on, 0.0)
            br = np.array([game.best_response(i, d)[0] for i in range(n)])
            target = (1 - self.omega) * reactive + self.omega * br
            if np.max(np.abs(target - d)) < self.tol:
                return pure_solution(f"{self.name}={self.omega:g}", game, target, True, it)
            d = (1 - self.damping) * d + self.damping * target
        return pure_solution(f"{self.name}={self.omega:g}", game, d, False, self.max_iter)
