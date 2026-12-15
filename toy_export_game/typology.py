"""Behavior types and config-built players.

A player is a (name, type, size) triple. The type supplies the objective
weights, the instrument and whether the player acts; the size (production,
exports or consumption, elasticity) is per player. Per-player overrides of
type fields are allowed but recorded, so that a scenario remains readable
as a mix of types.

Type presets live in YAML (default: ``configs/types.yaml``, provisional
until the wheat policy typology is agreed).
"""

from __future__ import annotations

from dataclasses import replace
from importlib import resources
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import yaml

from .markets import Market
from .types import BehaviorType, ContagionParams, Crisis, Exporter, Importer, Weights

DEFAULT_TYPES = "default"


def load_types(source: str | Path | Mapping = DEFAULT_TYPES) -> dict[str, BehaviorType]:
    """Read type presets from the packaged default, a YAML path or a mapping."""
    if isinstance(source, Mapping):
        raw = source
    elif str(source) == DEFAULT_TYPES:
        raw = yaml.safe_load(resources.files("toy_export_game").joinpath("configs/types.yaml").read_text())
    else:
        raw = yaml.safe_load(Path(source).read_text())
    out: dict[str, BehaviorType] = {}
    for role, key in (("exporter", "exporters"), ("importer", "importers")):
        for name, spec in (raw.get(key) or {}).items():
            if name in out:
                raise ValueError(f"duplicate type name {name!r}")
            spec = dict(spec)
            w = Weights(**spec.pop("weights", {}))
            active = spec.pop("active", role == "exporter")
            crisis = spec.pop("crisis", None)
            contagion = spec.pop("contagion", None)
            out[name] = BehaviorType(name=name, role=role, weights=w, active=active,
                                     crisis=Crisis(**crisis) if crisis else None,
                                     contagion=ContagionParams(**contagion) if contagion else None, **spec)
    return out


def make_exporter(name: str, t: BehaviorType, production: float, exports: float, eps_d: float = 0.2,
                  **override: Any) -> Exporter:
    if t.role != "exporter":
        raise ValueError(f"{name}: type {t.name} is not an exporter type")
    w = replace(t.weights, **{k: v for k, v in override.items() if k in Weights.__dataclass_fields__})
    instrument = override.get("instrument", t.instrument)
    return Exporter(name, production, exports, eps_d, w, instrument, t.name, t.crisis, t.contagion)


def make_importer(name: str, t: BehaviorType, consumption: float, production: float, eps_d: float = 0.2) -> Importer:
    if t.role != "importer":
        raise ValueError(f"{name}: type {t.name} is not an importer type")
    return Importer(name, consumption, production, eps_d, t.name, t.active)


def build_market(cfg: Mapping, types: Mapping[str, BehaviorType] | None = None) -> Market:
    """Market from a scenario mapping.

    ``cfg`` keys: ``types`` (optional source for :func:`load_types`),
    ``action`` (default instrument for "share"-type players, default
    "share"), ``exporters`` (list of {name, type, production, exports,
    eps_d, override}) and ``importers`` (list of {name, type, consumption,
    production, eps_d}); an importer's ``production: auto`` makes total
    net imports equal total reference exports.
    """
    types = types or load_types(cfg.get("types", DEFAULT_TYPES))
    ex = []
    for p in cfg["exporters"]:
        t = _type(types, p["type"])
        ex.append(make_exporter(p["name"], t, p["production"], p["exports"], p.get("eps_d", 0.2),
                                **(p.get("override") or {})))
    total_x = sum(e.exports for e in ex)
    imps = cfg.get("importers") or [dict(name="rest_of_world", type="passive_importer", consumption=400_000.0,
                                         production="auto")]
    other_net = sum(i["consumption"] - i["production"] for i in imps if i["production"] != "auto")
    im = []
    for p in imps:
        prod = p["consumption"] - (total_x - other_net) if p["production"] == "auto" else p["production"]
        im.append(make_importer(p["name"], _type(types, p["type"]), p["consumption"], prod, p.get("eps_d", 0.2)))
    return Market(ex, im, cfg.get("action", "share"), cfg.get("t_max", 1.0))


def spread_thresholds(market: Market, sd: float, rng: np.random.Generator, theta_shock: float = 0.10,
                      theta_peer: float = 0.25) -> Market:
    """One draw of a market whose contagion thresholds vary within each type.

    Each exporter's thresholds are its type's values (or the given defaults)
    times independent exp(N(0, sd)) factors, so the type value is the median.
    Exporters of one type then do not switch on together merely because they
    share a number. Draws above 1 are set to 1; a type value above 1 ("never
    by this trigger") is kept as it is.
    """
    def draw(x):
        return x if x > 1 else min(1.0, float(x * np.exp(rng.normal(0.0, sd))))

    ex = []
    for e in market.exporters:
        c = e.contagion or ContagionParams()
        ex.append(replace(e, contagion=replace(
            c,
            theta_shock=draw(theta_shock if c.theta_shock is None else c.theta_shock),
            theta_peer=draw(theta_peer if c.theta_peer is None else c.theta_peer),
        )))
    return Market(ex, market.importers, market.action, market.t_max)


def type_mix(market: Market) -> dict[str, float]:
    """Reference export share held by each exporter type."""
    tot = market.Xbar.sum()
    mix: dict[str, float] = {}
    for e in market.exporters:
        mix[e.type_name or "untyped"] = mix.get(e.type_name or "untyped", 0.0) + e.exports / tot
    return mix


def _type(types: Mapping[str, BehaviorType], name: str) -> BehaviorType:
    try:
        return types[name]
    except KeyError:
        raise KeyError(f"unknown behavior type {name!r}; known: {sorted(types)}") from None
