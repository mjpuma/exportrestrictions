# Validation design (pre-registered; no data scored yet)

The rule below is fixed in `toy_export_game/validation/oos.py` before any
data are read.

**Unit.** Exporter (Agrimate region, or country where the data allow) ×
commodity × month, within episode windows.

**Targets.**
1. Restriction onset (binary).
2. The monthly export-weighted share of supply under restriction.

**Inputs.** Only information available at the time: production anomalies
and lagged prices.

**Episodes.**

| Episode | Months |
|---|---|
| 2007–08 (training) | 2007-07 to 2008-06 |
| 2010–11 (test) | 2010-07 to 2011-06 |
| 2022 (test) | 2022-02 to 2022-12 |

2023 rice is added only if rice is in scope. Behaviour types and thresholds
are fitted on 2007–08 only.

**Pass rule.** The model beats the non-strategic baseline only if both
conditions hold on held-out data:
1. its onset Brier score (Brier 1950) is lower than the baseline's; and
2. its share-series absolute error is lower than the baseline's.

Each difference must have a paired moving-block bootstrap interval (90 %,
block of 3 months) that excludes zero. The comparison is against B1
(own-shock rule) and B2 (price-taking insulation) with the same number of
fitted parameters.

**Limitation stated in advance.** With three or four episodes the
intervals will be wide. A failure to beat the baseline is reported as such.

## Data

Loaders read user-supplied files and bundle nothing. A missing file raises
`FileNotFoundError`. Column names of the downloaded files have not been
checked here, so each reader takes a `column_map`. Unknown measure labels
raise an error instead of being guessed.

- **OECD Database on Export Restrictions on Staple Crops.** Wheat, maize,
  rice and soybeans in the AMIS countries, 2007 onwards, annual updates.
  Measures: prohibitions, quotas, taxes, licensing, minimum export prices
  and customs restrictions.
- **IFPRI Food & Fertilizer Export Restrictions Tracker.** Live from March
  2020 and extended for 2022. It also includes a retrospective 2007–08
  dataset. No evidence was found that it covers 2010–11, so 2010–11 must
  come from the OECD/AMIS data.

Coverage gaps decide which episodes can be scored. They must be checked
when the files are in hand, not assumed.
