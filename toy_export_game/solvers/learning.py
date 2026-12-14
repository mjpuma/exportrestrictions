r"""Learning and adaptive dynamics (Fudenberg and Levine 1998).

In the static stage game the rounds are solver iterations: a stylised
account of how governments might grope toward a policy profile within one
crisis period, not calendar time. In :mod:`toy_export_game.dynamics` the
same rules can be run with one round per Agrimate step.

BestResponseDynamics: simultaneous continuous best responses with inertia
(each agent moves a share ``1 - inertia`` of the way to its best response).
Cycles are detected and reported.

FictitiousPlay (Brown 1951; Robinson 1951): on the grid, each agent
best-responds to the empirical frequencies of the others' past actions.
The empirical frequencies are returned as the mixed outcome.

RothErev reinforcement (Roth and Erev 1995; Erev and Roth 1998): each agent
holds propensities over grid actions, chooses with probability
proportional to them, and adds the realised payoff (shifted to be
non-negative and scaled by the payoff range) to the chosen action, with
forgetting φ and local experimentation ε. Seeded.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..payoffs import Game, expected_payoffs
from .base import Solution, grid_epsilon, mixed_solution, pure_solution


@dataclass
class BestResponseDynamics:
    inertia: float = 0.5
    max_iter: int = 500
    tol: float = 1e-7
    name: str = "Best-response dynamics"

    def solve(self, game: Game, rng=None) -> Solution:
        n = game.n_agents
        d = np.zeros(n)
        seen: list[np.ndarray] = []
        for it in range(1, self.max_iter + 1):
            br = np.array([game.best_response(i, d)[0] for i in range(n)])
            if np.max(np.abs(br - d)) < self.tol:
                return pure_solution(self.name, game, br, True, it, cycle=False)
            new = self.inertia * d + (1 - self.inertia) * br
            if any(np.max(np.abs(new - s)) < 1e-9 for s in seen[-50:]):
                return pure_solution(self.name, game, new, False, it, cycle=True)
            seen.append(new)
            d = new
        return pure_solution(self.name, game, d, False, self.max_iter, cycle=False)


@dataclass
class FictitiousPlay:
    n_rounds: int = 3000
    tol: float = 1e-3
    name: str = "Fictitious play"

    def solve(self, game: Game, rng=None) -> Solution:
        U = game.payoff_tensor()
        N, K = U.shape[0], U.shape[1]
        counts = [np.eye(K)[0].copy() for _ in range(N)]  # prior: one observation of no policy
        prev = None
        r = 0
        for r in range(1, self.n_rounds + 1):
            freqs = [c / c.sum() for c in counts]
            acts = [int(np.argmax(expected_payoffs(U, freqs, i))) for i in range(N)]
            for i, a in enumerate(acts):
                counts[i][a] += 1
            if r % 100 == 0:
                f = np.concatenate([c / c.sum() for c in counts])
                if prev is not None and np.max(np.abs(f - prev)) < self.tol:
                    break
                prev = f
        freqs = [c / c.sum() for c in counts]
        return mixed_solution(
            self.name, game, freqs, converged=r < self.n_rounds, iterations=r,
            last_actions=[float(game.grid[a]) for a in acts],
            epsilon=float(grid_epsilon(U, freqs).max()),
        )


@dataclass
class RothErev:
    n_rounds: int = 5000
    forgetting: float = 0.02
    experimentation: float = 0.05
    initial_strength: float = 1.0
    name: str = "Roth-Erev reinforcement"

    def solve(self, game: Game, rng: np.random.Generator | None = None) -> Solution:
        rng = rng if rng is not None else np.random.default_rng(0)
        U = game.payoff_tensor()
        N, K = U.shape[0], U.shape[1]
        lo = np.array([U[i].min() for i in range(N)])
        span = np.array([np.ptp(U[i]) or 1.0 for i in range(N)])
        q = np.full((N, K), self.initial_strength / K)
        e = self.experimentation
        for _ in range(self.n_rounds):
            probs = q / q.sum(1, keepdims=True)
            acts = tuple(int(rng.choice(K, p=probs[i])) for i in range(N))
            pay = (U[(slice(None),) + acts] - lo) / span
            gain = np.zeros((N, K))
            for i, a in enumerate(acts):
                gain[i, a] += pay[i] * (1 - e)
                nb = [b for b in (a - 1, a + 1) if 0 <= b < K]
                for b in nb:
                    gain[i, b] += pay[i] * e / len(nb)
            q = (1 - self.forgetting) * q + gain
        probs = [q[i] / q[i].sum() for i in range(N)]
        return mixed_solution(self.name, game, probs, converged=True, iterations=self.n_rounds,
                              epsilon=float(grid_epsilon(U, probs).max()))
