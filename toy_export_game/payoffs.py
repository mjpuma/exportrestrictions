r"""Government payoffs and the explicit game object.

Welfare changes are measured against the reference state p = 1 because
consumer-surplus levels are infinite for inelastic constant-elasticity
demand (ε < 1, the realistic case for grains):

.. math::

    \Delta CS_i = -\int_1^{p_i} A_i q^{-\varepsilon_i}\,dq
               = -A_i \frac{p_i^{1-\varepsilon_i} - 1}{1-\varepsilon_i},
    \qquad
    \Delta PS_i = Q_i p_i - \bar Q_i ,

(supply is fixed within the period, so producer surplus is revenue), the
quota rent R_i = (p_w - p_i) X_i, and a penalty on the domestic price above
a target, scaled by domestic demand so that w_v is dimensionless:

.. math::

    W_i = w_c \Delta CS_i + w_p \Delta PS_i + w_r R_i
          - w_v A_i (p_i - \bar p_i)_+^2 - w_m L_i .

The last term is the cost of losing customers to rivals that stay open,

.. math::

    L_i = p_w (F_i - X_i)\, O_{-i}, \qquad
    O_{-i} = \frac{\sum_{j \ne i} X_j}{\sum_{j \ne i} F_j},

the value of the withheld sales times the share of rivals' free exports still
shipped. It is zero by default (w_m = 0). A type may also carry a crisis
regime (:class:`~toy_export_game.types.Crisis`) whose w_v and target price
apply once the government's own supply shortfall reaches a threshold.

The penalty form follows the deleted SHEAF export-restriction game
(sheaf-model commit 1c78376) and the political-economy motive for
insulation in Martin and Anderson (2012) and Anderson and Nelgen (2012).

The :class:`Game` keeps strategy sets and payoffs explicit and separate
from solvers: solvers call :meth:`Game.payoff`, :meth:`Game.best_response`
or read the payoff tensor from :meth:`Game.payoff_tensor`, which can be
saved and inspected (and later quantised).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
from scipy.optimize import minimize_scalar

from .markets import Market, Outcome


def delta_cs(A, eps, p) -> np.ndarray:
    """Consumer-surplus change from p = 1 to p for D = A p^-eps."""
    A, eps, p = np.broadcast_arrays(np.asarray(A, float), np.asarray(eps, float), np.asarray(p, float))
    out = np.empty(np.broadcast(A, eps, p).shape)
    one = np.isclose(eps, 1.0)
    out[one] = -A[one] * np.log(p[one])
    ne = ~one
    out[ne] = -A[ne] * (p[ne] ** (1 - eps[ne]) - 1) / (1 - eps[ne])
    return out


@dataclass
class Welfare:
    dcs: np.ndarray
    dps: np.ndarray
    rent: np.ndarray
    penalty: np.ndarray
    rivalry: np.ndarray
    W: np.ndarray


def price_weights(market: Market, shock) -> tuple[np.ndarray, np.ndarray]:
    """(w_v, p_target) per exporter at supply shortfalls ``shock`` (..., N), crisis regimes applied."""
    s = np.asarray(shock, float)
    w_v = np.broadcast_to([e.weights.w_v for e in market.exporters], s.shape).astype(float)
    p_t = np.broadcast_to([e.weights.p_target for e in market.exporters], s.shape).astype(float)
    for i, e in enumerate(market.exporters):
        if e.crisis is None:
            continue
        on = s[..., i] >= e.crisis.shock - 1e-9
        if e.crisis.w_v is not None:
            w_v[..., i] = np.where(on, e.crisis.w_v, w_v[..., i])
        if e.crisis.p_target is not None:
            p_t[..., i] = np.where(on, e.crisis.p_target, p_t[..., i])
    return w_v, p_t


def rival_openness(out: Outcome) -> np.ndarray:
    """O_{-i}: share of the other exporters' free exports that is shipped (0 if they have none)."""
    F = out.F.sum(-1, keepdims=True) - out.F
    X = out.X.sum(-1, keepdims=True) - out.X
    return np.clip(np.where(F > 1e-9, X / np.where(F > 1e-9, F, 1.0), 0.0), 0.0, 1.0)


def exporter_welfare(market: Market, out: Outcome, assume_rivals_open: bool = False) -> Welfare:
    """Welfare of every exporter.

    ``assume_rivals_open`` sets O_{-i} = 1 where rivals have anything to ship.
    It is used for price-taking insulation (B2), in which no government
    reasons about the others.
    """
    w = market.exporters
    w_c = np.array([e.weights.w_c for e in w])
    w_p = np.array([e.weights.w_p for e in w])
    w_r = np.array([e.weights.w_r for e in w])
    w_m = np.array([e.weights.w_m for e in w])
    w_v, p_t = price_weights(market, 1.0 - out.Q / market.Qbar)
    dcs = delta_cs(market.A, market.eps, out.p_dom)
    dps = out.Q * out.p_dom - market.Qbar
    rent = (out.pw[..., None] - out.p_dom) * out.X
    pen = market.A * np.maximum(0.0, out.p_dom - p_t) ** 2
    openness = rival_openness(out)
    if assume_rivals_open:
        openness = (out.F.sum(-1, keepdims=True) - out.F > 1e-9).astype(float)
    loss = w_m * out.pw[..., None] * np.maximum(0.0, out.F - out.X) * openness
    W = w_c * dcs + w_p * dps + w_r * rent - w_v * pen - loss
    return Welfare(dcs, dps, rent, w_v * pen, loss, W)


def importer_welfare(market: Market, out: Outcome) -> np.ndarray:
    """dCS_j + dPS_j for every (passive) importer, shape (..., R); reported, not optimised."""
    pw = np.asarray(out.pw, float)[..., None]
    return delta_cs(market.A_R, market.eps_R, pw) + market.Q_R * (pw - 1.0)


class Game:
    """Stage game: N exporting governments choose Δ_i ∈ [0, 1]."""

    def __init__(self, market: Market, shock=0.0, grid_size: int = 11):
        self.market = market
        self.shock = np.broadcast_to(np.asarray(shock, float), (market.n,)).copy()
        self.grid = np.linspace(0.0, 1.0, grid_size)
        self._tensor: np.ndarray | None = None

    @property
    def n_agents(self) -> int:
        return self.market.n

    @property
    def agent_names(self) -> tuple[str, ...]:
        return self.market.names

    @property
    def export_weights(self) -> np.ndarray:
        """Reference export shares, used to weight cascade size and contagion."""
        return self.market.Xbar / self.market.Xbar.sum()

    @property
    def agent_exporters(self) -> tuple:
        """The :class:`Exporter` behind each agent, in agent order."""
        return tuple(self.market.exporters)

    def outcome(self, delta) -> Outcome:
        return self.market.clear(delta, self.shock)

    def agent_welfare(self, out, assume_rivals_open: bool = False) -> np.ndarray:
        """Payoff of every agent at an outcome; subclasses with other markets override."""
        return exporter_welfare(self.market, out, assume_rivals_open).W

    def importer_welfare(self, out) -> np.ndarray:
        """Total importer welfare change per profile."""
        return importer_welfare(self.market, out).sum(-1)

    def payoff(self, delta) -> np.ndarray:
        """Payoff W_i for every agent, for a batch of profiles (..., N)."""
        return self.agent_welfare(self.outcome(delta))

    def payoff_price_taking(self, delta, pw) -> np.ndarray:
        """Payoffs when every government takes the world price as given and rivals as open."""
        out = self.market.outcome_at(pw, delta, self.shock)
        return self.agent_welfare(out, assume_rivals_open=True)

    def world_price(self, delta) -> np.ndarray:
        return self.market.clear_price(delta, self.shock)

    def best_response(self, i: int, delta, n_scan: int = 101, pw: float | None = None) -> tuple[float, float]:
        """Best response of agent i on [0, 1] to the others' actions in ``delta``.

        Coarse scan of ``n_scan`` points, then bounded Brent refinement on the
        bracket around the best scan point. The audit of the deleted SHEAF
        game found that a 5-point grid flipped who restricts, so the
        continuous refinement is always applied. If ``pw`` is given the
        government takes the world price as given (price-taking insulation).
        """
        base = np.array(delta, float)
        xs = np.linspace(0.0, 1.0, n_scan)
        prof = np.repeat(base[None, :], n_scan, 0)
        prof[:, i] = xs

        def f_batch(p):
            if pw is None:
                return self.payoff(p)[..., i]
            return self.payoff_price_taking(p, pw)[..., i]

        vals = f_batch(prof)
        k = int(np.argmax(vals))
        lo, hi = xs[max(k - 1, 0)], xs[min(k + 1, n_scan - 1)]

        def neg(x):
            p = base.copy()
            p[i] = x
            return -float(f_batch(p[None, :])[0])

        best_x, best_v = xs[k], vals[k]
        if hi > lo:
            r = minimize_scalar(neg, bounds=(lo, hi), method="bounded", options={"xatol": 1e-7})
            if -r.fun > best_v:
                best_x, best_v = float(r.x), -float(r.fun)
        return float(best_x), float(best_v)

    def profiles(self) -> np.ndarray:
        """All grid profiles, shape (K^N, N), in C order of the tensor axes."""
        K, N = len(self.grid), self.n_agents
        idx = np.indices((K,) * N).reshape(N, -1).T
        return self.grid[idx]

    def payoff_tensor(self, chunk: int = 50_000) -> np.ndarray:
        """U[i, k_1, ..., k_N]: payoff of agent i when agent j plays grid[k_j]."""
        if self._tensor is None:
            K, N = len(self.grid), self.n_agents
            prof = self.profiles()
            U = np.empty((prof.shape[0], N))
            P = np.empty(prof.shape[0])
            Xt = np.empty(prof.shape[0])
            WR = np.empty(prof.shape[0])
            for s in range(0, prof.shape[0], chunk):
                out = self.outcome(prof[s : s + chunk])
                U[s : s + chunk] = self.agent_welfare(out)
                P[s : s + chunk] = out.pw
                Xt[s : s + chunk] = out.X.sum(-1)
                WR[s : s + chunk] = self.importer_welfare(out)
            self._tensor = np.moveaxis(U.reshape((K,) * N + (N,)), -1, 0)
            self._tensor_pw = P.reshape((K,) * N)
            self._tensor_x = Xt.reshape((K,) * N)
            self._tensor_wr = WR.reshape((K,) * N)
        return self._tensor

    def price_tensor(self) -> np.ndarray:
        self.payoff_tensor()
        return self._tensor_pw

    def exports_tensor(self) -> np.ndarray:
        self.payoff_tensor()
        return self._tensor_x

    def importer_welfare_tensor(self) -> np.ndarray:
        self.payoff_tensor()
        return self._tensor_wr

    def save_tensor(self, path: str) -> None:
        np.savez(
            path,
            payoffs=self.payoff_tensor(),
            world_price=self.price_tensor(),
            grid=self.grid,
            agents=np.array(self.agent_names),
            shock=self.shock,
        )

    def epsilon_gap(self, delta, n_scan: int = 201) -> np.ndarray:
        """Largest gain any agent could get by deviating unilaterally (continuous)."""
        delta = np.asarray(delta, float)
        base = self.payoff(delta[None, :])[0]
        return np.array([self.best_response(i, delta, n_scan)[1] - base[i] for i in range(self.n_agents)])


def expected_payoffs(U: np.ndarray, sigmas: Sequence[np.ndarray], i: int) -> np.ndarray:
    """Expected payoff of each of agent i's grid actions when others mix by ``sigmas``.

    U has shape (N, K, ..., K); returns shape (K,).
    """
    T = U[i]
    N = T.ndim
    # contract other axes from the last to the first so axis numbers stay valid
    for j in reversed(range(N)):
        if j == i:
            continue
        T = np.tensordot(T, sigmas[j], axes=([j], [0]))
    return T


def expected_value(T: np.ndarray, sigmas: Sequence[np.ndarray]) -> float:
    """E[T] under independent mixed strategies (T has one axis per agent)."""
    for j in reversed(range(T.ndim)):
        T = np.tensordot(T, sigmas[j], axes=([j], [0]))
    return float(T)
