# Nash equilibrium (benchmark)

In this repository, **Nash equilibrium** is the **benchmark** solution concept: a profile of export policies where no government can raise its welfare payoff by changing **only its own** restriction share, given everyone else's policy and the cleared world price. All **alternative** approaches ([logit QRE](approach-qre.md), [level-k](approach-levelk.md), [learning and adaptive dynamics](approach-learning.md), [threshold contagion](approach-contagion.md)) are run on the **same** payoff tensor so amplification can be compared fairly.

**In the Python toy:** `PureNash`, `GridNash`, and two-player mixed Nash live under `toy_export_game/solvers/` (see `base.py`, `nash.py`). The default experiment runner reports Nash alongside every other concept.

[← Back to overview](README.md#modeling-portfolio)

## 1. What Nash equilibrium assumes

The static Nash story (Nash 1951; Osborne and Rubinstein 1994, Sec. 2.2–2.3; Fudenberg and Tirole 1991, Ch. 1) is a **small-world idealization**: finitely many players and actions, payoff functions that are **well defined** before play, **rational** maximization of expected utility, and **common knowledge** of the game (everyone knows the structure, and everyone knows that everyone knows, and so on). It is a benchmark for mutual best responses, not a claim that governments in a price spike literally satisfy those premises.

In this toy, exporter \(i\) chooses a restriction share \(\Delta_i \in [0,1]\). World price \(p_w\) clears export supply and import demand. Welfare payoff \(W_i\) is a weighted sum of consumer surplus, producer surplus, rent or revenue, and penalties on high domestic prices ([model equations](EQUATIONS.md)). Nash asks: holding others' \(\Delta_{-i}\) and the resulting \(p_w\), could any government raise \(W_i\) by moving \(\Delta_i\) alone?

## 2. Pure Nash: best responses and no profitable deviation

A **pure strategy** fixes one action. Write \(u_i(s_i, s_{-i}) \equiv W_i\) at the associated market outcome. Profile \(s=(s_1,\ldots,s_n)\) is a **Nash equilibrium** if, for every player \(i\) and every alternative \(s_i'\),

\[
u_i(s_i, s_{-i}) \geq u_i(s_i', s_{-i}).
\]

Equivalently, each \(s_i\) is a **best response** to \(s_{-i}\):

\[
s_i \in \arg\max_{s_i'} u_i(s_i', s_{-i}).
\]

<p align="center">
  <img src="docs/assets/intuition-nash-pure.png" class="cs-intuition" alt="Intuition: 2×2 payoffs with mutual best-response cell shaded." width="420">
</p>
<p align="center"><em>Intuition — pure Nash: at the shaded cell, neither government gains by moving to another row or column alone (Government A = rows, Government B = columns, as in the cartoons).</em></p>

**Worked 2×2 example (Restrict / Open).** Rows are **Government A**, columns **Government B**; cell \((a_A,a_B)\) lists \((u_A,u_B)\). If Government B plays O, Government A compares \(u_A(R,O)\) versus \(u_A(O,O)\) and best-responds with the larger payoff (ties allow either). Nash requires **mutual** best responses at the same cell. In the full model, actions are continuous shares on a grid; pure Nash is a vector \(\Delta^\ast\) that clears \(p_w\) with no profitable unilateral move.

<p align="center">
  <img src="docs/assets/panel-nash-pure.png" class="cs-explainer" alt="Panel 1. Pure Nash equilibrium — mutual best responses in a 2×2 sketch." width="320">
</p>
<p align="center"><em>Panel 1 — Pure Nash equilibrium. No one can do better by changing only their own policy, given everyone else.</em></p>

## 3. Mixed Nash: randomization and indifference

A **mixed strategy** \(\sigma_i\) is a distribution over pure actions with \(\sum_{a_i} \sigma_i(a_i)=1\). Expected payoff is

\[
\mathbb{E}[u_i \mid \sigma] = \sum_{a_1,\ldots,a_n} \Big(\prod_j \sigma_j(a_j)\Big)\, u_i(a_i, a_{-i}).
\]

In a **mixed-strategy Nash equilibrium**, every pure action in the **support** of \(\sigma_i\) (played with positive probability) yields the same expected payoff against \(\sigma_{-i}\)—the **indifference** condition.

**Same 2×2 with mixing.** Let Government A play R with probability \(p\) and Government B play R with probability \(q\). If Government B mixes with \(q\), Government A's expected payoffs are

\[
\mathbb{E}[u_A \mid R] = q\,u_A(R,R) + (1-q)\,u_A(R,O), \quad
\mathbb{E}[u_A \mid O] = q\,u_A(O,R) + (1-q)\,u_A(O,O).
\]

Interior mixed Nash requires \(\mathbb{E}[u_A \mid R] = \mathbb{E}[u_A \mid O]\) (one equation in \(q\)); Government B must be indifferent when A mixes with \(p\), giving a second equation in \(p\).

<p align="center">
  <img src="docs/assets/intuition-nash-mixed.png" class="cs-intuition" alt="Intuition: Government A expected payoffs Restrict vs Open cross at q star when B mixes." width="460">
</p>
<p align="center"><em>Intuition — mixed Nash for Government A when B mixes with \(q\): both pure actions must be equally good, so the expected-payoff lines cross at \(q^\ast\).</em></p>

<p align="center">
  <img src="docs/assets/panel-nash-mixed.png" class="cs-explainer" alt="Panel 2. Mixed-strategy Nash — randomize over restrict vs. open shares." width="320">
</p>
<p align="center"><em>Panel 2 — Mixed-strategy Nash. Governments may randomize over restrict vs. open export shares.</em></p>

For \(N>2\) players the toy can trace mixed equilibria via the large-\(\lambda\) limit of [logit QRE](approach-qre.md) with an \(\varepsilon\)-Nash certificate; not every mixed equilibrium is guaranteed found.

**Panel 3** on the [overview](README.md#modeling-portfolio) (export-restriction game cartoon) maps Nash payoffs onto harvest shock, insulation and revenue motives, and world-price amplification.

## 4. Where the benchmark strains in crises

Several familiar objections bite hardest when harvests fail and trade policy cascades:

- **Common knowledge and shared models.** Export games in spikes are not transparent auctions with a posted ruleset. Governments infer others' motives from thin signals; coordination can run through domestic politics and media narratives rather than infinite mutual knowledge.
- **Well-defined payoffs.** Savage's (1954) **small-world** expected-utility framework treats consequences as enumerated before uncertainty resolves. Binmore (2009) stresses that real **large-world** choice collapses rich structure into a payoff number that analysts supply. Welfare weights in this toy are **provisional** political-economy encodings (`configs/types.yaml` behavior types).
- **Equilibrium as prediction.** Taleb (2020) cautions that fat-tailed shocks and convex payoffs weaken comfort with one-shot equilibrium **comparative statics** when tails are misspecified. Martin and Anderson (2012) and Giordani, Rocha, and Ruta (2016) document insulation and complementarity in trade policy during food crises.

None of this makes Nash useless. It marks **when** to treat pure Nash as a descriptive claim versus a **mechanical** mapping from stated payoffs to one mutual best-response profile. The [alternative approaches](README.md#modeling-portfolio) relax different parts of that story while holding payoffs fixed.

<p align="center">
  <img src="docs/assets/panel-critique-crises.png" class="cs-explainer" alt="Panel 4. Crisis critique — small-world Nash versus large-world food crisis." width="360">
</p>
<p align="center"><em>Panel 4 — Crisis critique (not small-world Nash). Well-defined payoffs and common knowledge strain; tails and feedback matter.</em></p>