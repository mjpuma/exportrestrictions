# Threshold contagion (imitation spillovers)

**Threshold contagion** is an **alternative** that replaces payoff maximization with **trigger rules**: governments restrict when a shock is large enough, when enough **peers** already restrict, or optionally when the domestic price crosses a level. It stylizes **imitation** and spillovers (Granovetter 1978; Giordani, Rocha, and Ruta 2016), not [Nash](approach-nash.md) best responses.

**Benchmark contrast:** Nash asks what is optimal given payoffs. Contagion asks what happens when policy **escalates** once thresholds are met. Headline amplification follows assumed ban depth \(\Delta^{\mathrm{on}}\) and thresholds **by construction**.

**In the Python toy:** `Contagion` and `Blended` in `toy_export_game/solvers/contagion.py`. The blended rule mixes contagion with best-response weight \(\omega\): \(\Delta_i = (1-\omega_i)\Delta_i^{\mathrm{contagion}} + \omega_i \mathrm{BR}_i(\Delta_{-i})\).

[← Back to overview](README.md#modeling-portfolio) · [Nash benchmark](approach-nash.md)

## Threshold update (monotone escalation)

Let \(s_i\) be exporter \(i\)'s harvest shock and \(\delta_i^{(r)}\) its restriction share after round \(r\). Export weights \(w_j\) define the **peer share** of others restricting:

\[
\mathrm{peer}^{(r)}_i = \frac{\sum_{j \neq i} w_j \mathbf{1}\{\delta_j^{(r)} > \delta_{\min}\}}{\sum_{j \neq i} w_j}.
\]

<p align="center">
  <img src="docs/assets/intuition-contagion.png" class="cs-intuition" alt="Intuition: count of restricting exporters stepping up as contagion rounds proceed." width="460">
</p>
<p align="center"><em>Intuition — monotone cascade: once peer share crosses \(\theta_{\mathrm{peer}}\) (or own shock fires), more exporters lock on at \(\Delta^{\mathrm{on}}\) (equal-weight sketch).</em></p>

Agent \(i\) **turns on** restriction at intensity \(\Delta^{\mathrm{on}}\) when any trigger holds:

- own shock: \(s_i \geq \theta_s\);
- peer spillover: \(\mathrm{peer}^{(r)}_i \geq \theta_{\mathrm{peer}}\);
- optional domestic price: \(p_i^{(r)} \geq \theta_p\).

**Thresholds by type.** \(\theta_s\), \(\theta_{\mathrm{peer}}\) and \(\Delta^{\mathrm{on}}\) can be set per behavior type (`contagion:` in `configs/types.yaml`); the solver's values apply otherwise. `spread_thresholds` draws slightly different thresholds for each exporter around its type's value, so that exporters of one type do not switch on together only because they share a number. Run it many times and report the distribution (`threshold_spread.yaml`).

Once on, restriction does not turn off within the episode (\(\delta_i^{(r+1)} = \max(\delta_i^{(r)}, \Delta^{\mathrm{on}}\) when triggered). Iteration is **monotone** and terminates at a cascade size reported as a metric, not a welfare optimum.

## Blended reactive–strategic rule

\[
\Delta_i = (1-\omega_i)\, \Delta_i^{\mathrm{contagion}} + \omega_i\, \mathrm{BR}_i(\Delta_{-i}),
\]

iterated with damping to a fixed point (\(\omega=0\) pure contagion, \(\omega=1\) best-response dynamics).

<p align="center">
  <img src="docs/assets/panel-contagion.png" class="cs-explainer" alt="Panel 9. Threshold contagion (imitation spillovers)." width="320">
</p>
<p align="center"><em>Panel 9 — Threshold contagion (imitation spillovers). Restrict when peers or shock cross thresholds — not a welfare optimum.</em></p>