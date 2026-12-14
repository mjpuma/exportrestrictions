# Export-restriction game toy: repo summary, model specification, module plan

Proposal for approval, 14 December 2026. Governing spec: the strategy brief (`/cursor/stores/bc-95431c59-7d47-4c01-9759-a3cbfe571fb2/internal/restriction-game-brief.md`). Earlier inputs reconciled here: `GATE2_FOUNDATIONS.md`, `GAME_CLOCK.md` and `GATE2_TYPOLOGY.md` in sheaf-model, and the first plan (`/cursor/stores/bc-95431c59-7d47-4c01-9759-a3cbfe571fb2/plans/restriction-game-toy.plan.md`). Nothing has been implemented and sheaf-model has not been modified.

Statements about sheaf-model or Agrimate internals are marked **[verified]** when I read the code or file, **[doc]** when they come from repo documentation only, and **[guess]** when they are inference.

---

## 0. Where the brief is out of date relative to the repo

| Brief says | Repo says now | Consequence for the toy |
|---|---|---|
| SHEAF is a separate model "being benchmarked against Agrimate"; long-term goal is an Agrimate–SHEAF integration. | Agrimate-SHEAF *is* the published Julia Agrimate code vendored in `agrimate_julia/` (Kuhla et al. 2025; Zenodo 14022004), plus SHEAF's extensions written inside that code. Python is only drivers, input builders, scoring and plots. The earlier stand-alone Python SHEAF hosts were retired on 2026-10-07 (commit `690913a`). [verified: `CLAUDE.md`, `ARCHITECTURE.md`, git log] | There is one host, not two models to couple. The toy's integration target is Agrimate's restriction input (§a.4), not a separate SHEAF market. |
| Gate 0 is an "aggregate model". | Gate 0 is the Agrimate agent-based market: 27 regions in code (`AgrimateEU28`; the paper counts 28 with Egypt), one supplier and one purchaser per region, 24 steps a year. Wheat Gate 0 accepted (G0-P, 2026-10-07; decision log marks re-acceptance under a raised solver budget as provisional, 2026-10-15). Rice and maize smoke runs met; a "Gate 0 v2" line on Kilian Kuhla's inputs is active and finds rice unstable without shocks in Southeast Asia (commits `3ad00b8`, `e032e36`). [verified] | Indexing, units and clock must follow Agrimate (§a.1). Rice experiments in a later port inherit the rice instability. |
| Gate 1 is commodity substitution (wheat/maize/rice). | Correct in spirit, but the mechanism is a scale factor ξ on each crop's purchase and consumption budget shares, driven by the other crops' price indices relative to an undisturbed run. It is not a cross-price demand system and not Armington σ, and it is not Slutsky-symmetric. Partly coded (`coupling.jl`, `step_coupled!`, `drivers/run.py --coupled --xi`); not accepted. `ARCHITECTURE.md` still says "designed, not coded" (stale). [verified] | The toy's two-commodity extension should use the same ξ·ρ·ε_d cross term so it mirrors Gate 1 (§b.6). |
| Markets clear at a world price. | Agrimate has no Walrasian clearing. Suppliers solve a profit-maximisation plan, post offer prices from inverse-demand functions of expected supply, purchasers send requests, suppliers ration (domestic first). The "world price" is a reported index: the monthly export-weighted mean of cross-border transaction prices, around 1. [verified code; Kuhla et al. 2025 Eq. 3–5 via quoted text] | The toy's clearing is a reduced form. Its amplification numbers are mechanism evidence, not predictions of Agrimate magnitudes. |
| Exporters choose an export tax, ban as the limit. | Agrimate's restriction is a quantity share Δ ∈ [0,1] of planned international sales moved to the domestic market (main-text Eq. 4a–b; Suppl. Sec. D.6). A tax-equivalent path exists only off the `two_markets` setting used by the accepted runs. [verified] | The toy can keep the tax as its decision variable, but the adapter must convert to Δ (§a.4, decision D2). |
| Existing strategic code may exist. | None in the current tree. Deleted history holds a Nash export-tax game and a Gate 2 beta (§a.2). Agrimate's own "Nash" is the supplier initialisation equilibrium (Suppl. D.5), not a policy game. [verified] | Reuse lessons from the deleted audit, not the code. |
| Use the IFPRI tracker for 2008, 2010–11 and 2022. | As far as I know the IFPRI Food and Fertilizer Export Restrictions Tracker starts in 2022. [guess; verify] The repo already holds the OECD/AMIS export-restriction database (1,782 rows, `data/amis_policies/`), which covers 2007–11. [verified] | The loader should take AMIS/OECD for 2007–11 and the IFPRI tracker for 2022 onward. |
| Gate 2 is the next thing to build. | Gate 2 inside sheaf-model stays blocked until Gate 1 is accepted, and its design was already chosen there (blended reactive and strategic rule, Nash as a nested limit, Headey clock, a Russia–Kazakhstan beta). [verified] | The toy is standalone and does not unblock Gate 2. Its pluggable concepts include the repo's blended rule (§b.5). |

---

## (a) SHEAF repo summary

### a.1 Gates 0–1: state, clearing, time step, units

- **Host.** `agrimate_julia/src/AgrimateModel/`, Julia 1.6.5, Manifest pinned, no `Pkg.update()`/`Pkg.resolve()`. Run from Python by subprocess (`drivers/run.py`). [verified]
- **Time step.** `N_year = 24` steps per year (~15.2 days), exact month tiling; supplier planning horizon `N_hor = 24`; delivery lag `N_del = 2`. A standard wheat run is `t_max = 312` (13 years). [verified `AgrimateModel.jl` l. 25–27]
- **Units.** Quantities in 1000 t per step; prices are dimensionless indices normalised to about 1 in the baseline. [doc: `CLAUDE.md`]
- **Indexing.** Region ids are strings (`"Russia"`, `"EU-28"`, `"Southeast Asia"`, …) from `src/regions.jl`. Agents live in `Dict{String,Producer}` and `Dict{String,Consumer}`; one supplier ("producer") and one purchaser ("consumer") per region. Crops are separate `Model` objects; Gate 1 holds them in `Dict{String,Model}` keyed `"wheat"`, `"rice"`, `"maize"`. Time is integer `t` from 1. [verified]
- **State per supplier.** Harvest, expected harvests, storage, optimal domestic and foreign sales paths over the horizon, expected and communicated sales, offer prices, `export_restrictions[1:N_hor]`, `export_restriction`, `restricted_export`, `export_tax_factor`. [verified `agents.jl`]
- **State per purchaser.** Storage, baseline storage path, budget, baseline budget share, demand shares across suppliers, price index, consumer price, consumption, substitution factor (Gate 1). [verified]
- **Step order** (`model.jl` `step!`): for each supplier: harvest, `export_restriction_step!`, `sales_step!`; then `policy_implementation_step!`; then `communication_step!`; then for each purchaser: delivery, consumption, accounting, price index, procurement. [verified]
- **Price formation.** Suppliers set offer prices from inverse-demand functions of expected supply (inverse elasticity α = 3 default; α_I per Tbl. D.8), purchasers buy with Armington shares (σ = 2) and restock toward seasonal targets; the world price is an output index. [verified code + doc]
- **Gate 1.** `M^g_s(t) = Π_{h≠g} (P^h_s(t)/P̄^h_s(t))^{ξ ρ_gh ε_d^g}` multiplies the purchase share now and the consumption share with a one-step lag; ρ fixed (wheat–rice 0.3, wheat–maize 0.4, rice–maize 0.2); ξ ∈ {0, 0.3, 0.6}. At ξ = 0 `step_coupled!` falls back to three independent `step!` calls. [verified `coupling.jl`, `model.jl`]

### a.2 Existing strategic, export-tax and Nash code

Current tree: none. Agrimate's suppliers adjust sales against expectations of others' sales, and the baseline is initialised at a supplier Nash equilibrium (Suppl. D.5). Neither is a government game. [verified]

Deleted history (restore with `git show <commit>:<path>`):

| Commit | Path | What it was |
|---|---|---|
| `1c78376` → `3c1c6fe` | `grist/core.py` → `sheaf/core.py`, later `sheaf/annual/core.py` | Annual spatial price equilibrium (cvxpy QP, Slutsky-symmetric linear demand, MMT and $/t) with `ExportRestrictionGame`: per-grain export tax τ on a grid of 5 points in [0, 120] $/t, welfare W = CS + producer income − fs_weight·(p − p_target)²₊ (+ unused revenue term), Nash by Gauss–Seidel coordinate best response, invoked only when price > 1.12 × normal. Parked at `11cfac1` (tag `annual-spe-in-tree`), retired in `690913a`. |
| `11cfac1` | `audit_reports/phase1_agent2_game_theory.md` | Audit of that game. Solver returned exact Nash equilibria of the discretised game (ε = 0 in 204 runs), unique and acyclic in tested states. **Headline defect: the 5-point grid flipped the extensive margin** (zero restricters mid-shock where the converged answer had two or three). Also: saturation at the τ bound in 9/20 multi-grain scenarios; no convergence flag; revenue term never switched on. |
| `d747de6`, `795ee84`, `a2abb06` | `sheaf/dynamic_policy.py`, `scripts/score_gate2_beta.py`, `tests/test_gate2_policy_beta.py`, `diagnostics/GATE2_PLAN.md` | Gate 2 beta on the retired 24-step Python host. Russia and Kazakhstan; τ_t = τ_on when S/S_calm < 0.85 in the shock year; nested year-grid best response W(τ) = Σ p X − α·(s_gov − S̄)²₊. All eight bars passed; the cascade was harvest diversion, not ban-on-ban. |
| `c36366c` | `overleaf/gate2_assessment/` | Write-up of the beta. |

Lessons carried into this spec: keep a continuous solver or a grid-refinement step, always report grid sensitivity, flag saturation at the strategy bound, return convergence diagnostics, and test that every weight in the payoff is actually reachable.

### a.3 Agrimate's restriction mechanism (baseline to cite)

- Kuhla et al. (2025), main text Eq. 4a–b: restrictions are quantity restrictions (cf. Suppl. Sec. D.6). The supplier moves the expected restricted share Δ̂ of its optimal international supply to its domestic market over the horizon. Suppliers cannot foresee restrictions; once one is implemented, the issuing region's supplier knows its announced duration but not later changes, and re-plans whenever it is tightened or relaxed (motivated by AMIS practice of announcing restrictions with an expiry). [doc, quoted from the paper]
- Supplement sections (ToC): D.3 process scheduling, D.6 input data, D.7.1.2 policy update, D.7.1.3 sales. Equation numbers D.2 (restriction expectation) and D.3–D.6 (sales) come from an earlier agent's notes. [guess: verify against the PDF]
- Code: `export_restriction_step!` (`agents/producer.jl` l. 38) fills `export_restrictions[1:N_hor]` from `export_restriction_dict[(t+n−1, region)]`, carrying a value forward only while it is unchanged (`pol_hor = true`). `sales_step!` cuts foreign deliveries by `export_restriction`. `policy_implementation_step!` (l. 342) moves `optimal_sales_foreign · Δ` to domestic over steps 2…N_hor. Purchasers move demand shares away from restricting suppliers with timescale τ_a = 0.2 yr under `switch_preference` (`agents/consumer.jl` l. 225–299). [verified]
- Tax equivalence inside Agrimate: off the `two_markets` path, `export_tax_factor = (1 − Δ)^(−1/σ)` multiplies the purchaser's offer price, and the purchaser inverts it as Δ = 1 − f^(−σ) (`producer.jl` l. 380, `consumer.jl` l. 215, 254). The accepted wheat runs use `two_markets = true`, where only the quantity share acts. [verified code; that accepted runs use `two_markets = true` is from `GATE1_DESIGN.md`]
- Input: country-level restriction rows (`Exporter, From, To, Value`) are scaled by each country's share of its region's extra-regional exports in `aggregate_export_restrictions` (`src/preprocess.jl` l. 113) and become `export_restriction_dict[(t, region)]`. [verified]

### a.4 Interfaces the toy must eventually plug into

1. **Write point.** `InputData.export_restriction_dict::Dict{Tuple{Int,String},Float64}`, one per crop. Today it is filled once before the run; an endogenous layer would have to write it between steps. [verified]
2. **Read point.** Supplier and purchaser fields listed in a.1, and the observation variables already written to NetCDF (`harvest`, `producer storage`, `consumer storage`, `sales domestic`, `sales foreign`, `transaction price`, `transaction quantity`, `consumer price`, `export restriction`, `restricted export`, …). [verified `run/observation.jl`]
3. **Calm reference.** An undisturbed run per crop, already used by Gate 1 for P̄ (`coupling.jl` reference sidecar). The same mechanism would provide S_calm and P_calm for calm-relative triggers. [verified for P̄; extending to S is a proposal]
4. **Language barrier.** No Julia–Python bridge (PyCall, PythonCall) is in the pinned Manifest, and adding one is a package change the repo forbids. [verified] So a Python `StrategicLayer` cannot be called inside an Agrimate step without breaking that rule. Realistic paths: (i) port the accepted rule to Julia, with the Python toy as reference implementation and shared test vectors; (ii) offline two-pass (open run, compute decisions, rerun), as the old beta did; (iii) a persistent process exchanging files each step (slow; 312 handshakes per run). [guess about feasibility of (iii)]

---

## (b) Model specification

Notation follows Agrimate where possible: i exporters, R rest-of-world importer, g crops, p prices as indices, quantities in 1000 t per period.

### b.1 Market (one commodity)

Exporter i has realised production Q_i = Q̄_i (1 − s_i), with shock s_i ∈ [0, 1). Supply is fixed within a period (harvested grain); an optional stock release Z_i adds to it (§b.7).

Domestic demand, constant elasticity (default) or linear (closed-form checks):

  D_i(p) = A_i p^{−ε_i}   or   D_i(p) = a_i − b_i p.

An ad valorem export tax t_i ≥ 0 separates the domestic and world price, p_i = p_w / (1 + t_i). Exports are

  X_i(p_w, t_i) = max{0, Q_i + Z_i − D_i(p_w/(1 + t_i))}.

A ban is the limit t_i → ∞, implemented exactly as X_i = 0 with the autarky price p_i^A solving D_i(p_i^A) = Q_i + Z_i. Any tax with t_i ≥ p_w/p_i^A − 1 is a de facto ban, which makes "ban as the limiting case" precise.

Rest-of-world net import demand: M(p_w) = A_R p_w^{−ε_R} − Q_R.

World-price clearing: Σ_i X_i(p_w, t_i) = M(p_w).

The left side is non-decreasing and the right side strictly decreasing in p_w, so the clearing price is unique and bracketable (Brent's method). Reference prices are normalised so that p_w = p_i = 1 with no shock and no policy, matching Agrimate's index.

### b.2 Policy space

- Continuous: t_i ∈ [0, t̄], with t̄ reported and saturation flagged (audit F10).
- Discrete: a grid T = {t^(1), …, t^(K)} including 0 and "ban". Grid refinement around the coarse optimum is built in, and every headline result reports K-sensitivity (audit F3).
- The game object stores the strategy sets and, for discrete games, the full payoff tensor U[i, k_1, …, k_N], saved as an inspectable array. Solvers only read U or call `payoff(profile)`; payoffs are never computed inside solver code (needed for the later quantised version).

### b.3 Government objective

Welfare changes are measured against the no-shock, no-policy reference (p = 1), because consumer surplus levels are infinite for inelastic constant-elasticity demand (ε < 1, the realistic case for grains):

  ΔCS_i = −∫_1^{p_i} D_i(q) dq,  ΔPS_i = ∫_1^{p_i} S_i(q) dq = Q_i (p_i − 1) for fixed supply,  Rev_i = t_i p_i X_i = (p_w − p_i) X_i,

  W_i(t) = w_C ΔCS_i + w_P ΔPS_i + w_R Rev_i − w_V Φ(p_i),

with Φ either a level penalty (p_i − p̄_i)²₊ (as in the old SHEAF game) or a deviation penalty (p_i − 1)². All weights are per-country parameters; they are where the political economy and the typology live (§b.8). Importer welfare W_R = ΔCS_R + ΔPS_R is reported, not optimised.

### b.4 Outputs

- World price p_w and domestic prices p_i.
- **Price amplification**, the key metric: A = (p_w^c − 1)/(p_w^B − 1), where c is a solution concept and B a baseline; reported for each baseline in b.5 and as a decomposition.
- Cascade size: number and export-weighted share of exporters with t_i > t_min (t_min stated; bans counted separately).
- Trade lost: Σ_i X_i^B − Σ_i X_i^c (1000 t).
- Welfare by country, including the importer.
- Convergence diagnostics: iterations, converged flag, ε-Nash gap on the grid and on the continuum.

### b.5 Solution concepts (common interface)

`Solver.solve(game, state, rng) -> PolicyProfile` (pure: vector t; mixed: distribution over T; plus diagnostics).

1. **Non-strategic baselines.** These need a decision (D3), because the brief's "non-strategic" is ambiguous:
   - B0, no policy: t ≡ 0.
   - B1, own-shock rule: t_i = f(s_i), ignoring prices.
   - B2, price-taking insulation: each exporter sets t_i to hold p_i at target taking p_w as given, iterated until consistent. This is the Martin and Anderson collective-action mechanism. It already amplifies prices without anyone reasoning about anyone else.

   Proposal: report A against B0, and decompose (B2 − B0) as the insulation effect and (concept − B2) as the strategic-interaction effect. That directly answers "how much worse does the cascade get when exporters react to each other".
2. **Pure Nash.** Continuous: simultaneous or Gauss–Seidel best response with a convergence flag and multi-start. Discrete: exhaustive check on U for N·K small; otherwise best-response iteration with ε-gap verification.
3. **Mixed Nash.** Exact support enumeration for two players; for N > 2, the limit of the logit QRE path as λ grows (McKelvey and Palfrey 1995), with an ε-Nash certificate. All mixed equilibria for N > 2 are not guaranteed to be found; the report says so.
4. **Logit QRE.** σ_i(k) ∝ exp(λ ū_i(k, σ_{−i})), solved by homotopy in λ from 0 (uniform) upward.
5. **Level-k.** L0 = the chosen baseline (B0 or B2); Lk best-responds to everyone at L(k−1); k = 0…4. A Poisson cognitive hierarchy is proposed, not built.
6. **Learning dynamics.** Best-response dynamics, fictitious play, and Roth–Erev reinforcement (seeded), over rounds r. Whether rounds are solver iterations within one period or real Agrimate steps is decision D4.
7. **Contagion.** Restrict at intensity t^on when the export-weighted share of peers restricting last round is at least θ_i, or when own shock exceeds θ_s (Granovetter 1978; Giordani, Rocha and Ruta 2016).
8. **Blended rule (from GATE2_FOUNDATIONS).** t_i = (1 − ω_i) t_i^{contagion} + ω_i t_i^{BR}. Here it is one concept among many, not the default. Proposed, low cost because it composes 6 and 7.

Robustness rule (brief): every headline result is shown for all concepts; results that hold under only one are flagged.

### b.6 Two substitutable commodities

Mirror Gate 1 rather than invent a demand system:

  D_i^g(p^g, p^h) = A_i^g (p^g)^{−ε^g} (p^h)^{η_gh},  η_gh = ξ ρ_gh ε^g,

with ρ and ξ ∈ {0, 0.3, 0.6} as in `GATE1_DESIGN.md`, and the same form for the importer. At ξ = 0 the commodities separate exactly (a unit test). Clearing becomes a two-dimensional root solve; with η ≥ 0 demand satisfies gross substitutes, so the equilibrium is unique. Actions are per commodity, t_i^g. Like Gate 1, this is not Slutsky-symmetric; the docs say so. A symmetric variant is possible but would no longer mirror Gate 1 (decision D7).

### b.7 Time and stocks

The brief asks for a minimal conservation test (supply = demand + stock change) and for SHEAF's time step. Proposal:

- Phase 1 core: a static stage game, one period.
- Repeated version: 24 periods per year, harvest arriving at a region-specific calendar step, stocks carried over with a simple release rule Z_{i,τ} = κ S_{i,τ}, and the stage game replayed each period on the current state. Conservation: S_{i,τ+1} = S_{i,τ} + H_{i,τ} − D_{i,τ} − X_{i,τ}, exact to machine precision.

This keeps Agrimate's clock without importing its agents (decision D5).

### b.8 How earlier ideas fit the brief

| Idea (source) | Fit with brief | Treatment |
|---|---|---|
| Blended ω rule (GATE2_FOUNDATIONS) | Fits as a concept; conflicts with the repo's choice of it as *the* behavioural rule. The brief requires robustness across concepts. | Concept 8, not the default. |
| Nash as nested limit, not default (repo) | Agrees with the brief. | Same. |
| Headey clock: slow types, fast actions (GAME_CLOCK) | Fits. Welfare weights are slow types; t is a fast action in the repeated version. | b.7; D4. |
| Calm-relative stock trigger S/S_calm | Needed only in the repeated version. | Contagion and B1 triggers use it there. |
| Typology (big exporter, sensitive consumers, export-dependent farmers) | Fits as weight presets (w_C high, w_P high, market share) and as an experiment: same withheld volume from different types. | Config presets and experiment E6. |
| Duration limit (storage fills, Indonesia 2022) | Needs stocks; small. | Repeated version only; propose. |
| Importer market-share loss (Agrimate τ_a) | Dynamic; beyond the brief's minimal toy. | Propose for the port, not the toy. |
| Fat-tailed and correlated shocks, ruin, convexity, ergodicity (first plan) | The brief cites Taleb against equilibrium assumptions, not for fat-tailed shocks, and asks to keep the toy small. | One cheap switch (shock distribution in config) plus a convexity check from the sensitivity runs. Ruin metrics and the ergodicity analysis are proposed, not built (D8). |
| Out-of-sample test with a held-out episode (typology guardrails) | Same as the brief. | b.9. |

### b.9 Verification and validation

Unit tests: clearing residual below 1e−10; conservation; payoff components against hand calculations; ban equals the autarky limit.

Analytical checks:
- Zero shock with B0 or B2 gives t = 0 for all concepts.
- Small-country limit: as Q̄_i/ΣQ̄ → 0, ∂p_w/∂t_i → 0, so i's best response stops depending on t_{−i} and the strategic-interaction part of A vanishes. Pure insulation (B2) does not vanish; the test targets the interaction term only.
- Symmetric two-exporter linear case: closed-form best responses and symmetric Nash, derived in the docs and matched to 1e−8; plus a hand-computed 2×2 open/ban game.
- QRE: λ → 0 gives uniform play exactly; as λ grows the principal branch converges to a Nash equilibrium (in general one of them, not necessarily a chosen one; the test checks the ε-gap goes to 0).

Sensitivity: Morris screening, then Sobol on the survivors, over elasticities, weights, shock size, N, λ and k. SALib is the natural tool; it is an extra dependency beyond numpy/scipy (D9).

Out of sample, defined operationally. Unit: exporter (Agrimate region, or country where data allow) × commodity × month within episode windows. Targets: restriction onset (binary), and the monthly export-weighted share of supply under restriction. Inputs: only information available at the time (production anomalies, lagged prices). Fit slow types and thresholds on 2007–08; test on 2010–11 and 2022, and on 2023 rice if rice is in scope. "Gate 2 beats the non-strategic baseline" means a lower held-out Brier score for onset **and** lower error on the share series than B1 and B2 with the same number of fitted parameters, with a paired block-bootstrap interval that excludes zero. The rule is written down before any data are scored. With four episodes the intervals will be wide; that is reported as a limitation, not hidden. Loaders read user-supplied AMIS/OECD and IFPRI files; no data are invented, and missing files raise errors.

### b.10 StrategicLayer and the Agrimate mapping

```python
@dataclass(frozen=True)
class MarketState:
    t: int                                # Agrimate step, 1-based, 24 per year
    regions: tuple[str, ...]              # Agrimate region ids
    crops: tuple[str, ...]                # ("wheat",) or ("wheat", "rice", "maize")
    world_price: np.ndarray               # [crop], index ~1
    harvest: np.ndarray                   # [crop, region], 1000 t per step
    expected_harvest: np.ndarray          # [crop, region, horizon]
    producer_storage: np.ndarray          # [crop, region]
    consumer_storage: np.ndarray          # [crop, region]
    sales_domestic: np.ndarray            # [crop, region]
    sales_foreign: np.ndarray             # [crop, region]
    consumer_price: np.ndarray            # [crop, region]
    trade_flows: np.ndarray               # [crop, region, region]
    restriction_prev: np.ndarray          # [crop, region], Agrimate Δ in [0, 1]
    calm_storage: np.ndarray              # [crop, region], undisturbed run, same step
    calm_price: np.ndarray                # [crop, region]

@dataclass(frozen=True)
class PolicyDecision:
    restriction_share: np.ndarray         # [crop, region], Δ in [0, 1]
    tax_equivalent: np.ndarray            # [crop, region], for reporting
    expiry_step: np.ndarray               # [crop, region], announced end
    diagnostics: dict

class StrategicLayer(Protocol):
    def decide(self, state: MarketState, rng: np.random.Generator) -> PolicyDecision: ...
```

No global state; a seeded `Generator` is passed in.

**Mapping onto Agrimate.**
- **When it runs.** A new phase at the top of `step!` at step t, before `export_restriction_step!`, reading end-of-(t−1) state. This is the Headey clock: actions every step, types fixed per run.
- **What it writes.** `export_restriction_dict[(t + n, region)] = Δ` for n = 0 … expiry − t. With `pol_hor = true`, `export_restriction_step!` then gives the supplier the announced duration. Changing the value later triggers Agrimate's existing re-planning. `policy_implementation_step!` and `sales_step!` are untouched, as `DEVELOPMENT.md` already requires.
- **Coupled crops.** Under `step_coupled!`, one dict per crop's `InputData`.
- **Regions, not countries.** Decisions are per Agrimate region. A country inside an aggregate region (Vietnam and Thailand inside Southeast Asia, Egypt inside Northern Africa for some region sets) cannot act alone. The country-to-region scaling in `aggregate_export_restrictions` would be bypassed or reapplied (question for PIK).
- **Tax to quantity.** The toy chooses t; Agrimate needs Δ. Two conversions (decision D2):
  - Q1, toy-consistent: Δ_i = 1 − X_i(t)/X_i(0) at the toy's clearing, the share of trade actually withheld.
  - Q2, Agrimate's own Armington map: Δ = 1 − (1 + t)^{−σ} with σ = 2. For example, t = 0.1 gives 0.17, t = 0.25 gives 0.36, t = 1 gives 0.75.

  Q2 is used by Agrimate only off the `two_markets` path. I recommend Q1, or making Δ the toy's action outright.
- **Language.** See a.4: a Julia port of the accepted rule, with the toy as the reference oracle, is the realistic path under the no-Pkg rule.

**Open questions for PIK (Kuhla, Otto, Kubiczek).**
1. Is writing `export_restriction_dict` between steps compatible with how `pol_hor` and supplier re-planning were meant to work?
2. Should a government layer read purchaser (strategic) storage, supplier storage, or both?
3. Is the Armington tax-equivalence path still supported, or legacy?
4. How should restrictions by countries inside aggregate regions be represented?
5. What is the status of the rice instability found on the v2 inputs?
6. Does the group have unpublished endogenous-restriction work to align with?

---

## (c) File and module plan

New standalone repo (name to confirm, e.g. `exportgame`), outside sheaf-model; Python 3.11+, numpy, scipy, pytest, PyYAML; MkDocs site mirroring `mjpuma/cropsubstitution`.

```
toy_export_game/
  __init__.py
  types.py            # MarketState, PolicyDecision, PolicyProfile, config dataclasses (units in docstrings)
  markets.py          # demand/supply forms, X_i(p_w, t), clearing (1- and 2-commodity), autarky/ban, conservation
  policies.py         # strategy sets (continuous, grid with refinement), tax <-> Δ conversions (Q1, Q2)
  payoffs.py          # ΔCS, ΔPS, revenue, penalties, W_i; Game object; payoff tensor build/save/load
  metrics.py          # amplification + decomposition, cascade size, trade lost, welfare table, ε-Nash gap
  shocks.py           # deterministic and seeded shock draws (Gaussian default; Student-t switch)
  dynamics.py         # repeated 24-period version with stocks (proposal-gated)
  solvers/
    base.py           # Solver protocol, result + diagnostics
    baseline.py       # B0, B1, B2
    nash.py           # pure (continuous BR, grid enumeration), mixed (2-player support enumeration)
    qre.py            # logit QRE homotopy; large-λ limit for N>2 mixed
    levelk.py
    learning.py       # BR dynamics, fictitious play, Roth–Erev
    contagion.py      # threshold rule; blended ω rule
  strategic_layer.py  # StrategicLayer protocol + reference implementation wrapping any solver
  data/
    loaders.py        # AMIS/OECD and IFPRI readers; schema checks; no bundled data
  validation/
    oos.py            # pre-registered out-of-sample scoring (Brier, share-series error, block bootstrap)
experiments/
  configs/*.yaml      # one file per experiment, seed included
  run.py              # config -> results (NetCDF or Parquet) + figures
  sensitivity.py      # Morris/Sobol (SALib if approved)
notebooks/
  exploration.ipynb   # amplification vs N, vs λ, cascade phase diagrams
tests/
  test_markets.py     # clearing, uniqueness bracket, conservation, ban = autarky
  test_payoffs.py     # hand-computed components
  test_limits.py      # zero shock, small country, symmetric 2-player closed form, QRE limits, ξ=0 separation
  test_solvers.py     # each concept on a hand-solved 2×2; grid-refinement regression (audit F3)
  test_layer.py       # determinism given seed, shapes/units, Δ in [0,1]
docs/                 # MkDocs: overview, mechanism, equations, rationale (incl. Taleb/Binmore), results,
                      # calculations, design choices, evidence, integration, glossary, references, reproduce
INTEGRATION.md        # §a.4 and §b.10 in full, PIK questions
README.md             # assumptions and what the model does not claim
```

Build order (after approval), each a small commit with tests first:

1. Markets and payoffs (one commodity).
2. B0, B1, B2 and pure Nash.
3. Two-player checks.
4. QRE and mixed Nash.
5. Level-k and learning.
6. Contagion and blend.
7. Metrics and the first experiments (amplification vs N).
8. Two commodities.
9. Sensitivity.
10. Data loaders and the out-of-sample scaffold.
11. Repeated 24-period version, if approved.
12. `INTEGRATION.md`, docs and notebook.

## Decisions needed from the user

- **D1** Repo name and whether it is public from the start (the substitution toy went public).
- **D2** Action variable: keep the export tax (brief) with conversion Q1 or Q2, or use Agrimate's quantity share Δ directly with a tax-equivalent for reporting.
- **D3** Which non-strategic baseline defines amplification: B0, B1 or B2. Proposal: B0 as the reference, with the B2 decomposition separating insulation from strategic interaction.
- **D4** Do learning rounds represent solver iterations within one period, or real time on the 24-step clock?
- **D5** Static stage game only in Phase 1, or also the repeated 24-period version with stocks.
- **D6** Players: stylized typology presets or named Agrimate regions (Russia, Ukraine, Kazakhstan, USA, EU-28, Argentina, Canada, Australia; India and Southeast Asia for rice), and wheat only or wheat plus rice for the single-commodity phase.
- **D7** Two-commodity demand: mirror Gate 1 (ξρε_d, not symmetric) or use a Slutsky-symmetric form.
- **D8** How much of the fat-tail, ruin and ergodicity agenda to include now: the cheap shock-distribution switch only, or ruin metrics too.
- **D9** Extra dependencies beyond numpy/scipy: SALib for sensitivity, a NetCDF or Parquet writer.
- **D10** Welfare penalty form: price level above target, or deviation from reference (volatility).
