# Economic rationale

Grain export restrictions reappear in every major price spike. Governments face domestic political pressure to hold consumer prices down while collecting revenue or rents on scarce exports. Neighbours respond, and the world price moves again — the cascade Martin and Anderson (2012) emphasise.

## Why a toy game

Agrimate (Kuhla, Kubiczek & Otto 2025) models export restrictions as **quantity shares** \(\Delta\) of planned international sales diverted domestically, with rich agent heterogeneity and no Walrasian clearing. That fidelity makes it the right host for integrated runs, but it is heavy for comparing **solution concepts on identical payoffs** or for separating **insulation** from **strategic interaction**.

This repository is a reduced-form stage game that:

- uses the same \(\Delta\) action and tax-equivalent reporting where possible;
- encodes **behaviour types** (insulation-only, revenue-seeking, inactive) rather than one representative government;
- solves the **same payoff tensor** under Nash, QRE, level-\(k\), learning, contagion and non-strategic baselines;
- decomposes price amplification into a **Martin–Anderson insulation channel** (B2 − B0) and a **strategic part** (concept − B2).

It is a mechanism map onto Agrimate's restriction input, not a forecast of Agrimate magnitudes. Clearing is Walrasian; posted prices and rationing in the host can change quantitative answers (`INTEGRATION.md`).

## What each motive captures

| Motive | Typical weights | Literature anchor |
|---|---|---|
| Consumer surplus | high \(w_C\) | Political pressure in price spikes (Anderson & Nelgen 2012) |
| Producer surplus | high \(w_P\) | Farm income and export dependence |
| Rent or revenue | \(w_R > 0\) | Optimum-tariff / terms-of-trade logic (Johnson 1953–54; Gouel 2016) |
| Price target penalty | \(w_V\) | Domestic price ceiling as political constraint |

Whether government tax revenue should enter like producer income (\(w_R\) versus \(w_P\)) is an open typology question; the toy switches sharply as \(w_R\) approaches \(w_P\) (`novelty.md` N1).

## Trade cascades and contagion

Giordani, Rocha & Ruta (2016) model how importer and exporter policy interact; Headey (2011) stresses trade shocks in 2008. The contagion solver is a **threshold stylisation** of spillovers (Granovetter 1978), not an empirical replication of any one episode. Headline contagion amplification follows assumed ban depth and thresholds by construction.

## Non-claims

See `README.md` §“What the model does NOT claim”: no calibration to countries, no scored out-of-sample validation yet, no equilibrium selection, myopic governments in the repeated version.