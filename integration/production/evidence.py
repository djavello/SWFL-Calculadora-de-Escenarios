"""Private synthetic adapter. No workbook path or scenario is accepted from callers."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from math import isfinite

import numpy as np

from integration.benchmark_render import cases, fixture
from integration.indicator_contract import FIELDS, input_map
from swfl_forecasting_etapa7 import add_month
import swfl_validacion_final_paso8 as stage8
from swfl_simulador_etapa6 import LOG_COLUMNS

CASES = tuple(cases())
START = "2026-10"
NAMES = {f.key: f for f in FIELDS}


@lru_cache(maxsize=2)
def synthetic_engine(seed=17):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "fixture.xlsx"
        fixture(path, seed=seed)
        data = stage8.read_data(path)
    if set(data) != {f"Test{i}, FL" for i in range(9)}:
        raise ValueError("Synthetic data required")
    methods, _ = stage8.calibration(data)
    future = {k: stage8.extend_six_months(v, methods, START) for k, v in data.items()}
    return stage8.ConservativeScenarioEngine(future, train_end=START)


def checked(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, np.number)) or not isfinite(value):
        raise ValueError("Missing or invalid numeric evidence")
    return float(value)


def delta(a, b, digits):
    return round(round(checked(a), digits) - round(checked(b), digits), digits)


def history(records, cutoff=START):
    # Descriptive evidence only. Synthetic observations have no real audit scores.
    months = sorted(m for m in records if m <= cutoff)
    x = np.array([records[m] for m in months], dtype=float)
    if not 31 <= len(months) <= 34 or not np.isfinite(x).all():
        raise ValueError("Invalid synthetic history")
    d = np.diff(x, axis=0)
    for i in LOG_COLUMNS:
        d[:, i] = np.diff(np.log(x[:, i]))
    result = {}
    for a, b in combinations(FIELDS, 2):
        u, v = d[:, a.index], d[:, b.index]
        if np.std(u) and np.std(v):
            result[f"h:{a.key}:{b.key}"] = round(checked(np.corrcoef(u, v)[0, 1]), 4)
    return result


def snapshot(case_id):
    if type(case_id) is not int or not 0 <= case_id < len(CASES):
        raise ValueError("Invalid synthetic case")
    return _snapshot(*CASES[case_id])


def _snapshot(city, horizon, edits, *, seed=17):
    engine = synthetic_engine() if seed==17 else synthetic_engine(seed)
    return _series(engine,city,horizon,edits,START)


def _series(engine,city,horizon,edits,start,*,verified=None):
    allowed=verified if verified is not None else {f"Test{i}" for i in range(9)}
    if city not in allowed or set(engine.data)!={c+", FL" for c in allowed}:
        raise ValueError("Synthetic cities only")
    cut=min(START,start)
    months = [add_month(start, t) for t in range(horizon + 1)]

    def simulate(values):
        rows = engine.simulate(city, start, input_map(values), ahead=len(months))
        if [r["mes"] for r in rows] != months or any(r["ciudad"] != city + ", FL" for r in rows):
            raise ValueError("Wrong period or city")
        for k, v in values.items():
            if rows[0]["escenario"][stage8.DISPLAY[NAMES[k].index]] != v:
                raise ValueError("Control changed")
        return rows

    rows = simulate(edits)
    unedited = simulate({}) if edits else rows
    omitted = {k: simulate({j: v for j, v in edits.items() if j != k}) for k in edits}
    data = {}
    for f in FIELDS:
        key = stage8.DISPLAY[f.index]
        base = [checked(r["base"][key]) for r in rows]
        scenario = [checked(r["escenario"][key]) for r in rows]
        control = [checked(r["escenario"][key]) for r in unedited]
        gap = [delta(s, b, f.decimals) for s, b in zip(scenario, base)]
        data[f.key] = dict(
            name=f.label, unit=f.unit, precision=f.decimals,
            base=[round(b, f.decimals) for b in base],
            scenario=[round(s, f.decimals) for s in scenario],
            rule_gap=[delta(c, b, f.decimals) for c, b in zip(control, base)],
            vs_unedited=[delta(s, c, f.decimals) for s, c in zip(scenario, control)],
            gap=gap, end_change=delta(scenario[-1], scenario[0], f.decimals),
            peak_index=max(range(len(gap)), key=lambda j: abs(gap[j])),
            exact_equal=[s == b for s, b in zip(scenario, base)],
            without_gap={k: [delta(s, other["escenario"][key], f.decimals)
                             for s, other in zip(scenario, alt)]
                         for k, alt in omitted.items() if k != f.key})
    return dict(source="verified-v3" if verified else "fixture-17/synthetic-only", city=city, months=months,
                edits=edits, series=data, history=history(engine.data[city + ", FL"],cut),
                history_end=cut, changes=sum(m<=cut for m in engine.data[city+', FL'])-1, audited=False,
                persistence=engine.persistence,
                rules=["originalListRatio <= ratio", "above + below <= 100"])

