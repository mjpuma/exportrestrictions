r"""Contagion (threshold) rule and the blended reactive-strategic rule.

Contagion follows the threshold model of collective behavior (Granovetter
1978; on networks Watts 2002) and the empirical finding that a restriction
by one exporter raises the probability that others restrict (Giordani,
Rocha and Ruta 2016). Agent i restricts at intensity Δ^on when any trigger
holds:

* its own shock s_i ≥ θ_s;
* the export-weighted share of other exporters restricting in the previous
  round is ≥ θ_peer;
* optionally, its domestic price in the previous round is ≥ θ_p.

The thresholds and Δ^on can differ by behavior type
(:class:`~toy_export_game.types.ContagionParams`); the solver's values apply
where a type sets none. An exporter that cannot restrict (instrument "none")
never turns on and is never counted as restricting by its peers.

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

    def agent_params(self, game: Game, name: str) -> np.ndarray:
        """``theta_shock``, ``theta_peer`` or ``delta_on`` per agent: the type's value, else the solver's."""
        own = [getattr(e.contagion, name, None) for e in game.agent_exporters]
        return np.array([getattr(self, name) if x is None else x for x in own], float)

    def triggers(self, game: Game, delta: np.ndarray) -> np.ndarray:
        n = game.n_agents
        can_act = np.asarray(getattr(game.market, "can_act", np.ones(n)), float) > 0
        on = game.shock >= self.agent_params(game, "theta_shock")
        theta_peer = self.agent_params(game, "theta_peer")
        w = game.export_weights
        restricting = (delta > self.delta_min) & can_act
        for i in range(n):
            others = np.arange(n) != i
            share = (w[others] * restricting[others]).sum() / max(w[others].sum(), 1e-300)
            if share >= theta_peer[i]:
                on[i] = True
        if self.theta_price is not None:
            p = game.outcome(delta[None, :]).p_dom[0]
            on |= p >= self.theta_price
        return on & can_act

    def solve(self, game: Game, rng=None) -> Solution:
        d = np.zeros(game.n_agents)
        delta_on = self.agent_params(game, "delta_on")
        rounds = []
        for r in range(1, self.max_rounds + 1):
            on = self.triggers(game, d) | (d > self.delta_min)
            new = np.where(on, np.maximum(d, delta_on), d)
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
        delta_on = c.agent_params(game, "delta_on")
        d = np.zeros(n)
        for it in range(1, self.max_iter + 1):
            reactive = np.where(c.triggers(game, d), delta_on, 0.0)
            br = np.array([game.best_response(i, d)[0] for i in range(n)])
            target = (1 - self.omega) * reactive + self.omega * br
            if np.max(np.abs(target - d)) < self.tol:
                return pure_solution(f"{self.name}={self.omega:g}", game, target, True, it)
            d = (1 - self.damping) * d + self.damping * target
        return pure_solution(f"{self.name}={self.omega:g}", game, d, False, self.max_iter)
