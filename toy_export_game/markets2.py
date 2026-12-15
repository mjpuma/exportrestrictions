r"""Two substitutable commodities coupled by the Gate 1 budget-share term.

Demand for commodity g in region i mirrors sheaf-model
``diagnostics/GATE1_DESIGN.md`` (decision D7):

.. math::

    D_i^g(p^g, p^h) = A_i^g (p^g)^{-\varepsilon^g} (p^h)^{\eta^g},
    \qquad \eta^g = \xi \rho \varepsilon^g ,

with the same form for the rest of the world. In logs the two domestic
prices of a government solve a linear system,

.. math::

    \begin{pmatrix} -\varepsilon^g & \eta^g \\ \eta^h & -\varepsilon^h \end{pmatrix}
    \begin{pmatrix} \ln p^g \\ \ln p^h \end{pmatrix}
    = \begin{pmatrix} \ln (D^g/A^g) \\ \ln (D^h/A^h) \end{pmatrix},

whose determinant ε^g ε^h (1 - ξ²ρ²) is positive. With η ≥ 0 excess demand
has the gross-substitutes property, so the world clearing prices are unique;
they are found by Gauss-Seidel over commodities, each step a vectorised
bisection in log price.

Free exports are F_i^g = max{0, Q_i^g - D_i^g(p_w^g, p_w^h)}, and the action
of agent (i, g) is the share Δ_i^g withheld, as in :mod:`.markets`.

Welfare. The cross term is not Slutsky-symmetric (∂D^g/∂p^h ≠ ∂D^h/∂p^g in
general), so consumer surplus is path-dependent. It is computed as a line
integral along the straight path in log prices from (1, 1):

.. math::

    \Delta CS_i = -\int_0^1 \sum_g D_i^g(p(s))\, p^g(s) \ln p^g \, ds,
    \qquad p(s) = (p^g)^s .

This choice is a convention and is documented as such. At ξ = 0 it equals
the one-commodity formula exactly. A government's welfare is the sum over
commodities of producer surplus, rent and the price penalty plus ΔCS, and
both of its agents (one per commodity) receive it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from .payoffs import Game, delta_cs
from .types import CommodityPair, Exporter, Importer

GL_NODES, GL_WEIGHTS = np.polynomial.legendre.leggauss(16)
GL_S = 0.5 * (GL_NODES + 1.0)
GL_W = 0.5 * GL_WEIGHTS


@dataclass
class Outcome2:
    """Arrays: world prices (..., G); per agent (..., G*N), agent k = g*N + i."""

    pw_all: np.ndarray
    pw: np.ndarray
    Q: np.ndarray
    F: np.ndarray
    X: np.ndarray
    D: np.ndarray
    p_dom: np.ndarray
    M: np.ndarray

    @property
    def tax_equivalent(self) -> np.ndarray:
        G = self.pw_all.shape[-1]
        N = self.p_dom.shape[-1] // G
        return np.repeat(self.pw_all, N, axis=-1) / self.p_dom - 1.0


class TwoCommodityMarket:
    """G = 2 commodities, N governments, one agent per (government, commodity).

    ``exporters[g][i]`` is government i's market for commodity g; weights are
    taken from commodity 0 (one objective per government). ``headline`` is
    the commodity whose world price is reported as ``pw``.
    """

    G = 2

    def __init__(
        self,
        exporters: Sequence[Sequence[Exporter]],
        importers: Sequence[Importer],
        pair: CommodityPair = CommodityPair(),
        headline: int = 0,
        gs_tol: float = 1e-12,
        gs_max: int = 500,
    ):
        if len(exporters) != 2 or len(importers) != 2 or len(exporters[0]) != len(exporters[1]):
            raise ValueError("need two commodities with the same governments")
        self.exporters = [tuple(e) for e in exporters]
        self.importers = tuple(importers)
        self.pair = pair
        self.headline = headline
        self.gs_tol, self.gs_max = gs_tol, gs_max
        self.N = len(exporters[0])
        self.gov_names = tuple(e.name for e in exporters[0])
        self.names = tuple(f"{e.name}:{c}" for c, row in zip(pair.names, exporters) for e in row)
        self.Qbar = np.array([[e.production for e in row] for row in exporters], float)
        self.Xbar_gn = np.array([[e.exports for e in row] for row in exporters], float)
        self.A = self.Qbar - self.Xbar_gn
        self.eps = np.array([[e.eps_d for e in row] for row in exporters], float)
        self.eta = pair.xi * pair.rho * self.eps
        self.A_R = np.array([m.consumption for m in importers], float)
        self.Q_R = np.array([m.production for m in importers], float)
        self.eps_R = np.array([m.eps_d for m in importers], float)
        self.eta_R = pair.xi * pair.rho * self.eps_R
        if any(e.crisis is not None or e.weights.w_m != 0 for e in exporters[0]):
            raise NotImplementedError("crisis regimes and the rivalry cost w_m are one-commodity only for now")
        w = [e.weights for e in exporters[0]]
        self.w = {k: np.array([getattr(x, k) for x in w]) for k in ("w_c", "w_p", "w_r", "w_v", "p_target")}
        if np.any(self.A <= 0) or np.any(self.A_R <= self.Q_R):
            raise ValueError("need A > 0 for exporters and net imports by the rest of the world")

    @property
    def n(self) -> int:
        return self.G * self.N

    @property
    def Xbar(self) -> np.ndarray:
        return self.Xbar_gn.reshape(-1)

    def production(self, shock) -> np.ndarray:
        s = np.broadcast_to(np.asarray(shock, float), (self.n,)).reshape(self.G, self.N)
        if np.any(s >= 1):
            raise ValueError("shock must be < 1")
        return self.Qbar * (1.0 - s)

    def demand(self, p, q):
        """Exporter demand D[g, i] at own price p (..., G, N) and other-commodity price q."""
        return self.A * p ** (-self.eps) * q ** self.eta

    def free_exports(self, pw_all, Q):
        pw = np.asarray(pw_all, float)[..., :, None]
        other = pw[..., ::-1, :]
        return np.maximum(0.0, Q - self.demand(pw, other))

    def import_demand(self, pw_all):
        pw = np.asarray(pw_all, float)
        return self.A_R * pw ** (-self.eps_R) * pw[..., ::-1] ** self.eta_R - self.Q_R

    def _excess(self, pw_all, delta_gn, Q):
        X = (1.0 - delta_gn) * self.free_exports(pw_all, Q)
        return X.sum(-1) - self.import_demand(pw_all)

    def _newton(self, dg, Q, n_iter: int = 40):
        """Vectorised Newton in log prices; returns (log prices, converged mask)."""
        lp = np.zeros(dg.shape[:-2] + (self.G,))
        ok = np.zeros(dg.shape[:-2], bool)
        for _ in range(n_iter):
            p = np.exp(lp)
            own, oth = p[..., :, None], p[..., ::-1, None]
            Dx = self.demand(own, oth)
            pos = (Q - Dx) > 0
            keep = (1.0 - dg) * pos
            # d(exports)/d ln p_own = ε D, d/d ln p_other = -η D
            dX_own = (keep * self.eps * Dx).sum(-1)
            dX_oth = (keep * -self.eta * Dx).sum(-1)
            MR = self.A_R * p ** (-self.eps_R) * p[..., ::-1] ** self.eta_R
            J = np.empty(lp.shape + (self.G,))
            J[..., 0, 0] = dX_own[..., 0] + self.eps_R[0] * MR[..., 0]
            J[..., 1, 1] = dX_own[..., 1] + self.eps_R[1] * MR[..., 1]
            J[..., 0, 1] = dX_oth[..., 0] - self.eta_R[0] * MR[..., 0]
            J[..., 1, 0] = dX_oth[..., 1] - self.eta_R[1] * MR[..., 1]
            r = (keep * (Q - Dx)).sum(-1) - (MR - self.Q_R)
            det = J[..., 0, 0] * J[..., 1, 1] - J[..., 0, 1] * J[..., 1, 0]
            step0 = (J[..., 1, 1] * r[..., 0] - J[..., 0, 1] * r[..., 1]) / det
            step1 = (J[..., 0, 0] * r[..., 1] - J[..., 1, 0] * r[..., 0]) / det
            step = np.clip(np.stack([step0, step1], -1), -1.0, 1.0)
            lp = lp - np.where(np.isfinite(step), step, 0.0)
            ok = np.max(np.abs(step), axis=-1) < self.gs_tol
            if ok.all():
                break
        return lp, ok

    def clear_price(self, delta, shock=0.0) -> np.ndarray:
        """World prices (..., 2): Newton in log prices, Gauss-Seidel bisection as fallback."""
        delta = self._check(delta)
        dg = delta.reshape(delta.shape[:-1] + (self.G, self.N))
        Q = self.production(shock)
        lp, ok = self._newton(dg, Q)
        if ok.all():
            return np.exp(lp)
        lp = np.zeros(delta.shape[:-1] + (self.G,))
        for _ in range(self.gs_max):
            old = lp.copy()
            for g in range(self.G):
                lo = np.full(lp.shape[:-1], np.log(1e-4))
                hi = np.full(lp.shape[:-1], np.log(1e4))
                for _ in range(64):
                    mid = 0.5 * (lo + hi)
                    trial = lp.copy()
                    trial[..., g] = mid
                    pos = self._excess(np.exp(trial), dg, Q)[..., g] > 0
                    hi = np.where(pos, mid, hi)
                    lo = np.where(pos, lo, mid)
                lp[..., g] = 0.5 * (lo + hi)
            if np.max(np.abs(lp - old)) < self.gs_tol:
                return np.exp(lp)
        raise RuntimeError("Gauss-Seidel clearing did not converge")

    def domestic_prices(self, D):
        """Solve the log-linear system for (p^g, p^h) of every government."""
        c = np.log(D / self.A)
        e0, e1 = self.eps[0], self.eps[1]
        n0, n1 = self.eta[0], self.eta[1]
        det = e0 * e1 - n0 * n1
        lp0 = (-e1 * c[..., 0, :] - n0 * c[..., 1, :]) / det
        lp1 = (-e0 * c[..., 1, :] - n1 * c[..., 0, :]) / det
        return np.exp(np.stack([lp0, lp1], axis=-2))

    def outcome_at(self, pw_all, delta, shock=0.0) -> Outcome2:
        delta = self._check(delta)
        dg = delta.reshape(delta.shape[:-1] + (self.G, self.N))
        pw_all = np.broadcast_to(np.asarray(pw_all, float), delta.shape[:-1] + (self.G,))
        Q = np.broadcast_to(self.production(shock), dg.shape)
        F = self.free_exports(pw_all, Q)
        X = (1.0 - dg) * F
        D = Q - X
        p = self.domestic_prices(D)
        flat = lambda a: a.reshape(a.shape[:-2] + (self.n,))
        return Outcome2(pw_all, pw_all[..., self.headline], flat(Q), flat(F), flat(X), flat(D), flat(p),
                        self.import_demand(pw_all))

    def clear(self, delta, shock=0.0) -> Outcome2:
        return self.outcome_at(self.clear_price(delta, shock), delta, shock)

    def _check(self, delta):
        delta = np.asarray(delta, float)
        if delta.shape[-1:] != (self.n,):
            raise ValueError(f"delta must end in an axis of length {self.n}")
        if np.any(delta < -1e-12) or np.any(delta > 1 + 1e-12):
            raise ValueError("restriction shares must lie in [0, 1]")
        return np.clip(delta, 0.0, 1.0)

    def _gn(self, a):
        a = np.asarray(a)
        return a.reshape(a.shape[:-1] + (self.G, self.N))

    @staticmethod
    def consumer_surplus(p, A, eps, eta, axis: int):
        """Line integral of -Σ_g D^g dp^g along the log-linear path from 1 (module docstring).

        ``axis`` is the commodity axis of ``p`` (-2 for exporters' (G, N)
        arrays, -1 for the importer's (G,) arrays).
        """
        L = np.log(p)
        ps = np.exp(GL_S.reshape((-1,) + (1,) * L.ndim) * L)
        D = A * ps ** (-eps) * np.flip(ps, axis) ** eta
        integrand = (D * ps * L).sum(axis)
        return -np.tensordot(GL_W, integrand, axes=(0, 0))

    def government_welfare(self, out: Outcome2) -> np.ndarray:
        """W per government, shape (..., N)."""
        p = self._gn(out.p_dom)
        Q, X = self._gn(out.Q), self._gn(out.X)
        dcs = self.consumer_surplus(p, self.A, self.eps, self.eta, axis=-2)
        dps = (Q * p - self.Qbar).sum(-2)
        rent = ((out.pw_all[..., :, None] - p) * X).sum(-2)
        pen = (self.A * np.maximum(0.0, p - self.w["p_target"]) ** 2).sum(-2)
        w = self.w
        return w["w_c"] * dcs + w["w_p"] * dps + w["w_r"] * rent - w["w_v"] * pen

    def importer_welfare(self, out: Outcome2) -> np.ndarray:
        pw = np.asarray(out.pw_all)
        dcs = self.consumer_surplus(pw, self.A_R, self.eps_R, self.eta_R, axis=-1)
        return dcs + (self.Q_R * (pw - 1.0)).sum(-1)


class TwoCommodityGame(Game):
    """Stage game with one agent per (government, commodity) sharing the government's welfare.

    Price-taking best responses (B2) hold both world prices fixed at their
    values for the current profile.
    """

    market: TwoCommodityMarket

    @property
    def agent_exporters(self) -> tuple:
        return tuple(e for row in self.market.exporters for e in row)

    def agent_welfare(self, out, assume_rivals_open: bool = False) -> np.ndarray:
        W = self.market.government_welfare(out)
        return np.concatenate([W] * self.market.G, axis=-1)

    def importer_welfare(self, out) -> np.ndarray:
        return self.market.importer_welfare(out)

    def world_prices(self, delta) -> np.ndarray:
        return self.market.clear_price(delta, self.shock)

    def world_price(self, delta) -> np.ndarray:
        return self.world_prices(delta)[..., self.market.headline]

    def best_response(self, i, delta, n_scan=101, pw=None):
        if pw is not None:
            pw = self.world_prices(np.asarray(delta, float)[None, :])[0]
        return super().best_response(i, delta, n_scan, pw)


def one_commodity_cs(market: TwoCommodityMarket, p_gn) -> np.ndarray:
    """Sum of the one-commodity ΔCS formulas (equals the line integral at ξ = 0)."""
    return delta_cs(market.A, market.eps, p_gn).sum(-2)
