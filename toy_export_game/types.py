"""Configuration dataclasses for the toy export-restriction game.

Units follow Agrimate (Kuhla, Kubiczek and Otto 2025): quantities in 1000 t
per period, prices as dimensionless indices equal to 1 in the reference
(no shock, no policy) state. In the static stage game a period is one
marketing year; in :mod:`toy_export_game.dynamics` a period is one of
Agrimate's 24 steps per year.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class Weights:
    """Government objective weights (the political economy of the model).

    W_i = w_c dCS_i + w_p dPS_i + w_r R_i - w_v A_i (p_i - p_target)_+^2

    ``w_r`` weights the quota rent (p_w - p_i) X_i created by a quantity
    restriction. It is 0 by default because an Agrimate restriction raises
    no revenue and the rent accrues to whoever holds the export licences.
    With ``w_r > 0`` a large exporter has a terms-of-trade motive to restrict
    even without a shock (Johnson 1953).
    """

    w_c: float = 1.0
    w_p: float = 1.0
    w_r: float = 0.0
    w_v: float = 1.0
    p_target: float = 1.10


@dataclass(frozen=True)
class Exporter:
    """One exporting government and its market.

    ``production`` is reference output Q̄ and ``exports`` reference exports
    X̄ at p = 1, so domestic demand at p = 1 is A = Q̄ - X̄.
    """

    name: str
    production: float
    exports: float
    eps_d: float = 0.2
    weights: Weights = field(default_factory=Weights)

    @property
    def demand_scale(self) -> float:
        return self.production - self.exports

    def with_weights(self, **kw) -> "Exporter":
        return replace(self, weights=replace(self.weights, **kw))


@dataclass(frozen=True)
class Importer:
    """Aggregate rest of world. Net import demand M(p) = A_R p^-eps - Q_R."""

    name: str = "rest_of_world"
    consumption: float = 400_000.0
    production: float = 341_000.0
    eps_d: float = 0.2


@dataclass(frozen=True)
class CommodityPair:
    """Gate 1 substitution structure for two commodities.

    eta_gh = xi * rho * eps_d^g, as in sheaf-model diagnostics/GATE1_DESIGN.md
    (rho fixed per pair; xi in {0, 0.3, 0.6}).
    """

    names: tuple[str, str] = ("wheat", "maize")
    rho: float = 0.40
    xi: float = 0.3
