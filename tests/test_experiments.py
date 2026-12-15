import json

import yaml

from toy_export_game.experiments import figures as figmod
from toy_export_game.experiments.run import CONFIG_DIR, EXPERIMENTS, run_config


def test_every_config_names_a_known_experiment():
    for p in CONFIG_DIR.glob("*.yaml"):
        cfg = yaml.safe_load(p.read_text())
        assert cfg["experiment"] in EXPERIMENTS, p.name
        assert "seed" in cfg


def test_small_runs_are_deterministic(tmp_path):
    cfg = dict(name="t", experiment="concepts", seed=3,
               params=dict(shock={0: 0.3}, grid_size=5, concepts=["B0", "B2", "RL"],
                           solver_params={"RL": {"n_rounds": 200}}))
    f = tmp_path / "c.yaml"
    f.write_text(yaml.safe_dump(cfg))
    a = run_config(f, tmp_path / "a")["results"]
    b = run_config(f, tmp_path / "b")["results"]
    for r in a["default"]["rows"] + b["default"]["rows"]:
        r.pop("seconds")  # wall-clock timing is the only non-deterministic field
    assert json.dumps(a, default=str) == json.dumps(b, default=str)
    assert (tmp_path / "a" / "t" / "results.json").exists()


def test_new_experiment_plotters_write_pngs(tmp_path):
    crisis = [
        dict(type="open_large", origin="home", shock=0.2, concept="Nash", player_delta=0.0,
             delta={}, world_price=1.1, amplification=1.0, converged=True),
        dict(type="open_large", origin="home", shock=0.3, concept="Nash", player_delta=0.0,
             delta={}, world_price=1.2, amplification=1.0, converged=True),
        dict(type="open_large", origin="home", shock=0.2, concept="Contagion", player_delta=0.0,
             delta={}, world_price=1.1, amplification=1.0, converged=True),
        dict(type="open_large", origin="home", shock=0.3, concept="Contagion", player_delta=0.5,
             delta={}, world_price=1.5, amplification=2.0, converged=True),
        dict(type="open_crisis_large", origin="abroad", shock=0.3, concept="Nash", player_delta=0.0,
             delta={}, world_price=1.3, amplification=1.0, converged=True),
        dict(type="open_crisis_large", origin="abroad", shock=0.3, concept="Contagion", player_delta=0.5,
             delta={}, world_price=1.6, amplification=2.0, converged=True),
    ]
    for origin in ("abroad", "everywhere"):
        for typ in ("open_large", "open_crisis_large"):
            for concept in ("Nash", "Contagion"):
                crisis.append(dict(type=typ, origin=origin, shock=0.2, concept=concept, player_delta=0.0,
                                   delta={}, world_price=1.1, amplification=1.0, converged=True))
    rivalry = [
        dict(type="revenue_seeking_large", w_m=0.0, origin="one", pw_b0=1.1, pw_b2=1.11, pw_nash=1.15,
             mean_delta=0.2, n_equilibria=1, converged=True),
        dict(type="revenue_seeking_large", w_m=0.3, origin="one", pw_b0=1.1, pw_b2=1.1, pw_nash=1.1,
             mean_delta=0.0, n_equilibria=1, converged=True),
        dict(type="insulating_large", w_m=0.0, origin="one", pw_b0=1.1, pw_b2=1.1, pw_nash=1.1,
             mean_delta=0.0, n_equilibria=1, converged=True),
    ]
    spread = [
        dict(sd=0.0, shock=0.09, mean_restricting=0.0, share_none=1.0, share_all=0.0, mean_pw=1.1),
        dict(sd=0.0, shock=0.10, mean_restricting=8.0, share_none=0.0, share_all=1.0, mean_pw=1.5),
        dict(sd=0.1, shock=0.09, mean_restricting=2.0, share_none=0.4, share_all=0.2, mean_pw=1.2),
        dict(sd=0.1, shock=0.10, mean_restricting=7.0, share_none=0.0, share_all=0.8, mean_pw=1.4),
    ]
    figmod.plot("crisis_origin", crisis, tmp_path)
    figmod.plot("rivalry", rivalry, tmp_path)
    figmod.plot("threshold_spread", spread, tmp_path)
    assert (tmp_path / "crisis_origin_player_delta.png").exists()
    assert (tmp_path / "rivalry_vs_wm.png").exists()
    assert (tmp_path / "threshold_spread_cascade.png").exists()
