# Logit quantal response equilibrium (QRE)

**Logit QRE** is an **alternative** to pure Nash in the modeling portfolio: players still care about payoffs, but they **randomize** with probabilities that tilt toward higher-payoff actions. The precision parameter \(\lambda\) controls how close the distribution is to a sharp best response. At \(\lambda \to 0\) play is nearly uniform; as \(\lambda\) grows, the principal branch approaches a Nash equilibrium of the **discretized** game on the restriction grid.

**Benchmark contrast:** Nash requires **exact** best responses. QRE allows **noise** and is often used when laboratory or field behavior is smoother than deterministic equilibrium.

**In the Python toy:** `LogitQRE` in `toy_export_game/solvers/qre.py` solves the fixed point by **homotopy continuation** in \(\lambda\) (warm-started damped iteration). The runner reports world price and amplification along the \(\lambda\) path and at the headline \(\lambda\) in config.

[← Back to overview](README.md#modeling-portfolio) · [Nash benchmark](approach-nash.md)

## Fixed-point system on the grid

On the game's grid, exporter \(i\) assigns probability \(\sigma_i(k)\) to grid point \(k\) (restriction share). Let \(\bar u_i(k, \sigma_{-i})\) be the expected payoff to \(i\) from that share against opponents' mixtures. With payoff scale \(S\) (the largest payoff range across agents, so \(\lambda\) is dimensionless),

\[
\sigma_i(k) = \frac{\exp\big(\lambda\, \bar u_i(k, \sigma_{-i}) / S\big)}
{\sum_{k'} \exp\big(\lambda\, \bar u_i(k', \sigma_{-i}) / S\big)}.
\]

<p align="center">
  <img src="docs/assets/intuition-qre-softmax.png" class="cs-intuition" alt="Intuition: logit probability of the higher-payoff action versus lambda and versus payoff gap." width="520">
</p>
<p align="center"><em>Intuition — logit softmax for two actions (higher vs lower payoff). Left: as \(\lambda\) rises with scale \(S\) fixed, play moves from 50/50 toward the best response. Right: at fixed \(\lambda\), a larger payoff gap \(\Delta u\) tilts the same curve (payoffs enter as \(\bar u_i/S\) in the formula above).</em></p>

Profile \(\sigma\) is a **logit QRE** if the display above holds for every exporter \(i\) and every grid action \(k\) in the support. The toy increases \(\lambda\) along a geometric path from near zero and solves the fixed point at each step (McKelvey and Palfrey 1995; simple continuation, not Turocy's predictor–corrector).

**2×2 intuition (Governments A and B).** With two actions, logit probabilities are a softmax: the higher-payoff action gets more weight, but the lower-payoff action still receives positive probability when \(\lambda\) is finite. That can **restrict exports** even when a pure best response would stay open—raising world price through **noise**, not only through strategic reasoning (see [toy results](RESULTS.md)).

<p align="center">
  <img src="docs/assets/panel-qre.png" class="cs-explainer" alt="Panel 6. Logit QRE (quantal response)." width="320">
</p>
<p align="center"><em>Panel 6 — Logit QRE (quantal response). Probabilities tilt toward higher payoffs; \(\lambda\) pins how sharp best response is.</em></p>