"""Single source per deployment. Default synthetic, no client-controlled file paths."""
import hmac
import os
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

import swfl_validacion_final_paso8 as audit
from integration.benchmark_render import fixture
from hashlib import sha256

MODE=os.getenv("SWFL_SOURCE","synthetic")
if MODE not in {"synthetic","verified-v3"}:
    raise RuntimeError("Unknown source")
REAL=MODE=="verified-v3"



@asynccontextmanager
async def lifespan(app):
    secret = os.environ.pop("PILOT_TOKEN", "")
    if not secret.isascii() or not secret.isalnum() or len(secret) < 43:
        raise RuntimeError("A random alphanumeric pilot secret is required")
    app.state.auth = b"Bearer " + secret.encode("ascii")
    if REAL:
        if os.environ.get("SWFL_PROCESSING_AUTHORIZED")!="verified-v3":
            raise RuntimeError("Processing disabled")
        from integration.local_api import WORKBOOK_SHA256
        path=Path("/etc/secrets/verified-v3.xlsx")
        if sha256(path.read_bytes()).hexdigest()!=WORKBOOK_SHA256:
            raise RuntimeError("Unverified source")
        history=audit.read_data(path)
    else:
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"synthetic.xlsx"
            fixture(path)
            history=audit.read_data(path)
        if set(history)!={f"Test{i}, FL" for i in range(9)}:
            raise RuntimeError("Unexpected fixture")
    app.state.cities={c.removesuffix(", FL") for c in history}
    if len(app.state.cities)!=9:
        raise RuntimeError("Invalid coverage")
    choice, _ = audit.calibration(history)
    future = {c: audit.extend_six_months(v, choice, "2026-10") for c, v in history.items()}
    app.state.model = audit.ConservativeScenarioEngine(future, train_end="2026-10")
    try:
        yield
    finally:
        del app.state.model, app.state.auth


app = FastAPI(lifespan=lifespan, openapi_url=None, redirect_slashes=False)


@app.middleware("http")
async def authorize(request: Request, call_next):
    headers = request.headers.getlist("authorization")
    if request.url.path == "/health" and request.method == "GET":
        response = await call_next(request)
    elif len(headers) != 1 or not hmac.compare_digest(
            headers[0].encode("latin1"), app.state.auth):
        response = JSONResponse({"detail": "Unauthorized"}, 401,
                                headers={"WWW-Authenticate": "Bearer"})
    elif "origin" in request.headers or request.url.query:
        response = JSONResponse({"detail": "Forbidden"}, 403)
    else:
        response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health")
def health():
    return {"ready": True, "synthetic": not REAL}



@app.get("/source")
def source():
    return {"cities": sorted(app.state.cities), "synthetic": not REAL}


if not REAL:
    from integration.benchmark_render import cases
    from integration.indicator_contract import FIRST_MONTH, aligned_rows, input_map
    CASES=tuple(cases())
    @app.post("/simulate/{case_id}")
    async def simulate(case_id: int, request: Request):
        if not 0 <= case_id < len(CASES) or request.headers.get("content-length", "0") != "0" or (
                "transfer-encoding" in request.headers):
            return JSONResponse({"detail": "Invalid request"}, 400)
        city, horizon, edits = CASES[case_id]
        raw = app.state.model.simulate(city, FIRST_MONTH, input_map(edits), ahead=horizon)
        rows = aligned_rows(raw, audit.DISPLAY, horizon)
        return {"synthetic": True, "months": len(rows), "indicators": len(rows[0]["scenario"])}

