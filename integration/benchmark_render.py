"""PB17. Windows loopback benchmark. Run python -B -m integration.benchmark_render."""
from contextlib import chdir
import re
import ctypes as ct
import http.client
import json
import os
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from hashlib import sha256
from importlib.metadata import distribution
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("swfl_simulador_etapa6", "swfl_validacion_escenarios_etapa7",
           "swfl_motor_escenarios_conservador_etapa7", "swfl_forecasting_etapa7",
           "swfl_horizonte_4_a_6_meses_etapa7", "swfl_validacion_final_paso8",
           "integration/indicator_contract", "integration/local_api")
CLOCK = time.perf_counter


def memory():
    # PROCESS_MEMORY_COUNTERS on Windows, in decimal MB.
    class Counters(ct.Structure):
        _fields_ = [("cb", ct.c_uint32), ("faults", ct.c_uint32),
                    ("peak", ct.c_size_t), ("rss", ct.c_size_t),
                    ("other", ct.c_size_t * 6)]

    info = Counters()
    if not ct.windll.psapi.GetProcessMemoryInfo(ct.c_void_p(-1), ct.byref(info), ct.sizeof(info)):
        raise ct.WinError()
    return [round(n / 1e6, 2) for n in (info.rss, info.peak)]


def fixture(destination="synthetic.xlsx", *, seed=17):
    from openpyxl import Workbook
    from swfl_simulador_etapa6 import DISPLAY

    rng = Random(seed)
    book = Workbook()
    sheet = book.active
    sheet.append(["Ciudad", "Mes", *DISPLAY])
    for c in range(9):
        for i in range(34):
            row = [round(v * rng.uniform(.92, 1.08), 2) for v in
                   (100000, 50, 60, 150, 45, 30, 3, 120, 110000, 96, 55, 25, 20, 94)]
            row[1:5] = map(round, row[1:5])
            row[6] = row[3] / row[1]
            sheet.append([f"Test{c}, FL", f"{2024+i//12}-{i%12+1:02}", *row])
    book.save(destination)


def engine_only():
    import swfl_validacion_final_paso8 as audit
    if not (ROOT / ".benchmark").is_file():
        raise RuntimeError("Isolated fixture required")
    start = CLOCK()
    history = audit.read_data(ROOT / "synthetic.xlsx")
    choice, _ = audit.calibration(history)
    future = {c: audit.extend_six_months(v, choice, "2026-10") for c, v in history.items()}
    engine = audit.ConservativeScenarioEngine(future, train_end="2026-10")
    elapsed = CLOCK() - start
    from integration.indicator_contract import input_map
    for city, h, edits in cases():
        assert len(engine.simulate(city, audit.FIRST, input_map(edits), ahead=h)) == h
    print("Engine only init s, RSS and peak MB", round(elapsed, 3), memory())


def serve():
    # This copy runs only in the temporary tree. Redirect before importing Stage 8.
    import swfl_simulador_etapa6 as sim
    fake = ROOT / "synthetic.xlsx"
    if not (ROOT / ".benchmark").exists() or not fake.is_file():
        raise RuntimeError("Isolated fixture required")
    sim.SOURCE.parent.mkdir(parents=True, exist_ok=False)
    fake.replace(sim.SOURCE)
    from integration import local_api as api
    api.WORKBOOK_SHA256 = sha256(sim.SOURCE.read_bytes()).hexdigest()
    imported = memory()
    server = api.uvicorn.Server(api.uvicorn.Config(
        api.app, proxy_headers=False, access_log=False, log_level="error"))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        started = CLOCK()
        thread.start()
        while not server.started:
            if not thread.is_alive() or CLOCK() - started > 60:
                raise RuntimeError("Startup failed")
            time.sleep(.001)
        print(json.dumps([sock.getsockname()[1], imported, memory(), CLOCK()-started]), flush=True)
        input()
        engine = api.app.state.engine
        batches = []
        cpu = time.process_time()
        for city, h, edits in cases():
            before = CLOCK()
            engine.simulate(city, "2026-11", api.input_map(edits), ahead=h)
            batches.append((CLOCK()-before)*1000)
        print(json.dumps([memory(), batches, (time.process_time()-cpu)*1000/len(batches)]))
        server.should_exit = True
        thread.join(10)
        assert not thread.is_alive()


def cases():
    for c in range(9):
        for h in (4, 5, 6):
            controls = dict(price=105000, sales=52, listings=61, inventory=165,
                            pending=46, days=31, asking=112000)
            for edit in [{}, *({k: v} for k, v in controls.items()), controls]:
                yield f"Test{c}", h, edit


def trial():
    start = CLOCK()
    with subprocess.Popen([sys.executable, "-I", "-B", "-c",
            "import sys; sys.path.insert(0, '.'); from integration.benchmark_render import serve; serve()"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
            env={**os.environ, "OPENBLAS_NUM_THREADS": "1"}) as proc:
        try:
            port, imported, ready, init = json.loads(proc.stdout.readline())
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
            conn.request("GET", "/health")
            assert json.loads(conn.getresponse().read()) == {"ready": True}
            startup = CLOCK() - start
            latencies = []
            for city, h, edits in cases():
                body = json.dumps(dict(city=city, horizon=h, edits=edits))
                before = CLOCK()
                conn.request("POST", "/scenario", body, {"Content-Type": "application/json"})
                response = conn.getresponse()
                data = response.read()
                latencies.append((CLOCK()-before)*1000)
                rows = json.loads(data)
                assert response.status == 200 and len(rows) == h
                assert all(len(r["baseline"]) == len(r["scenario"]) == 14 for r in rows)
            conn.close()
            output, _ = proc.communicate("\n", timeout=30)
            assert proc.returncode == 0
            used, direct, cpu = json.loads(output)
            print("Startup s, init s, imported/ready/end RSS and peak MB, direct CPU ms",
                  round(startup, 3), round(init, 3), imported, ready, used, round(cpu, 3))
            return latencies, direct
        finally:
            if proc.poll() is None:
                proc.kill()


def main():
    if not __debug__ or sys.platform != "win32":
        raise RuntimeError("Use Windows with assertions enabled")
    deps = set()
    def collect(name):
        package = distribution(name)
        for f in package.files or []:
            if f.suffix != ".pyc":
                deps.add(package.locate_file(f))
        for spec in package.requires or []:
            if ";" not in spec:
                child = re.match(r"[\w.-]+", spec)[0]
                if child.lower() not in seen:
                    seen.add(child.lower())
                    collect(child)

    seen = set()
    for line in (ROOT / "requirements-api.txt").read_text().splitlines():
        collect(line.split("==")[0])
    print("Unconditional installed dependency bytes", sum(p.stat().st_size for p in deps if p.is_file()))
    results = []
    for _ in range(5):
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            (temp / "integration").mkdir()
            (temp / ".benchmark").touch()
            for name in (*MODULES, "integration/benchmark_render"):
                shutil.copyfile(ROOT / (name+".py"), temp / (name+".py"))
            with chdir(temp):
                fixture()
                if not results:
                    print("Runtime source, synthetic XLSX bytes",
                          sum(Path(n+".py").stat().st_size for n in MODULES),
                          Path("synthetic.xlsx").stat().st_size)
                subprocess.run([sys.executable, "-I", "-B", "-c",
                                "import sys; sys.path.insert(0, '.'); "
                                "from integration.benchmark_render import engine_only; engine_only()"],
                               check=True, timeout=60, env={**os.environ, "OPENBLAS_NUM_THREADS": "1"})
                results.append(trial())
    for i, mode in enumerate(("HTTP", "Direct")):
        times = [t for result in results for t in result[i]]
        assert len(times) == 1215
        print(mode, "ms median/p95/max", *(round(v, 3) for v in (
            statistics.median(times), sorted(times)[1154], max(times))))


if __name__ == "__main__":
    main()
