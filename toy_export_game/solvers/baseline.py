r"""Non-strategic baselines.

B0, no policy: Δ ≡ 0. The reference for price amplification.

B1, own-shock rule: Δ_i = min{1, κ (s_i - θ_s)_+}. Reacts to the domestic
shock only, ignoring prices and other countries.

B2, price-taking insulation: every government chooses Δ_i to maximise W_i
taking the world price as given, and the world price clears given all
choices; iterate to a fixed point. This is the Martin and Anderson (2012)
mechanism: each government insulates its domestic market as if it were
small, and the combined insulation pushes the adjustment onto the world
price. No government reasons about any other, so the gap between B2 and B0
measures insulation, and the gap between a strategic concept and B2
measures what is added by governments accounting for their own and others'
influence on the world price.

Restricting B2 to one active government gives its unilateral insulation
effect; the ratio of the joint effect to the sum of unilateral effects is a
multiplier in the spirit of Giordani, Rocha and Ruta (2016).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from ..payoffs import Game
from .base import Solution, pure_solution


@dataclass
class NoPolicy:
    name: str = "B0 no policy"

    def solve(self, game: Game, rng=None) -> Solution:
        return pure_solution(self.name, game, np.zeros(game.n_agents))


@dataclass
class OwnShockRule:
    kappa: float = 2.0
    threshold: float = 0.05
    name: str = "B1 own-shock rule"

    def solve(self, game: Game, rng=None) -> Solution:
        d = np.minimum(1.0, self.kappa * np.maximum(0.0, game.shock - self.threshold))
        return pure_solution(self.name, game, d)


@dataclass
class PriceTakingInsulation:
    active: Sequence[int] | None = None
    damping: float = 0.5
    tol: float = 1e-7
    max_iter: int = 500
    name: str = "B2 price-taking insulation"

    def solve(self, game: Game, rng=None) -> Solution:
        n = game.n_agents
        active = range(n) if self.active is None else list(self.active)
        delta = np.zeros(n)
        for it in range(1, self.max_iter + 1):
            pw = float(game.world_price(delta[None, :])[0])
            new = delta.copy()
            for i in active:
                new[i] = game.best_response(i, delta, pw=pw)[0]
            step = np.max(np.abs(new - delta))
            delta = (1 - self.damping) * delta + self.damping * new
            if step < self.tol:
                return pure_solution(self.name, game, delta, True, it)
        return pure_solution(self.name, game, delta, False, self.max_iter)
