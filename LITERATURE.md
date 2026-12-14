# Literature: what each modelling choice rests on

Citations were checked on 2026-12-14 against Crossref, OpenAlex, IDEAS/RePEc
and publisher or catalogue pages by a separate checking pass. The status
column says what was found. "Corrected" means the draft reference was wrong
and is fixed here. Relevance notes come from abstracts or summaries that were
actually read. Where only secondary sources were read, the note says so.

## Modelling choices and their grounding

| Choice in the toy | Where in code | Grounding |
|---|---|---|
| Action is the quantity share Δ withheld from free exports; ban = autarky | `markets.py` | Kuhla, Kubiczek & Otto (2025), main text Eq. 4a–b and Suppl. D.6/D.7.1.2 (Agrimate's restriction moves a share of planned international sales to the domestic market) |
| Tax-equivalent t = p_w/p_i − 1; Q1 conversion | `markets.py`, `policies.py` | Bhagwati (1965): under competition, tariffs and quotas are equivalent. Rodriguez (1974): they are not equivalent under retaliation, which is why the toy reports both actions |
| Q2 conversion Δ = 1 − (1+t)^−σ, σ = 2 | `policies.py` | Agrimate's Armington tax path (Kuhla et al. 2025, Suppl. D.7.1.2), used only off `two_markets` |
| Welfare = CS + PS + w_r·rent − penalty on price above target | `payoffs.py`, `types.py` | Political-economy motive for insulation: Martin & Anderson (2012); Anderson & Nelgen (2012). Penalty form from the retired SHEAF game (sheaf-model `1c78376`) |
| w_r > 0 is the terms-of-trade (optimum-tariff) motive | `types.py`, `analysis.py` | Johnson (1953–54); Gouel (2016), whose government objective includes terms of trade; Bouët & Laborde Debucquet (2012) |
| No-policy baseline B0 and price-taking insulation B2; decomposition into insulation and strategic parts | `solvers/baseline.py`, `metrics.py` | Martin & Anderson (2011 WP; 2012 AJAE): insulation as a collective-action problem; about 45 % of the 2006–08 rice price rise and 30 % of the wheat rise (WP abstract; the body text says 2005–08, more than 45 % and 29 %) |
| Multiplier and strategic complementarity | `metrics.py`, `novelty.md` N2 | Giordani, Rocha & Ruta (2016). Their theory model was not read in full here, so N2's comparison with it is flagged |
| Trade shocks drove the 2008 overshooting | motivation | Headey (2011) |
| Policy options and WTO disciplines | `INTEGRATION.md` | Anania (2013); Mitra & Josling (2009) |
| Empirical domestic effects of 2007/08 wheat controls | validation targets | Götz, Glauben & Brümmer (2013) |
| Logit QRE; λ path | `solvers/qre.py` | McKelvey & Palfrey (1995). Turocy (2005) for homotopy continuation; the toy uses simple warm-start continuation, not Turocy's method |
| Level-k and cognitive hierarchy | `solvers/levelk.py` | Nagel (1995); Stahl & Wilson (1995); Camerer, Ho & Chong (2004). The toy implements level-k (best response to level k−1), not the Poisson CH mixture |
| Fictitious play | `solvers/learning.py` | Brown (1951); Robinson (1951); Fudenberg & Levine (1998) |
| Roth–Erev reinforcement with forgetting and experimentation | `solvers/learning.py` | Roth & Erev (1995); Erev & Roth (1998) |
| Threshold contagion | `solvers/contagion.py` | Granovetter (1978); Watts (2002); empirical spillover in Giordani et al. (2016) |
| Morris screening, then Sobol indices via SALib | `experiments/sensitivity.py` | Morris (1991); Saltelli et al. (2010); Herman & Usher (2017) |
| One fat-tail switch (Student-t shocks) | `shocks.py` | Taleb (2020) |
| Small-world caution about equilibrium assumptions | `README.md` | Savage (1954); Binmore (2009) |
| Brier score for onset forecasts | `validation/oos.py` | Brier (1950) |
| Restriction data sources | `data/loaders.py`, `VALIDATION.md` | OECD Database on Export Restrictions on Staple Crops (feeds the AMIS Policy Database); IFPRI Food & Fertilizer Export Restrictions Tracker (Laborde Debucquet & Mamun 2022 documentation) |

## Reference list

| Reference | Status |
|---|---|
| Anania, G. (2013). *Agricultural Export Restrictions and the WTO: What Options do Policy-Makers Have for Promoting Food Security?* ICTSD Issue Paper 50. doi:10.7215/ap_ip_20131115 | verified |
| Anderson, K. & Nelgen, S. (2012). Trade barrier volatility and agricultural price stabilization. *World Development* 40(1): 36–48. doi:10.1016/j.worlddev.2011.05.018 | verified |
| Baake, P. & Huck, S. (2013). Crop failures and export tariffs. DIW Berlin Discussion Paper 1342. doi:10.2139/ssrn.2387510 | verified (no journal version found) |
| Bhagwati, J. N. (1965). On the equivalence of tariffs and quotas. In Baldwin et al. (eds), *Trade, Growth, and the Balance of Payments*, Rand McNally, 53–67 | verified; pages taken from citing works |
| Binmore, K. (2009). *Rational Decisions*. Princeton University Press. doi:10.1515/9781400833092 | verified |
| Bouët, A. & Laborde Debucquet, D. (2012). Food crisis and export taxation: the cost of non-cooperative trade policies. *Review of World Economics* 148(1): 209–233. doi:10.1007/s10290-011-0108-8 | verified |
| Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review* 78(1): 1–3. doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2 | verified (Crossref, this run) |
| Brown, G. W. (1951). Iterative solution of games by fictitious play. In Koopmans (ed.), *Activity Analysis of Production and Allocation*, Wiley, 374–376 | verified |
| Camerer, C. F., Ho, T.-H. & Chong, J.-K. (2004). A cognitive hierarchy model of games. *QJE* 119(3): 861–898. doi:10.1162/0033553041502225 | verified |
| Erev, I. & Roth, A. E. (1998). Predicting how people play games. *AER* 88(4): 848–881 | verified |
| Fudenberg, D. & Levine, D. K. (1998). *The Theory of Learning in Games*. MIT Press | verified |
| Giordani, P. E., Rocha, N. & Ruta, M. (2016). Food prices and the multiplier effect of trade policy. *J. Int. Econ.* 101: **102–122**. doi:10.1016/j.jinteco.2016.04.001 | **corrected** (the draft gave pages 55–69) |
| Götz, L., Glauben, T. & Brümmer, B. (2013). Wheat export restrictions and domestic market effects in Russia and Ukraine during the food crisis. *Food Policy* 38: 214–226. doi:10.1016/j.foodpol.2012.12.001 | verified |
| Gouel, C. (2016). Trade policy coordination and food price volatility. *AJAE* 98(4): 1018–1037. doi:10.1093/ajae/aaw020 | verified |
| Granovetter, M. (1978). Threshold models of collective behavior. *AJS* 83(6): 1420–1443. doi:10.1086/226707 | verified |
| Headey, D. (2011). Rethinking the global food crisis: the role of trade shocks. *Food Policy* 36(2): 136–146. doi:10.1016/j.foodpol.2010.10.003 | verified |
| Herman, J. & Usher, W. (2017). SALib. *JOSS* 2(9): 97. doi:10.21105/joss.00097 | verified |
| Jensen, H. G. & Anderson, K. (2017). Grain price spikes and beggar-thy-neighbor policy responses. *WBER* 31(1): 158–175. doi:10.1093/wber/lhv047 | verified |
| Johnson, H. G. (1953–54). Optimum tariffs and retaliation. *Rev. Econ. Stud.* 21(2): 142–153. doi:10.2307/2296006 | verified |
| Kuhla, K., Kubiczek, P. & Otto, C. (2025). Understanding agricultural market dynamics in times of crisis: the dynamic agent-based network model Agrimate. *Ecological Economics* 231: 108546. doi:10.1016/j.ecolecon.2025.108546 | verified |
| Laborde Debucquet, D. & Mamun, A. (2022). Documentation for Food and Fertilizers Export Restriction Tracker. IFPRI. doi:10.2499/p15738coll2.135857 | **corrected** (attribution: the tracker is by Laborde and Mamun, not Glauber et al.) |
| Martin, W. & Anderson, K. (2011). Export restrictions and price insulation during commodity price booms. World Bank PRWP 5645. doi:10.1596/1813-9450-5645 | verified |
| Martin, W. & Anderson, K. (2012). Same title. *AJAE* 94(2): 422–427. doi:10.1093/ajae/aar105 | verified |
| Martin, W. & Minot, N. (2022). The impacts of price insulation on world wheat markets during the 2022 food price crisis. *AJARE* 66(4): 753–774. doi:10.1111/1467-8489.12498 | verified |
| McKelvey, R. D. & Palfrey, T. R. (1995). Quantal response equilibria for normal form games. *GEB* 10(1): 6–38. doi:10.1006/game.1995.1023 | verified |
| Mitra, S. & Josling, T. (2009). *Agricultural Export Restrictions: Welfare Implications and Trade Disciplines*. IPC Position Paper | verified |
| Morris, M. D. (1991). Factorial sampling plans for preliminary computational experiments. *Technometrics* 33(2): 161–174. doi:10.1080/00401706.1991.10484804 | verified |
| Nagel, R. (1995). Unraveling in guessing games. *AER* 85(5): 1313–1326 | verified |
| OECD. Database on Export Restrictions on Staple Crops (2007–, annual; feeds the AMIS Policy Database) | **corrected** (dataset name; do not confuse with the industrial raw-materials inventory) |
| Robinson, J. (1951). An iterative method of solving a game. *Annals of Mathematics* 54(2): 296–301. doi:10.2307/1969530 | verified |
| Rodriguez, C. A. (1974). The non-equivalence of tariffs and quotas under retaliation. *J. Int. Econ.* 4(3): 295–298. doi:10.1016/0022-1996(74)90048-8 | verified (Crossref, this run) |
| Roth, A. E. & Erev, I. (1995). Learning in extensive-form games. *GEB* 8(1): 164–212. doi:10.1016/S0899-8256(05)80020-X | verified |
| Saltelli, A. et al. (2010). Variance based sensitivity analysis of model output. *CPC* 181(2): 259–270. doi:10.1016/j.cpc.2009.09.018 | verified |
| Savage, L. J. (1954). *The Foundations of Statistics*. Wiley | verified |
| Stahl, D. O. & Wilson, P. W. (1995). On players' models of other players. *GEB* 10(1): 218–254. doi:10.1006/game.1995.1031 | verified |
| Taleb, N. N. (2020). *Statistical Consequences of Fat Tails*. STEM Academic Press. arXiv:2001.10488 | verified |
| Turocy, T. L. (2005). A dynamic homotopy interpretation of the logistic QRE correspondence. *GEB* 51(2): 243–263. doi:10.1016/j.geb.2004.04.003 | verified |
| Watts, D. J. (2002). A simple model of global cascades on random networks. *PNAS* 99(9): 5766–5771. doi:10.1073/pnas.082090499 | verified |

**Not verified (do not cite yet):**
- A 2025 multi-agent reinforcement-learning trade-network paper in *Simulation Modelling Practice and Theory* (doi:10.1016/j.simpat.2025.103219). Its authors were not recorded.
- A 2019 *JASSS* 22(3):4 wheat market model of the 2010 Russian ban. Its authors were not recorded.
- Adjemian, Petroff & Robe (2026), *J. Int. Money Finance* 164: 103552. Checked on IDEAS only.

## Novelty search

The search ran through a web-search API only, not Scopus or Google Scholar, and
its confidence is about 70 %. It found no published work that:
- applies QRE, level-k, fictitious play or reinforcement learning to
  export-restriction decisions; or
- splits a price spike into an insulation part and a strategic-interaction
  part.

See `novelty.md`.
