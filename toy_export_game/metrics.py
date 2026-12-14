r"""Outputs and the amplification decomposition.

Let p^ref = 1 be the world price with no shock and no policy, p^{B0} the
price after the shock with no policy, p^{B2} the price under price-taking
insulation and p^c the price under solution concept c.

* Amplification: A_c = (p^c - 1) / (p^{B0} - 1). A_c = 1 means policy adds
  nothing to the shock-induced rise.
* Insulation part: A_{B2} - 1, the rise added when every government
  insulates as a price taker (Martin and Anderson 2012).
* Strategic-interaction part: A_c - A_{B2}, what concept c adds beyond
  price-taking insulation.
* Policy share of the price rise: (p^c - p^{B0}) / (p^c - 1), the measure
  Martin and Anderson report for 2006-08.
* Interaction multiplier: (p^{B2} - p^{B0}) / Σ_i (p^{B2,i} - p^{B0}),
  where B2,i lets only government i insulate. Above 1 means the joint
  price effect exceeds the sum of unilateral effects. Two sources are
  reported separately: the convexity of the world price in withheld
  supply (present even when no government changes its choice), and
  behavioural reinforcement (a government restricting more when others
  restrict), measured by comparing each government's joint and unilateral
  B2 restriction. Cf. the multiplier of Giordani, Rocha and Ruta (2016).

Cascade size is the number (and reference-export-weighted share) of
exporters with Δ_i > δ_min; for mixed outcomes, the expected values.
Trade lost is reference-free: exports under B0 minus exports under c.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np

from .payoffs import Game, exporter_welfare, importer_welfare, expected_value
from .solvers.base import Solution
from .solvers.baseline import NoPolicy, PriceTakingInsulation

DELTA_MIN = 0.01


@dataclass
class Baselines:
    pw_b0: float
    pw_b2: float
    exports_b0: float
    delta_b2: np.ndarray
    unilateral_rise: np.ndarray
    exports_b2: np.ndarray
    unilateral_exports: np.ndarray

    @property
    def behavioural_reinforcement(self) -> float:
        """Extra withholding (1000 t) when all insulate jointly vs one at a time."""
        return float((self.unilateral_exports - self.exports_b2).sum())

    @property
    def insulation_multiplier(self) -> float:
        s = self.unilateral_rise.sum()
        return float((self.pw_b2 - self.pw_b0) / s) if s > 1e-12 else float("nan")


def baselines(game: Game, with_unilateral: bool = True) -> Baselines:
    b0 = NoPolicy().solve(game)
    b2 = PriceTakingInsulation().solve(game)
    x0 = float(game.outcome(b0.delta[None, :]).X.sum())
    uni = np.zeros(game.n_agents)
    x_b2 = game.outcome(b2.delta[None, :]).X[0]
    x_uni = x_b2.copy()
    if with_unilateral:
        for i in range(game.n_agents):
            s = PriceTakingInsulation(active=[i]).solve(game)
            if b2.delta[i] <= DELTA_MIN and s.delta[i] <= DELTA_MIN:
                uni[i] = s.pw - b0.pw
                continue  # export changes of non-restricting governments are market responses
            uni[i] = s.pw - b0.pw
            x_uni[i] = game.outcome(s.delta[None, :]).X[0, i]
    return Baselines(b0.pw, b2.pw, x0, b2.delta, uni, x_b2, x_uni)


def _can_act(game: Game) -> np.ndarray:
    return np.asarray(getattr(game.market, "can_act", np.ones(game.n_agents)), float)


def summarize(game: Game, sol: Solution, base: Baselines) -> dict:
    rise0 = base.pw_b0 - 1.0
    amp = (sol.pw - 1.0) / rise0 if abs(rise0) > 1e-12 else float("nan")
    amp_b2 = (base.pw_b2 - 1.0) / rise0 if abs(rise0) > 1e-12 else float("nan")
    w = game.export_weights
    if sol.is_mixed:
        p_on = np.array([s[game.grid > DELTA_MIN].sum() for s in sol.mixed]) * _can_act(game)
        U = game.payoff_tensor()
        welfare = np.array([expected_value(U[i], sol.mixed) for i in range(game.n_agents)])
        exports = expected_value(game.exports_tensor(), sol.mixed)
        w_row = expected_value(game.importer_welfare_tensor(), sol.mixed)
        tax = None
        share = None
    else:
        p_on = (sol.delta > DELTA_MIN).astype(float)
        out = game.outcome(sol.delta[None, :])
        welfare = game.agent_welfare(out)[0]
        exports = float(out.X.sum())
        w_row = float(np.sum(game.importer_welfare(out)[0]))
        tax = out.tax_equivalent[0]
        F = out.F[0]
        share = np.where(F > 0, 1.0 - out.X[0] / np.where(F > 0, F, 1.0), 0.0)
    return dict(
        concept=sol.concept,
        world_price=sol.pw,
        amplification=amp,
        insulation_part=amp_b2 - 1.0,
        strategic_part=amp - amp_b2,
        policy_share_of_rise=(sol.pw - base.pw_b0) / (sol.pw - 1.0) if sol.pw - 1.0 > 1e-12 else 0.0,
        cascade_n=float(p_on.sum()),
        cascade_share=float((w * p_on).sum()),
        trade_lost=base.exports_b0 - exports,
        welfare=dict(zip(game.agent_names, map(float, welfare))),
        importer_welfare=w_row,
        delta=dict(zip(game.agent_names, map(float, sol.delta))),
        tax_equivalent=None if tax is None else dict(zip(game.agent_names, map(float, tax))),
        restriction_share=None if tax is None else dict(zip(game.agent_names, map(float, share))),
        converged=bool(sol.converged),
        mixed=sol.is_mixed,
        epsilon=sol.info.get("epsilon"),
        n_equilibria=len(sol.info["equilibria"]) if "equilibria" in sol.info else None,
    )
