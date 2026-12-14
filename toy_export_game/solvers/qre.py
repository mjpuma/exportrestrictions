r"""Logit quantal response equilibrium (McKelvey and Palfrey 1995).

On the game's grid, agent i plays action k with probability

.. math::

    \sigma_i(k) = \frac{\exp(\lambda\, \bar u_i(k, \sigma_{-i}) / S)}
                       {\sum_{k'} \exp(\lambda\, \bar u_i(k', \sigma_{-i}) / S)},

where ū_i is the expected payoff against the others' mixtures and S is a
payoff scale (the largest payoff range across agents), so λ is
dimensionless: λ = 0 is uniform play, and as λ grows the principal branch
approaches a Nash equilibrium of the discretised game.

The solver follows the principal branch by continuation: λ increases on a
geometric path from 0 and the fixed point at each λ is found by damped
iteration warm-started from the previous λ. This is a simple
continuation, not the predictor-corrector path-following of Turocy (2005);
near turning points of the QRE correspondence it can jump branches. The
fixed-point residual is reported at every λ so such jumps are visible.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..payoffs import Game, expected_payoffs
from .base import Solution, grid_epsilon, mixed_solution


def payoff_scale(U: np.ndarray) -> float:
    N = U.shape[0]
    return float(max(np.ptp(U[i]) for i in range(N))) or 1.0


def logit(u: np.ndarray, lam: float) -> np.ndarray:
    z = lam * (u - u.max())
    e = np.exp(z)
    return e / e.sum()


def qre_fixed_point(U, lam, sigmas, scale, damping=0.5, tol=1e-10, max_iter=20_000):
    N = U.shape[0]
    sig = [s.copy() for s in sigmas]
    for it in range(1, max_iter + 1):
        new = [logit(expected_payoffs(U, sig, i) / scale, lam) for i in range(N)]
        resid = max(np.max(np.abs(n - s)) for n, s in zip(new, sig))
        sig = [(1 - damping) * s + damping * n for s, n in zip(sig, new)]
        if resid < tol:
            return sig, resid, it
    return sig, resid, max_iter


@dataclass
class LogitQRE:
    lam: float = 50.0
    n_steps: int = 60
    lam_min: float = 0.05
    damping: float = 0.5
    tol: float = 1e-10
    name: str = "Logit QRE"

    def path(self, game: Game) -> list[dict]:
        U = game.payoff_tensor()
        N, K = U.shape[0], U.shape[1]
        scale = payoff_scale(U)
        sig = [np.full(K, 1.0 / K) for _ in range(N)]
        lams = np.concatenate([[0.0], np.geomspace(self.lam_min, self.lam, self.n_steps)])
        out = []
        for lam in lams:
            sig, resid, it = qre_fixed_point(U, lam, sig, scale, self.damping, self.tol)
            sol = mixed_solution(self.name, game, sig)
            out.append(dict(lam=float(lam), sigmas=[s.copy() for s in sig], pw=sol.pw, delta=sol.delta,
                            residual=float(resid), iterations=it))
        return out

    def solve(self, game: Game, rng=None) -> Solution:
        p = self.path(game)
        last = p[-1]
        U = game.payoff_tensor()
        return mixed_solution(
            f"{self.name} (λ={self.lam:g})",
            game,
            last["sigmas"],
            converged=last["residual"] < 1e-6,
            iterations=sum(x["iterations"] for x in p),
            lam=self.lam,
            residual=last["residual"],
            epsilon=float(grid_epsilon(U, last["sigmas"]).max()),
            payoff_scale=payoff_scale(U),
            path=[(x["lam"], x["pw"], x["residual"]) for x in p],
        )
