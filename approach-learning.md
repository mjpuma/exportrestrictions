# Learning and adaptive dynamics

**Learning and adaptive dynamics** are **alternatives** that treat policy as **adjusted over rounds** within a crisis period rather than as a one-shot mutual best response. The toy implements three rules on the same welfare payoffs: **best-response dynamics** with inertia, **fictitious play**, and **Roth–Erev reinforcement learning**.

**Benchmark contrast:** Nash describes a **fixed point** of simultaneous optimization. Learning rules describe **paths** that may converge to Nash, cycle, or settle on noisy play that is not an equilibrium.

**In the Python toy:** `BestResponseDynamics`, `FictitiousPlay`, and `RothErev` in `toy_export_game/solvers/learning.py`. Rounds are **solver iterations** for the static stage game unless the same rules are plugged into `dynamics.py` (one round per Agrimate step). Experiments are **seeded** for Roth–Erev.

[← Back to overview](README.md#modeling-portfolio) · [Nash benchmark](approach-nash.md)

## Best-response dynamics

Let \(\Delta_i^{(r)}\) be exporter \(i\)'s restriction share after round \(r\). Simultaneous update with inertia \(\iota \in [0,1)\):

\[
\Delta_i^{(r+1)} = \iota\, \Delta_i^{(r)} + (1-\iota)\, \mathrm{BR}_i\big(\Delta_{-i}^{(r)}\big),
\]

<p align="center">
  <img src="docs/assets/intuition-learning.png" class="cs-intuition" alt="Intuition: restriction share moving toward best response over rounds with inertia." width="460">
</p>
<p align="center"><em>Intuition — one government’s restriction share crawls toward \(\mathrm{BR}\) when updates are damped by inertia \(\iota\) (illustrative \(\iota=0.5\)).</em></p>

where \(\mathrm{BR}_i\) is the continuous best response on the grid given others' shares and cleared \(p_w\). The solver flags convergence or **cycles**.

## Fictitious play

On the discrete grid, each government maintains counts \(n_i(k)\) of past plays of grid index \(k\) by others (empirical frequencies \(\hat\sigma_{-i}\)). Each round,

\[
a_i^{(r)} \in \arg\max_{k} \bar u_i\big(k, \hat\sigma_{-i}^{(r)}\big),
\]

and counts update. The reported mixed outcome is the **time-averaged** frequency profile (Brown 1951; Robinson 1951).

## Roth–Erev reinforcement

Each government holds **propensities** \(q_i(k)\) over grid actions. Action \(k\) is chosen with probability \(q_i(k) / \sum_{k'} q_i(k')\). After realized payoff \(\pi_i\) (shifted non-negative and scaled by the payoff range),

\[
q_i(k) \leftarrow (1-\phi)\, q_i(k) + \pi_i,
\]

with forgetting \(\phi\) and local experimentation \(\varepsilon\) (Roth and Erev 1995; Erev and Roth 1998). Play need not converge to Nash; **noise in learning** can raise world prices in headline runs.

<p align="center">
  <img src="docs/assets/panel-learning.png" class="cs-explainer" alt="Panel 8. Learning and adaptive dynamics." width="320">
</p>
<p align="center"><em>Panel 8 — Learning and adaptive dynamics. Iterated adjustment within a crisis period, not necessarily Nash at once.</em></p>