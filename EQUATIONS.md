# Model equations

Notation follows Agrimate where possible: \(i\) exporters, \(R\) rest-of-world importer, \(g\) crops, prices as indices, quantities in 1000 t per period. The implemented code uses export shares \(\Delta\) as Agrimate does; taxes are reported via equivalence mappings in `markets.py` and `policies.py`.

## One-commodity market

Exporter \(i\) has realised production \(Q_i = \bar Q_i (1 - s_i)\), with shock \(s_i \in [0, 1)\). Optional stock release \(Z_i\) adds to supply.

Domestic demand (constant elasticity by default):

\[
D_i(p) = A_i p^{-\varepsilon_i}
\]

An ad valorem export tax \(t_i \ge 0\) separates domestic and world prices, \(p_i = p_w / (1 + t_i)\). Exports are

\[
X_i(p_w, t_i) = \max\{0,\, Q_i + Z_i - D_i(p_w/(1 + t_i))\}.
\]

A ban is \(X_i = 0\) with autarky price \(p_i^A\) solving \(D_i(p_i^A) = Q_i + Z_i\).

Rest-of-world net import demand:

\[
M(p_w) = A_R p_w^{-\varepsilon_R} - Q_R.
\]

World-price clearing:

\[
\sum_i X_i(p_w, t_i) = M(p_w).
\]

Reference prices are normalized so \(p_w = p_i = 1\) with no shock and no policy.

## Government objective

Welfare changes are measured against the no-shock, no-policy reference (\(p = 1\)):

\[
\Delta CS_i = -\int_1^{p_i} D_i(q)\,dq,\quad
\Delta PS_i = Q_i (p_i - 1),\quad
Rev_i = t_i p_i X_i = (p_w - p_i) X_i,
\]

\[
W_i(t) = w_C \Delta CS_i + w_P \Delta PS_i + w_R Rev_i - w_V \Phi(p_i) - w_M L_i,
\]

with \(\Phi\) a penalty on the domestic price above a target.

**Rivalry cost.** \(L_i\) is the value of the sales withheld, weighted by how open rivals still are:

\[
L_i = p_w (F_i - X_i)\, O_{-i}, \qquad O_{-i} = \frac{\sum_{j \neq i} X_j}{\sum_{j \neq i} F_j},
\]

with \(F_i\) the exports \(i\) would make without a restriction. It is zero by default (\(w_M = 0\)). It makes it costly to restrict alone, and the cost fades as rivals restrict too, so it discourages moving first but not following. Price-taking insulation (B2) sets \(O_{-i} = 1\), because in B2 no government reasons about the others.

**Crisis regime.** A type can carry a second pair \((w_V, \bar p)\) that replaces the normal one once the government's own supply shortfall \(s_i\) reaches a threshold. The switch depends on \(s_i\) only, so a shortfall at home and the same world price caused abroad can meet different responses.

Importer welfare \(W_R = \Delta CS_R + \Delta PS_R\) is reported, not optimized.

## Outputs and amplification

Price amplification (key metric):

\[
\mathcal{A} = \frac{p_w^{c} - 1}{p_w^{B} - 1},
\]

where \(c\) is a solution concept and \(B\) a baseline. The decomposition reports \((B2 - B0)\) as the insulation part and \((c - B2)\) as the strategic-interaction part.

## Two substitutable commodities

Cross-crop demand mirrors Agrimate Gate 1:

\[
D_i^g(p^g, p^h) = A_i^g (p^g)^{-\varepsilon^g} (p^h)^{\eta_{gh}},\quad
\eta_{gh} = \xi \rho_{gh} \varepsilon^g,
\]

with \(\xi \in \{0, 0.3, 0.6\}\) as in the host design. At \(\xi = 0\) the commodities separate exactly.

## Repeated game and stocks

In the dynamic layer (`dynamics.py`), 24 steps per year carry stocks with release rule \(Z_{i,\tau} = \kappa S_{i,\tau}\) and conservation

\[
S_{i,\tau+1} = S_{i,\tau} + H_{i,\tau} - D_{i,\tau} - X_{i,\tau}.
\]

The stage game is replayed each step on the current state.

## Solution concepts (interface)

All solvers read a common payoff tensor or call `payoff(profile)`. The website **modeling portfolio** develops each approach with equations and cartoons:

- [Nash benchmark](approach-nash.md) · [Logit QRE](approach-qre.md) · [Level-k](approach-levelk.md) · [Learning](approach-learning.md) · [Contagion](approach-contagion.md)

1. **Baselines:** B0 (no policy), B1 (own-shock rule), B2 (price-taking insulation).
2. **Pure and mixed Nash** on a grid or continuous best responses (benchmark).
3. **Logit QRE** with homotopy in \(\lambda\).
4. **Level-\(k\)** best responses.
5. **Learning:** best-response dynamics, fictitious play, Roth–Erev reinforcement.
6. **Contagion** and a blend with best responses.

See `proposal.md` §b.5 and `README.md` for defaults and experiment configs.