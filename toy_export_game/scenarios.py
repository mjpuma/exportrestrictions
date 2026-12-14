"""Stylized scenarios (illustrative, not calibrated).

The four exporter types follow the three yes/no questions in sheaf-model
``diagnostics/GATE2_TYPOLOGY.md`` (big exporter? consumers sensitive?
farmers export-dependent?). Magnitudes are wheat-like orders of magnitude
in 1000 t per marketing year; they are not estimates for any country.
"""

from __future__ import annotations

from .markets import Market
from .types import Exporter, Importer, Weights

EPS_D = 0.2  # short-run grain demand elasticity, order of magnitude


def stylized_exporters() -> list[Exporter]:
    return [
        # big, moderately sensitive consumers, export-dependent farmers
        Exporter("strategic_large", 60_000, 20_000, EPS_D, Weights(w_v=2.0, p_target=1.10)),
        # big, insensitive consumers: rarely restricts
        Exporter("open_large", 55_000, 27_000, EPS_D, Weights(w_v=0.2, p_target=1.30)),
        # smaller, export-dependent neighbour
        Exporter("lean_neighbor", 17_000, 8_000, EPS_D, Weights(w_v=1.0, p_target=1.10)),
        # big producer, small exporter, very sensitive consumers
        Exporter("consumer_sensitive", 85_000, 4_000, 0.15, Weights(w_v=5.0, p_target=1.05)),
    ]


def default_importer(total_exports: float, consumption: float = 400_000.0, eps_d: float = EPS_D) -> Importer:
    """Rest of world sized so that net imports equal total reference exports."""
    return Importer("rest_of_world", consumption, consumption - total_exports, eps_d)


def stylized_market() -> Market:
    ex = stylized_exporters()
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
