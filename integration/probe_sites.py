"""Offline Sites build gate and local HTTP control. No workbook or deployment."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = """
import numpy as np
from fastapi import FastAPI
from swfl_motor_escenarios_conservador_etapa7 import ConservativeScenarioEngine

app = FastAPI()
history = {}
rng = np.random.default_rng(17)
for i in range(34):
    row = np.array([100000, 50, 60, 150, 45, 30, 3, 120, 110000, 96, 55, 25, 20, 94])
    row = row * rng.uniform(.95, 1.05, 14)
    row[1:5] = row[1:5].round()
    row[6] = row[3] / row[1]
    history[f"{2000+i//12}-{1+i%12:02}"] = row
engine = ConservativeScenarioEngine({"Synthetic, FL": history}, train_end="2002-06")

@app.get("/check")
def check(inventory: int):
    rows = engine.simulate("Synthetic", "2002-07", {3: ("value", inventory)}, ahead=4)
    assert len(rows) == 4
    assert all(len(r["escenario"]) == 14 for r in rows)
    assert list(rows[0]["escenario"].values())[3] == inventory
    return {"months": len(rows), "fields": len(rows[0]["escenario"])}
"""
JS = "export default {async fetch(){return Response.json({control:true})}}"
HTTP = """
from index import app
import json, socket, threading, time, uvicorn
from urllib.request import ProxyHandler, build_opener
client = build_opener(ProxyHandler({}))
server = uvicorn.Server(uvicorn.Config(app, access_log=False, proxy_headers=False, log_level="error"))
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 15
        while not server.started:
            assert thread.is_alive() and time.monotonic() < deadline
            time.sleep(.02)
        for value in (160, 170):
            with client.open(f"http://127.0.0.1:{port}/check?inventory={value}", timeout=5) as r:
                assert r.status == 200 and json.load(r) == {"months":4, "fields":14}
        print("Local HTTP passed twice, 4 months x 14 fields")
    finally:
        server.should_exit = True
        thread.join(5)
        assert not thread.is_alive()
"""


def main(node, helper):
    if not __debug__:
        raise RuntimeError("Assertions required")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for kind in ("python", "javascript", "static"):
            project = root / kind
            server = project / "dist/server"
            server.mkdir(parents=True)
            for module in ("swfl_simulador_etapa6", "swfl_validacion_escenarios_etapa7",
                           "swfl_motor_escenarios_conservador_etapa7"):
                shutil.copyfile(ROOT / (module + ".py"), server / (module + ".py"))
            (server / "index.py").write_text(PYTHON, encoding="utf8")
            if kind == "python":
                subprocess.run([sys.executable, "-E", "-s", "-B", "-c", HTTP],
                               cwd=server, check=True, timeout=40)
            if kind == "javascript":
                (server / "index.js").write_text(JS, encoding="utf8")
            manifest = '{"project_id":"offline-probe"}'
            if kind == "static":
                manifest = '{"project_id":"offline-probe","static":{"directory":"dist"}}'
                (project / "dist/index.html").write_text("<p>Static control</p>")
            (project / ".openai").mkdir()
            (project / ".openai/hosting.json").write_text(manifest)
            out = root / ("out-" + kind)
            result = subprocess.run([node, helper, project, out], capture_output=True, text=True)
            message = (result.stdout + result.stderr).strip()
            print(kind, result.returncode, message, "Python copied:", (out / "server/index.py").exists())
            if kind == "python":
                assert result.returncode and "index.js" in message
            else:
                assert result.returncode == 0 and message == ("worker" if kind == "javascript" else "static")
                assert (out / "server/index.py").exists()


if __name__ == "__main__":
    main(*sys.argv[1:])
