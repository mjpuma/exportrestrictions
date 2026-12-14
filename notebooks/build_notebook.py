"""Build and execute ``exploration.ipynb`` (python notebooks/build_notebook.py)."""

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

HERE = Path(__file__).parent

cells = [
    ("md", """# Exploring the toy export-restriction game

Illustrative, uncalibrated magnitudes (1000 t, price index 1 = calm). Every
cell is deterministic. Players are defined by behaviour types
(`toy_export_game/configs/types.yaml`, provisional)."""),
    ("code", """import numpy as np, matplotlib.pyplot as plt
from toy_export_game.payoffs import Game
from toy_export_game.metrics import baselines, summarize
from toy_export_game.scenarios import stylized_market, typed_symmetric_market
from toy_export_game.solvers import (NoPolicy, PriceTakingInsulation, PureNash, LogitQRE, LevelK,
                                     Contagion, FictitiousPlay)
rng = np.random.default_rng(0)"""),
    ("md", "## 1. One market, many solution concepts\nA 30 % shortfall at the largest insulating exporter."),
    ("code", """g = Game(stylized_market(), [0.3, 0, 0, 0])
base = baselines(g)
rows = []
for s in (NoPolicy(), PriceTakingInsulation(), PureNash(), LevelK(1), LevelK(2), FictitiousPlay(),
          LogitQRE(lam=100), Contagion()):
    r = summarize(g, s.solve(g, rng), base)
    rows.append((r['concept'], r['world_price'], r['amplification'], r['strategic_part'], r['cascade_share']))
for r in rows:
    print('%-32s p=%.4f  A=%.3f  strategic=%+.3f  cascade=%.2f' % r)
print('insulation multiplier', round(base.insulation_multiplier, 3),
      '| behavioural reinforcement (1000 t)', round(base.behavioural_reinforcement, 3))"""),
    ("md", """With only insulating types, Nash equals price-taking insulation (B2): the
strategic part is zero. QRE and contagion differ for non-strategic reasons
(noise; assumed ban depth)."""),
    ("md", "## 2. Strategic part vs the mix of types"),
    ("code", """ks, parts = range(5), []
for k in ks:
    gg = Game(typed_symmetric_market(['revenue_seeking_large'] * k + ['insulating_large'] * (4 - k)), [0.25, 0, 0, 0])
    parts.append(summarize(gg, PureNash().solve(gg), baselines(gg, with_unilateral=False))['strategic_part'])
plt.plot(list(ks), parts, 'o-'); plt.xlabel('revenue-seeking players of 4'); plt.ylabel('strategic part'); plt.show()"""),
    ("md", "## 3. Amplification vs number of exporters (common 15 % shock)"),
    ("code", """for t in ('insulating_large', 'revenue_seeking_large'):
    ns, amps = range(2, 6), []
    for n in ns:
        gg = Game(typed_symmetric_market([t] * n), 0.15, grid_size=6)
        b = baselines(gg, with_unilateral=False)
        amps.append(summarize(gg, PureNash().solve(gg), b)['amplification'])
    plt.plot(list(ns), amps, 'o-', label=t)
plt.xlabel('N'); plt.ylabel('Nash amplification'); plt.legend(); plt.show()"""),
    ("md", "## 4. Amplification vs QRE rationality λ"),
    ("code", """path = LogitQRE(lam=1000, n_steps=40).path(g)
plt.semilogx([x['lam'] for x in path], [x['pw'] for x in path], label='QRE')
plt.axhline(base.pw_b2, ls='--', c='k', label='B2 = Nash'); plt.axhline(base.pw_b0, ls=':', c='k', label='B0')
plt.xlabel('λ'); plt.ylabel('expected world price'); plt.legend(); plt.show()"""),
    ("md", "## 5. Cascade phase diagram (threshold contagion)"),
    ("code", """ths, shs = np.linspace(0.05, 0.6, 12), np.linspace(0, 0.4, 9)
Z = np.zeros((shs.size, ths.size))
for a, s in enumerate(shs):
    gg = Game(stylized_market(), [s, 0, 0, 0])
    for b, th in enumerate(ths):
        sol = Contagion(theta_peer=th).solve(gg)
        Z[a, b] = (gg.export_weights * (sol.delta > 0.01)).sum()
plt.imshow(Z, origin='lower', aspect='auto', extent=[ths[0], ths[-1], shs[0], shs[-1]], vmin=0, vmax=1)
plt.colorbar(label='export share restricting'); plt.xlabel('θ_peer'); plt.ylabel('shock'); plt.show()"""),
]

nb = nbf.v4.new_notebook()
nb["cells"] = [nbf.v4.new_markdown_cell(s) if k == "md" else nbf.v4.new_code_cell(s) for k, s in cells]
NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(HERE)}}).execute()
nbf.write(nb, HERE / "exploration.ipynb")
print("wrote", HERE / "exploration.ipynb")
