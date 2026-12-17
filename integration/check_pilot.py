"""Local PB17 checks by default. Explicit HTTPS mode for an approved Render host."""
import argparse
import getpass
import http.client
import json
import os
import re
import secrets
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .benchmark_render import MODULES, ROOT

CLOCK = time.perf_counter


def check(conn, token, start):
    conn.request("GET", "/health")
    response = conn.getresponse()
    assert response.status == 200 and json.loads(response.read()) == {"ready": True, "synthetic": True}
    print("Ready seconds", round(CLOCK()-start, 3))
    auth = {"Authorization": "Bearer " + token}

    def post(headers, expected, case=0, body=None):
        before = CLOCK()
        conn.request("POST", f"/simulate/{case}", body, headers)
        res = conn.getresponse()
        payload = res.read()
        ms = (CLOCK()-before)*1000
        assert res.status == expected, (case, res.status)
        assert "no-store" in res.getheader("Cache-Control", "")
        assert token.encode() not in payload
        if expected == 200:
            assert json.loads(payload) == {"synthetic": True, "months": 4 + (case//9)%3,
                                           "indicators": 14}
        else:
            assert set(json.loads(payload)) == {"detail"}
        return ms

    post({}, 401)
    post({"Authorization": "Bearer invalid"}, 401)
    post({"Authorization": "Basic invalid"}, 401)
    post({**auth, "Origin": "https://example.invalid"}, 403)
    post(auth, 400, 243)
    post(auth, 400, body=b"{}")
    print("Six rejection checks passed")
    times = [post(auth, 200, i) for i in range(243)]
    print("HTTP ms median/p95/max", *(round(t, 3) for t in (
        statistics.median(times), sorted(times)[230], max(times))))
    conn.close()


def local():
    if sys.platform != "win32":
        raise RuntimeError("Local working set check requires Windows")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "integration").mkdir()
        for name in (*MODULES[:-1], "integration/benchmark_render", "integration/render_pilot"):
            assert name != "integration/local_api"
            shutil.copyfile(ROOT / (name+".py"), root / (name+".py"))
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        # Bypass the Windows venv redirector so the measured PID owns the server.
        packages = str(Path(sys.prefix) / "Lib" / "site-packages")
        bootstrap = (f"import sys; sys.path[:0] = ['.', {packages!r}]; "
                     "from uvicorn.main import main; main()")
        cmd = [sys._base_executable, "-I", "-B", "-c", bootstrap, "integration.render_pilot:app",
               "--host", "127.0.0.1", "--port", str(port), "--workers", "1",
               "--no-access-log", "--no-proxy-headers"]
        env = {k: os.environ[k] for k in ("SystemRoot", "TEMP", "TMP", "PATH") if k in os.environ}
        env["OPENBLAS_NUM_THREADS"] = "1"
        failed = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=30)
        assert failed.returncode and b"random alphanumeric pilot secret" in failed.stderr
        print("Missing secret blocked startup")
        token = secrets.token_hex(32)
        env["PILOT_TOKEN"] = token
        start = CLOCK()
        with subprocess.Popen(cmd, cwd=root, env=env) as proc:
            try:
                while True:
                    if proc.poll() is not None or CLOCK()-start > 60:
                        raise RuntimeError("Startup failed")
                    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                    try:
                        conn.connect()
                        break
                    except ConnectionRefusedError:
                        time.sleep(.02)
                check(conn, token, start)
                peak = subprocess.check_output(["powershell.exe", "-NoProfile", "-Command",
                                                f"(Get-Process -Id {proc.pid}).PeakWorkingSet64"])
                assert int(peak) > 10000000
                print("Server peak MB", round(int(peak)/1e6, 2))
                assert not list(root.rglob("*.xlsx"))
            finally:
                if proc.poll() is None:
                    proc.terminate()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", help="Approved Render hostname only")
    host = parser.parse_args().host
    if host is None:
        local()
    else:
        if not re.fullmatch(r"[a-z0-9-]+\.onrender\.com", host) or not sys.stdin.isatty():
            parser.error("Use an interactive terminal and verified Render hostname")
        token = getpass.getpass("Pilot token (hidden): ")
        check(http.client.HTTPSConnection(host, timeout=180), token, CLOCK())
