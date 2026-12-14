from datetime import date

import numpy as np
import pytest

from toy_export_game.data.loaders import load_restriction_events, month_index, monthly_panel
from toy_export_game.validation.oos import PreRegisteredRule, block_bootstrap_diff, brier, evaluate


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_restriction_events(tmp_path / "absent.csv")


def test_schema_and_measure_checks(tmp_path):
    f = tmp_path / "ev.csv"
    f.write_text("Country,Product,Type,From,To\nA,Wheat,Export ban,2010-08-15,2011-06-30\nB,wheat,tax,2010-12-01,\n")
    with pytest.raises(ValueError, match="columns"):
        load_restriction_events(f)
    cmap = dict(country="Country", commodity="Product", measure="Type", start="From", end="To")
    with pytest.raises(ValueError, match="unknown measure"):
        load_restriction_events(f, cmap)
    ev = load_restriction_events(f, cmap, measure_map={"Export ban": "ban"})
    assert [e.measure for e in ev] == ["ban", "tax"] and ev[1].end is None


def test_monthly_panel(tmp_path):
    f = tmp_path / "ev.csv"
    f.write_text("country,commodity,measure,start,end\nA,wheat,ban,2010-08-15,2010-10-02\nB,wheat,tax,2010-12-01,\n")
    months = month_index("2010-07", "2011-01")
    p = monthly_panel(load_restriction_events(f), ["A", "B", "C"], "wheat", months)
    assert p["active"][0].tolist() == [False, True, True, True, False, False, False]
    assert p["onset"][0].sum() == 1 and p["onset"][1, 5]
    assert not p["active"][2].any()
    assert months[0] == date(2010, 7, 1)


def test_bootstrap_and_rule_on_synthetic_arrays():
    rng = np.random.default_rng(0)
    y = (rng.uniform(size=(5, 24)) < 0.2).astype(float)
    good, bad = 0.8 * y + 0.1, np.full_like(y, 0.5)
    r = block_bootstrap_diff(brier(good, y), brier(bad, y), 3, 1000, rng)
    assert r["hi"] < 0 < -r["mean"]
    share = rng.uniform(0, 0.3, 24)
    out = evaluate(PreRegisteredRule(), y, good, bad, share, share + 0.01, share + 0.1, rng)
    assert out["model_beats_baseline"]
    out2 = evaluate(PreRegisteredRule(), y, bad, good, share, share + 0.01, share + 0.1, rng)
    assert not out2["model_beats_baseline"]
