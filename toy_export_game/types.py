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

    W_i = w_c dCS_i + w_p dPS_i + w_r R_i - w_v A_i (p_i - p_target)_+^2 - w_m L_i

    ``w_m`` weights the customer loss L_i = p_w (F_i - X_i) O_{-i}: the value
    of the sales withheld, times the share O_{-i} of rivals' free exports that
    is still shipped. It is 0 by default. ``w_r`` weights the quota rent (p_w - p_i) X_i created by a quantity
    restriction. It is 0 by default because an Agrimate restriction raises
    no revenue and the rent accrues to whoever holds the export licenses.
    With ``w_r > 0`` a large exporter has a terms-of-trade motive to restrict
    even without a shock (Johnson 1953).
    """

    w_c: float = 1.0
    w_p: float = 1.0
    w_r: float = 0.0
    w_v: float = 1.0
    p_target: float = 1.10
    w_m: float = 0.0


@dataclass(frozen=True)
class Crisis:
    """Objective of a government whose own supply shortfall reaches ``shock``.

    From that point ``w_v`` and ``p_target`` replace the normal weights
    (None keeps the normal value). Only the government's own shortfall
    triggers the switch, so the same world price can meet a different response
    depending on where the crisis started.
    """

    shock: float
    w_v: float | None = None
    p_target: float | None = None

    def __post_init__(self):
        if not 0.0 < self.shock < 1.0:
            raise ValueError("crisis shock must lie in (0, 1)")


@dataclass(frozen=True)
class ContagionParams:
    """Per-type contagion rule; None keeps the solver's value."""

    theta_shock: float | None = None
    theta_peer: float | None = None
    delta_on: float | None = None


INSTRUMENTS = ("share", "tax", "none")


@dataclass(frozen=True)
class BehaviorType:
    """A behavior type: the slow, per-run part of a player (the Headey clock).

    Players are defined by type, not by country (sheaf-model
    ``diagnostics/GATE2_TYPOLOGY.md``; the wheat typology is drafted in
    ``docs/wheat-policy-typology.md`` of the Project store). A type fixes the
    objective weights, the instrument and whether the player acts at all.

    ``instrument``: "share" (Agrimate's quantity share Δ), "tax" (ad valorem
    export tax) or "none" (never restricts). Importer types are passive by
    default; ``active=True`` is reserved for insulating importers.
    """

    name: str
    role: str = "exporter"  # "exporter" | "importer"
    weights: Weights = field(default_factory=Weights)
    instrument: str = "share"
    active: bool = True
    description: str = ""
    source: str = ""
    crisis: Crisis | None = None
    contagion: ContagionParams | None = None

    def __post_init__(self):
        if self.role not in ("exporter", "importer"):
            raise ValueError(f"type {self.name}: role must be exporter or importer")
        if self.instrument not in INSTRUMENTS:
            raise ValueError(f"type {self.name}: instrument must be one of {INSTRUMENTS}")


@dataclass(frozen=True)
class Exporter:
    """One exporting government and its market.

    ``production`` is reference output Q̄ and ``exports`` reference exports
    X̄ at p = 1, so domestic demand at p = 1 is A = Q̄ - X̄. ``instrument``
    None means the market's default action.
    """

    name: str
    production: float
    exports: float
    eps_d: float = 0.2
    weights: Weights = field(default_factory=Weights)
    instrument: str | None = None
    type_name: str | None = None
    crisis: Crisis | None = None
    contagion: ContagionParams | None = None

    @property
    def demand_scale(self) -> float:
        return self.production - self.exports

    def with_weights(self, **kw) -> "Exporter":
        return replace(self, weights=replace(self.weights, **kw))


@dataclass(frozen=True)
class Importer:
    """An importing region (or the aggregate rest of world). M(p) = A p^-eps - Q.

    Passive by default: it does not choose a policy.
    """

    name: str = "rest_of_world"
    consumption: float = 400_000.0
    production: float = 341_000.0
    eps_d: float = 0.2
    type_name: str | None = None
    active: bool = False


@dataclass(frozen=True)
class CommodityPair:
    """Gate 1 substitution structure for two commodities.

    eta_gh = xi * rho * eps_d^g, as in sheaf-model diagnostics/GATE1_DESIGN.md
    (rho fixed per pair; xi in {0, 0.3, 0.6}).
    """

    names: tuple[str, str] = ("wheat", "maize")
    rho: float = 0.40
    xi: float = 0.3
