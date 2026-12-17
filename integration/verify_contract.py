"""Read-only contract checks. Run from project root with python -B -m integration.verify_contract."""
import ast
import json
import re
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import swfl_validacion_final_paso8 as audit
from .indicator_contract import (
    CONTROL_INDEX, FIELDS, FIRST_MONTH, HORIZONS, aligned_rows, input_map,
)

ROOT = Path(__file__).resolve().parents[1]
BACKUP = ROOT / "backups/v13/SWFL-Calculator-Sites-v13-exact.zip"
DIGEST = "d642c1b8fd347ca69ed10da4755c1c26f2019e2ef5723a1227c9b1d2029cf607"


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert sha256(BACKUP.read_bytes()).hexdigest() == DIGEST
    with ZipFile(BACKUP) as z:
        page = z.read("dist/index.html").decode("utf8")
        assert json.loads(z.read(".openai/hosting.json"))["static"]["directory"] == "dist"
    metrics = page.split("function metricsFor(d){")[1].split("function comparisonChart")[0]
    assert re.findall(r"\['([^']+)',", metrics) == [f.original for f in FIELDS]
    assert ast.literal_eval(re.search(r"const controls=(\[.*?\]);", page)[1]) == list(CONTROL_INDEX)
    assert tuple(CONTROL_INDEX.values()) == audit.CONTROLS
    assert set(f.index for f in FIELDS[7:]) == set(audit.RESULTS)
    assert len(set(f.key for f in FIELDS)) == len(audit.DISPLAY) == 14
    assert FIRST_MONTH == audit.FIRST and HORIZONS == audit.HORIZONS
    assert [audit.DISPLAY[f.index] for f in FIELDS] == [
        "Precio mediano venta ($)", "Viviendas vendidas", "Nuevos listados",
        "Inventario", "Ventas pendientes", "Días medianos mercado",
        "Precio med. listado nuevo ($)", "Meses de oferta", "Precio mediano $/pie²",
        "Venta/listado prom. (%)", "Vendidas sobre listado (%)",
        "Vendidas bajo listado (%)", "Inventario >60 días (%)", "Venta/listado original (%)",
    ]
    for invalid in ({"supply": 1}, {"sales": 0.5}, {"price": 0}, {"days": float("nan")}):
        try:
            input_map(invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid input accepted")
    history = audit.read_data()
    cities = {r[0] for r in ast.literal_eval(re.search(r"const cities=(\[.*?\]);",page)[1])}
    assert len(cities) == 9 and cities == {c.removesuffix(", FL") for c in history}
    choice, _ = audit.calibration(history)
    future = {c: audit.extend_six_months(v, choice, "2026-10") for c,v in history.items()}
    engine = audit.ConservativeScenarioEngine(future, train_end="2026-10")
    paths = months = 0
    for city in cities:
        for h in HORIZONS:
            baseline = engine.simulate(city, FIRST_MONTH, input_map({}), ahead=h)
            assert all(r["base"] == r["escenario"] for r in baseline)
            edits = [{}]
            for k,j in CONTROL_INDEX.items():
                val = baseline[0]["base"][audit.DISPLAY[j]]
                edits.append({k: val + 1})
            edits.append({k:v for edit in edits for k,v in edit.items()})
            for edit in edits:
                raw = engine.simulate(city, FIRST_MONTH, input_map(edit), ahead=h)
                out = aligned_rows(raw, audit.DISPLAY, h)
                assert out[0]["city"].removesuffix(", FL") == city
                assert all(out[0]["scenario"][k] == v for k,v in edit.items())
                for record, ui in zip(raw, out):
                    for f in FIELDS:
                        for a,b in (("base","baseline"),("escenario","scenario")):
                            assert ui[b][f.key] == record[a][audit.DISPLAY[f.index]]
                paths += 1
                months += h
    print("Verified paths, months, numeric values:", paths, months, months * 28)


if __name__ == "__main__":
    main()
