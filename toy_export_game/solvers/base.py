"""Common interface for behavioural solution concepts.

Every concept maps a :class:`~toy_export_game.payoffs.Game` to a
:class:`Solution`. Pure concepts return a profile Δ; mixed concepts return a
distribution over the game's grid for each agent, from which expected
outcomes are computed with the payoff, price and export tensors.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from ..payoffs import Game, expected_value


@dataclass
class Solution:
    concept: str
    delta: np.ndarray
    pw: float
    converged: bool
    iterations: int
    mixed: list[np.ndarray] | None = None
    info: dict = field(default_factory=dict)

    @property
    def is_mixed(self) -> bool:
        return self.mixed is not None


class Solver(Protocol):
    name: str

    def solve(self, game: Game, rng: np.random.Generator | None = None) -> Solution: ...


def pure_solution(name: str, game: Game, delta, converged: bool = True, iterations: int = 0, **info) -> Solution:
    delta = np.clip(np.asarray(delta, float), 0.0, 1.0)
    pw = float(game.world_price(delta[None, :])[0])
    return Solution(name, delta, pw, converged, iterations, None, dict(info))


def mixed_solution(name: str, game: Game, sigmas, converged: bool = True, iterations: int = 0, **info) -> Solution:
    sigmas = [np.asarray(s, float) / np.sum(s) for s in sigmas]
    delta = np.array([s @ game.grid for s in sigmas])
    pw = expected_value(game.price_tensor(), sigmas)
    return Solution(name, delta, pw, converged, iterations, sigmas, dict(info))


def grid_epsilon(U: np.ndarray, sigmas) -> np.ndarray:
    """Per-agent gain from the best grid deviation against mixed play ``sigmas``."""
    from ..payoffs import expected_payoffs

    gaps = []
    for i in range(U.shape[0]):
        u = expected_payoffs(U, sigmas, i)
        gaps.append(float(u.max() - u @ sigmas[i]))
    return np.array(gaps)
