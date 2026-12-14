"""Global sensitivity: Morris screening (Morris 1991), then Sobol indices
(Saltelli et al. 2010) on the screened parameters, via SALib (Herman and
Usher 2017).

Outputs per sample: amplification under B2 insulation, Nash, logit QRE and
threshold contagion, and the strategic part (Nash minus B2). Parameters are
scenario-level multipliers on the stylized market, so each sample keeps the
type structure and changes its intensity.

Usage::

    python -m toy_export_game.experiments.sensitivity --out results/sensitivity --morris-r 10 --sobol-n 64
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from ..markets import Market
from ..metrics import baselines, summarize
from ..payoffs import Game
from ..scenarios import default_importer, stylized_exporters
from ..solvers import Contagion, LogitQRE, PureNash

PARAMS = {
    "eps_scale": (0.5, 2.0),
    "eps_importer": (0.1, 0.5),
    "shock": (0.05, 0.45),
    "w_v_scale": (0.25, 4.0),
    "p_target_shift": (-0.05, 0.15),
    "w_r_largest": (0.0, 1.2),
    "log10_lambda": (1.0, 3.0),
    "delta_on": (0.1, 1.0),
    "theta_peer": (0.05, 0.6),
}
OUTPUTS = ("amp_b2", "amp_nash", "strategic_part", "amp_qre", "amp_contagion")


def build_game(x: dict) -> Game:
    ex = []
    for k, e in enumerate(stylized_exporters()):
        w = replace(e.weights, w_v=e.weights.w_v * x["w_v_scale"], p_target=e.weights.p_target + x["p_target_shift"],
                    w_r=x["w_r_largest"] if k == 0 else e.weights.w_r)
        ex.append(replace(e, eps_d=e.eps_d * x["eps_scale"], weights=w))
    imp = default_importer(sum(e.exports for e in ex), eps_d=x["eps_importer"])
    return Game(Market(ex, imp), [x["shock"], 0, 0, 0], grid_size=7)


def evaluate(x: dict) -> np.ndarray:
    g = build_game(x)
    base = baselines(g, with_unilateral=False)
    nash = summarize(g, PureNash().solve(g), base)
    qre = summarize(g, LogitQRE(lam=10 ** x["log10_lambda"]).solve(g), base)
    con = summarize(g, Contagion(theta_peer=x["theta_peer"], delta_on=x["delta_on"]).solve(g), base)
    amp_b2 = nash["insulation_part"] + 1.0
    return np.array([amp_b2, nash["amplification"], nash["strategic_part"], qre["amplification"],
                     con["amplification"]])


def problem(names):
    return dict(num_vars=len(names), names=list(names), bounds=[list(PARAMS[n]) for n in names])


def run_morris(r: int, seed: int):
    from SALib.analyze import morris as ma
    from SALib.sample import morris as ms

    prob = problem(PARAMS)
    X = ms.sample(prob, r, num_levels=4, seed=seed)
    Y = np.array([evaluate(dict(zip(PARAMS, row))) for row in X])
    res = {}
    for j, o in enumerate(OUTPUTS):
        a = ma.analyze(prob, X, Y[:, j], num_levels=4, seed=seed)
        res[o] = {n: dict(mu_star=float(a["mu_star"][i]), sigma=float(a["sigma"][i])) for i, n in enumerate(PARAMS)}
    return res, X, Y


def screen(morris: dict, k: int) -> list[str]:
    """Top-k parameters by the largest normalised μ* across outputs."""
    score = {n: 0.0 for n in PARAMS}
    for o in OUTPUTS:
        m = max(v["mu_star"] for v in morris[o].values()) or 1.0
        for n, v in morris[o].items():
            score[n] = max(score[n], v["mu_star"] / m)
    return sorted(score, key=score.get, reverse=True)[:k]


def run_sobol(names, n: int, seed: int):
    from SALib.analyze import sobol as sa
    from SALib.sample import sobol as ss

    prob = problem(names)
    X = ss.sample(prob, n, calc_second_order=False, seed=seed)
    mid = {p: 0.5 * sum(b) for p, b in PARAMS.items()}
    Y = np.array([evaluate(mid | dict(zip(names, row))) for row in X])
    res = {}
    for j, o in enumerate(OUTPUTS):
        a = sa.analyze(prob, Y[:, j], calc_second_order=False, seed=seed)
        res[o] = {nm: dict(S1=float(a["S1"][i]), S1_conf=float(a["S1_conf"][i]), ST=float(a["ST"][i]),
                           ST_conf=float(a["ST_conf"][i])) for i, nm in enumerate(names)}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/sensitivity")
    ap.add_argument("--morris-r", type=int, default=10)
    ap.add_argument("--sobol-n", type=int, default=64)
    ap.add_argument("--top", type=int, default=4)
    ap.add_argument("--seed", type=int, default=20261214)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    morris, X, Y = run_morris(a.morris_r, a.seed)
    top = screen(morris, a.top)
    sobol = run_sobol(top, a.sobol_n, a.seed)
    (out / "results.json").write_text(json.dumps(dict(params=PARAMS, outputs=OUTPUTS, morris=morris, screened=top,
                                                      sobol=sobol, morris_samples=X.tolist(),
                                                      morris_outputs=Y.tolist()), indent=1))
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, len(OUTPUTS), figsize=(4 * len(OUTPUTS), 4), sharey=True)
        for ax, o in zip(axes, OUTPUTS):
            names = list(PARAMS)
            ax.barh(names, [morris[o][n]["mu_star"] for n in names])
            ax.set_title(o)
            ax.set_xlabel("Morris μ*")
        fig.tight_layout()
        fig.savefig(out / "morris_mu_star.png", dpi=150)
    except ImportError:
        pass
    print("screened:", top)


if __name__ == "__main__":
    main()
