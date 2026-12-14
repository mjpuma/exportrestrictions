# Where the toy may be novel

Status: for discussion with the user before any paper framing. Each item
states what is new, the closest prior work, why it matters, and the risks.
Numbers are from the stylized four-exporter scenario (wheat-like, 1000 t,
a 30 % harvest shortfall in `strategic_large`, grid K = 11 plus continuous
refinement). They are illustrative, not estimates.

The novelty search (web-search API only, not Scopus or Scholar; about 70 %
confidence) found no published work that applies QRE, level-k, fictitious
play or reinforcement learning to export-restriction decisions, and none
that splits a price spike into insulation and strategic-interaction parts.
See `LITERATURE.md` for the verified references.

## N1. Strategic amplification depends on the mix of types: zero for pure insulators, whatever the instrument

**What is new.** If a government's welfare depends on policy only through
its own domestic price (consumer and producer surplus plus a penalty on
the price above a target, with no weight on quota rent or export revenue,
w_r = 0), then it has a dominant target price p_i* and a dominant export
quantity X_i*. Pure Nash, price-taking insulation (B2), level-k as k grows
and best-response dynamics all give the same outcome, under the quantity
share Δ and under an export tax alike. The closed form is in
`toy_export_game/analysis.py`, and tests check every concept against it to
about 1e-8. A strategic increment over insulation appears only when the
objective contains a world-price term (w_r > 0, the Johnson 1953
terms-of-trade motive). Then Nash is 1.244 against 1.216 for B2, and Nash
restricts even in calm markets (p_w 1.039).

**Closest prior.**
- Targeting and optimum-tariff theory: Johnson 1953; Bhagwati 1965.
- Constant-domestic-price rules: Bouët & Laborde 2012.
- Governments that also care about the terms of trade: Gouel 2016.
- Collective-action insulation: Martin & Anderson 2012.
- Strategic complementarity in export policy: Giordani, Rocha & Ruta 2016.

**Restated by type mix (user direction, 2026-12-14).** Players are now
defined by behaviour-type presets (`toy_export_game/configs/types.yaml`,
provisional until the wheat policy typology is agreed). The result becomes:
*strategic amplification depends on the mix of types.* In a symmetric
four-exporter market with a 25 % shock to one exporter, the strategic part
of amplification is 0, 0.021, 0.109, 0.197 and 0.286 for zero to four
revenue-seeking players (w_r = 1, tax instrument) among insulating ones
(w_r = 0). A market of pure insulators has no strategic part at all. No
single headline w_r is fixed; the w_r sweep stays as an experiment.

**Sharp threshold in w_r.** In the stylized market the strategic part is
below 0.003 for w_r ≤ 0.9, 0.02 at 0.95, and 0.15 at w_r = w_p = 1, where
all four players also restrict in calm markets. A restriction moves
(p_w − p)X from producers to rent holders. With w_r < w_p, that transfer
costs (w_p − w_r) of itself, at first order, against the terms-of-trade
gain. So "is revenue valued like producer income?" (export-tax revenue to
the treasury versus quota rents to licence holders) is a first-order
typology question.

**Why it matters.** The "strategic interaction" component of any
decomposition is identified only by the presence of types with a
world-price (rent or revenue) motive. Agrimate restrictions raise no
revenue (Kuhla et al. 2025, Eq. 4a–b), so a population of pure insulators
inside Agrimate would give a Nash layer observationally identical to a
rule-based insulation layer. The typology, not the solution concept, is
the substantive assumption.

**Risks.** This is probably a known targeting result in another guise:
with fixed supply and a separable objective, a dominant strategy is
textbook. Novelty, if any, lies in stating it for the insulation
decomposition and in its implication for Agrimate, not in the theorem.
The result also depends on fixed (post-harvest) supply. It may fail in
the repeated game with stocks, where today's exports change tomorrow's
domestic price.

## N2. The "multiplier" is price convexity in quantity space but looks like reaction in tax space

**What is new.** Two diagnostics:
- **Insulation multiplier:** the joint B2 price rise divided by the sum of
  unilateral B2 rises. It is 1.109 at w_r = 0.
- **Behavioural reinforcement:** extra tonnage withheld when all insulate
  together versus one at a time. It is about 0 at w_r = 0 and −12.7
  thousand t at w_r = 1.

At w_r = 0 the multiplier is pure convexity of the world price in
withheld supply. Nobody withholds more because others do. Yet the
tax-equivalent rates do rise with others' restrictions: 0.065 → 0.084 for
the shocked exporter and 0.140 → 0.148 for the consumer-sensitive one. So
a complementarity measured in policy rates, the object Giordani et al.
regress, can coexist with zero behavioural interaction in quantities.

**Closest prior.**
- Giordani, Rocha & Ruta 2016, which finds strategic complementarity in
  restriction rates. I have not checked whether their theoretical model
  has large countries, so this item is flagged.
- The Martin–Anderson collective-action argument.

**Why it matters.** An empirical "multiplier" coefficient on others'
restrictions need not mean that governments react to each other. It can
arise mechanically from insulating against a higher world price. This
bears on how to read GRR-type regressions, and on whether Agrimate needs
a game at all or only an insulation rule.

**Risks.** The point may be implicit in GRR. Their rate-based measure is
not wrong, only differently interpreted. The finding is toy-specific
(isoelastic demand, fixed supply). The sign of reinforcement at
w_r = 1 is negative, which means strategic substitutes in quantities; this
needs checking against Baake & Huck 2013, which reports tariffs as
strategic complements.

## N3. One price spike across solution concepts (Nash, QRE, level-k, learning, threshold contagion)

**What is new.** The same payoff tensor is solved by
- baselines B0 and B2,
- pure, grid and mixed Nash,
- logit QRE (McKelvey & Palfrey 1995),
- level-k (Stahl & Wilson 1995; Nagel 1995; Camerer, Ho & Chong 2004),
- best-response dynamics, fictitious play (Brown 1951) and Roth–Erev
  reinforcement (Erev & Roth 1998),
- Granovetter threshold contagion and a blend of contagion with best
  response.

Amplification is then compared across these concepts. Headline at
w_r = 0, with shock 0.3, B0 1.186 and B2/Nash 1.212:
- Level-1 gives 1.210.
- QRE at λ = 100 gives 1.280, because noisy play restricts even when it
  does not pay.
- Contagion with Δ_on = 0.5 gives 1.534 (A ≈ 2.9).

**Closest prior.** None found that applies these concepts to export
bans. Bouët & Laborde 2012 use mechanistic rules, Gouel 2016 a fully
rational repeated game, and Baake & Huck 2013 Nash with a trader.

**Why it matters.** The spread across concepts measures how much a
conclusion about amplification depends on the behavioural assumption,
which is the model-uncertainty point the brief asks for.

**Risks.**
- Contagion amplification is set almost entirely by the assumed ban
  depth Δ_on and the thresholds, so it is a scenario, not a finding.
- QRE's extra amplification is noise around a dominant strategy, not
  strategic.
- Without calibration to behaviour (AMIS/OECD, IFPRI tracker) the
  comparison is descriptive only.

## N4. Quantity-share action matched to Agrimate's Δ, with a Bhagwati tax-equivalent for reporting

**What is new.** The action is the share of free exports withheld,
exactly the Δ that `export_restriction_dict` feeds into Agrimate. The
tax-equivalent t = p_w/p_i − 1 is reported. This lets the toy act as a
reference oracle for a Julia strategic layer.

**Closest prior.** Kuhla et al. 2025 (Δ as exogenous forcing); Bhagwati
1965 (quota–tariff equivalence under competition).

**Risks.** This is an engineering contribution, not a scientific one.

## N5 (planned, not yet built). A Gate 1 non-Slutsky budget-share cross term inside a policy game

**What is new.** Two substitutable commodities, coupled through Gate 1's
ξρε_d budget-share factor, so that a wheat ban moves maize demand and
can trigger maize restrictions.

**Closest prior.** Standard multi-commodity CGE treatments (Jensen &
Anderson 2017) use Slutsky-consistent demand. The ξ term is SHEAF's own,
and its status is decided by Gate 1, not here.

**Risks.**
- The cross term is not Slutsky-symmetric, so consumer surplus is
  path-dependent. I will use a documented line integral.
- Any result depends on Gate 1 acceptance.
