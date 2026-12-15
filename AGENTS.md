# AGENTS.md

Instructions for coding agents (Grok Build, Claude, Cursor) working in this repository.

## What this is

A toy model of grain export restrictions. N exporting governments each choose how much of their exports to hold back after a harvest shock. The same game is solved under many decision rules, to see how much of the world price rise comes from the rule itself. It is built to map onto Agrimate later. Magnitudes are illustrative, not calibrated.

## Commands

```bash
pip install -e '.[experiments,test]'
pytest                                                           # 1-2 minutes
python -m toy_export_game.experiments.run --all --out results    # about 4 minutes
python -m toy_export_game.experiments.run toy_export_game/experiments/configs/concepts.yaml --out results
```

Build the site exactly as CI does:

```bash
pip install -r requirements-docs.txt
python docs/generate_approach_plots.py
python docs/sync_docs.py
mkdocs build --strict
```

## Where things are

| Path | Contents |
|---|---|
| `toy_export_game/markets.py`, `markets2.py` | Market clearing, one and two commodities |
| `toy_export_game/payoffs.py` | Government welfare and the `Game` every solver takes |
| `toy_export_game/types.py`, `typology.py`, `configs/types.yaml` | Behavior types and players |
| `toy_export_game/solvers/` | One file per family of decision rules |
| `toy_export_game/dynamics.py` | The only run with calendar time (24 steps a year, stocks, harvests) |
| `toy_export_game/experiments/` | Runner and one YAML config per experiment |
| `EQUATIONS.md`, `approach-*.md`, `RESULTS.md`, `TYPOLOGY.md` | Source text of the website |

## Rules

1. **Keep existing results fixed.** New features are off by default. Before and after a change, run all experiments and compare `results.json`, ignoring timings. If a number moves, say which and why in the commit message.
2. **Every player keeps its own data.** Types share goals and decision settings. Production, exports, elasticity and shocks belong to the player. Do not merge players of one type into a single player: that makes them act as a cartel.
3. **Keep solvers general in the number of players.** `MixedNash2` is the one two-player exception. Methods that use the payoff table grow as K^N (K grid points, N players), so use continuous solvers for large N.
4. **Respect exporters that cannot act.** A player with instrument `none` never restricts and is never counted as restricting (`market.can_act`).
5. **Do not present placeholders as estimates.** Every value in `types.yaml` is provisional until fitted to restriction data.
6. **Test what you add.** Check new behavior against a hand calculation or closed form where one exists.

## Website

- The site is built from `main` by `.github/workflows/pages.yml`. **Every push to `main` publishes it**, if the tests and the strict build pass.
- Edit the Markdown at the repository root. `docs/*.md` is generated and ignored by git, except `docs/glossary.md`.
- A new page needs an entry in `PAGES` in `docs/sync_docs.py` and in `nav` in `mkdocs.yml`.
- Generate figures with a script, so they can be reproduced.

## Current status (December 2026)

Recently added, all off by default:

- **Crisis regime** (`Crisis` in `types.py`): a government's own shortfall past a threshold switches it to stricter protection of its home price. Used by the type `open_crisis_large`, with a 25% placeholder threshold.
- **Contagion thresholds by type** (`ContagionParams`), and `spread_thresholds` to vary them slightly between exporters.
- **Rivalry cost** (`w_m`): withholding sales costs more while rivals stay open. It discourages going first, not following.
- **Experiments:** `crisis_origin`, `rivalry`, `threshold_spread`.

Known limits:

- Importers are passive, and an exporter cannot become an importer when its surplus is gone.
- There is one world price, with no bilateral trade.
- Crisis regimes and `w_m` work with one commodity only.
- QRE at λ = 100 is well above Nash. Use λ near 10,000 as a stand-in for Nash.

Possible next steps, to confirm with the maintainer first:

- Assign types by region and crop from OECD and IFPRI restriction records, then test them on 2022.
- Replace the payoff table with sampling, so that QRE and the learning rules can handle Agrimate's 27 regions.
- Add site pages that explain each experiment as forcing, response and lesson.
