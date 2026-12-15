# Level-k reasoning

**Level-k** is an **alternative** that models **limited strategic depth**: each government best-responds to the belief that everyone else plays one cognitive step below. Level 0 is a non-strategic anchor; higher levels nest best responses without requiring full mutual Nash reasoning.

**Benchmark contrast:** Nash assumes everyone simultaneously best-responds to everyone else's **equilibrium** play. Level-k builds play from a transparent anchor (no policy or uniform grid play) and stops at a fixed depth \(k\).

**In the Python toy:** `LevelK` in `toy_export_game/solvers/levelk.py` returns the profile where **every** agent is level \(k\), with `level0` either `no_policy` (\(\Delta=0\)) or `uniform` on the grid. The Poisson cognitive hierarchy (Camerer, Ho, and Chong 2004) is noted in docs as a proposed extension, not implemented.

[← Back to overview](README.md#modeling-portfolio) · [Nash benchmark](approach-nash.md)

## Definition used in the toy

Let \(a_i^{(m)}\) be the action (restriction share or grid index) of exporter \(i\) at level \(m\).

- **Level 0:** anchor profile \(a^{(0)}\)—either all zeros (B0-style) or uniform randomization over the grid.
- **Level \(m \ge 1\):** each government \(i\) chooses a best response to the belief that **every** opponent plays \(a_{-i}^{(m-1)}\):

\[
a_i^{(m)} \in \arg\max_{a_i} W_i(a_i, a_{-i}^{(m-1)}).
\]

<p align="center">
  <img src="docs/assets/intuition-levelk.png" class="cs-intuition" alt="Intuition: illustrative restriction share at levels L0 through L4." width="440">
</p>
<p align="center"><em>Intuition — level-\(k\) chain: each level best-responds to the profile one step below (numeric path is illustrative; the toy computes \(a^{(k)}\) from payoffs and the level-0 anchor).</em></p>

The reported **level-\(k\)** outcome is \(a^{(k)} = (a_1^{(k)}, \ldots, a_n^{(k)})\) with common depth \(k\) across governments (Nagel 1995; Stahl and Wilson 1995).

**Insulator-only types:** when welfare reduces to a dominant domestic price target, level-\(k\) with large \(k\) coincides with [Nash](approach-nash.md) and price-taking insulation (B2)—a useful diagnostic that the strategic **part** of amplification is zero regardless of depth.

<p align="center">
  <img src="docs/assets/panel-levelk.png" class="cs-explainer" alt="Panel 7. Level-k reasoning." width="320">
</p>
<p align="center"><em>Panel 7 — Level-k reasoning. Each step best-responds to everyone playing one level below.</em></p>