r"""Level-k reasoning (Nagel 1995; Stahl and Wilson 1995).

Level 0 is a non-strategic anchor: either the no-policy baseline (Δ = 0)
or uniform play over the grid. A level-m agent best-responds to the belief
that every other agent is level m-1. The solver returns the profile in
which every agent is level k. With a pure anchor, best responses are
continuous; with the uniform anchor, level 1 best-responds on the grid to
uniform mixing and higher levels are continuous.

The Poisson cognitive hierarchy of Camerer, Ho and Chong (2004), where a
level-m agent best-responds to a mixture of all lower levels, is a natural
extension; it is proposed, not built.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..payoffs import Game, expected_payoffs
from .base import Solution, pure_solution


@dataclass
class LevelK:
    k: int = 2
    level0: str = "no_policy"
    name: str = "Level-k"

    def levels(self, game: Game) -> list[np.ndarray]:
        n = game.n_agents
        if self.level0 == "no_policy":
            prof = [np.zeros(n)]
            start = 1
        elif self.level0 == "uniform":
            U = game.payoff_tensor()
            K = len(game.grid)
            uni = [np.full(K, 1.0 / K)] * n
            l1 = np.array([game.grid[int(np.argmax(expected_payoffs(U, uni, i)))] for i in range(n)])
            prof = [np.full(n, np.nan), l1]
            start = 2
        else:
            raise ValueError("level0 must be 'no_policy' or 'uniform'")
        for _ in range(start, self.k + 1):
            prev = prof[-1]
            prof.append(np.array([game.best_response(i, prev)[0] for i in range(n)]))
        return prof

    def solve(self, game: Game, rng=None) -> Solution:
        if self.k < 1 and self.level0 == "uniform":
            raise ValueError("level 0 with a uniform anchor is not a pure profile")
        prof = self.levels(game)
        return pure_solution(f"{self.name} (k={self.k}, L0={self.level0})", game, prof[self.k],
                             levels=[p.tolist() for p in prof])
