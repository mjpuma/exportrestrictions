r"""Analytical results used as test oracles and in the documentation.

Domestic targeting (w_r = 0, fixed supply)
-----------------------------------------
If a government's welfare depends on policy only through its own domestic
price p_i, i.e. W_i = w_c ΔCS_i(p_i) + w_p ΔPS_i(p_i) - w_v A_i (p_i - p̄_i)_+^2,
then it has a dominant target price. With w_c = w_p = 1 the first-order
condition is

.. math::

    Q_i - A_i p^{-\varepsilon_i} = 2 w_v A_i (p - \bar p_i)_+ ,

whose left side is exports at domestic price p (rising in p) and whose
right side is the marginal political cost of a higher domestic price. Let
p_i^* solve it. Government i restricts iff the world price exceeds p_i^*,
and then exports exactly X_i^* = Q_i - A_i (p_i^*)^{-ε_i}, whatever others
do. Any instrument that can reach p_i^* (a quantity share, an export tax or
a quota) therefore yields the same equilibrium outcome, and price-taking
insulation (B2), pure Nash and the limit of level-k reasoning coincide.
The amplification is then entirely insulation; the excess of the joint
over the sum of unilateral price effects comes from the convexity of the
world price in withheld supply, not from governments reacting to each
other. This is the targeting logic of trade-policy theory applied to
insulation: a strategic increment requires an objective term that depends
on the world price, such as the quota rent or export revenue (w_r > 0, the
terms-of-trade motive of Johnson 1953).
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from .markets import Market
from .payoffs import price_weights


def target_price(market: Market, i: int, shock) -> float:
    """p_i^* for w_c = w_p = 1, w_r = 0 (see module docstring)."""
    e = market.exporters[i]
    w = e.weights
    if not (w.w_c == w.w_p == 1.0 and w.w_r == 0.0 and w.w_m == 0.0):
        raise ValueError("closed form needs w_c = w_p = 1 and w_r = w_m = 0")
    Q = market.production(shock)[i]
    w_v, p_target = (x[i] for x in price_weights(market, 1.0 - market.production(shock) / market.Qbar))
    A, eps = market.A[i], market.eps[i]
    f = lambda p: (Q - A * p ** (-eps)) - 2 * w_v * A * max(0.0, p - p_target)
    # Below the target W rises with p while the country exports, so the optimum
    # lies at or above max(p_aut, p_target); W is concave there when 2 w_v > ε p^(-ε-1).
    lo = max((Q / A) ** (-1 / eps), p_target)
    if f(lo) <= 0:
        return lo
    hi = lo * 2 + 10
    return brentq(f, lo, hi, xtol=1e-14)


def domestic_targeting_equilibrium(market: Market, shock) -> tuple[float, np.ndarray]:
    """World price and exports when every government targets p_i^*.

    Government i's exports are min{F_i(p_w), X_i^*}; the world price clears.
    """
    Q = market.production(shock)
    pstar = np.array([target_price(market, i, shock) for i in range(market.n)])
    Xstar = Q - market.A * pstar ** (-market.eps)

    def excess(pw):
        return np.minimum(market.free_exports(pw, Q), Xstar).sum() - market.import_demand(pw)

    pw = brentq(excess, 1e-3, 1e3, xtol=1e-15)
    return pw, np.minimum(market.free_exports(pw, Q), Xstar)
