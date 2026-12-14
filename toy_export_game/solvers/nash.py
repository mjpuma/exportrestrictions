r"""Nash equilibrium concepts.

PureNash: continuous best-response iteration (Gauss-Seidel) from several
starting profiles; a profile is accepted when no agent can gain more than
``eps_tol`` by a unilateral deviation on [0, 1]. Every distinct
equilibrium found is reported, because export-restriction games can have
several (Bouët and Laborde 2012 and Gouel 2016 study the non-cooperative
equilibrium of export taxes; Johnson 1953 the optimum-tariff war).

GridNash: exhaustive enumeration of pure equilibria of the discretised game
on the payoff tensor (feasible for small N times log K).

MixedNash2: all equilibria of a two-player discretised game by support
enumeration (equal-size supports suffice for nondegenerate games; see
e.g. von Stengel 2007 in Nisan et al., Algorithmic Game Theory). For N > 2,
mixed equilibria are approximated by the large-λ limit of logit QRE
(:mod:`toy_export_game.solvers.qre`), reported with an ε-Nash certificate.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np

from ..payoffs import Game
from .base import Solution, grid_epsilon, mixed_solution, pure_solution


@dataclass
class PureNash:
    starts: tuple[str, ...] = ("zeros", "ones", "half")
    max_iter: int = 200
    tol: float = 1e-7
    eps_tol: float = 1e-3
    name: str = "Nash (pure, continuous)"

    def _start(self, kind: str, n: int) -> np.ndarray:
        return {"zeros": np.zeros(n), "ones": np.ones(n), "half": np.full(n, 0.5)}[kind]

    def _iterate(self, game: Game, delta: np.ndarray) -> tuple[np.ndarray, bool, int]:
        for it in range(1, self.max_iter + 1):
            old = delta.copy()
            for i in range(game.n_agents):
                delta[i] = game.best_response(i, delta)[0]
            if np.max(np.abs(delta - old)) < self.tol:
                return delta, True, it
        return delta, False, self.max_iter

    def solve(self, game: Game, rng=None) -> Solution:
        found: list[np.ndarray] = []
        total_it, nonconv = 0, 0
        for kind in self.starts:
            d, ok, it = self._iterate(game, self._start(kind, game.n_agents))
            total_it += it
            if not ok:
                nonconv += 1
                continue
            gap = game.epsilon_gap(d).max()
            if gap > self.eps_tol:
                nonconv += 1
                continue
            if not any(np.max(np.abs(d - f)) < 1e-4 for f in found):
                found.append(d)
        if not found:
            return pure_solution(self.name, game, d, False, total_it, nonconverged_starts=nonconv)
        prices = [float(game.world_price(f[None, :])[0]) for f in found]
        order = np.argsort(prices)
        eqs = [found[k] for k in order]
        return pure_solution(
            self.name,
            game,
            eqs[0],
            True,
            total_it,
            equilibria=eqs,
            equilibrium_prices=sorted(prices),
            nonconverged_starts=nonconv,
            epsilon=float(game.epsilon_gap(eqs[0]).max()),
        )


@dataclass
class GridNash:
    tol: float = 1e-9
    name: str = "Nash (pure, grid)"

    def solve(self, game: Game, rng=None) -> Solution:
        U = game.payoff_tensor()
        mask = np.ones(U.shape[1:], bool)
        for i in range(U.shape[0]):
            mask &= U[i] >= U[i].max(axis=i, keepdims=True) - self.tol
        idx = np.argwhere(mask)
        if len(idx) == 0:
            return pure_solution(self.name, game, np.zeros(game.n_agents), False, 0, equilibria=[])
        eqs = [game.grid[k] for k in idx]
        prices = [float(game.price_tensor()[tuple(k)]) for k in idx]
        order = np.argsort(prices)
        eqs = [eqs[k] for k in order]
        return pure_solution(
            self.name, game, eqs[0], True, 0, equilibria=eqs, equilibrium_prices=sorted(prices)
        )


@dataclass
class MixedNash2:
    tol: float = 1e-9
    name: str = "Nash (mixed, 2-player grid)"

    def solve(self, game: Game, rng=None) -> Solution:
        if game.n_agents != 2:
            raise ValueError("MixedNash2 needs exactly two agents; use LogitQRE limits for N > 2")
        U = game.payoff_tensor()
        A, B = U[0], U[1]  # A[k1, k2] payoff to player 1, B[k1, k2] to player 2
        K = A.shape[0]
        eqs = []
        for size in range(1, K + 1):
            for S1 in combinations(range(K), size):
                for S2 in combinations(range(K), size):
                    sol = _support_pair(A, B, S1, S2, self.tol)
                    if sol is not None and not any(
                        np.allclose(sol[0], e[0], atol=1e-7) and np.allclose(sol[1], e[1], atol=1e-7) for e in eqs
                    ):
                        eqs.append(sol)
        if not eqs:
            return mixed_solution(self.name, game, [np.eye(K)[0]] * 2, False, 0, equilibria=[])
        sols = [mixed_solution(self.name, game, list(e)) for e in eqs]
        sols.sort(key=lambda s: s.pw)
        best = sols[0]
        best.info.update(
            equilibria=[s.mixed for s in sols],
            equilibrium_prices=[s.pw for s in sols],
            epsilon=float(grid_epsilon(U, best.mixed).max()),
        )
        return best


def _support_pair(A, B, S1, S2, tol):
    """Equilibrium with supports S1 (player 1) and S2 (player 2), or None."""
    k = len(S1)
    K = A.shape[0]
    # player 2 mixes y on S2 so player 1 is indifferent on S1:  A[S1, S2] y = v 1, sum y = 1
    M = np.zeros((k + 1, k + 1))
    M[:k, :k] = A[np.ix_(S1, S2)]
    M[:k, k] = -1.0
    M[k, :k] = 1.0
    rhs = np.zeros(k + 1)
    rhs[k] = 1.0
    N = np.zeros((k + 1, k + 1))
    N[:k, :k] = B[np.ix_(S1, S2)].T
    N[:k, k] = -1.0
    N[k, :k] = 1.0
    try:
        ys = np.linalg.solve(M, rhs)
        xs = np.linalg.solve(N, rhs)
    except np.linalg.LinAlgError:
        return None
    y_s, v = ys[:k], ys[k]
    x_s, w = xs[:k], xs[k]
    if np.any(y_s < -tol) or np.any(x_s < -tol):
        return None
    x = np.zeros(K)
    y = np.zeros(K)
    x[list(S1)] = np.clip(x_s, 0, None)
    y[list(S2)] = np.clip(y_s, 0, None)
    x /= x.sum()
    y /= y.sum()
    scale = max(1.0, np.abs(A).max(), np.abs(B).max())
    if np.max(A @ y) > x @ A @ y + tol * scale:
        return None
    if np.max(x @ B) > x @ B @ y + tol * scale:
        return None
    return x, y
