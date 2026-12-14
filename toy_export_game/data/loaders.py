"""Readers for user-supplied export-restriction event files. No data are bundled.

Sources the validation design expects (see ``VALIDATION.md``):

* OECD Database on Export Restrictions on Staple Crops (feeds the AMIS
  Policy Database; wheat, maize, rice, soybeans; AMIS countries; 2007-).
* IFPRI Food and Fertilizer Export Restrictions Tracker (Laborde Debucquet
  and Mamun 2022; live from March 2020, plus a retrospective 2007-08 set).

The column names of the downloadable files have not been checked here, so
every reader takes a ``column_map`` from the file's columns to the canonical
schema below and fails loudly on anything missing. Missing files raise
``FileNotFoundError``; nothing is ever filled in.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Mapping, Sequence

import numpy as np

CANONICAL = ("country", "commodity", "measure", "start", "end")
RESTRICTIVE_MEASURES = ("ban", "quota", "tax", "licensing", "minimum_export_price", "other")


@dataclass(frozen=True)
class RestrictionEvent:
    country: str
    commodity: str
    measure: str
    start: date
    end: date | None
    source: str


def _parse_date(s: str) -> date | None:
    s = (s or "").strip()
    if not s:
        return None
    return date.fromisoformat(s[:10])


def load_restriction_events(
    path: str | Path,
    column_map: Mapping[str, str] | None = None,
    source: str = "user",
    measure_map: Mapping[str, str] | None = None,
) -> list[RestrictionEvent]:
    """Read a CSV of restriction events.

    ``column_map`` maps canonical names to file columns (identity if None);
    ``measure_map`` maps file measure labels to :data:`RESTRICTIVE_MEASURES`
    (labels not in the map must already be canonical). Dates are ISO
    (YYYY-MM-DD); an empty end means still in force.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path}: supply the downloaded file; no data are bundled")
    cmap = {k: k for k in CANONICAL} | dict(column_map or {})
    out = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        missing = [k for k in CANONICAL if cmap[k] not in (rows.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: columns for {missing} not found; got {rows.fieldnames}")
        for n, r in enumerate(rows, start=2):
            m = r[cmap["measure"]].strip()
            m = (measure_map or {}).get(m, m)
            if m not in RESTRICTIVE_MEASURES:
                raise ValueError(f"{path}:{n}: unknown measure {m!r}; extend measure_map")
            start = _parse_date(r[cmap["start"]])
            if start is None:
                raise ValueError(f"{path}:{n}: missing start date")
            end = _parse_date(r[cmap["end"]])
            if end is not None and end < start:
                raise ValueError(f"{path}:{n}: end before start")
            out.append(RestrictionEvent(r[cmap["country"]].strip(), r[cmap["commodity"]].strip().lower(), m, start,
                                        end, source))
    return out


def month_index(start: str, end: str) -> list[date]:
    """First days of months from ``start`` to ``end`` inclusive (YYYY-MM)."""
    y, m = map(int, start.split("-"))
    y1, m1 = map(int, end.split("-"))
    out = []
    while (y, m) <= (y1, m1):
        out.append(date(y, m, 1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def monthly_panel(
    events: Iterable[RestrictionEvent],
    countries: Sequence[str],
    commodity: str,
    months: Sequence[date],
    measures: Sequence[str] = RESTRICTIVE_MEASURES,
) -> dict[str, np.ndarray]:
    """Active and onset indicators, shape (country, month).

    A restriction is active in a month if it is in force on any day of that
    month; onset is the first active month of a spell.
    """
    active = np.zeros((len(countries), len(months)), bool)
    ci = {c: k for k, c in enumerate(countries)}
    for e in events:
        if e.commodity != commodity or e.measure not in measures or e.country not in ci:
            continue
        for j, m0 in enumerate(months):
            m_end = date(m0.year + (m0.month == 12), m0.month % 12 + 1, 1)
            if e.start < m_end and (e.end is None or e.end >= m0):
                active[ci[e.country], j] = True
    onset = active & ~np.concatenate([np.zeros((len(countries), 1), bool), active[:, :-1]], axis=1)
    return dict(active=active, onset=onset)
