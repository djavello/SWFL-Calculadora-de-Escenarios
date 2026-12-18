"""Loopback-only dashboard candidate. Run from the repository root as a module."""
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response

from integration import local_api

PORT = 39269
HOST = f"127.0.0.1:{PORT}"
INDEX = Path(__file__).with_name("index.html")


def lifespan(_):
    return local_api.lifespan(local_api.app)


app = FastAPI(lifespan=lifespan, openapi_url=None)


@app.middleware("http")
async def loopback_only(request: Request, call_next):
    headers = request.headers
    if (not request.client or request.client.host != "127.0.0.1"
            or headers.get("host") != HOST
            or headers.get("sec-fetch-site", "none") not in ("none", "same-origin")
            or request.method == "POST" and (
                headers.get("origin") != "http://" + HOST
                or headers.get("content-type") != "application/json")):
        return Response(status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; connect-src 'self'; style-src 'unsafe-inline'; "
        "script-src 'unsafe-inline'; img-src data:; frame-ancestors 'none'; "
        "base-uri 'none'; form-action 'none'"
    )
    return response


@app.get("/")
def index():
    return HTMLResponse(INDEX.read_text("utf8"))


app.post("/scenario")(local_api.scenario)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT, proxy_headers=False, access_log=False)
