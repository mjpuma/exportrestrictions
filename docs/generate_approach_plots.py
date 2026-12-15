#!/usr/bin/env python3
"""Simple intuition plots for approach-*.md (run before mkdocs build)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)

STYLE = {
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.alpha": 0.35,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
}


def _save(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    path = OUT / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path.name)


def logit_two(u_hi: float, u_lo: float, lam: float, scale: float) -> float:
    z_hi = lam * (u_hi / scale)
    z_lo = lam * (u_lo / scale)
    z = np.array([z_hi, z_lo])
    z -= z.max()
    p = np.exp(z)
    return float(p[0] / p.sum())


def plot_nash_pure() -> None:
    """2×2 payoffs (u1, u2); highlight mutual best response at (Open, Open)."""
    plt.rcParams.update(STYLE)
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    rows, cols = ["Restrict", "Open"], ["Restrict", "Open"]
    payoffs = np.array([[(3, 3), (2, 4)], [(4, 2), (3, 3)]], dtype=object)
    for i in range(2):
        for j in range(2):
            u1, u2 = payoffs[i, j]
            face = "#fff3cd" if (i, j) == (1, 1) else "#f8f9fa"
            ax.add_patch(plt.Rectangle((j, 1 - i), 1, 1, facecolor=face, edgecolor="#333", lw=1.2))
            ax.text(j + 0.5, 1 - i + 0.62, f"({u1}, {u2})", ha="center", va="center", fontsize=11)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_xticks([0.5, 1.5], labels=cols)
    ax.set_yticks([0.5, 1.5], labels=rows[::-1])
    ax.set_xlabel("Government B")
    ax.set_ylabel("Government A")
    ax.set_title("Pure Nash: mutual best response (shaded)")
    _save(fig, "intuition-nash-pure.png")


def plot_nash_mixed() -> None:
    """Indifference: expected payoffs equal where mixed strategy mixes."""
    plt.rcParams.update(STYLE)
    # Stylized 2×2: Government A mixes on R/O when B mixes with q.
    u_rr, u_ro, u_or, u_oo = 3.0, 1.0, 4.0, 2.0
    q = np.linspace(0, 1, 200)
    e_r = q * u_rr + (1 - q) * u_ro
    e_o = q * u_or + (1 - q) * u_oo
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.plot(q, e_r, label=r"$\mathbb{E}[u_A \mid R]$", color="#1f4e79", lw=2)
    ax.plot(q, e_o, label=r"$\mathbb{E}[u_A \mid O]$", color="#c45c26", lw=2)
    cross = np.argmin(np.abs(e_r - e_o))
    ax.axvline(q[cross], color="#666", ls="--", lw=1, alpha=0.8)
    ax.text(q[cross] + 0.03, (e_r[cross] + e_o[cross]) / 2, r"$q^*$", fontsize=10)
    ax.set_xlabel(r"Government B mix $q$ on Restrict")
    ax.set_ylabel("Government A expected payoff")
    ax.set_title("Mixed Nash: indifference where curves cross")
    ax.legend(loc="best", frameon=False)
    _save(fig, "intuition-nash-mixed.png")


def plot_qre_softmax() -> None:
    """σ on higher-payoff action vs λ; second panel vs payoff gap at fixed λ."""
    plt.rcParams.update(STYLE)
    u_lo = 0.0
    u_hi_base = 1.0
    scale = 1.0
    lams = np.concatenate(([0.0], np.logspace(-1, 2.5, 120)))
    sigma = [logit_two(u_hi_base, u_lo, lam, scale) for lam in lams]

    gaps = np.linspace(0, 2.0, 100)
    lam_fix = 5.0
    sigma_gap = [logit_two(g, 0.0, lam_fix, scale) for g in gaps]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.2))
    ax1.plot(lams, sigma, color="#1f4e79", lw=2)
    ax1.axhline(0.5, color="#999", ls=":", lw=1)
    ax1.set_xscale("symlog", linthresh=0.05)
    ax1.set_xlabel(r"Precision $\lambda$ (payoffs scaled by $S=1$)")
    ax1.set_ylabel(r"$\sigma(\text{higher payoff action})$")
    ax1.set_ylim(-0.02, 1.02)
    ax1.set_title(r"Logit: $\lambda \to 0$ uniform, large $\lambda$ → best response")

    ax2.plot(gaps, sigma_gap, color="#c45c26", lw=2)
    ax2.axhline(0.5, color="#999", ls=":", lw=1)
    ax2.set_xlabel(r"Payoff gap $\Delta u$ (with $\lambda=5$, $S=1$)")
    ax2.set_ylabel(r"$\sigma(\text{higher payoff action})$")
    ax2.set_ylim(-0.02, 1.02)
    ax2.set_title("Larger gap → sharper softmax")
    _save(fig, "intuition-qre-softmax.png")


def plot_levelk() -> None:
    """Stylized restriction share rising with cognitive depth (illustrative)."""
    plt.rcParams.update(STYLE)
    levels = np.arange(0, 5)
    # Illustrative BR chain: all start at 0, best-respond to uniform belief → climb toward NE.
    delta = np.array([0.0, 0.15, 0.28, 0.36, 0.39])
    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    ax.step(levels, delta, where="mid", color="#1f4e79", lw=2)
    ax.scatter(levels, delta, c="#1f4e79", s=40, zorder=3)
    for lv, d in zip(levels, delta):
        ax.text(lv, d + 0.03, f"L{lv}", ha="center", fontsize=9)
    ax.set_xlabel("Cognitive level $m$")
    ax.set_ylabel(r"Restriction share $\Delta$ (illustrative)")
    ax.set_title("Level-k: each step best-responds to level $m-1$")
    ax.set_xticks(levels)
    ax.set_ylim(0, 0.5)
    _save(fig, "intuition-levelk.png")


def plot_learning() -> None:
    """Inertial best-response dynamics approaching a fixed point."""
    plt.rcParams.update(STYLE)
    inertia = 0.5
    br = 0.42
    d = 0.05
    rounds = np.arange(0, 12)
    path = [d]
    for _ in range(len(rounds) - 1):
        d = inertia * d + (1 - inertia) * br
        path.append(d)
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.plot(rounds, path, "o-", color="#1f4e79", lw=2, markersize=5)
    ax.axhline(br, color="#c45c26", ls="--", lw=1.5, label=r"Best response $\mathrm{BR}$")
    ax.set_xlabel("Round $r$")
    ax.set_ylabel(r"Restriction share $\Delta^{(r)}$")
    ax.set_title(r"Best-response dynamics with inertia $\iota=0.5$")
    ax.legend(frameon=False, loc="lower right")
    _save(fig, "intuition-learning.png")


def plot_contagion() -> None:
    """Share of exporters restricting as peers cross threshold (toy 4-player sketch)."""
    plt.rcParams.update(STYLE)
    theta_peer = 0.25
    n = 4
    restricting = [0]
    # One shock trigger, then peer contagion in export-weighted share.
    state = [False] * n
    state[0] = True  # own shock
    for _ in range(6):
        k = sum(state)
        if k < n:
            # next largest exporter switches when peer share >= theta
            peer_share = k / n  # equal weights
            if peer_share >= theta_peer or k == 1:
                state[k] = True
        restricting.append(sum(state))
    rounds = np.arange(len(restricting))
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.step(rounds, restricting, where="post", color="#1f4e79", lw=2)
    ax.axhline(n * theta_peer, color="#999", ls=":", lw=1)
    ax.text(0.1, n * theta_peer + 0.15, r"$\theta_{\mathrm{peer}}$ (equal weights)", fontsize=9, color="#666")
    ax.set_xlabel("Contagion round $r$")
    ax.set_ylabel("Number restricting (of 4)")
    ax.set_title("Threshold cascade (monotone, illustrative)")
    ax.set_ylim(0, n + 0.5)
    ax.set_yticks(range(n + 1))
    _save(fig, "intuition-contagion.png")


def main() -> None:
    plot_nash_pure()
    plot_nash_mixed()
    plot_qre_softmax()
    plot_levelk()
    plot_learning()
    plot_contagion()


if __name__ == "__main__":
    main()