# Strategic grain export restrictions (toy_export_game)

<p align="center">
  <img src="docs/assets/site-logo.png" alt="Strategic grain export restrictions logo (globe, grain sacks, export gate, chessboard)" width="160">
</p>

A small, standalone model of grain export restrictions as a game between
governments. It is built to map onto the Agrimate trade model (Kuhla,
Kubiczek & Otto 2025) and its SHEAF extensions. It is a toy for exploring
mechanisms and comparing solution concepts on one set of payoffs. It is not
a forecasting model.

**Website:** https://mjpuma.github.io/exportrestrictions/

Game-theory and economics terms on the site are underlined with dots; hover, focus or tap for a short definition (full list in the [Glossary](https://mjpuma.github.io/exportrestrictions/glossary/)).

## What it does

This repository is a **portfolio of modeling approaches** for the same strategic grain export game: one payoff tensor \(W_i(\Delta, p_w)\), many mappings from payoffs to policy profiles. Terms with dotted underlines open short definitions ([Glossary](https://mjpuma.github.io/exportrestrictions/glossary/)).

## Modeling portfolio

| Role | Approach | Page (equations + cartoons) | Python (`toy_export_game/solvers/`) |
|------|----------|----------------------------|----------------------------------------|
| **Benchmark** | Nash equilibrium (pure, mixed, grid) | [Nash benchmark](approach-nash.md) | `nash.py`, `base.py` |
| Alternative | Logit quantal response (QRE) | [Logit QRE](approach-qre.md) | `qre.py` |
| Alternative | Level-k reasoning | [Level-k](approach-levelk.md) | `levelk.py` |
| Alternative | Learning and adaptive dynamics | [Learning](approach-learning.md) | `learning.py` |
| Alternative | Threshold contagion (imitation spillovers) | [Contagion](approach-contagion.md) | `contagion.py` |

**Nash** is the **benchmark**: mutual best responses on stated payoffs. **QRE**, **level-k**, **learning**, and **contagion** are **alternatives** that relax different parts of the Nash story (noise, depth, adjustment, thresholds) while holding welfare payoffs fixed. Each linked page develops the equations and includes a tutorial cartoon. Portfolio cartoons are numbered **Panels 1–9** (the same numbers printed in the artwork).

The **Python toy explores all of them**: `python -m toy_export_game.experiments.run --all --out results` solves the same `Game` under every concept and reports price amplification \(\mathcal{A}=(p_w^c-1)/(p_w^{B0}-1)\) per concept \(c\) ([toy results](results.md)). Baselines B0 (no policy), B1 (own-shock rule), and B2 (price-taking insulation) sit alongside the portfolio for decomposition ([economic rationale](rationale.md)).

<div class="cs-buildup-panels">
  <figure>
    <a href="approach-nash.md#2-pure-nash-best-responses-and-no-profitable-deviation"><img src="docs/assets/panel-nash-pure.png" alt="Panel 1. Pure Nash equilibrium."></a>
    <figcaption>Panel 1 — <a href="approach-nash.md">Pure Nash</a></figcaption>
  </figure>
  <figure>
    <a href="approach-nash.md#3-mixed-nash-randomization-and-indifference"><img src="docs/assets/panel-nash-mixed.png" alt="Panel 2. Mixed-strategy Nash."></a>
    <figcaption>Panel 2 — <a href="approach-nash.md">Mixed Nash</a></figcaption>
  </figure>
  <figure>
    <img src="docs/assets/panel-export-game.png" alt="Panel 3. Export-restriction game.">
    <figcaption>Panel 3 — Export game</figcaption>
  </figure>
</div>
<p align="center"><em>Panel 3 — Harvest shock + government payoffs → strategic export restrictions and world price amplification.</em></p>

<div class="cs-buildup-panels">
  <figure>
    <a href="approach-nash.md#4-where-the-benchmark-strains-in-crises"><img src="docs/assets/panel-critique-crises.png" alt="Panel 4. Crisis critique (not small-world Nash)."></a>
    <figcaption>Panel 4 — <a href="approach-nash.md">Crisis critique</a></figcaption>
  </figure>
  <figure>
    <img src="docs/assets/panel-multi-concept.png" alt="Panel 5. Same payoffs, many solution concepts.">
    <figcaption>Panel 5 — Portfolio hub</figcaption>
  </figure>
</div>
<p align="center"><em>Panel 5 — Same payoffs, many solution concepts. Stress-test amplification across concepts—not Nash hard-wired.</em></p>

<div class="cs-buildup-panels cs-buildup-panels--four">
  <figure>
    <a href="approach-qre.md"><img src="docs/assets/panel-qre.png" alt="Panel 6. Logit QRE (quantal response)."></a>
    <figcaption>Panel 6 — <a href="approach-qre.md">QRE</a></figcaption>
  </figure>
  <figure>
    <a href="approach-levelk.md"><img src="docs/assets/panel-levelk.png" alt="Panel 7. Level-k reasoning."></a>
    <figcaption>Panel 7 — <a href="approach-levelk.md">Level-k</a></figcaption>
  </figure>
  <figure>
    <a href="approach-learning.md"><img src="docs/assets/panel-learning.png" alt="Panel 8. Learning and adaptive dynamics."></a>
    <figcaption>Panel 8 — <a href="approach-learning.md">Learning</a></figcaption>
  </figure>
  <figure>
    <a href="approach-contagion.md"><img src="docs/assets/panel-contagion.png" alt="Panel 9. Threshold contagion (imitation spillovers)."></a>
    <figcaption>Panel 9 — <a href="approach-contagion.md">Contagion</a></figcaption>
  </figure>
</div>

<p align="center">
  <img src="docs/assets/export-game-detail.png" class="cs-explainer" alt="Detailed cartoon of the export-restriction game: exporter and importer players, welfare payoffs, harvest shock, restrict versus stay-open choices, world price clearing, and amplification versus the no-policy baseline B0.">
</p>

<p align="center"><em>Detail figure — players and payoffs → shock → restrict or stay open → world price → amplification vs. baseline B0 (extends Panel 3).</em></p>

<p align="center">
  <img src="docs/assets/explainer-flow.png" class="cs-explainer" alt="Cartoon flow: harvest shock, then governments choose export restrictions, world grain price rises, and joint action amplifies the price move and can cascade relative to the no-policy baseline B0." width="720">
</p>

<p align="center"><em>Flow figure — harvest shock → restrictions → world price → cascade vs. baseline B0 (unnumbered; narrative companion to Panels 3–5).</em></p>

- **Market.** One commodity, N exporters and one or more importers clear a
  world price. A two-commodity version couples wheat and maize through the
  Gate 1 budget-share term η = ξρε (`markets2.py`).
- **Actions.** Each exporter withholds a share Δ of its free exports, as
  Agrimate does; a ban is autarky. An export tax is available for
  comparison, and the tax-equivalent is always reported.
- **Players and types.** Players are defined by **behavior types**
  (`configs/types.yaml`). A type sets:
  - the objective weights on consumer surplus, producer surplus, rent or
    revenue (`w_r`), a penalty on the domestic price above a target, and
    optionally the cost of losing customers to open rivals (`w_m`);
  - optionally a crisis regime, switched on by the player's own shortfall,
    and its own contagion thresholds;
  - the instrument (share, tax or none);
  - whether the player acts at all.

  Importers can be typed too, and are passive by default. The presets are
  **provisional** until fitted to restriction data; see [behavior types](TYPOLOGY.md).
- **Solution concepts.** The [modeling portfolio](#modeling-portfolio) lists Nash (benchmark) and four alternatives (QRE, level-k, learning, contagion) with dedicated pages; `toy_export_game/solvers/` implements all of them plus baselines B0–B2 and blended rules on one payoff tensor.
- **Outputs.** World price, amplification against B0, its split into an
  insulation part (B2) and a strategic part (concept − B2), cascade size,
  trade lost and welfare by player.
- **Repeated version** (`dynamics.py`): 24 steps per year with stocks and
  region-specific harvest dates.
- **Integration and checks.**
  - `StrategicLayer` interface: see `INTEGRATION.md`.
  - Data loaders and a pre-registered out-of-sample rule: see
    `VALIDATION.md`.
  - Morris and Sobol sensitivity analysis.

## Main results so far (illustrative magnitudes)

1. **With only insulating types, strategic amplification is zero.** A
   government that cares only about its own domestic price has a dominant
   target price, so Nash = price-taking insulation = level-k (as k grows) =
   best-response dynamics, under the share and the tax alike (closed form in
   `analysis.py`).
2. **The strategic part depends on the mix of types.** It appears only with
   types that value the world price through rent or revenue. In a symmetric
   four-exporter market with a 25 % shock, it is 0, 0.02, 0.11, 0.20 and 0.29
   with 0–4 revenue-seeking players.
3. **The rent motive switches on sharply** as w_r approaches w_p. A
   restriction moves (p_w − p)X from producers to rent holders, so it costs
   (w_p − w_r) of that transfer. Whether revenue is valued like producer
   income (government tax revenue versus license rents) is therefore a
   first-order typology question. No single headline w_r is fixed.
4. **The joint-versus-unilateral multiplier is not behavior.** With
   insulators only, the ratio of the joint price rise to the sum of
   unilateral rises (1.11) is price convexity. Nobody withholds more tonnage
   because others restrict, yet tax-equivalent rates rise with others'
   restrictions.
5. **Off-equilibrium concepts mostly measure their assumptions.** QRE and
   reinforcement learning raise prices through noise. Contagion's
   amplification (about 2.9) is set by the assumed ban depth and thresholds.
6. **Coarse grids change who restricts** when w_r > 0 (2 versus 4 players),
   so continuous best responses are always checked.

`novelty.md` lists what may be new and the risks.

![Amplification by solution concept and type mix](figures/amplification_by_concept.png)
![Strategic part vs type mix](figures/strategic_part_vs_type_mix.png)
![World price vs rent weight](figures/world_price_vs_wr.png)

Further figures are in `figures/`: amplification vs N and vs λ, the cascade
phase diagram, dynamic price paths, price exceedance under Gaussian and
Student-t shocks, Morris μ*, and the crisis-origin, rivalry and threshold-spread
experiments. Morris screening shows that the largest player's w_r drives Nash
amplification and the strategic part, λ drives QRE, and the assumed ban depth
drives contagion. Amplification ratios are ill-conditioned for small shocks,
where the no-policy price rise in the denominator is near zero.

## What the model does NOT claim

- **No calibration.** Magnitudes are illustrative orders of magnitude for
  wheat, not estimates for any country, and type presets are placeholders.
- **No Agrimate behavior.** Clearing is Walrasian, unlike Agrimate's
  posted prices and rationing, and stocks follow a release rule, not
  optimized storage. Results do not transfer to Agrimate without the port
  and checks in `INTEGRATION.md`.
- **No empirical validation yet.** The validation design is pre-registered,
  but no data have been scored.
- **No equilibrium selection or welfare-optimal policy.** Multiple
  equilibria are reported, not ranked.
- **No forward-looking governments.** In the repeated version governments
  are myopic, stocks do not respond to prices and decisions are retaken each
  step.
- **No active importers.** Importer tariff cuts (Giordani et al. 2016) are
  typed but not yet solvable.
- **Amplification includes calm-state restrictions** for w_r > 0, because
  such types restrict even without a shock. Compare with the calm Nash price
  in `wr_sweep`.

## Use

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[experiments,notebook,test]'
pytest
python -m toy_export_game.experiments.run --all --out results
python -m toy_export_game.experiments.sensitivity --out results/sensitivity
python notebooks/build_notebook.py
python docs/sync_docs.py && pip install -r requirements-docs.txt && mkdocs serve
```

Units follow Agrimate: 1000 t; prices are indices equal to 1 in the calm
state. Every experiment is seeded, there is no global random state, and
results are deterministic given the config.

## Layout

| Path | Contents |
|---|---|
| `toy_export_game/markets.py`, `markets2.py` | Clearing, one and two commodities |
| `toy_export_game/payoffs.py` | Welfare and the explicit `Game` with its payoff tensor |
| `toy_export_game/types.py`, `typology.py`, `configs/types.yaml` | Behavior types and players |
| `toy_export_game/solvers/` | Solution concepts |
| `toy_export_game/metrics.py`, `analysis.py` | Decomposition and closed forms |
| `toy_export_game/policies.py`, `shocks.py`, `dynamics.py`, `strategic_layer.py` | Strategy sets and conversions, shocks, repeated game, host interface |
| `toy_export_game/data/`, `validation/` | Loaders and out-of-sample scoring |
| `toy_export_game/experiments/` | Configs, runner, figures, sensitivity |
| `notebooks/` | Exploration notebook |
| `figures/` | Figures from the default experiment configs |
| `approach-*.md` | Portfolio pages (Nash benchmark + QRE, level-k, learning, contagion) |
| `LITERATURE.md`, `INTEGRATION.md`, `VALIDATION.md`, `novelty.md`, `proposal.md`, `EQUATIONS.md`, `RATIONALE.md`, `RESULTS.md` | Documentation |
| `docs/` | Website source (MkDocs Material, MathJax) |
| `.github/workflows/pages.yml` | Rebuilds and publishes the website on push to `main` |

## License

Code is released under the [MIT License](LICENSE). Text, figures and site content are released under [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0.md).

Agrimate is CC-BY 4.0 (Zenodo 14022004); no Agrimate code is included in this repository.

## Citation

Puma, M. J. (2026). *Strategic grain export restrictions: a toy game built to map onto Agrimate.* https://github.com/mjpuma/exportrestrictions
