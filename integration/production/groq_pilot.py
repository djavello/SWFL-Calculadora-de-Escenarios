"""Five synthetic scenarios only. No other provider, model or automatic retry."""
from functools import lru_cache
from http.client import HTTPSConnection
from time import perf_counter
import json
import os

from .analysis import Analysis, Blocked, PROMPT, Rejected, canonical, validate
from .evidence import START, NAMES, synthetic_engine, _snapshot

MODEL = "openai/gpt-oss-120b"
PLANS = (
    ("Test0", 6, {"price": 1.15}),
    ("Test1", 5, {"inventory": 1.2, "sales": .9}),
    ("Test2", 4, {"asking": 1.08, "days": 1.2}),
    ("Test3", 6, {"listings": 1.15, "pending": .85}),
    ("Test4", 5, {}),
)


def prepare(index):
    if type(index) is not int or not 1 <= index <= len(PLANS):
        raise ValueError("Unknown case")
    city, horizon, factors = PLANS[index-1]
    start = synthetic_engine().data[city+", FL"][START]
    edits = {k: round(float(start[NAMES[k].index])*factor, NAMES[k].decimals)
             for k, factor in factors.items()}
    data = _snapshot(city, horizon, edits)
    # Keep full trajectories but transmit only history relevant to the intervention
    # and cross-market diagnostics. All pairs remain available for local validation.
    keys = set(edits) or {"price","sales"}
    pairs = {k:v for k,v in data["history"].items() if keys.intersection(k.split(":")[1:])
             or k in {"h:sales:pending","h:listings:inventory","h:inventory:days","h:price:sqft"}}
    data["history"] = pairs
    return data


