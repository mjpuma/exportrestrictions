import json

import yaml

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
