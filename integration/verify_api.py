"""Exercise a temporary loopback server without recording scenario values."""
import json
import socket
import threading
import time
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

import uvicorn

import swfl_validacion_final_paso8 as audit
from .indicator_contract import CONTROL_INDEX, FIELDS
from .local_api import app


def verify(url):
    opener = build_opener(ProxyHandler({}))

    def call(path, body=None, status=200, **headers):
        payload = None if body is None else json.dumps(body).encode()
        req = Request(url + path, payload, {"Content-Type": "application/json", **headers})
        try:
            response = opener.open(req, timeout=10)
        except HTTPError as error:
            response = error
        with response:
            assert response.status == status, response.status
            if status == 200:
                assert response.headers["Cache-Control"] == "no-store"
            return json.load(response)

    assert call("/health") == {"ready": True}
    call("/health", status=403, Origin="https://example.invalid")
    call("/health", status=403, Host="example.invalid")
    call("/openapi.json", status=404)
    history = audit.read_data()
    choice, _ = audit.calibration(history)
    future = {c: audit.extend_six_months(v, choice, "2026-10") for c, v in history.items()}
    engine = audit.ConservativeScenarioEngine(future, train_end="2026-10")
    paths = months = 0
    for name in history:
        city = name.removesuffix(", FL")
        for h in audit.HORIZONS:
            base = engine.simulate(city, audit.FIRST, {}, ahead=h)[0]["base"]
            edits = {k: base[audit.DISPLAY[i]] + 1 for k, i in CONTROL_INDEX.items()}
            for change in [{}, *({k: v} for k, v in edits.items()), edits]:
                result = call("/scenario", dict(city=city, horizon=h, edits=change))
                direct = {audit.CONTROLS[list(CONTROL_INDEX).index(k)]: ("value", v)
                          for k, v in change.items()}
                expected = engine.simulate(city, audit.FIRST, direct, ahead=h)
                assert len(result) == len(expected) == h
                for row, raw in zip(result, expected):
                    assert row["city"] == raw["ciudad"] and row["month"] == raw["mes"]
                    for key, source in (("baseline", "base"), ("scenario", "escenario")):
                        assert row[key] == {f.key: raw[source][audit.DISPLAY[f.index]] for f in FIELDS}
                paths += 1
                months += h
    assert (paths, months) == (243, 1215)
    for invalid in (dict(city="unknown"), dict(horizon=3), dict(horizon="4"),
                    dict(extra=True), dict(edits={"sales": 0.5}), dict(edits={"price": True}),
                    dict(edits={"days": -1}), dict(edits={"supply": 1})):
        body = {"city": city, "horizon": 4, **invalid}
        assert set(call("/scenario", body, 422)) == {"detail"}
    print("HTTP parity passed", paths, months, months * 28)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    config = uvicorn.Config(app, proxy_headers=False, access_log=False, log_level="error")
    server = uvicorn.Server(config)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 60
            while not server.started:
                if not thread.is_alive() or time.monotonic() >= deadline:
                    raise RuntimeError("Startup failed")
                time.sleep(0.05)
            verify(f"http://127.0.0.1:{port}")
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive()


if __name__ == "__main__":
    main()
