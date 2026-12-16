"""SWFL, etapa 7.1: validación temporal y pronósticos mensuales de referencia.

La fuente es el Excel v3 de *meses reconstruidos*, no observaciones mensuales
verdaderas. Estos resultados son exploratorios, NO precios futuros observados.

Uso: python swfl_forecasting_etapa7.py
Genera: outputs/etapa7_forecasting/pronostico_y_validacion.json
"""

import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

from swfl_simulador_etapa6 import read_data, DISPLAY, COUNTS, SHARES


ROOT = Path(__file__).resolve().parent
DEST = ROOT / "outputs/etapa7_forecasting/pronostico_y_validacion.json"
METHODS = ("ultimo_valor", "mismo_mes_ano_anterior", "mixto", "tendencia_amortiguada", "estacional_con_tendencia")
TRAIN_LAST_MONTH = "2026-04"
FORECAST_FIRST_MONTH = "2026-11"
FORECAST_LAST_MONTH = "2027-03"


def add_month(month: str, n: int) -> str:
    year, mo = map(int, month.split("-"))
    ix = year * 12 + mo - 1 + n
    return f"{ix // 12:04}-{ix % 12 + 1:02}"


def candidate(series: np.ndarray, origin: int, horizon: int, method: str) -> float:
    """Predice sin mirar ninguno de los meses posteriores a 'origin'."""
    last = float(series[origin])
    seasonal_idx = origin + horizon - 12
    seasonal = float(series[seasonal_idx]) if 0 <= seasonal_idx <= origin else last
    if method == "ultimo_valor":
        return last
    if method == "mismo_mes_ano_anterior":
        return seasonal
    if method == "mixto":
        return .45 * last + .55 * seasonal
    if method == "tendencia_amortiguada":
        reference = float(series[max(0, origin - 6)])
        return last + np.clip((last - reference) * horizon / 12, -abs(last) * .25, abs(last) * .25)
    if method == "estacional_con_tendencia":
        recent = series[max(0, origin - 2):origin + 1]
        historic = series[max(0, origin - 14):max(0, origin - 11)]
        if len(historic) != len(recent) or np.mean(historic) <= 0:
            return seasonal
        ratio = float(np.clip(np.mean(recent) / np.mean(historic), .80, 1.20))
        return seasonal * ratio
    raise ValueError(f"Método desconocido: {method}")


def calibration(data: dict) -> tuple[dict[int, str], dict]:
    """Escoge UN método por indicador, usando solo ventanas hasta abr-2026.

    Orígenes 2025-01 a 2025-10, y horizontes 1..6. Todos sus resultados
    terminan como máximo en abril-2026; no se consulta la prueba final.
    """
    sums = defaultdict(list)
    n = 0
    for city, by_month in data.items():
        months = sorted(by_month)
        values = np.array([by_month[month] for month in months])
        scale = np.maximum(np.median(abs(values), axis=0), 1.)
        for anchor in range(months.index("2025-01"), months.index("2025-10") + 1):
            for h in range(1, 7):
                dest_idx = anchor + h
                assert months[dest_idx] <= TRAIN_LAST_MONTH
                for j in range(14):
                    if j == 6:
                        continue  # meses oferta es dependiente de inventario y ventas
                    actual = values[dest_idx, j]
                    for method in METHODS:
                        estimated = candidate(values[:, j], anchor, h, method)
                        sums[(j, method)].append(abs(estimated - actual) / scale[j])
                n += 1
    selected = {
        j: min(METHODS, key=lambda method: np.mean(sums[(j, method)]))
        for j in range(14) if j != 6
    }
    calibration_details = {
        DISPLAY[j]: {
            "elegido": selected[j],
            "error_validacion_normalizado": round(float(np.mean(sums[(j, selected[j])])), 5),
        } for j in selected
    }
    return selected, {"origenes_mes":"2025-01 a 2025-10", "horizontes":"1 a 6 meses", "evaluaciones_ciudad_origen_horizonte":n,
                       "seleccion":calibration_details}


def stock_and_flow_reconcile(values: np.ndarray, recent_sales: list[float], supply_factor: float) -> np.ndarray:
    """Conserva reglas obligatorias; no crea información de ventas reales."""
    out = values.copy()
    for j in range(14):
        if j == 6:
            continue
        if j in COUNTS:
            out[j] = max(1, round(out[j]))
        elif j in SHARES:
            out[j] = np.clip(out[j], 0, 100)
        else:
            out[j] = max(.01, out[j])
    if out[10] + out[12] > 100:
        multiplier = 100 / (out[10] + out[12])
        out[10] *= multiplier
        out[12] *= multiplier
    out[13] = min(out[9], out[13])
    pace = np.mean(recent_sales)
    out[6] = np.clip(supply_factor * out[3] / max(1, pace), .01, 60)
    return out


def forecast_city(by_month: dict, cutoff: str, chosen: dict, months_to_forecast: int) -> list[dict]:
    """Pronóstico directo de horizontes 1..6 desde UN corte (sin fuga futura)."""
    months = [month for month in sorted(by_month) if month <= cutoff]
    history = np.array([by_month[month] for month in months])
    anchor = len(months) - 1
    assert anchor >= 14
    # Calibración dimensional de meses oferta sobre los últimos 12 meses.
    factors = []
    for end in range(max(2, anchor - 11), anchor + 1):
        avg_sold = float(np.mean(history[end - 2:end + 1, 1]))
        factors.append(float(history[end, 6] * avg_sold / history[end, 3]))
    factor = float(np.median(factors))
    built = []
    for h in range(1, months_to_forecast + 1):
        raw = np.zeros(14, dtype=float)
        for j in chosen:
            raw[j] = candidate(history[:, j], anchor, h, chosen[j])
        # Últimos tres meses de ventas, incorporando resultados de meses
        # simulados anteriores; conserva estacionalidad sin inventar observados.
        sold = np.concatenate((history[:, 1], np.array([row["values"][1] for row in built])))
        recent_sales = list(sold[-2:]) + [raw[1]]
        normalized = stock_and_flow_reconcile(raw, recent_sales, factor)
        built.append({"month":add_month(cutoff, h), "values":normalized})
    return built


def held_out(data: dict, chosen: dict) -> dict:
    """Prueba final NO usada en la elección: mayo-octubre de 2026."""
    errors = defaultdict(list)
    baseline_errors = defaultdict(list)
    for city, by_month in data.items():
        got = forecast_city(by_month, TRAIN_LAST_MONTH, chosen, 6)
        origin = by_month[TRAIN_LAST_MONTH]
        for item in got:
            actual = by_month[item["month"]]
            for j in range(14):
                errors[j].append(abs(item["values"][j] - actual[j]))
                baseline_errors[j].append(abs(origin[j] - actual[j]))
    details = {}
    for j in range(14):
        v = float(np.mean(errors[j]))
        ref = float(np.mean(baseline_errors[j]))
        details[DISPLAY[j]] = {
            "mae_pronostico": round(v, 3),
            "mae_si_repite_abril_2026": round(ref, 3),
            "mejora_vs_repetir_ultimo_mes": bool(v < ref),
        }
    improved = sum(item["mejora_vs_repetir_ultimo_mes"] for item in details.values())
    return {"corte":"2026-04", "evaluacion":"2026-05 a 2026-10", "pares_ciudad_mes":54,
            "indicadores_con_menor_mae":improved, "total_indicadores":14, "detalle":details}


def main():
    data = read_data()
    chosen, calibrated = calibration(data)
    tested = held_out(data, chosen)
    predictions = []
    for city, by_month in sorted(data.items()):
        for row in forecast_city(by_month, "2026-10", chosen, 5):
            predictions.append({
                "Ciudad":city,
                "Mes":row["month"],
                **{DISPLAY[j]:float(row["values"][j]) for j in range(14)},
            })
    assert len(predictions) == 45
    assert {row["Mes"] for row in predictions} == {"2026-11","2026-12","2027-01","2027-02","2027-03"}
    for row in predictions:
        assert all(np.isfinite(row[name]) for name in DISPLAY)
        assert all(row[DISPLAY[i]] == int(row[DISPLAY[i]]) for i in COUNTS)
        assert all(0 <= row[DISPLAY[i]] <= 100 for i in SHARES)
        assert row[DISPLAY[10]] + row[DISPLAY[12]] <= 100.00001
        assert row[DISPLAY[13]] <= row[DISPLAY[9]]
    output = {
        "contexto":"Forecasting exploratorio de meses simulados Redfin v3; NO observaciones ni validacion futura",
        "metodo":"Selección entre 5 reglas sencillas por indicador, con backtesting antes del test final",
        "datos":"306 registros, 9 ciudades, 14 indicadores, 2024-01 a 2026-10, reconstruidos",
        "calibracion":calibrated,
        "prueba_temporal":tested,
        "pronostico":predictions,
    }
    DEST.parent.mkdir(parents=True,exist_ok=True)
    DEST.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf8")
    print(f"Métodos elegidos: {dict(Counter(chosen.values()))}")
    print(f"Evaluaciones de calibración: {calibrated['evaluaciones_ciudad_origen_horizonte']}")
    print(f"Prueba sin fuga temporal: {tested['indicadores_con_menor_mae']} de 14 superan repetir abril 2026")
    for name, r in tested["detalle"].items():
        marker = "+" if r["mejora_vs_repetir_ultimo_mes"] else "-"
        print(f"{marker} {name:37} {r['mae_pronostico']:>12.3f} vs {r['mae_si_repite_abril_2026']:>12.3f}")
    print(f"45 registros proyectados hasta 2027-03: {DEST}")


if __name__ == "__main__":
    main()
