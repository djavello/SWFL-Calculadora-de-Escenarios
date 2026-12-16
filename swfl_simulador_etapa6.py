"""SWFL: motor experimental mensual de escenarios (etapa 6/8).

Trabaja EXCLUSIVAMENTE con el Excel mensual simulado v3. No predice causas
demostradas: estima asociaciones estadísticas y conserva los valores fijados
por el usuario. No reescribe el archivo de entrada.

Ejemplo de uso:
    python swfl_simulador_etapa6.py --city "Cape Coral" --month 2026-06 \
        --change "Precio mediano venta ($)=+10%" \
        --change "Inventario=+20%" --ahead 4

Dependencias para ejecutar: numpy, openpyxl.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
SOURCE = (
    ROOT
    / "outputs/redfin_simulacion_mensual_14_indicadores_v3/"
    / "SWFL_Redfin_9_Ciudades_14_Indicadores_Simulados_Mensuales_2024-2026_v3.xlsx"
)
DISPLAY = [
    "Precio mediano venta ($)", "Viviendas vendidas", "Nuevos listados",
    "Inventario", "Ventas pendientes", "Días medianos mercado",
    "Meses de oferta", "Precio mediano $/pie²",
    "Precio med. listado nuevo ($)", "Venta/listado prom. (%)",
    "Vendidas bajo listado (%)", "Inventario >60 días (%)",
    "Vendidas sobre listado (%)", "Venta/listado original (%)",
]
CONTROLS = (0, 1, 2, 3, 4, 5, 8)
RESULTS = (6, 7, 9, 10, 11, 12, 13)
COUNTS = {1, 2, 3, 4}
SHARES = {10, 11, 12}
# Índices de cambios logarítmicos: magnitudes positivas (incluye días).
LOG_COLUMNS = {0, 1, 2, 3, 4, 5, 7, 8}
MODEL_COLUMNS = tuple(i for i in range(14) if i != 6)
INDEX_MODEL = {k: j for j, k in enumerate(MODEL_COLUMNS)}


def read_data(path: Path = SOURCE) -> dict[str, dict[str, np.ndarray]]:
    """Lee el Excel como valores sin modificar ni escribir en la fuente."""
    if not path.is_file():
        raise FileNotFoundError(f"No aparece el Excel mensual v3: {path}")
    book = load_workbook(path, read_only=True, data_only=True)
    sheet = book.active
    lines = iter(sheet.values)
    header = next(lines)
    if list(header) != ["Ciudad", "Mes", *DISPLAY]:
        raise ValueError("La cabecera de v3 no coincide con los 14 indicadores esperados.")
    output = defaultdict(dict)
    for line in lines:
        if not line or not line[0]:
            continue
        city, when, *raw = line
        month = when.strftime("%Y-%m") if isinstance(when, datetime) else str(when)[:7]
        v = np.asarray(raw, dtype=float)
        if len(v) != 14 or not np.isfinite(v).all():
            raise ValueError(f"Datos incompletos: {city} {month}")
        output[city][month] = v
    book.close()
    if len(output) != 9 or any(len(rows) != 34 for rows in output.values()):
        raise ValueError("Se esperaban 9 ciudades × 34 meses.")
    return dict(output)


def transformed_difference(current: np.ndarray, prior: np.ndarray) -> np.ndarray:
    """En precios y conteos emplea log-variación; en porcentajes, puntos."""
    delta = np.zeros(len(MODEL_COLUMNS), dtype=float)
    for col in MODEL_COLUMNS:
        pos = INDEX_MODEL[col]
        if col in LOG_COLUMNS:
            delta[pos] = math.log(max(float(current[col]), 1e-9) / max(float(prior[col]), 1e-9))
        else:
            delta[pos] = float(current[col] - prior[col])
    return delta


def offset_to_level(base: np.ndarray, offset: np.ndarray) -> np.ndarray:
    """Convierte desviaciones del escenario respecto al mismo mes base."""
    values = base.copy()
    for col in MODEL_COLUMNS:
        shift = offset[INDEX_MODEL[col]]
        if col in LOG_COLUMNS:
            values[col] = base[col] * math.exp(float(np.clip(shift, -3, 3)))
        else:
            values[col] = base[col] + shift
    return values


def level_to_offset(base: np.ndarray, values: np.ndarray) -> np.ndarray:
    return transformed_difference(values, base)


class ScenarioEngine:
    def __init__(self, data=None, *, train_end: str | None = None):
        self.data = data or read_data()
        changes = []
        for city, recs in self.data.items():
            months = sorted(recs)
            for prev, cur in zip(months, months[1:]):
                if train_end is None or cur <= train_end:
                    changes.append(transformed_difference(recs[cur], recs[prev]))
        history = np.asarray(changes)
        self.mean = np.mean(history, axis=0)
        self.std = np.maximum(np.std(history, axis=0, ddof=1), 1e-5)
        z = (history - self.mean) / self.std
        cov = np.cov(z.T)
        # Covarianzas cruzadas reducidas: evita respuestas extremas con muestra pequeña.
        self.cov = .6 * cov + .4 * np.diag(np.diag(cov))
        self.cap = np.maximum(np.quantile(abs(history), .95, axis=0) * 2, 1e-4)
        self.response_strength = .5  # prudencia; NO corrige controles fijados
        self.persistence = .70       # supuesta persistencia del efecto cada mes

    def infer(self, changed: dict[int, float]) -> np.ndarray:
        """Condiciona el cambio de cualquier subconjunto de los 7 controles."""
        if not changed:
            return np.zeros(len(MODEL_COLUMNS))
        keys = sorted(changed)
        obs = np.array([INDEX_MODEL[k] for k in keys])
        delta = np.array([changed[k] for k in keys])
        normalized = delta / self.std[obs]
        regularized = self.cov[np.ix_(obs, obs)] + np.eye(len(obs)) * .40
        coeff = np.linalg.solve(regularized, normalized)
        predicted = self.response_strength * (
            self.cov[:, obs] @ coeff
        ) * self.std
        predicted = np.clip(predicted, -self.cap, self.cap)
        # Ningún ajuste estadístico altera un control editado por el usuario.
        for col, value in changed.items():
            predicted[INDEX_MODEL[col]] = value
        return predicted

    @staticmethod
    def _enforce_bounds(current: np.ndarray, base: np.ndarray, edited: set[int]) -> np.ndarray:
        """Solo limita resultados ESTIMADOS; nunca ajusta controles del usuario."""
        v = current.copy()
        for col in range(14):
            if col in edited or col == 6:
                continue
            if col in COUNTS:
                v[col] = max(0, round(v[col]))
            elif col in SHARES:
                v[col] = max(0, min(100, v[col]))
            else:
                v[col] = max(.01, v[col])
        # Los controles de conteo no editados siguen siendo enteros.
        for col in COUNTS - edited:
            v[col] = max(0, round(v[col]))
        # Subconjuntos 'sobre lista' y 'bajo lista' no se solapan.
        total = v[10] + v[12]
        if total > 100:
            v[10], v[12] = v[10] / total * 100, v[12] / total * 100
        v[13] = min(v[13], v[9])
        return v

    @staticmethod
    def _check_override(col: int, val: float):
        if not math.isfinite(val) or val <= 0:
            raise ValueError(f"El valor editado de {DISPLAY[col]} debe ser positivo.")
        if col in COUNTS and val != int(val):
            raise ValueError(f"{DISPLAY[col]} exige cantidad entera.")

    def simulate(
        self,
        city: str,
        month: str,
        overrides: dict[int, tuple[str, float]],
        ahead: int = 5,
    ) -> list[dict]:
        """Crea escenario del mes elegido y sus meses posteriores disponibles.

        overrides: {índice: ('pct', 10) o ('value', 450000)}.
        Un +10% se aplica AL MES BASE, no al mes anterior.
        """
        matches = [key for key in self.data if key.split(",")[0].casefold() == city.casefold().replace(", fl", "")]
        if len(matches) != 1:
            raise ValueError(f"Ciudad desconocida: {city}. Disponibles: {', '.join(self.data)}")
        city_key = matches[0]
        records = self.data[city_key]
        if month not in records:
            raise ValueError(f"Mes fuera de los datos simulados (2024-01 a 2026-10): {month}")
        if ahead < 1:
            raise ValueError("ahead debe ser 1 o mayor")
        unknown = set(overrides) - set(CONTROLS)
        if unknown:
            raise ValueError(f"Solo pueden editarse los 7 controles; no {sorted(unknown)}")
        months = sorted(records)
        begin = months.index(month)
        scenario = []
        previous_shift = np.zeros(len(MODEL_COLUMNS))
        values_by_month = {}
        # Meses anteriores a la simulación: continúan sin cambios.
        for prior in months[:begin]:
            values_by_month[prior] = records[prior].copy()

        for pos in range(begin, min(len(months), begin + ahead)):
            date = months[pos]
            base = records[date]
            shift = previous_shift * self.persistence
            edited = set(overrides) if pos == begin else set()
            if edited:
                desired = offset_to_level(base, shift)
                shock = {}
                for col, (kind, requested) in overrides.items():
                    if kind == "pct":
                        new = base[col] * (1 + requested / 100)
                        if col in COUNTS:
                            new = round(new)  # unidades de viviendas son indivisibles
                    elif kind == "value":
                        new = requested
                    else:
                        raise ValueError(f"Tipo de cambio inválido: {kind}")
                    self._check_override(col, float(new))
                    desired[col] = float(new)
                    shock[col] = transformed_difference(desired, base)[INDEX_MODEL[col]] - shift[INDEX_MODEL[col]]
                # Se mantiene la perturbación heredada y se añade la nueva.
                shift += self.infer(shock)
                # La interpretación de controles es absoluta respecto al mes base.
                for col in edited:
                    shift[INDEX_MODEL[col]] = transformed_difference(desired, base)[INDEX_MODEL[col]]
            values = offset_to_level(base, shift)
            # Evita residuos de coma flotante al invertir el logaritmo:
            # los controles introducidos se copian exactamente, sin redondeos ocultos.
            if edited:
                for col in edited:
                    values[col] = desired[col]
            values = self._enforce_bounds(values, base, edited)
            # Meses de oferta: numerador inventario, denominador ventas de los
            # últimos 3 meses. La razón mantiene el factor calibrado por ciudad
            # existente en v3, sin inventar otro factor.
            prior_keys = months[max(0, pos-2): pos+1]
            base_pace = sum(records[m][1] for m in prior_keys)
            new_pace = sum((values if m == date else values_by_month[m])[1] for m in prior_keys)
            if new_pace <= 0:
                raise ValueError("No es posible calcular meses de oferta con cero ventas recientes")
            values[6] = base[6] * (values[3] / base[3]) * (base_pace / new_pace)
            values_by_month[date] = values
            previous_shift = level_to_offset(base, values)
            scenario.append({
                "ciudad": city_key,
                "mes": date,
                "base": {DISPLAY[i]: float(base[i]) for i in range(14)},
                "escenario": {DISPLAY[i]: float(values[i]) for i in range(14)},
            })
        return scenario


def parse_changes(parts: list[str]) -> dict[int, tuple[str, float]]:
    changes = {}
    for part in parts:
        if "=" not in part:
            raise ValueError(f"Use 'Nombre variable=+10%' o 'Nombre variable=450000': {part}")
        name, raw = part.split("=", 1)
        if name not in DISPLAY:
            raise ValueError(f"Indicador no reconocido: {name}")
        col = DISPLAY.index(name)
        if col in changes:
            raise ValueError(f"Indicador repetido: {name}")
        value = float(raw.removesuffix("%"))
        changes[col] = ("pct" if raw.endswith("%") else "value", value)
    return changes


def quick_validation(engine: ScenarioEngine) -> dict:
    """Test estructural sobre las 9 ciudades, 7 controles y 14 resultados."""
    checks = 0
    maximum_base_diff = 0.0
    for city in engine.data:
        for month in engine.data[city]:
            baseline = engine.simulate(city, month, {}, ahead=1)[0]
            for name in DISPLAY:
                maximum_base_diff = max(maximum_base_diff,
                    abs(baseline["escenario"][name] - baseline["base"][name]))
            checks += 1
        for col in CONTROLS:
            rows = engine.simulate(city, "2026-06", {col: ("pct", 10)}, ahead=5)
            target = round(rows[0]["base"][DISPLAY[col]] * 1.1) if col in COUNTS else rows[0]["base"][DISPLAY[col]] * 1.1
            assert math.isclose(rows[0]["escenario"][DISPLAY[col]], target, rel_tol=1e-10)
            for row in rows:
                v = row["escenario"]
                assert all(math.isfinite(v[name]) for name in DISPLAY)
                assert 0 <= v[DISPLAY[10]] <= 100
                assert 0 <= v[DISPLAY[11]] <= 100
                assert 0 <= v[DISPLAY[12]] <= 100
                assert v[DISPLAY[10]] + v[DISPLAY[12]] <= 100.00001
                assert v[DISPLAY[13]] <= v[DISPLAY[9]] + 1e-9
                assert all(v[DISPLAY[c]] == int(v[DISPLAY[c]]) for c in COUNTS)
            checks += 1
        # Las 127 combinaciones no vacías de los 7 controles, para cada ciudad.
        for mask in range(1, 1 << len(CONTROLS)):
            combo = {
                col: ("pct", 5 if col % 2 else -5)
                for j, col in enumerate(CONTROLS) if (mask >> j) & 1
            }
            res = engine.simulate(city, "2026-06", combo, ahead=4)
            for col in combo:
                base_value = res[0]["base"][DISPLAY[col]]
                target = base_value * (1 + combo[col][1] / 100)
                if col in COUNTS:
                    target = round(target)
                assert math.isclose(res[0]["escenario"][DISPLAY[col]], target, rel_tol=1e-10)
            for row in res:
                v = row["escenario"]
                assert all(math.isfinite(v[name]) for name in DISPLAY)
                assert all(v[DISPLAY[c]] == int(v[DISPLAY[c]]) for c in COUNTS)
                assert all(0 <= v[DISPLAY[c]] <= 100 for c in SHARES)
                assert v[DISPLAY[10]] + v[DISPLAY[12]] <= 100.00001
                assert v[DISPLAY[13]] <= v[DISPLAY[9]] + 1e-9
            checks += 1
    assert maximum_base_diff < 1e-9
    return {"comprobaciones": checks, "max_diferencia_base_sin_cambios": maximum_base_diff}


def temporal_validation(data: dict) -> dict:
    """Prueba temporal: aprender hasta abril-2026, probar mayo-octubre.

    Los siete controles se tratan como conocidos en el mismo mes; se predicen
    los seis resultados dependientes. No prueba capacidad predictiva futura.
    """
    model = ScenarioEngine(data, train_end="2026-04")
    errors = defaultdict(list)
    control_deltas = defaultdict(list)
    for city, recs in data.items():
        months = sorted(recs)
        for previous, current in zip(months, months[1:]):
            if current < "2026-05":
                continue
            actual = transformed_difference(recs[current], recs[previous])
            controls = {k: actual[INDEX_MODEL[k]] for k in CONTROLS}
            predicted = model.infer(controls)
            estimated = offset_to_level(recs[previous], predicted)
            for col in (7, 9, 10, 11, 12, 13):
                errors[col].append(abs(float(estimated[col] - recs[current][col])))
                control_deltas[col].append(abs(float(recs[previous][col] - recs[current][col])))
    return {
        "train_hasta": "2026-04", "test": "2026-05 a 2026-10",
        "observaciones_test": 54,
        "mae": {
            DISPLAY[col]: {
                "modelo": round(float(np.mean(errors[col])), 4),
                "sin_cambio": round(float(np.mean(control_deltas[col])), 4),
            } for col in errors
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Simulador mensual SWFL, etapa 6")
    parser.add_argument("--city", default="Cape Coral")
    parser.add_argument("--month", default="2026-06")
    parser.add_argument("--ahead", type=int, default=5)
    parser.add_argument("--change", action="append", default=[],
                        help='Ej.: "Inventario=+20%%" o "Viviendas vendidas=120"')
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--all-cities", action="store_true",
                        help="Genera el mismo escenario para las 9 ciudades.")
    parser.add_argument("--out", type=Path, help="Ruta opcional para guardar JSON de resultados")
    args = parser.parse_args()
    data = read_data()
    model = ScenarioEngine(data)
    changes = parse_changes(args.change)
    result = model.simulate(args.city, args.month, changes, ahead=args.ahead)
    first = result[0]
    print(f"\n{first['ciudad']} | {first['mes']} | Base vs escenario")
    for name in DISPLAY:
        print(f"{name:39} {first['base'][name]:>12,.2f}  → {first['escenario'][name]:>12,.2f}")
    print(f"Meses generados: {len(result)} (hasta {result[-1]['mes']})")
    if args.validate:
        structural = quick_validation(model)
        temporal = temporal_validation(data)
        print("\nValidación estructural:", structural)
        print("Validación temporal (modelo vs sin cambio):", json.dumps(temporal, ensure_ascii=False))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        export = (
            [row for city in data for row in model.simulate(city, args.month, changes, ahead=args.ahead)]
            if args.all_cities else result
        )
        args.out.write_text(json.dumps(export, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Resultados JSON: {args.out}")


if __name__ == "__main__":
    main()
