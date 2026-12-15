# Behavior types (provisional)

Players in the toy are defined by **behavior type**, not by country. A type sets objective weights, the instrument, and optional crisis or contagion settings. Production, exports, elasticities and shocks stay with the player. Every value below is a **placeholder** until types are fitted to restriction records (OECD, IFPRI and related sources). Magnitudes are illustrative.

Full presets live in `toy_export_game/configs/types.yaml`. The government objective is

\[
W_i = w_c\,\Delta CS_i + w_p\,\Delta PS_i + w_r\,R_i - w_v A_i (p_i - \bar p_i)_+^2 - w_m L_i,
\]

with \(R_i\) the quota rent or export-tax revenue and \(L_i\) the sales withheld while rivals stay open (`w_m = 0` by default).

## Exporter types

| Type | Role in the toy | Distinctive settings |
|---|---|---|
| `insulating_large` | Large exporter that holds the home price near a target | Moderate \(w_v\), \(\bar p = 1.10\); share |
| `open_large` | Large exporter that rarely restricts in normal times | Low \(w_v\), high \(\bar p\); share |
| `lean_neighbor` | Smaller export-dependent neighbor | Moderate consumer weight; share |
| `consumer_protective` | Large producer, small exporter, sensitive consumers | High \(w_v\), low \(\bar p\); share |
| `revenue_seeking_large` | Large exporter that also values rent or tax revenue | \(w_r > 0\); tax (terms-of-trade motive) |
| `open_crisis_large` | Stays open in calm times; protects consumers in a severe **own** shortfall | Crisis block at 25% shortfall; higher contagion thresholds; small \(w_m\) |
| `committed_open` | Counterfactual that **cannot** restrict | Instrument `none` (never counted as restricting) |

## Importer types

| Type | Role | Notes |
|---|---|---|
| `passive_importer` | Default rest of world | Does not choose policy in the episode |
| `insulating_importer` | Reserved tariff-cutting insulator | Typed but not yet solvable |

## Optional blocks

- **Crisis.** When the player's own supply shortfall reaches a threshold, \(w_v\) and \(\bar p\) can switch. The same world price can therefore meet different responses depending on where the shortfall started (`crisis_origin` experiment).
- **Contagion.** Per-type \(\theta_s\), \(\theta_{\mathrm{peer}}\) and \(\Delta^{\mathrm{on}}\) override the Contagion solver. Contagion does not read crisis welfare weights.
- **Rivalry cost \(w_m\).** Penalizes withholding while rivals stay open; discourages moving first, not following (`rivalry` experiment).

## How to read these presets

Do not treat the numbers as estimates. Use them to ask: which mix of types produces strategic amplification, when a crisis at home differs from a crisis abroad, and how much assumed ban depth and thresholds drive Contagion. Replacing a type's weights or thresholds should leave the rest of the code unchanged.
