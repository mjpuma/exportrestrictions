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

<p><strong>From Nash to export restrictions</strong> (same payoffs, different solution concepts). Read the four-step guide beside the cartoons; terms with dotted underlines open short definitions.</p>

<div class="cs-nash-intro" markdown="1">

### 1. What Nash equilibrium assumes

The static Nash story (Nash 1951; Osborne and Rubinstein 1994, Sec. 2.2–2.3; Fudenberg and Tirole 1991, Ch. 1) is a benchmark, not a literal description of trade policy. It posits **rational** players who maximize expected payoff, **complete information** about payoff functions and strategy sets, and **common knowledge** of the game. This toy holds payoffs fixed across Nash, QRE, level-k, and learning so differences come from the solution concept, not from reshaping the game.

### 2. Pure Nash: best responses and no profitable deviation

A **pure strategy** chooses one action for sure. A strategy profile \(s=(s_1,\ldots,s_n)\) is a **Nash equilibrium** if no player has a **profitable deviation**: for every player \(i\),

\[
u_i(s_i, s_{-i}) \geq u_i(s_i', s_{-i}) \quad \text{for all alternative actions } s_i'.
\]

Each \(s_i\) is then a **best response** to \(s_{-i}\). Panel 1 is the usual 2×2 intuition—highlighted cells are mutual best responses. In the export game, a pure Nash is a vector of restriction shares (or taxes) that clears the world market with no government wanting to move alone.

### 3. Mixed Nash: randomization and indifference

If no pure profile is stable, **mixed strategies** \(\sigma_i\) assign probabilities to actions (for example restrict vs. stay open). In a **mixed-strategy Nash equilibrium**, every action in the support of \(\sigma_i\) yields the same expected payoff against \(\sigma_{-i}\)—the **indifference** condition. Panel 2 is that idea: a spinner over restrict/open, not indecision by assumption.

### 4. Minimal math (2×2 sketch)

Label rows for player 1 and columns for player 2; each cell lists payoffs \((u_1,u_2)\). Player 1's **best response** to column \(j\) is any row that maximizes \(u_1(\cdot,j)\). For mixing, let player 1 play Restrict with probability \(p\) and player 2 with \(q\). Indifference for player 2 between Restrict and Open gives one linear equation in \(p\); symmetry gives \(q\). The export toy solves larger games on a grid or with dedicated mixed-Nash search ([model equations](equations.md)).

<div class="cs-buildup-panels" markdown="0">
  <figure>
    <img src="docs/assets/panel-nash-pure.png" alt="Panel 1: Pure Nash equilibrium—no government can improve its payoff by changing only its own export policy, given everyone else’s.">
    <figcaption>1. Pure Nash</figcaption>
  </figure>
  <figure>
    <img src="docs/assets/panel-nash-mixed.png" alt="Panel 2: Mixed-strategy Nash—governments may randomize over restrict versus open export shares.">
    <figcaption>2. Mixed Nash</figcaption>
  </figure>
  <figure>
    <img src="docs/assets/panel-export-game.png" alt="Panel 3: Export-restriction game—harvest shock and government welfare weights map Nash ideas onto strategic export restrictions and world price amplification.">
    <figcaption>3. This toy model</figcaption>
  </figure>
</div>
</div>

<p align="center">
  <img src="docs/assets/export-game-detail.png" class="cs-explainer" alt="Detailed cartoon of the export-restriction game: exporter and importer players, welfare payoffs, harvest shock, restrict versus stay-open choices, world price clearing, and amplification versus the no-policy baseline B0.">
</p>

<p align="center"><em>Players and payoffs → shock → restrict or stay open → world price → amplification vs. baseline B0.</em></p>

<p align="center">
  <img src="docs/assets/explainer-flow.png" class="cs-explainer" alt="Cartoon flow: harvest shock, then governments choose export restrictions, world grain price rises, and joint action amplifies the price move and can cascade relative to the no-policy baseline B0." width="720">
</p>

<p align="center"><em>Harvest shock → governments restrict exports → world price rises → amplification and cascade (versus baseline B0, no policy).</em></p>

- **Market.** One commodity, N exporters and one or more importers clear a
  world price. A two-commodity version couples wheat and maize through the
  Gate 1 budget-share term η = ξρε (`markets2.py`).
- **Actions.** Each exporter withholds a share Δ of its free exports, as
  Agrimate does; a ban is autarky. An export tax is available for
  comparison, and the tax-equivalent is always reported.
- **Players and types.** Players are defined by **behavior types**
  (`configs/types.yaml`). A type sets:
  - the objective weights on consumer surplus, producer surplus, rent or
    revenue (`w_r`) and a penalty on the domestic price above a target;
  - the instrument (share, tax or none);
  - whether the player acts at all.

  Importers can be typed too, and are passive by default. The presets are
  **provisional** until the wheat policy typology is agreed.
- **Solution concepts.** The same payoff tensor is solved by:
  - no policy (B0), an own-shock rule (B1) and price-taking insulation (B2);
  - pure, grid and two-player mixed Nash;
  - logit QRE;
  - level-k;
  - best-response dynamics, fictitious play and Roth–Erev reinforcement;
  - threshold contagion, and a contagion/best-response blend.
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
Student-t shocks, and Morris μ*. Morris screening shows that the largest
player's w_r drives Nash amplification and the strategic part, λ drives
QRE, and the assumed ban depth drives contagion. Amplification ratios are
ill-conditioned for small shocks, where the no-policy price rise in the
denominator is near zero.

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
| `LITERATURE.md`, `INTEGRATION.md`, `VALIDATION.md`, `novelty.md`, `proposal.md`, `EQUATIONS.md`, `RATIONALE.md`, `RESULTS.md` | Documentation |
| `docs/` | Website source (MkDocs Material, MathJax) |
| `.github/workflows/pages.yml` | Rebuilds and publishes the website on push to `main` |

## License

Code is released under the [MIT License](LICENSE). Text, figures and site content are released under [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0.md).

Agrimate is CC-BY 4.0 (Zenodo 14022004); no Agrimate code is included in this repository.

## Citation

Puma, M. J. (2026). *Strategic grain export restrictions: a toy game built to map onto Agrimate.* https://github.com/mjpuma/exportrestrictions
