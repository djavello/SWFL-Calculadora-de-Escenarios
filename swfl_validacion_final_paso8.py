"""Paso 8 de 8: auditoría cerrada del motor de escenarios SWFL.

Se reutilizan sin modificaciones los 9 municipios, los 14 indicadores, el
motor conservador y la base futura hipotética aprobados en paso 7.
Comprueba exactitud de controles, dependencias, coherencia, combinaciones y
estabilidad entre horizontes de cuatro, cinco y seis meses.

Las pruebas estructurales NO cuantifican la precisión frente al mercado real.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from swfl_horizonte_4_a_6_meses_etapa7 import extend_six_months
from swfl_forecasting_etapa7 import calibration
from swfl_motor_escenarios_conservador_etapa7 import ConservativeScenarioEngine
from swfl_simulador_etapa6 import COUNTS, CONTROLS, DISPLAY, SHARES, quick_validation, read_data

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs/paso8_auditoria_final/resultados_paso8.json"
FIRST = "2026-11"
HORIZONS = (4, 5, 6)
SHOCKS = (-20, -10, 10, 20)
RESULTS = (6, 7, 9, 10, 11, 12, 13)


def assert_values(rows):
    checks = 0
    for row in rows:
        actual = row["escenario"]
        base = row["base"]
        assert all(math.isfinite(actual[m]) for m in DISPLAY)
        assert all(actual[DISPLAY[i]] == int(actual[DISPLAY[i]]) for i in COUNTS)
        assert all(0 <= actual[DISPLAY[i]] <= 100 for i in SHARES)
        assert actual[DISPLAY[10]] + actual[DISPLAY[12]] <= 100 + 1e-10
        assert actual[DISPLAY[13]] <= actual[DISPLAY[9]] + 1e-10
        assert actual[DISPLAY[6]] > 0
        assert all(actual[DISPLAY[i]] > 0 for i in (0, 5, 7, 8, 9, 13))
        assert all(base[DISPLAY[i]] > 0 for i in (0, 3, 6))
        checks += 1
    return checks


def exact_change(first, col, pct):
    before = first["base"][DISPLAY[col]]
    expected = before * (1 + pct / 100)
    if col in COUNTS:
        expected = round(expected)
    actual = first["escenario"][DISPLAY[col]]
    assert math.isclose(actual, expected, abs_tol=1e-8, rel_tol=1e-10), (DISPLAY[col], actual, expected)


def verify_supply(city_history, rows):
    ordered = sorted(city_history)
    values_by_month = {month: city_history[month][1] for month in ordered if month < FIRST}
    for row in rows:
        month = row["mes"]
        actual = row["escenario"]
        base = row["base"]
        pos = ordered.index(month)
        last3 = ordered[max(0, pos - 2):pos + 1]
        base_pace = sum(city_history[m][1] for m in last3)
        after_pace = sum(actual[DISPLAY[1]] if m == month else values_by_month[m] for m in last3)
        calculated = base[DISPLAY[6]] * (actual[DISPLAY[3]] / base[DISPLAY[3]]) * (base_pace / after_pace)
        assert math.isclose(actual[DISPLAY[6]], calculated, rel_tol=1e-10, abs_tol=1e-10)
        values_by_month[month] = actual[DISPLAY[1]]


def main():
    original = read_data()
    choice, _ = calibration(original)
    future = {city: extend_six_months(months, choice, "2026-10") for city, months in original.items()}
    model = ConservativeScenarioEngine(future, train_end="2026-10")
    original_structural = quick_validation(model)

    tests = defaultdict(int)
    effects = defaultdict(list)
    unchanged = defaultdict(int)
    counterintuitive = []
    for city in sorted(original):
        name = city.removesuffix(", FL")
        history = future[city]
        for col in CONTROLS:
            for pct in SHOCKS:
                paths = {h: model.simulate(name, FIRST, {col: ("pct", pct)}, ahead=h) for h in HORIZONS}
                assert paths[4] == paths[6][:4] and paths[5] == paths[6][:5]
                tests["horizontes_consistentes"] += 1
                for h, rows in paths.items():
                    assert len(rows) == h
                    exact_change(rows[0], col, pct)
                    tests["controles_fijados"] += 1
                    tests["filas_verificadas"] += assert_values(rows)
                    verify_supply(history, rows)
                    tests["meses_oferta_recalculados"] += len(rows)
                    tests["trayectorias_individuales"] += 1
                if pct == 10:
                    for other in range(14):
                        if other == col:
                            continue
                        b_other = paths[6][0]["base"][DISPLAY[other]]
                        a_other = paths[6][0]["escenario"][DISPLAY[other]]
                        if math.isclose(a_other, b_other, rel_tol=0, abs_tol=1e-8):
                            unchanged[col] += 1
                    for output in RESULTS:
                        b = paths[6][0]["base"][DISPLAY[output]]
                        a = paths[6][0]["escenario"][DISPLAY[output]]
                        effects[(col, output)].append(100 * (a - b) / b if b else 0)

        # Todas las combinaciones de los siete controles: variaciones simultáneas.
        for mask in range(1, 1 << len(CONTROLS)):
            combo = {
                col: ("pct", 10 if k % 2 else -10)
                for k, col in enumerate(CONTROLS) if mask & (1 << k)
            }
            paths = {h: model.simulate(name, FIRST, combo, ahead=h) for h in HORIZONS}
            assert paths[4] == paths[6][:4] and paths[5] == paths[6][:5]
            tests["combinaciones_de_controles"] += 3
            for h, rows in paths.items():
                for col, (_, pct) in combo.items():
                    exact_change(rows[0], col, pct)
                    tests["controles_fijados"] += 1
                tests["filas_verificadas"] += assert_values(rows)
                verify_supply(history, rows)
                tests["meses_oferta_recalculados"] += len(rows)

        # Invariante físico que SÍ es derivado y no causal: más inventario,
        # manteniendo iguales las ventas, implica más meses de oferta.
        current = history[FIRST]
        for changes, expected in [({3: ("pct", 20), 1: ("value", float(current[1]))}, "sube"),
                                  ({1: ("pct", 20), 3: ("value", float(current[3]))}, "baja")]:
            result = model.simulate(name, FIRST, changes, ahead=1)[0]
            actual = result["escenario"][DISPLAY[6]]
            base = result["base"][DISPLAY[6]]
            # Los conteos anteriores al mes editado permanecen sin cambios.
            if expected == "sube" and actual <= base:
                counterintuitive.append((city, "inventario", actual, base))
            if expected == "baja" and actual >= base:
                counterintuitive.append((city, "ventas", actual, base))
            tests["signos_meses_oferta"] += 1

    impacts = []
    for col in CONTROLS:
        row = {"control": DISPLAY[col], "cambio": "+10 %", "indicadores_sin_cambio_de_117": unchanged[col]}
        for output in RESULTS:
            row[DISPLAY[output]] = round(float(np.median(effects[(col, output)])), 3)
        impacts.append(row)

    assert tests["trayectorias_individuales"] == 9 * 7 * len(SHOCKS) * len(HORIZONS)
    assert tests["combinaciones_de_controles"] == 9 * (2**7 - 1) * len(HORIZONS)
    report = {
        "titulo": "SWFL Real Estate Data: validación final de sensibilidad, paso 8 de 8",
        "fecha_inicial_escenario": FIRST,
        "datos": "9 ciudades, 14 indicadores; base histórica mensual reconstruida 2024-01 a 2026-10",
        "metodo": "Simulación multivariable condicionada; sin Monte Carlo",
        "pruebas": dict(tests),
        "verificacion_previa_motor": original_structural,
        "escenarios_individuales": "Cambios ±10 % y ±20 % para cada uno de los 7 controles, 9 ciudades, 4/5/6 meses",
        "escenarios_combinados": "127 combinaciones no vacías de 7 controles por ciudad, perturbaciones mixtas ±10 %, 4/5/6 meses",
        "hallazgos": [
            "El ajuste elegido es exacto solo en el primer mes (noviembre 2026); su efecto posterior decae según el 70 % mensual del motor.",
            "Los resultados son escenarios derivados de una base mensual previamente reconstruida, no predicciones verificadas de mercados reales.",
            "Las proporciones de viviendas bajo/sobre listado mostraron debilidad en pruebas temporales previas y se mantienen como salidas exploratorias.",
            "No es posible exigir identidad exacta de flujos de inventario sin datos de retiradas, retornos ni cambios de estado de listados.",
        ],
        "signos_meses_oferta_inesperados": counterintuitive,
        "impacto_mediano_relativo_por_ciudad": impacts,
        "salidas_sin_cambio": "De cada 117 combinaciones de ciudad e indicador no editado (9×13), cuenta respuestas exactamente iguales con +10 % en el control.",
        "limitacion": "Las comprobaciones demuestran consistencia interna, no una tasa de precisión de proyección futura.",
        "estado": "APROBADO estructuralmente para exploración, NO validado como predicción del mercado real",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print("Control y coherencia:", dict(tests))
    print("Incoherencias de meses de oferta:", len(counterintuitive))
    print("Efectos medianos con control +10%:")
    for r in impacts:
        print(r["control"], "| meses de oferta:", r[DISPLAY[6]], "% | precio/pie²:", r[DISPLAY[7]], "%")
    print("Reporte:", OUT)


if __name__ == "__main__":
    main()
