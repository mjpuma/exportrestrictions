# Integration with Agrimate-SHEAF

This toy is standalone. It does not edit `agrimate_julia/` and does not
start Gate 2 in sheaf-model, which waits on Gate 1 acceptance. This note
says how its `StrategicLayer` would map onto the Julia host once Gate 2 is
allowed.

## What the host already has

Facts verified in sheaf-model (see `proposal.md` §a):

- **Restrictions.** Agrimate restricts by a quantity share Δ ∈ [0, 1] of
  planned international sales, moved to the domestic market (Kuhla et al.
  2025, Eq. 4a–b; Suppl. D.6). It reads `export_restriction_dict[(t,
  region)]` in `export_restriction_step!` and applies it in
  `policy_implementation_step!`. The supplier re-plans when the
  restriction changes.
- **Clock.** 24 steps per year. Step order per supplier: harvest, then
  `export_restriction_step!`, then `sales_step!`. After the suppliers come
  `policy_implementation_step!` and `communication_step!`, then the
  purchasers.
- **Tax path.** The tax-equivalent path
  `export_tax_factor = (1 − Δ)^(−1/σ)` is used only off `two_markets`.
- **Language.** There is no Julia–Python bridge in the pinned Manifest, and
  adding one would be a package change the repo forbids.

## Mapping

| Toy | Agrimate |
|---|---|
| Player | An Agrimate region (not a country) with a behaviour type from the typology |
| Action Δ_i | `export_restriction_dict[(t + n, region)] = Δ` for n = 0 … expiry − t |
| `MarketState` | End-of-(t−1) observation variables: harvest, producer and consumer storage, domestic and foreign sales, consumer price, trade flows, previous restriction, plus the calm run's storage and price at the same step |
| Shock in the stage game | Calm-relative availability 1 − S/S^calm (the Gate 2 beta signal). This is an assumption; see question 2 |
| When the layer runs | A new phase at the top of `step!` at step t, before `export_restriction_step!` |
| Coupled crops | One dict per crop's `InputData` under `step_coupled!`; the two-commodity toy uses the Gate 1 ξρε_d term |
| Tax-equivalent | Reported only. Q1 (toy-consistent) or Q2 (Agrimate's Armington map) in `policies.py` |

**Path.** Port the agreed rule to Julia and use this Python package as the
reference oracle, with shared test vectors (state in, Δ out). An offline
two-pass run (open run, compute decisions, rerun) is a fallback for
experiments. A file-exchange process at every step is possible but slow
(312 handshakes per run).

## What carries over and what does not

- **Carries over:**
  - behaviour types and objective weights;
  - the decision rules (insulation, Nash best response, QRE, level-k,
    contagion);
  - the analytic checks (zero shock means no restriction; pure insulators
    give Nash = B2; the small-country limit).
- **Does not carry over:**
  - Walrasian clearing. Agrimate has posted offer prices, rationing and an
    export-weighted price index, so the toy's ∂p_w/∂Δ is only an
    approximation to how the host responds. A strategic government inside
    Agrimate needs its own price-response estimate, for example from the
    supplier's inverse demand.
  - Myopic stock release. The toy's stocks are a release rule, not
    Agrimate's optimised storage.

## Open questions for PIK (Kuhla, Otto, Kubiczek)

1. Is writing `export_restriction_dict` between steps compatible with how
   `pol_hor` and supplier re-planning were meant to work?
2. Should a government read purchaser (strategic) storage, supplier
   storage, or both? Is calm-relative availability a sensible shock
   signal?
3. Is the Armington tax-equivalence path still supported, or legacy?
4. How should restrictions by countries inside aggregate regions be
   represented, given the scaling in `aggregate_export_restrictions`?
5. What is the status of the rice instability seen on the v2 inputs?
6. Does the group have unpublished endogenous-restriction work to align
   with?
7. New from the toy: does an Agrimate restriction create a rent anyone
   values? If not, the w_r of every type is 0 in the host. A Nash layer
   would then reproduce rule-based insulation (`novelty.md` N1), and
   strategic interaction would need an explicit revenue or terms-of-trade
   term.
