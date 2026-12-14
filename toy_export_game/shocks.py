r"""Seeded production-shortfall draws.

A shock s_i < 1 is the proportional shortfall of exporter i's harvest
(negative values are bumper harvests). Draws are

.. math::

    s = \mu + \sigma\, L z, \qquad L L^\top = (1-\rho) I + \rho \mathbf{1}\mathbf{1}^\top,

with z standard normal, or Student-t with ν degrees of freedom rescaled to
unit variance (the one fat-tail switch of decision D8; Taleb 2020 on why
thin-tailed defaults understate tail outcomes). Values are clipped to
[clip_lo, clip_hi] so that supply stays positive. No global random state:
every draw takes a ``numpy.random.Generator``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ShockSpec:
    dist: str = "gaussian"  # "deterministic" | "gaussian" | "student_t"
    mean: float = 0.0
    sd: float = 0.08
    df: float = 3.0
    rho: float = 0.0
    clip_lo: float = -0.5
    clip_hi: float = 0.9

    def draw(self, n_exporters: int, n_draws: int, rng: np.random.Generator) -> np.ndarray:
        """Shocks of shape (n_draws, n_exporters)."""
        if self.dist == "deterministic":
            return np.full((n_draws, n_exporters), self.mean)
        C = (1 - self.rho) * np.eye(n_exporters) + self.rho * np.ones((n_exporters, n_exporters))
        L = np.linalg.cholesky(C)
        if self.dist == "gaussian":
            z = rng.standard_normal((n_draws, n_exporters))
        elif self.dist == "student_t":
            if self.df <= 2:
                raise ValueError("Student-t needs df > 2 for a finite variance")
            # a common chi-square mixing variable makes the draw multivariate t
            w = np.sqrt(rng.chisquare(self.df, (n_draws, 1)) / self.df)
            z = rng.standard_normal((n_draws, n_exporters)) / w * np.sqrt((self.df - 2) / self.df)
        else:
            raise ValueError(f"unknown shock distribution {self.dist!r}")
        return np.clip(self.mean + self.sd * z @ L.T, self.clip_lo, self.clip_hi)
