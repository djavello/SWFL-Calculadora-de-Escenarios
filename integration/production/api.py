"""Authenticated deployment of the approved calculator."""
from fastapi import HTTPException, BackgroundTasks
from pydantic import BaseModel, ConfigDict, Field
from threading import Lock
from .service import app, audit, REAL
import os
from swfl_forecasting_etapa7 import add_month
from .evidence import _series
from .gemini_semantic import _cached
from integration.indicator_contract import FIELDS, aligned_rows, input_map, HORIZONS
from functools import lru_cache

import numpy as np

class DatedScenario(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    city: str
    horizon: int
    edits: dict[str, int | float] = Field(default_factory=dict, max_length=7)
    start: str


last='2026-10'
starts=tuple(add_month(last,i) for i in range(-3,6))

from swfl_forecasting_etapa7 import candidate

def extend(records, choices, cutoff):
    future = audit.extend_six_months(records, choices, cutoff)
    history = np.asarray([records[t] for t in sorted(records) if t <= cutoff])
    for h in range(1, 7):
        row = future[add_month(cutoff, h)]
        for col in (5, 11):  # Stage 7 engine order, not UI order
            row[col] = candidate(history[:, col], len(history)-1, h, "mixto")
    return future

@lru_cache(maxsize=len(starts))
def build(start):
    cutoff=min(start,last)
    data={c:{m:r.copy() for m,r in rec.items() if m<=cutoff}
          for c,rec in app.state.model.data.items()}
    choices,_=audit.calibration(data)
    future={c:extend(rec,choices,cutoff) for c,rec in data.items()}
    if start>last:
        # Keep all months in the first approved block. Continue only past April.
        future={c:extend(rec,choices,add_month(last,6)) for c,rec in future.items()}
    return audit.ConservativeScenarioEngine(future, train_end=cutoff)

@lru_cache(maxsize=9*len(starts))
def widths(city,start):
    # Stage 7 calibration origins. Never use a projected price as an observation.
    cutoff=min(last,start)
    rec=app.state.model.data[city]
    origins=[add_month('2025-01',i) for i in range(10)]
    out={}
    for h in range(1,12):
        target=add_month(cutoff,h)
        if target>add_month(start,6):break
        errors=[abs(float(rec[add_month(m,h)][0]-rec[m][0]))
                for m in origins if add_month(m,h)<=cutoff]
        if len(errors)==len(origins):
            out[target]=float(np.quantile(errors,.8))
    return out

def entry(row):
    return dict(month=row['mes'],baseline={f.key:row['base'][audit.DISPLAY[f.index]] for f in FIELDS},
                scenario={f.key:row['escenario'][audit.DISPLAY[f.index]] for f in FIELDS})

@app.post('/projection')
def projection(data:DatedScenario):
    if data.start not in starts or data.horizon not in HORIZONS or data.city not in app.state.cities:
        raise HTTPException(422,'Unsupported window')
    engine=build(data.start)
    try:
        result=engine.simulate(data.city,data.start,input_map(data.edits),ahead=data.horizon+1)
    except (ValueError,ArithmeticError):
        raise HTTPException(422,'Invalid scenario') from None
    first=result[0]
    city=first['ciudad']
    rec=engine.data[city]
    months=sorted(m for m in rec if m<data.start)
    hist=[dict(month=m,values={f.key:float(rec[m][f.index]) for f in FIELDS})
          for m in months if add_month(min(last,data.start),-4)<=m]
    return dict(history=hist,origin=entry(first),cutoff=min(last,data.start),
                rows=aligned_rows(result[1:],audit.DISPLAY,data.horizon,start=add_month(data.start,1)),
                widths=widths(city,data.start))


lock=Lock()
active=None
failed=None

def generate(d):
    global active,failed
    try:
        _cached('dashboard',d,True)
    except Exception as exc:
        reason=str(exc) if isinstance(exc,RuntimeError) and str(exc) in {
            'HTTP 400','HTTP 401','HTTP 403','HTTP 404','HTTP 429','HTTP 500','HTTP 503',
            'Free only','Model mismatch','Rate limit','Pilot budget'} else type(exc).__name__
        print('Insights unavailable',reason,flush=True)
        failed=d
    finally:
        active=None
        lock.release()

from fastapi import Request
from fastapi.responses import JSONResponse
@app.post('/insights')
def insights(data:DatedScenario, tasks:BackgroundTasks, request:Request):
    global active,failed
    if REAL and os.getenv('SWFL_GEMINI_AUTHORIZED')!='verified-v3':
        raise HTTPException(503,'External processing disabled')
    lookup=request.headers.get("x-cache-only")=="1"
    if (data.city not in app.state.cities or
        data.start not in starts or data.horizon not in HORIZONS):
        raise HTTPException(422,'Unsupported input')
    try:
        input_map(data.edits)
        d=_series(build(data.start),data.city,0,data.edits,data.start,verified=app.state.cities if REAL else None)
        keys=set(data.edits) or {'price','sales'}
        d['history']={k:v for k,v in d['history'].items() if keys.intersection(k.split(':')[1:])
            or k in {'h:sales:pending','h:listings:inventory','h:inventory:days','h:price:sqft'}}
    except (ValueError,ArithmeticError,KeyError):
        raise HTTPException(422,'Invalid input') from None
    try:
        saved=_cached('dashboard',d,True,lookup=True)
        if saved is not None:return dict(cards=saved)

        if d==active:return JSONResponse({"pending":True},202)
        if lookup:
            if d==failed:
                failed=None
                raise HTTPException(503,'Unavailable')
            return dict(missing=True)
        if not lock.acquire(blocking=False):raise HTTPException(409,'Busy')
        active=d
        failed=None
        tasks.add_task(generate,d)
        return JSONResponse({"pending":True},202)
    except (RuntimeError,OSError,ValueError,KeyError,IndexError):
        raise HTTPException(503,'Unavailable') from None
