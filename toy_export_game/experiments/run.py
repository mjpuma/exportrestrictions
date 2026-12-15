"""Run YAML-configured experiments; write ``results.json`` and figures.

Usage::

    python -m toy_export_game.experiments.run toy_export_game/experiments/configs/concepts.yaml
    python -m toy_export_game.experiments.run --all --out results

Every experiment is deterministic given the config's ``seed``.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np
import yaml

from ..dynamics import DynamicsConfig, StockTrigger, run as run_dynamic
from ..markets2 import TwoCommodityGame
from ..metrics import baselines, summarize
from ..payoffs import Game
from ..scenarios import stylized_market, stylized_two_commodity_market, typed_symmetric_market
from ..shocks import ShockSpec
from ..typology import spread_thresholds
from ..solvers import (
    BestResponseDynamics, Blended, Contagion, FictitiousPlay, GridNash, LevelK, LogitQRE, NoPolicy, OwnShockRule,
    PriceTakingInsulation, PureNash, RothErev,
)

CONFIG_DIR = Path(__file__).parent / "configs"

FACTORIES: dict[str, Callable[..., Any]] = {
    "B0": NoPolicy, "B1": OwnShockRule, "B2": PriceTakingInsulation, "Nash": PureNash, "GridNash": GridNash,
    "QRE": LogitQRE, "Level-1": lambda **k: LevelK(1, **k), "Level-2": lambda **k: LevelK(2, **k),
    "Level-3": lambda **k: LevelK(3, **k), "BRD": BestResponseDynamics, "FP": FictitiousPlay, "RL": RothErev,
    "Contagion": Contagion, "Blended": Blended,
}


def make_solvers(names, params=None):
    params = params or {}
    return {n: FACTORIES[n](**params.get(n, {})) for n in names}


def _shock(n, spec):
    s = np.zeros(n)
    for k, v in (spec or {}).items():
        s[int(k)] = v
    return s


def _market(p):
    if p.get("scenario", "stylized") == "stylized":
        return stylized_market(retype=p.get("retype"), action=p.get("action", "share"))
    return typed_symmetric_market(p["types"])


def _with_wr(market, wr):
    from ..markets import Market

    ex = [e.with_weights(w_r=wr) for e in market.exporters]
    return Market(ex, market.importers, market.action, market.t_max)


def _with_wm(market, wm):
    from ..markets import Market

    ex = [e.with_weights(w_m=wm) for e in market.exporters]
    return Market(ex, market.importers, market.action, market.t_max)


def concept_table(game, solvers, rng, with_unilateral=True):
    base = baselines(game, with_unilateral)
    rows = []
    for name, s in solvers.items():
        t = time.perf_counter()
        sol = s.solve(game, rng)
        r = summarize(game, sol, base)
        r["label"], r["seconds"] = name, time.perf_counter() - t
        rows.append(r)
    extra = dict(pw_b0=base.pw_b0, pw_b2=base.pw_b2, insulation_multiplier=base.insulation_multiplier,
                 behavioral_reinforcement=base.behavioral_reinforcement if with_unilateral else None)
    return rows, extra


# ---------------------------------------------------------------- experiments

def exp_concepts(p, rng):
    out = {}
    for mix_name, retype in (p.get("type_mixes") or {"default": None}).items():
        m = _market(dict(p, retype=retype))
        g = Game(m, _shock(m.n, p["shock"]), p.get("grid_size", 11))
        rows, extra = concept_table(g, make_solvers(p["concepts"], p.get("solver_params")), rng)
        out[mix_name] = dict(rows=rows, **extra)
    return out


def exp_type_mix(p, rng):
    out = []
    n = p["n"]
    for shock in p["shocks"]:
        for k in range(n + 1):
            types = [p["strategic_type"]] * k + [p["base_type"]] * (n - k)
            g = Game(typed_symmetric_market(types), _shock(n, {0: shock}) if p.get("shock_one") else shock)
            base = baselines(g, with_unilateral=False)
            r = summarize(g, PureNash().solve(g), base)
            out.append(dict(shock=shock, n_strategic=k, pw_b0=base.pw_b0, pw_b2=base.pw_b2, pw_nash=r["world_price"],
                            amplification=r["amplification"], strategic_part=r["strategic_part"],
                            insulation_part=r["insulation_part"]))
    return out


def exp_wr_sweep(p, rng):
    out = []
    for wr in p["w_r"]:
        m = _with_wr(_market(p), wr)
        g = Game(m, _shock(m.n, p["shock"]))
        base = baselines(g, with_unilateral=False)
        r = summarize(g, PureNash().solve(g), base)
        calm = PureNash().solve(Game(m, 0.0))
        out.append(dict(w_r=wr, pw_b2=base.pw_b2, pw_nash=r["world_price"], strategic_part=r["strategic_part"],
                        calm_nash_pw=calm.pw, calm_restrictors=int((calm.delta > 0.01).sum())))
    return out


def exp_amp_vs_n(p, rng):
    out = []
    for type_name in p["types"]:
        for n in p["n"]:
            g = Game(typed_symmetric_market([type_name] * n), p["common_shock"], p.get("grid_size", 6))
            rows, extra = concept_table(g, make_solvers(p["concepts"], p.get("solver_params")), rng, False)
            for r in rows:
                out.append(dict(type=type_name, n=n, concept=r["label"], amplification=r["amplification"],
                                world_price=r["world_price"], cascade_share=r["cascade_share"]))
    return out


def exp_amp_vs_lambda(p, rng):
    m = _market(p)
    g = Game(m, _shock(m.n, p["shock"]), p.get("grid_size", 11))
    base = baselines(g, with_unilateral=False)
    path = LogitQRE(lam=p["lam_max"], n_steps=p.get("n_steps", 60)).path(g)
    nash = PureNash().solve(g).pw
    return dict(pw_b0=base.pw_b0, pw_b2=base.pw_b2, pw_nash=nash,
                path=[dict(lam=x["lam"], pw=x["pw"], amplification=(x["pw"] - 1) / (base.pw_b0 - 1)) for x in path])


def exp_cascade_phase(p, rng):
    m = _market(p)
    res = []
    for th in p["theta_peer"]:
        for s in p["shock_size"]:
            g = Game(m, _shock(m.n, {p.get("shocked", 0): s}))
            b0 = NoPolicy().solve(g).pw
            sol = Contagion(theta_peer=th, delta_on=p["delta_on"], theta_shock=p["theta_shock"]).solve(g)
            r = summarize(g, sol, baselines(g, with_unilateral=False))
            res.append(dict(theta_peer=th, shock=s, cascade_share=r["cascade_share"], amplification=r["amplification"],
                            pw=sol.pw, pw_b0=b0))
    return res


def exp_share_vs_tax(p, rng):
    out = {}
    for action in ("share", "tax"):
        for wr in p["w_r"]:
            m = _with_wr(stylized_market(action=action), wr)
            g = Game(m, _shock(m.n, p["shock"]), p.get("grid_size", 11))
            rows, extra = concept_table(g, make_solvers(p["concepts"], p.get("solver_params")), rng, False)
            out[f"{action}_wr{wr:g}"] = [dict(concept=r["label"], world_price=r["world_price"],
                                              amplification=r["amplification"]) for r in rows]
    return out


def exp_grid_refinement(p, rng):
    out = []
    for wr in p["w_r"]:
        m = _with_wr(_market(p), wr)
        cont = PureNash().solve(Game(m, _shock(m.n, p["shock"])))
        for K in p["grid_sizes"]:
            g = Game(m, _shock(m.n, p["shock"]), K)
            sol = GridNash().solve(g)
            out.append(dict(w_r=wr, K=K, pw_grid=sol.pw, pw_continuous=cont.pw,
                            restrictors_grid=int((sol.delta > 0.01).sum()),
                            restrictors_cont=int((cont.delta > 0.01).sum()),
                            n_equilibria=len(sol.info.get("equilibria", []))))
    return out


def exp_two_commodity(p, rng):
    out = []
    for xi in p["xi"]:
        m = stylized_two_commodity_market(xi)
        s = np.zeros(m.n)
        s[0] = p["wheat_shock"]
        g = TwoCommodityGame(m, s)
        for name, solver in make_solvers(p["concepts"]).items():
            sol = solver.solve(g, rng)
            pw = g.world_prices(sol.delta[None, :])[0]
            out.append(dict(xi=xi, concept=name, wheat=pw[0], maize=pw[1],
                            maize_restrictors=int((sol.delta[m.N:] > 0.01).sum()),
                            delta=dict(zip(m.names, map(float, sol.delta)))))
    return out


def exp_dynamics(p, rng):
    m = _market(p)
    cfg = DynamicsConfig(years=p["years"], harvest_step=p["harvest_step"], carryover=p["carryover"])
    shocks = np.zeros((cfg.years, m.n))
    shocks[0, p.get("shocked", 0)] = p["shock"]
    pols = {"B0": NoPolicy(), "B2": PriceTakingInsulation(), "Stock trigger": StockTrigger(**p.get("trigger", {}))}
    out = {}
    for k, pol in pols.items():
        r = run_dynamic(m, pol, shocks, cfg, rng)
        out[k] = dict(pw=r.pw.tolist(), conservation_error=r.conservation_error,
                      delta=r.delta.tolist(), names=list(r.names))
    return out


def exp_crisis_origin(p, rng):
    """Who restricts when the shortfall starts at home, abroad or everywhere, under every concept."""
    out = []
    i = p["player"]
    for type_name in p["types"]:
        m = _market(dict(p, retype={p["player_name"]: type_name}))
        for origin in ("home", "abroad", "everywhere"):
            for s in p["shocks"]:
                home = np.arange(m.n) == i
                shock = np.where({"home": home, "abroad": ~home, "everywhere": np.ones(m.n, bool)}[origin], s, 0.0)
                g = Game(m, shock, p.get("grid_size", 11))
                rows, _ = concept_table(g, make_solvers(p["concepts"], p.get("solver_params")), rng, False)
                for r in rows:
                    out.append(dict(type=type_name, origin=origin, shock=s, concept=r["label"],
                                    player_delta=list(r["delta"].values())[i], delta=r["delta"],
                                    world_price=r["world_price"], amplification=r["amplification"],
                                    converged=r["converged"]))
    return out


def exp_rivalry(p, rng):
    out = []
    for type_name in p["types"]:
        for wm in p["w_m"]:
            m = _with_wm(typed_symmetric_market([type_name] * p["n"]), wm)
            for origin, shock in (("one", _shock(p["n"], {0: p["shock"]})), ("all", p["shock"])):
                g = Game(m, shock)
                base = baselines(g, with_unilateral=False)
                sol = PureNash().solve(g)
                r = summarize(g, sol, base)
                out.append(dict(type=type_name, w_m=wm, origin=origin, pw_b0=base.pw_b0, pw_b2=base.pw_b2,
                                pw_nash=r["world_price"], mean_delta=float(sol.delta.mean()),
                                n_equilibria=r["n_equilibria"], converged=r["converged"]))
    return out


def exp_threshold_spread(p, rng):
    """Contagion when exporters of one type have the same or slightly different thresholds."""
    out = []
    m = typed_symmetric_market([p["type"]] * p["n"])
    for sd in p["sd"]:
        for s in p["shocks"]:
            sizes, prices = [], []
            for _ in range(p["n_draws"] if sd > 0 else 1):
                g = Game(spread_thresholds(m, sd, rng, p["theta_shock"], p["theta_peer"]), s)
                sol = Contagion(delta_on=p["delta_on"]).solve(g)
                sizes.append(int((sol.delta > 0.01).sum()))
                prices.append(sol.pw)
            out.append(dict(sd=sd, shock=s, mean_restricting=float(np.mean(sizes)),
                            share_none=float(np.mean(np.array(sizes) == 0)),
                            share_all=float(np.mean(np.array(sizes) == m.n)), mean_pw=float(np.mean(prices))))
    return out


def exp_shock_tails(p, rng):
    m = _market(p)
    out = {}
    for dist in p["dists"]:
        spec = ShockSpec(dist=dist, mean=p["mean"], sd=p["sd"], df=p.get("df", 3), rho=p.get("rho", 0))
        draws = spec.draw(m.n, p["n_draws"], rng)
        b0, b2 = [], []
        for s in draws:
            g = Game(m, s)
            b0.append(NoPolicy().solve(g).pw)
            b2.append(PriceTakingInsulation().solve(g).pw)
        b0, b2 = np.array(b0), np.array(b2)
        q = [0.5, 0.9, 0.99]
        out[dist] = dict(b0_quantiles=dict(zip(map(str, q), np.quantile(b0, q).tolist())),
                         b2_quantiles=dict(zip(map(str, q), np.quantile(b2, q).tolist())),
                         b0=b0.tolist(), b2=b2.tolist())
    return out


EXPERIMENTS = {
    "concepts": exp_concepts, "type_mix": exp_type_mix, "wr_sweep": exp_wr_sweep, "amp_vs_n": exp_amp_vs_n,
    "amp_vs_lambda": exp_amp_vs_lambda, "cascade_phase": exp_cascade_phase, "share_vs_tax": exp_share_vs_tax,
    "grid_refinement": exp_grid_refinement, "two_commodity": exp_two_commodity, "dynamics": exp_dynamics,
    "shock_tails": exp_shock_tails, "crisis_origin": exp_crisis_origin, "rivalry": exp_rivalry,
    "threshold_spread": exp_threshold_spread,
}


def run_config(path: Path, out_dir: Path) -> dict:
    cfg = yaml.safe_load(Path(path).read_text())
    rng = np.random.default_rng(cfg.get("seed", 0))
    t = time.perf_counter()
    res = EXPERIMENTS[cfg["experiment"]](cfg.get("params", {}), rng)
    d = out_dir / cfg["name"]
    d.mkdir(parents=True, exist_ok=True)
    payload = dict(config=cfg, seconds=time.perf_counter() - t, results=res)
    (d / "results.json").write_text(json.dumps(payload, indent=1, default=_jsonable))
    try:
        from . import figures

        figures.plot(cfg["experiment"], res, d)
    except ImportError as e:  # matplotlib is optional
        print(f"figures skipped: {e}")
    return payload


def _jsonable(x):
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.bool_,)):
        return bool(x)
    raise TypeError(type(x))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("configs", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    paths = sorted(CONFIG_DIR.glob("*.yaml")) if a.all else [Path(c) for c in a.configs]
    for pth in paths:
        r = run_config(pth, Path(a.out))
        print(f"{pth.name}: {r['seconds']:.1f} s")


if __name__ == "__main__":
    main()
