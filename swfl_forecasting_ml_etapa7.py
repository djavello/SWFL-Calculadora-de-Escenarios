"""Etapa 7.2: prueba controlada de Machine Learning para forecasting SWFL.

Entrenamiento con series mensuales *reconstruidas* Redfin v3, nueve ciudades.
Prueba fuera de entrenamiento: mayo-octubre 2026, origen abril 2026.
No demuestra precisión frente a los meses reales, que no se observaron.

Se entrena Ridge para cada horizonte (1..6) e indicador (13); meses de
oferta se deriva del inventario y del ritmo reciente de viviendas vendidas.
El modelo no se selecciona ni ajusta mirando el período de prueba.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from swfl_simulador_etapa6 import read_data, DISPLAY, COUNTS, SHARES
from swfl_forecasting_etapa7 import (
    TRAIN_LAST_MONTH, add_month, forecast_city, calibration,
    stock_and_flow_reconcile,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs/etapa7_forecasting/comparacion_ml_con_metodos_previos.json"
HORIZONS = tuple(range(1, 7))
TARGETS = tuple(j for j in range(14) if j != 6)
RIDGE_ALPHA = 30.0  # regularización predefinida, NO escogida tras ver la prueba


def features(series: np.ndarray, origin: int, horizon: int) -> tuple[np.ndarray, float]:
    """Variables calculadas SOLO a partir de datos hasta el mes de origen."""
    base = float(series[origin])
    scale = max(1., float(np.median(np.abs(series[max(0, origin - 11):origin + 1]))))
    previous = float(series[origin - 1])
    mean3 = float(np.mean(series[origin - 2:origin + 1]))
    mean6 = float(np.mean(series[origin - 5:origin + 1]))
    year_ago = float(series[origin - 12])
    same_target_last_year = float(series[origin + horizon - 12])
    target_month = (origin + horizon) % 12  # ancla fija enero-2024
    x = np.array([
        (base - previous) / scale,
        (base - mean3) / scale,
        (base - mean6) / scale,
        (base - year_ago) / scale,
        (same_target_last_year - base) / scale,
        base / scale,
        math.sin(2 * math.pi * target_month / 12),
        math.cos(2 * math.pi * target_month / 12),
    ], dtype=float)
    return x, scale


class PooledRidgeForecaster:
    """Aprende asociaciones temporales comunes a las nueve ciudades."""

    def __init__(self, data: dict, train_end: str = TRAIN_LAST_MONTH):
        self.data = data
        self.train_end = train_end
        self.parameters = {}
        self.n_train = {}
        for j in TARGETS:
            for horizon in HORIZONS:
                xs, ys = [], []
                for city, by_month in data.items():
                    months = sorted(by_month)
                    values = np.asarray([by_month[month][j] for month in months])
                    for origin in range(12, len(months) - horizon):
                        if months[origin + horizon] > train_end:
                            continue
                        x, scale = features(values, origin, horizon)
                        y = (values[origin + horizon] - values[origin]) / scale
                        xs.append(x)
                        ys.append(y)
                x = np.asarray(xs)
                y = np.asarray(ys)
                if len(y) < 50:
                    raise RuntimeError("Insuficientes ejemplos para entrenar el modelo temporal")
                # Estandarización por entrenamiento; penalización de la norma L2.
                mean = x.mean(axis=0)
                std = np.maximum(x.std(axis=0), .0001)
                scaled = (x - mean) / std
                design = np.column_stack([np.ones(len(scaled)), scaled])
                penalty = np.eye(design.shape[1]) * RIDGE_ALPHA
                penalty[0, 0] = 0
                beta = np.linalg.solve(design.T @ design + penalty, design.T @ y)
                self.parameters[(j, horizon)] = (mean, std, beta)
                self.n_train[(j, horizon)] = len(y)

    def predict(self, series: np.ndarray, origin: int, horizon: int, j: int) -> float:
        x, scale = features(series, origin, horizon)
        mean, std, beta = self.parameters[(j, horizon)]
        normalized = (x - mean) / std
        shift = float(np.dot(np.r_[1, normalized], beta) * scale)
        last = float(series[origin])
        # Máximo 35% de cambio absoluto por seis meses para valores positivos.
        bounded = np.clip(shift, -abs(last) * .35, abs(last) * .35)
        return float(last + bounded)

    def forecast_city(self, by_month: dict, cutoff: str, months_ahead: int) -> list[dict]:
        months = sorted(month for month in by_month if month <= cutoff)
        history = np.array([by_month[month] for month in months])
        origin = len(months) - 1
        factors = [
            float(history[k, 6] * np.mean(history[k - 2:k + 1, 1]) / history[k, 3])
            for k in range(max(2, origin - 11), origin + 1)
        ]
        supply_factor = float(np.median(factors))
        built = []
        for horizon in range(1, months_ahead + 1):
            prediction = np.zeros(14, dtype=float)
            for j in TARGETS:
                prediction[j] = self.predict(history[:, j], origin, horizon, j)
            sales_history = np.concatenate((history[:, 1], np.array([r["values"][1] for r in built])))
            recent = list(sales_history[-2:]) + [prediction[1]]
            v = stock_and_flow_reconcile(prediction, recent, supply_factor)
            built.append({"month":add_month(cutoff, horizon), "values":v})
        return built


def evaluate(data: dict):
    """Evalúa 3 alternativas con un único corte de prueba mayo-octubre 2026."""
    ml = PooledRidgeForecaster(data)
    prior_selected, _ = calibration(data)
    errors = defaultdict(lambda: defaultdict(list))
    for city, by_month in data.items():
        learned = ml.forecast_city(by_month, TRAIN_LAST_MONTH, 6)
        first = forecast_city(by_month, TRAIN_LAST_MONTH, prior_selected, 6)
        base = by_month[TRAIN_LAST_MONTH]
        for original, candidate in zip(learned, first):
            real = by_month[original["month"]]
            for j in range(14):
                errors[j]["ml"].append(abs(original["values"][j] - real[j]))
                errors[j]["anterior"].append(abs(candidate["values"][j] - real[j]))
                errors[j]["ultimo_valor"].append(abs(base[j] - real[j]))
    detail = {}
    for j in range(14):
        v = {k:round(float(np.mean(err)), 4) for k, err in errors[j].items()}
        detail[DISPLAY[j]] = v | {
            "supera_referencia": v["ml"] < v["ultimo_valor"] - 1e-7,
            "supera_primera_prueba": v["ml"] < v["anterior"] - 1e-7,
        }
    return ml, {
        "corte":"2026-04",
        "evaluacion":"2026-05 a 2026-10",
        "ciudades":9,
        "predicciones_test":54,
        "modelos_entrenados":len(ml.parameters),
        "ejemplos_por_modelo_min_max":[min(ml.n_train.values()),max(ml.n_train.values())],
        "indicadores_mejora_vs_ultimo_valor":sum(v["supera_referencia"] for v in detail.values()),
        "indicadores_mejora_vs_primera_prueba":sum(v["supera_primera_prueba"] for v in detail.values()),
        "metricas":detail,
    }


def main():
    data = read_data()
    model, result = evaluate(data)
    projection = []
    for city, rows in sorted(data.items()):
        for item in model.forecast_city(rows, "2026-10", 5):
            projection.append({"ciudad":city, "mes":item["month"],
                **{DISPLAY[j]:float(item["values"][j]) for j in range(14)}})
    assert len(projection) == 45
    for rec in projection:
        assert all(np.isfinite(rec[name]) for name in DISPLAY)
        assert all(rec[DISPLAY[j]] == int(rec[DISPLAY[j]]) for j in COUNTS)
        assert all(0 <= rec[DISPLAY[j]] <= 100 for j in SHARES)
        assert rec[DISPLAY[10]] + rec[DISPLAY[12]] <= 100.0001
        assert rec[DISPLAY[13]] <= rec[DISPLAY[9]] + 1e-8
    result["proyeccion_exploratoria_2026_11_a_2027_03"] = projection
    result["limitacion"] = "Test en series mensuales reconstruidas, sin validación con datos reales mensuales"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print("Machine Learning entrenado:",result["modelos_entrenados"],"modelos Ridge;",
          result["ejemplos_por_modelo_min_max"],"ejemplos por modelo.")
    print("Mejora frente a último mes:",result["indicadores_mejora_vs_ultimo_valor"],"de 14")
    print("Mejora frente al primer forecasting:",result["indicadores_mejora_vs_primera_prueba"],"de 14")
    for name, scores in result["metricas"].items():
        print(f"{name[:38]:38s} | ML {scores['ml']:10.3f} | primer {scores['anterior']:10.3f} | último {scores['ultimo_valor']:10.3f}")
    print("Informe JSON:",OUTPUT)


if __name__ == "__main__":
    main()
