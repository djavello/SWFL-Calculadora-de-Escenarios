"""Private Stage 8 adapter. Run with python -B -m integration.local_api."""
from contextlib import asynccontextmanager
from hashlib import sha256

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

import swfl_validacion_final_paso8 as audit
from swfl_simulador_etapa6 import SOURCE
from .indicator_contract import FIRST_MONTH, HORIZONS, aligned_rows, input_map

WORKBOOK_SHA256 = "143acba80a4090a10d3e4618741123a8ce39059adadfcd007e3f5656e0e99e6f"


@asynccontextmanager
async def lifespan(app):
    if not SOURCE.is_file() or sha256(SOURCE.read_bytes()).hexdigest() != WORKBOOK_SHA256:
        raise RuntimeError("Verified private v3 workbook required")
    history = audit.read_data()
    choice, _ = audit.calibration(history)
    future = {c: audit.extend_six_months(v, choice, "2026-10") for c, v in history.items()}
    app.state.cities = {c.removesuffix(", FL") for c in history}
    app.state.engine = audit.ConservativeScenarioEngine(future, train_end="2026-10")
    yield
    del app.state.engine


app = FastAPI(lifespan=lifespan, openapi_url=None)


class Scenario(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    city: str
    horizon: int
    edits: dict[str, int | float] = Field(default_factory=dict, max_length=7)


@app.middleware("http")
async def local_only(request: Request, call_next):
    if (not request.client or request.client.host != "127.0.0.1"
            or request.url.hostname != "127.0.0.1" or "origin" in request.headers):
        return JSONResponse({"detail": "Local clients only"}, status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse({"detail": "Invalid scenario"}, status_code=422)


@app.get("/health")
def health():
    return {"ready": True}


@app.post("/scenario")
def scenario(data: Scenario):
    if data.city not in app.state.cities or data.horizon not in HORIZONS:
        raise HTTPException(422, "Invalid city or horizon")
    try:
        edits = input_map(data.edits)
        rows = app.state.engine.simulate(data.city, FIRST_MONTH, edits, ahead=data.horizon)
        return JSONResponse(aligned_rows(rows, audit.DISPLAY, data.horizon))
    except (ArithmeticError, ValueError):
        raise HTTPException(422, "Invalid scenario") from None


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, proxy_headers=False, access_log=False)
