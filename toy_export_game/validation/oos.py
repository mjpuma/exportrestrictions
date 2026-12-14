"""Pre-registered out-of-sample scoring (see ``VALIDATION.md``).

Targets: monthly restriction onset (binary) and the export-weighted share
of supply under restriction. A model "beats the non-strategic baseline" only
if, on held-out episodes, both its onset Brier score and its share error are
lower than the baseline's, with paired moving-block bootstrap intervals for
the differences that exclude zero. The rule is fixed in code before any data
are scored; with few episodes the intervals will be wide, which is reported,
not hidden.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class PreRegisteredRule:
    train_episodes: tuple[str, ...] = ("2007-08",)
    test_episodes: tuple[str, ...] = ("2010-11", "2022")
    episode_months: dict = field(default_factory=lambda: {
        "2007-08": ("2007-07", "2008-06"),
        "2010-11": ("2010-07", "2011-06"),
        "2022": ("2022-02", "2022-12"),
    })
    block_len: int = 3
    n_boot: int = 2000
    level: float = 0.90


def brier(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Brier loss per observation, (p - y)^2 (Brier 1950)."""
    return (np.asarray(p, float) - np.asarray(y, float)) ** 2


def block_bootstrap_diff(loss_model: np.ndarray, loss_base: np.ndarray, block_len: int, n_boot: int,
                         rng: np.random.Generator, level: float = 0.90) -> dict:
    """Paired moving-block bootstrap of mean(loss_model - loss_base) over the time axis (last axis).

    Losses may have leading unit axes; they are averaged per time step first
    so that cross-sectional dependence within a month is preserved.
    """
    d = np.asarray(loss_model, float) - np.asarray(loss_base, float)
    d = d.reshape(-1, d.shape[-1]).mean(0)
    T = d.size
    if T < block_len:
        raise ValueError("series shorter than one block")
    n_blocks = int(np.ceil(T / block_len))
    starts = rng.integers(0, T - block_len + 1, size=(n_boot, n_blocks))
    idx = (starts[..., None] + np.arange(block_len)).reshape(n_boot, -1)[:, :T]
    boots = d[idx].mean(1)
    a = (1 - level) / 2
    return dict(mean=float(d.mean()), lo=float(np.quantile(boots, a)), hi=float(np.quantile(boots, 1 - a)))


def evaluate(rule: PreRegisteredRule, onset: np.ndarray, p_model: np.ndarray, p_base: np.ndarray,
             share: np.ndarray, share_model: np.ndarray, share_base: np.ndarray,
             rng: np.random.Generator) -> dict:
    """Apply the rule to held-out arrays: onset (unit, month), share (month)."""
    b = block_bootstrap_diff(brier(p_model, onset), brier(p_base, onset), rule.block_len, rule.n_boot, rng,
                             rule.level)
    s = block_bootstrap_diff(np.abs(share_model - share)[None], np.abs(share_base - share)[None], rule.block_len,
                             rule.n_boot, rng, rule.level)
    return dict(brier_diff=b, share_error_diff=s, model_beats_baseline=bool(b["hi"] < 0 and s["hi"] < 0))
