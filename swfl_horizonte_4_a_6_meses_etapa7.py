"""Etapa 7 SWFL: escenario de 4, 5 o 6 meses, usando SOLO datos simulados v3.

La base futura es una HIPÓTESIS, no una observación mensual de Redfin:
se pronostican tres flujos con las reglas elegidas antes del período de prueba;
las demás variables permanecen en su último valor y meses de oferta se
calcula a partir del inventario y el ritmo de ventas de tres meses.

Ejecución: python swfl_horizonte_4_a_6_meses_etapa7.py
Salida: un JSON auditable para preparar un único Excel con los 14 indicadores.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from swfl_simulador_etapa6 import COUNTS, CONTROLS, DISPLAY, SHARES, quick_validation, read_data
from swfl_forecasting_etapa7 import (
    add_month, calibration, candidate, stock_and_flow_reconcile,
)
from swfl_motor_escenarios_conservador_etapa7 import ConservativeScenarioEngine


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs/etapa7_horizonte_6_meses/datos_y_validacion.json"
SOURCE_END = "2026-10"
FUTURE_MONTHS = [add_month(SOURCE_END, h) for h in range(1, 7)]
FORECASTED_FLOWS = (1, 2, 4)  # Vendidas, nuevos listados y pendientes.
EXAMPLE_CONTROLS = {0: ("pct", 10), 3: ("pct", 20)}


def supply_factor(history: np.ndarray) -> float:
    """Conserva la relación histórica propia de cada ciudad para meses de oferta."""
    factors = []
    for end in range(max(2, len(history) - 12), len(history)):
        sold = float(np.mean(history[end - 2:end + 1, 1]))
        factors.append(float(history[end, 6] * sold / history[end, 3]))
    return float(np.median(factors))


def extend_six_months(by_month: dict, chosen: dict[int, str], cutoff: str) -> dict:
    """Extrapola 6 meses sin consultar fechas después de cutoff."""
    historic_months = [month for month in sorted(by_month) if month <= cutoff]
    history = np.asarray([by_month[month] for month in historic_months])
    if len(history) < 15:
        raise ValueError("La serie disponible no permite aplicar los métodos calibrados.")
    baseline = {month: by_month[month].copy() for month in historic_months}
    factor = supply_factor(history)
    anchor = len(history) - 1
    for h in range(1, 7):
        month = add_month(cutoff, h)
        values = history[-1].copy()  # 11/14: hipótesis neutral, sin tendencia no validada.
        for col in FORECASTED_FLOWS:
            values[col] = candidate(history[:, col], anchor, h, chosen[col])
        # El denominador se calcula con las dos ventas previas y la proyectada.
        past_months = sorted(baseline)
        recent_sales = [float(baseline[m][1]) for m in past_months[-2:]]
        recent_sales.append(float(max(1, round(values[1]))))
        values = stock_and_flow_reconcile(values, recent_sales, factor)
        if not np.isfinite(values).all():
            raise ValueError(f"Valores no finitos en {month}.")
        baseline[month] = values
    return baseline


def backtest_horizons(data: dict, chosen: dict[int, str]) -> dict:
    """Mide error de los horizontes 4, 5, 6 en meses simulados retenidos.

    Corte abril 2026. No se usan mayo-octubre para producir las estimaciones.
    El error mide cercanía a la serie mensual RECONSTRUIDA, no al mercado real.
    """
    detail = {}
    for h in (4, 5, 6):
        error_prediction = {j: [] for j in range(14)}
        error_last = {j: [] for j in range(14)}
        month = add_month("2026-04", h)
        for _, city in data.items():
            constructed = extend_six_months(city, chosen, "2026-04")
            forecast = constructed[month]
            current = city[month]
            last = city["2026-04"]
            for j in range(14):
                error_prediction[j].append(abs(float(forecast[j] - current[j])))
                error_last[j].append(abs(float(last[j] - current[j])))
        detail[str(h)] = {
            "fecha": month,
            "ciudades": 9,
            "indicadores_con_menor_error": int(sum(
                np.mean(error_prediction[j]) < np.mean(error_last[j]) for j in range(14)
            )),
            "indicadores": {
                DISPLAY[j]: {
                    "mae_modelo": round(float(np.mean(error_prediction[j])), 3),
                    "mae_repetir_ultimo": round(float(np.mean(error_last[j])), 3),
                    "mejora": bool(np.mean(error_prediction[j]) < np.mean(error_last[j])),
                } for j in range(14)
            },
        }
    return detail


def assert_row(values: dict):
    """Comprobaciones de coherencia, no de precisión predictiva."""
    assert all(math.isfinite(values[name]) for name in DISPLAY)
    assert all(values[DISPLAY[c]] == int(values[DISPLAY[c]]) for c in COUNTS)
    assert all(0 <= values[DISPLAY[c]] <= 100 for c in SHARES)
    assert values[DISPLAY[10]] + values[DISPLAY[12]] <= 100 + 1e-9
    assert values[DISPLAY[13]] <= values[DISPLAY[9]] + 1e-9
    assert values[DISPLAY[6]] > 0


def main():
    data = read_data()
    chosen, calib = calibration(data)
    extended = {
        city: extend_six_months(by_month, chosen, SOURCE_END)
        for city, by_month in data.items()
    }
    engine = ConservativeScenarioEngine(extended, train_end=SOURCE_END)
    structural = quick_validation(engine)

    rows = []
    for city in sorted(data):
        name = city.removesuffix(", FL")
        simulated = engine.simulate(name, FUTURE_MONTHS[0], EXAMPLE_CONTROLS, ahead=6)
        for month_result in simulated:
            assert_row(month_result["base"])
            assert_row(month_result["escenario"])
            rows.append(month_result)

        # Todas las 127 combinaciones posibles de los siete controles, 6 meses.
        for mask in range(1, 1 << len(CONTROLS)):
            combo = {
                col: ("pct", 5 if col % 2 else -5)
                for k, col in enumerate(CONTROLS) if mask & (1 << k)
            }
            for h in (4, 5, 6):
                projected = engine.simulate(name, FUTURE_MONTHS[0], combo, ahead=h)
                assert len(projected) == h
                for col, (_, pct) in combo.items():
                    wanted = projected[0]["base"][DISPLAY[col]] * (1 + pct / 100)
                    if col in COUNTS:
                        wanted = round(wanted)
                    assert math.isclose(projected[0]["escenario"][DISPLAY[col]], wanted, rel_tol=1e-10)
                for item in projected:
                    assert_row(item["escenario"])

    assert len(rows) == 9 * 6
    assert {r["mes"] for r in rows} == set(FUTURE_MONTHS)
    report = {
        "titulo": "SWFL | Etapa 7 | horizonte de 4–6 meses",
        "datos_base": "9 ciudades, enero 2024–octubre 2026; 14 indicadores reconstruidos mensualmente",
        "etiqueta": "SIMULACIÓN EXPLORATORIA — sin observaciones reales mensuales futuras",
        "rango_proyectado": [FUTURE_MONTHS[0], FUTURE_MONTHS[-1]],
        "horizontes": {str(h): FUTURE_MONTHS[h - 1] for h in (4, 5, 6)},
        "metodo": "3 flujos pronosticados con reglas calibradas; 10 indicadores conservan el último nivel; meses de oferta se calcula",
        "flujos_proyectados": {DISPLAY[j]: chosen[j] for j in FORECASTED_FLOWS},
        "controles_ejemplo": {DISPLAY[j]: f"+{v}%" for j, (typ, v) in EXAMPLE_CONTROLS.items()},
        "regla_intervencion": "Los cambios se fijan exactamente en noviembre de 2026; se amortiguan 70% cada mes posterior según el motor de etapa 6",
        "limites": "El backtest compara meses reconstruidos, no mediciones reales; no demuestra causalidad ni porcentaje de certeza",
        "salidas_debiles": [DISPLAY[10], DISPLAY[12]],
        "calibracion": {"origenes": calib["origenes_mes"], "meses": calib["horizontes"]},
        "backtest_4_5_6": backtest_horizons(data, chosen),
        "validacion_estructural": structural,
        "combinaciones_7_controles_probadas_por_ciudad": 127,
        "comprobaciones_de_combinaciones_futuras": 9 * 127 * 3,
        "registros": rows,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Período:", *report["rango_proyectado"])
    print("Registros de escenarios futuros:", len(rows))
    print("Validación estructural:", structural)
    print("Combinaciones × horizontes × ciudades:", report["comprobaciones_de_combinaciones_futuras"])
    print("Backtest 4/5/6 meses:", {
        h: item["indicadores_con_menor_error"]
        for h, item in report["backtest_4_5_6"].items()
    })
    for h in ("4", "5", "6"):
        print(f"Horizonte {h}:", ", ".join(
            f"{DISPLAY[j]} {'mejora' if report['backtest_4_5_6'][h]['indicadores'][DISPLAY[j]]['mejora'] else 'NO mejora'}"
            for j in FORECASTED_FLOWS
        ))
    print("JSON:", OUTPUT)


if __name__ == "__main__":
    main()
