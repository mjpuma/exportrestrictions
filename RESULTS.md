# Toy results (illustrative)

All magnitudes below come from the default experiment configs in `toy_export_game/experiments/configs/` and the figures in `figures/`. They are **illustrative orders of magnitude** for wheat-like parameters, not empirical estimates. Behavior-type presets are [provisional](TYPOLOGY.md).

## Six headline patterns

1. **With only insulating types, strategic amplification is zero.** A government that cares only about its own domestic price has a dominant target price, so Nash = price-taking insulation = level-\(k\) (as \(k\) grows) = best-response dynamics, for both share and tax instruments (closed form in `analysis.py`).

2. **The strategic part depends on the mix of types.** It appears only when types value the world price through rent or revenue. In a symmetric four-exporter market with a 25 % shock, the strategic part of amplification is 0, 0.02, 0.11, 0.20 and 0.29 with 0–4 revenue-seeking players (`figures/strategic_part_vs_type_mix.png`).

3. **The rent motive switches on sharply** as \(w_r\) approaches \(w_p\). Whether revenue is valued like producer income is a first-order typology question (`figures/world_price_vs_wr.png`).

4. **The joint-versus-unilateral multiplier is not behavior.** With insulators only, the ratio of the joint price rise to the sum of unilateral rises (about 1.11 in the default config) is **price convexity**, not extra withholding because others restrict (`novelty.md` N2).

5. **Off-equilibrium concepts mostly measure their assumptions.** QRE and reinforcement learning raise prices through noise. Contagion amplification (about 2.9 in the default run) follows assumed ban depth and thresholds. Exporters that cannot restrict (`instrument: none`) never enter Contagion's cascade count.

6. **Coarse grids change who restricts** when \(w_r > 0\) (2 versus 4 players), so continuous best responses are always checked.

## Crisis origin, rivalry and threshold spread

Three experiments (off by default relative to the older portfolio) isolate levers that types can carry.

### Crisis origin (`crisis_origin.yaml`)

**Forcing.** Retype one large exporter as either `open_large` or `open_crisis_large`. Apply the same shock size at home, only abroad, or everywhere.

**Response.** Under Nash and B2, `open_crisis_large` restricts when its **own** shortfall crosses the crisis threshold and stays open when the same-sized shock is only abroad. Contagion is different: peers that still use the solver's lower shock threshold can tip the crisis type through peer share even when the shortfall is abroad (`figures/crisis_origin_player_delta.png`).

**Lesson.** Crisis welfare regimes change payoff-based concepts by origin. Contagion changes only through thresholds; do not read a Contagion abroad cascade as a failure of the crisis switch.

### Rivalry cost (`rivalry.yaml`)

**Forcing.** Symmetric markets of insulators or revenue-seekers; vary \(w_m\); shock one exporter or all.

**Response.** For revenue-seekers with a unilateral shock, mean Nash restriction and the Nash world price fall toward the no-policy baseline as \(w_m\) rises (`figures/rivalry_vs_wm.png`). Insulators are barely moved: they were not restricting for rent.

**Lesson.** \(w_m\) discourages going first while rivals stay open; it is not a substitute for fitting who values rent.

### Threshold spread (`threshold_spread.yaml`)

**Forcing.** Eight identical insulators under Contagion; shared thresholds (`sd = 0`) versus log-normal draws around the type median (`sd > 0`).

**Response.** With shared thresholds the cascade is all-or-nothing at the common shock threshold. With dispersed thresholds, mean cascade size rises smoothly through the threshold region (`figures/threshold_spread_cascade.png`).

**Lesson.** Identical types need not switch together; small threshold heterogeneity softens the knife-edge cascade.

## Figures from default runs

| Figure | Experiment |
|---|---|
| `amplification_by_concept.png` | `concepts.yaml` |
| `strategic_part_vs_type_mix.png` | `type_mix.yaml` |
| `world_price_vs_wr.png` | `wr_sweep.yaml` |
| `world_price_vs_lambda.png` | `amp_vs_lambda.yaml` |
| `amplification_vs_n.png` | `amp_vs_n.yaml` |
| `cascade_phase_diagram.png` | `cascade_phase.yaml` |
| `dynamic_price_paths.png` | `dynamics.yaml` |
| `price_exceedance.png` | `shock_tails.yaml` |
| `morris_mu_star.png` | Morris screening in `experiments/sensitivity.py` |
| `crisis_origin_player_delta.png` | `crisis_origin.yaml` |
| `rivalry_vs_wm.png` | `rivalry.yaml` |
| `threshold_spread_cascade.png` | `threshold_spread.yaml` |

Morris screening (see `results/sensitivity/` when regenerated locally) shows the largest player's \(w_r\) drives Nash amplification and the strategic part, \(\lambda\) drives QRE, and assumed ban depth drives contagion. Amplification ratios are ill-conditioned for very small shocks where the B0 denominator is near zero.

Regenerate figures:

```bash
pip install -e '.[experiments,test]'
pytest
python -m toy_export_game.experiments.run --all --out results
python -m toy_export_game.experiments.sensitivity --out results/sensitivity
cp results/crisis_origin/*.png results/rivalry/*.png results/threshold_spread/*.png figures/
```

Committed copies under `figures/` match the last full run in the development tree.
