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

**From Nash to export restrictions.** The steps below build static equilibrium logic, spell out where it strains in food crises, and how this repository still runs the **same payoffs** under many solution concepts. Terms with dotted underlines open short definitions. Cartoons match the step they sit under; they illustrate, not prove.

#### 1. What Nash equilibrium assumes

The static Nash story (Nash 1951; Osborne and Rubinstein 1994, Sec. 2.2–2.3; Fudenberg and Tirole 1991, Ch. 1) is a **small-world idealization**: finitely many players and actions, payoff functions that are **well defined** before play, **rational** maximization of expected utility, and **common knowledge** of the game (everyone knows the structure, and everyone knows that everyone knows, and so on). It is a benchmark for mutual best responses, not a claim that governments in a price spike literally satisfy those premises.

In this toy, exporter \(i\) chooses a restriction share \(\Delta_i \in [0,1]\). World price \(p_w\) clears export supply and import demand. Welfare payoff \(W_i\) is a weighted sum of consumer surplus, producer surplus, rent or revenue, and penalties on high domestic prices ([equations](equations.md)). Nash asks: holding others' \(\Delta_{-i}\) and the resulting \(p_w\), could any government raise \(W_i\) by moving \(\Delta_i\) alone?

#### 2. Pure Nash: best responses and no profitable deviation

A **pure strategy** fixes one action. Write \(u_i(s_i, s_{-i}) \equiv W_i\) at the associated market outcome. Profile \(s=(s_1,\ldots,s_n)\) is a **Nash equilibrium** if, for every player \(i\) and every alternative \(s_i'\),

\[
u_i(s_i, s_{-i}) \geq u_i(s_i', s_{-i}).
\]

Equivalently, each \(s_i\) is a **best response** to \(s_{-i}\):

\[
s_i \in \arg\max_{s_i'} u_i(s_i', s_{-i}).
\]

**Worked 2×2 example (Restrict / Open).** Rows are player 1, columns player 2; cell \((a_1,a_2)\) lists \((u_1,u_2)\). If player 2 plays O, player 1 compares \(u_1(R,O)\) versus \(u_1(O,O)\) and best-responds with the larger payoff (ties allow either). Nash requires **mutual** best responses at the same cell (Panel A). In the full model, actions are continuous shares on a grid; pure Nash is a vector \(\Delta^\ast\) that clears \(p_w\) with no profitable unilateral move ([model equations](equations.md)).

#### 3. Mixed Nash: randomization and indifference

A **mixed strategy** \(\sigma_i\) is a distribution over pure actions with \(\sum_{a_i} \sigma_i(a_i)=1\). Expected payoff is

\[
\mathbb{E}[u_i \mid \sigma] = \sum_{a_1,\ldots,a_n} \Big(\prod_j \sigma_j(a_j)\Big)\, u_i(a_i, a_{-i}).
\]

In a **mixed-strategy Nash equilibrium**, every pure action in the **support** of \(\sigma_i\) (played with positive probability) yields the same expected payoff against \(\sigma_{-i}\)—the **indifference** condition. Otherwise the player would shift probability toward the better action.

**Same 2×2 with mixing.** Let player 1 play R with probability \(p\) and player 2 play R with probability \(q\) (with \(1-p\), \(1-q\) on O). If player 2 mixes with \(q\), player 1's expected payoffs are

\[
\mathbb{E}[u_1 \mid R] = q\,u_1(R,R) + (1-q)\,u_1(R,O), \quad
\mathbb{E}[u_1 \mid O] = q\,u_1(O,R) + (1-q)\,u_1(O,O).
\]

Interior mixed Nash requires \(\mathbb{E}[u_1 \mid R] = \mathbb{E}[u_1 \mid O]\) (one equation in \(q\)); player 2 must be indifferent when 1 mixes with \(p\), giving a second equation in \(p\). A fully mixed equilibrium has \(p,q \in (0,1)\) solving both (Panel B). The toy searches mixed Nash on the same payoffs when pure profiles are unstable.

#### 4. Critique in crises: large worlds, fat tails, brittle rationality

Several familiar objections bite hardest when harvests fail and trade policy cascades:

- **Common knowledge and shared models.** Export games in spikes are not transparent auctions with a posted ruleset. Governments infer others' motives from thin signals; coordination can run through domestic politics and media narratives rather than infinite mutual knowledge (the Nash story presumes the game itself is **common knowledge**).
- **Well-defined payoffs.** Savage's (1954) **small-world** expected-utility framework treats consequences as enumerated and comparable before uncertainty resolves. Binmore (2009) stresses that real **large-world** choice collapses rich structure into a payoff number that analysts, not nature, supply. Welfare weights \(w_C, w_P, w_R, w_V\) in this toy are exactly that kind of **provisional** political-economy encoding (`toy_export_game/configs/types.yaml` behavior types).
- **Full rationality and equilibrium as prediction.** Taleb (2020) stresses that **fat-tailed** shocks and **convex** payoffs undermine comfort with one-shot equilibrium **comparative statics** when tails and dependence are misspecified. That is a caution about prediction, not a proof that no game model helps. Food crises are where **price-insulation** spillovers (Martin and Anderson 2012) and **strategic complementarity** in trade policy (Giordani, Rocha, and Ruta 2016) show up sharply—often while Nash is still used as a first benchmark.

None of this makes Nash useless. It marks **when** to treat pure Nash as a descriptive claim versus a **mechanical** mapping from **stated** payoffs to one mutual best-response profile.

<p align="center">
  <img src="docs/assets/panel-critique-crises.png" class="cs-explainer" alt="Cartoon: small-world Nash assumptions versus crisis large-world and fat-tail shocks." width="360">
</p>
<p align="center"><em>Panel C — crisis critique (steps 4–5): assumptions versus spikes.</em></p>

#### 5. How this toy responds (without pretending crises are small-world Nash)

This repository is explicit that it does **not** assert common knowledge or full rationality during crises. It is a **stress-test and mechanism** map onto Agrimate's restriction channel, not a forecast of observed policy ([economic rationale](rationale.md)). Concretely:

- **Multiple solution concepts on one payoff tensor.** The same \(W_i(\Delta, p_w)\) is solved under pure/mixed Nash, logit QRE, level-k, best-response dynamics, Roth–Erev learning, threshold contagion, and blended rules—not Nash hard-wired. Price amplification \(\mathcal{A}=(p_w^c-1)/(p_w^{B0}-1)\) is reported per concept \(c\) so results are **compared**, not cherry-picked ([toy results](results.md); figure below).
- **Non-strategic baselines.** B0 (no policy), B1 (own shock only), and B2 (price-taking insulation) separate Martin–Anderson insulation from the **strategic part** of amplification (concept \(c\) minus the B2 insulation baseline). Nash can coincide with B2 when only insulators play, which is itself a diagnostic.
- **Robustness across concepts and types.** Type mixes (insulator-only versus revenue-seeking) turn strategic interaction on or off by construction; the headline question is how much world price moves **across** concepts at fixed payoffs, not which single equilibrium is "true."
- **Optional fat-tailed shocks.** Configurable Student-\(t\) harvest shocks (`shocks.py`) widen tails without claiming the rest of the game is descriptively accurate—one lever named in `LITERATURE.md` alongside the Nash critique.
- **What we do not claim.** No country calibration, no equilibrium selection axiom, no proof that governments randomize as in mixed Nash. QRE and learning relax precision of best response; contagion replaces optimization with thresholds. See `README.md` §"What the model does NOT claim."

**Why bother with Nash at all?** Because it is the sharp reference for mutual best responses on **given** payoffs. Panels D–F and the flow figures below add harvest shock, welfare weights, and world-price feedback—then report how amplification moves when the **solution concept** changes while payoffs stay fixed.

<p align="center">
  <img src="docs/assets/panel-multi-concept.png" class="cs-explainer" alt="Cartoon: one payoff tensor solved by Nash, QRE, level-k, learning, contagion, and baselines B0–B2." width="360">
</p>
<p align="center"><em>Panel D — same payoffs, multiple concepts (step 5).</em></p>

<div class="cs-buildup-panels">
  <figure>
    <img src="docs/assets/panel-nash-pure.png" alt="Panel A: Pure Nash equilibrium—mutual best responses in a 2×2 Restrict/Open sketch.">
    <figcaption>A. Pure Nash</figcaption>
  </figure>
  <figure>
    <img src="docs/assets/panel-nash-mixed.png" alt="Panel B: Mixed-strategy Nash—indifference pins mixing probabilities p and q.">
    <figcaption>B. Mixed Nash</figcaption>
  </figure>
  <figure>
    <img src="docs/assets/panel-export-game.png" alt="Panel E: Bridge from Nash ideas to the export-restriction game with shock and welfare weights.">
    <figcaption>E. Export game</figcaption>
  </figure>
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
