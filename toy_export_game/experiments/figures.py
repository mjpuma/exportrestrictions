"""Figures for :mod:`.run` (matplotlib, optional dependency)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


def _save(fig, d: Path, name: str):
    fig.tight_layout()
    fig.savefig(d / f"{name}.png", dpi=150)
    plt.close(fig)


def plot(kind: str, res, d: Path):
    fn = globals().get(f"_plot_{kind}")
    if fn is not None:
        fn(res, d)


def _plot_concepts(res, d):
    mixes = list(res)
    fig, axes = plt.subplots(1, len(mixes), figsize=(5 * len(mixes), 4.5), sharey=True, squeeze=False)
    for ax, mix in zip(axes[0], mixes):
        rows = res[mix]["rows"]
        labels = [r["label"] for r in rows]
        amp = [r["amplification"] for r in rows]
        ax.barh(labels, amp, color=["0.6" if r["label"] in ("B0", "B1", "B2") else "C0" for r in rows])
        ax.axvline(1.0, color="k", lw=0.8)
        ax.axvline(res[mix]["rows"][[r["label"] for r in rows].index("B2")]["amplification"], color="C3", ls="--",
                   lw=0.8, label="B2 insulation")
        ax.set_title(mix.replace("_", " "))
        ax.set_xlabel("amplification (p − 1)/(p_B0 − 1)")
        ax.invert_yaxis()
        ax.legend(loc="lower right", fontsize=8)
    _save(fig, d, "amplification_by_concept")


def _plot_type_mix(res, d):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for s in sorted({r["shock"] for r in res}):
        rr = [r for r in res if r["shock"] == s]
        if s > 0:
            ax.plot([r["n_strategic"] for r in rr], [r["strategic_part"] for r in rr], "o-", label=f"shock {s:g}")
    ax.set_xlabel("number of revenue-seeking players (of 4)")
    ax.set_ylabel("strategic part of amplification")
    ax.axhline(0, color="k", lw=0.6)
    ax.legend()
    _save(fig, d, "strategic_part_vs_type_mix")


def _plot_wr_sweep(res, d):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    w = [r["w_r"] for r in res]
    ax.plot(w, [r["pw_b2"] for r in res], "s--", label="B2 price-taking insulation")
    ax.plot(w, [r["pw_nash"] for r in res], "o-", label="Nash (shock)")
    ax.plot(w, [r["calm_nash_pw"] for r in res], "^:", label="Nash (no shock)")
    ax.set_xlabel("rent / revenue weight w_r (all exporters)")
    ax.set_ylabel("world price index")
    ax.legend()
    _save(fig, d, "world_price_vs_wr")


def _plot_amp_vs_n(res, d):
    types = sorted({r["type"] for r in res})
    fig, axes = plt.subplots(1, len(types), figsize=(5 * len(types), 4), sharey=True, squeeze=False)
    for ax, t in zip(axes[0], types):
        for c in dict.fromkeys(r["concept"] for r in res):
            rr = [r for r in res if r["type"] == t and r["concept"] == c]
            ax.plot([r["n"] for r in rr], [r["amplification"] for r in rr], "o-", label=c)
        ax.set_title(t.replace("_", " "))
        ax.set_xlabel("number of exporters N (common shock)")
        ax.set_ylabel("amplification")
        ax.legend(fontsize=8)
    _save(fig, d, "amplification_vs_n")


def _plot_amp_vs_lambda(res, d):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    lam = [x["lam"] for x in res["path"]]
    ax.semilogx(lam, [x["pw"] for x in res["path"]], label="logit QRE")
    for k, ls in (("pw_b0", ":"), ("pw_b2", "--"), ("pw_nash", "-.")):
        ax.axhline(res[k], ls=ls, color="k", lw=0.8, label=k.replace("pw_", ""))
    ax.set_xlabel("λ (normalised by payoff range)")
    ax.set_ylabel("expected world price")
    ax.legend()
    _save(fig, d, "world_price_vs_lambda")


def _plot_cascade_phase(res, d):
    th = sorted({r["theta_peer"] for r in res})
    sh = sorted({r["shock"] for r in res})
    Z = np.array([[next(r["cascade_share"] for r in res if r["theta_peer"] == a and r["shock"] == b) for a in th]
                  for b in sh])
    fig, ax = plt.subplots(figsize=(6, 4.5))
    im = ax.imshow(Z, origin="lower", aspect="auto", cmap="viridis", vmin=0, vmax=1)
    ax.set_xticks(range(len(th)), [f"{x:g}" for x in th])
    ax.set_yticks(range(len(sh)), [f"{x:g}" for x in sh])
    ax.set_xlabel("peer threshold θ_peer")
    ax.set_ylabel("shock to largest insulator")
    fig.colorbar(im, label="export share restricting")
    _save(fig, d, "cascade_phase_diagram")


def _plot_dynamics(res, d):
    fig, ax = plt.subplots(figsize=(7, 4))
    for k, v in res.items():
        ax.plot(v["pw"], label=k)
    ax.set_xlabel("step (24 per year)")
    ax.set_ylabel("world price index")
    ax.legend()
    _save(fig, d, "dynamic_price_paths")


def _plot_shock_tails(res, d):
    fig, ax = plt.subplots(figsize=(6, 4))
    for dist, v in res.items():
        for k, ls in (("b0", ":"), ("b2", "-")):
            x = np.sort(v[k])
            ax.plot(x, 1 - np.arange(1, x.size + 1) / x.size, ls=ls, label=f"{dist} {k.upper()}")
    ax.set_yscale("log")
    ax.set_xlabel("world price index")
    ax.set_ylabel("exceedance probability")
    ax.legend(fontsize=8)
    _save(fig, d, "price_exceedance")


def _plot_crisis_origin(res, d):
    """Focal player's restriction vs shock: Nash (payoff) vs Contagion (thresholds)."""
    types = sorted({r["type"] for r in res})
    origins = ("home", "abroad", "everywhere")
    concepts = (("Nash", "-"), ("Contagion", "--"))
    fig, axes = plt.subplots(len(types), len(origins), figsize=(10, 2.8 * len(types)),
                             sharex=True, sharey=True, squeeze=False)
    for i, typ in enumerate(types):
        for j, origin in enumerate(origins):
            ax = axes[i][j]
            for concept, ls in concepts:
                rows = [r for r in res if r["type"] == typ and r["origin"] == origin and r["concept"] == concept]
                rows = sorted(rows, key=lambda r: r["shock"])
                if not rows:
                    continue
                ax.plot([r["shock"] for r in rows], [r["player_delta"] for r in rows], ls, marker="o",
                        ms=4, label=concept)
            if i == 0:
                ax.set_title(origin)
            if j == 0:
                ax.set_ylabel(f"{typ.replace('_', ' ')}\nplayer Δ")
            if i == len(types) - 1:
                ax.set_xlabel("shock size")
            ax.set_ylim(-0.05, 1.05)
            ax.axhline(0, color="0.7", lw=0.6)
            if i == 0 and j == len(origins) - 1:
                ax.legend(fontsize=8, loc="upper left")
    _save(fig, d, "crisis_origin_player_delta")


def _plot_rivalry(res, d):
    """Nash mean restriction and world price vs rivalry weight w_m."""
    types = sorted({r["type"] for r in res})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), squeeze=False)
    ax_d, ax_p = axes[0]
    for typ in types:
        rows = [r for r in res if r["type"] == typ and r["origin"] == "one"]
        rows = sorted(rows, key=lambda r: r["w_m"])
        if not rows:
            continue
        label = typ.replace("_", " ")
        ax_d.plot([r["w_m"] for r in rows], [r["mean_delta"] for r in rows], "o-", label=label)
        ax_p.plot([r["w_m"] for r in rows], [r["pw_nash"] for r in rows], "o-", label=label)
        ax_p.plot([r["w_m"] for r in rows], [r["pw_b0"] for r in rows], ":", color="0.5", lw=0.8)
    ax_d.set_xlabel("rivalry weight $w_m$")
    ax_d.set_ylabel("mean Nash restriction Δ")
    ax_d.set_title("One exporter shocked")
    ax_d.legend(fontsize=8)
    ax_p.set_xlabel("rivalry weight $w_m$")
    ax_p.set_ylabel("world price index")
    ax_p.set_title("Nash price (dotted: B0)")
    ax_p.legend(fontsize=8)
    _save(fig, d, "rivalry_vs_wm")


def _plot_threshold_spread(res, d):
    """Mean cascade size vs common shock under shared vs dispersed thresholds."""
    fig, ax = plt.subplots(figsize=(6, 4))
    for sd in sorted({r["sd"] for r in res}):
        rows = sorted([r for r in res if r["sd"] == sd], key=lambda r: r["shock"])
        ax.plot([r["shock"] for r in rows], [r["mean_restricting"] for r in rows], "o-",
                label=f"sd = {sd:g}")
    ax.set_xlabel("common harvest shock")
    ax.set_ylabel("mean number restricting (of 8)")
    ax.set_title("Contagion with shared vs dispersed thresholds")
    ax.legend()
    _save(fig, d, "threshold_spread_cascade")
