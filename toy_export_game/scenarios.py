"""Stylized scenarios (illustrative, not calibrated).

Players take their objectives from behaviour-type presets
(:mod:`toy_export_game.typology`, ``configs/types.yaml``). Magnitudes are
wheat-like orders of magnitude in 1000 t per marketing year; they are not
estimates for any country.
"""

from __future__ import annotations

from typing import Sequence

from .markets import Market
from .types import Exporter, Importer, Weights
from .typology import load_types, make_exporter

EPS_D = 0.2  # short-run grain demand elasticity, order of magnitude


STYLIZED_PLAYERS = (
    # name, type, production, exports, eps_d
    ("strategic_large", "insulating_large", 60_000, 20_000, EPS_D),
    ("open_large", "open_large", 55_000, 27_000, EPS_D),
    ("lean_neighbor", "lean_neighbor", 17_000, 8_000, EPS_D),
    ("consumer_sensitive", "consumer_protective", 85_000, 4_000, 0.15),
)


def stylized_exporters(types=None, retype: dict[str, str] | None = None) -> list[Exporter]:
    """The four stylized players; ``retype`` maps player name to another type."""
    types = types or load_types()
    retype = retype or {}
    return [make_exporter(n, types[retype.get(n, t)], q, x, e) for n, t, q, x, e in STYLIZED_PLAYERS]


def default_importer(total_exports: float, consumption: float = 400_000.0, eps_d: float = EPS_D) -> Importer:
    """Rest of world sized so that net imports equal total reference exports."""
    return Importer("rest_of_world", consumption, consumption - total_exports, eps_d)


def stylized_market(retype: dict[str, str] | None = None, action: str = "share") -> Market:
    ex = stylized_exporters(retype=retype)
    if action != "share":
        return Market(ex, default_importer(sum(e.exports for e in ex))).with_action(action)
    return Market(ex, default_importer(sum(e.exports for e in ex)))


def symmetric_market(
    n: int,
    total_exports: float = 60_000.0,
    export_share_of_output: float = 0.35,
    weights: Weights | None = None,
    eps_d: float = EPS_D,
    importer_consumption: float = 400_000.0,
) -> Market:
    """n identical exporters that together supply ``total_exports``."""
    x = total_exports / n
    q = x / export_share_of_output
    w = weights or Weights(w_v=2.0, p_target=1.10)
    ex = [Exporter(f"exporter_{k + 1}", q, x, eps_d, w) for k in range(n)]
    return Market(ex, default_importer(total_exports, importer_consumption))


def stylized_maize_exporters() -> list[Exporter]:
    """Maize markets of the same four governments (illustrative magnitudes).

    Weights are ignored by the two-commodity market, which uses the wheat
    entries as each government's objective.
    """
    return [
        Exporter("strategic_large", 15_000, 3_000, 0.25),
        Exporter("open_large", 380_000, 60_000, 0.25),
        Exporter("lean_neighbor", 30_000, 24_000, 0.25),
        Exporter("consumer_sensitive", 260_000, 1_000, 0.2),
    ]


def stylized_two_commodity_market(xi: float = 0.3, rho: float = 0.40, headline: int = 0):
    """Wheat (commodity 0) and maize (1) with the Gate 1 cross term η = ξ ρ ε."""
    from .markets2 import TwoCommodityMarket
    from .types import CommodityPair

    wheat, maize = stylized_exporters(), stylized_maize_exporters()
    imp_w = default_importer(sum(e.exports for e in wheat))
    imp_m = Importer("rest_of_world", 600_000.0, 600_000.0 - sum(e.exports for e in maize), 0.25)
    return TwoCommodityMarket([wheat, maize], [imp_w, imp_m], CommodityPair(("wheat", "maize"), rho, xi), headline)


def typed_symmetric_market(
    type_names: Sequence[str],
    total_exports: float = 60_000.0,
    export_share_of_output: float = 0.35,
    eps_d: float = EPS_D,
    types=None,
) -> Market:
    """Identical sizes, one exporter per entry of ``type_names``: isolates the effect of the type mix."""
    types = types or load_types()
    n = len(type_names)
    x = total_exports / n
    q = x / export_share_of_output
    ex = [make_exporter(f"exporter_{k + 1}", types[t], q, x, eps_d) for k, t in enumerate(type_names)]
    return Market(ex, default_importer(total_exports))
