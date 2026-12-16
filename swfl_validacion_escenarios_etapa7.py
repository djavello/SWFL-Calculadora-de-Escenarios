"""Paso 7: calibrar y comprobar respuestas a escenarios sobre base SWFL v3.

No crea observaciones mensuales ni afirma impactos causales. La prueba temporal
usa cambios realmente presentes en las series *reconstruidas* como aproximación
de validación; no existe verdad observada para los escenarios contrafactuales.
"""

from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from swfl_simulador_etapa6 import (
    ScenarioEngine, read_data, quick_validation, transformed_difference,
    offset_to_level, DISPLAY, CONTROLS, MODEL_COLUMNS, INDEX_MODEL,
)

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "outputs/etapa7_escenarios/validacion_calibracion_escenarios.json"
OUTPUTS = (7, 9, 10, 11, 12, 13)  # los otros son controles o meses de oferta
CANDIDATE_WEIGHTS = (0., .10, .25, .50, .75, 1.)


class CalibratedScenarioEngine(ScenarioEngine):
    """Una fuerza de respuesta por salida; mantiene las reglas de etapa 6."""

    def __init__(self, data, response_weights, *, train_end=None):
        super().__init__(data, train_end=train_end)
        self.response_weights = response_weights

    def infer(self, changed):
        if not changed:
            return np.zeros(len(MODEL_COLUMNS))
        keys = sorted(changed)
        obs = np.array([INDEX_MODEL[k] for k in keys])
        delta = np.array([changed[k] for k in keys])
        normalized = delta / self.std[obs]
        regularized = self.cov[np.ix_(obs, obs)] + np.eye(len(obs)) * .40
        coeff = np.linalg.solve(regularized, normalized)
        estimate = (self.cov[:, obs] @ coeff) * self.std
        for col, weight in self.response_weights.items():
            estimate[INDEX_MODEL[col]] *= weight
        for col in MODEL_COLUMNS:
            if col not in self.response_weights and col not in changed:
                estimate[INDEX_MODEL[col]] *= .5  # conserva la versión anterior
        estimate = np.clip(estimate, -self.cap, self.cap)
        for col, value in changed.items():
            estimate[INDEX_MODEL[col]] = value  # controles inalterables
        return estimate


def test_window(data, engine, first, last):
    errors = defaultdict(list)
    benchmark = defaultdict(list)
    observations = 0
    for city, recs in data.items():
        months = sorted(recs)
        for prior, current in zip(months, months[1:]):
            if not first <= current <= last:
                continue
            shock = transformed_difference(recs[current], recs[prior])
            controls = {k:shock[INDEX_MODEL[k]] for k in CONTROLS}
            estimated = offset_to_level(recs[prior],engine.infer(controls))
            for j in OUTPUTS:
                errors[j].append(abs(estimated[j] - recs[current][j]))
                benchmark[j].append(abs(recs[prior][j] - recs[current][j]))
            observations += 1
    return {
        "n_ciudad_mes":observations,
        "mae_modelo":{j:float(np.mean(errors[j])) for j in OUTPUTS},
        "mae_sin_cambio":{j:float(np.mean(benchmark[j])) for j in OUTPUTS},
    }


def calibrate(data):
    # Los meses de evaluación están ANTES del test final mayo-octubre 2026.
    weights_by_metric = {}
    calibrating = {}
    for j in OUTPUTS:
        errors_by_weight = {}
        for weight in CANDIDATE_WEIGHTS:
            engine = CalibratedScenarioEngine(data,{j:weight},train_end="2025-10")
            check = test_window(data,engine,"2025-11","2026-04")
            errors_by_weight[weight] = check["mae_modelo"][j]
        best = min(CANDIDATE_WEIGHTS,key=lambda w:(errors_by_weight[w],w))
        weights_by_metric[j] = best
        calibrating[DISPLAY[j]] = {
            "peso_elegido":best,
            "mae_por_peso":{str(w):round(e,5) for w,e in errors_by_weight.items()},
        }
    return weights_by_metric,calibrating


def main():
    data=read_data()
    weights,calibrating=calibrate(data)
    calibrated=CalibratedScenarioEngine(data,weights,train_end="2026-04")
    original=ScenarioEngine(data,train_end="2026-04")
    new_test=test_window(data,calibrated,"2026-05","2026-10")
    old_test=test_window(data,original,"2026-05","2026-10")
    complete=[]
    for j in OUTPUTS:
        n,b,o = (new_test["mae_modelo"][j],
                 new_test["mae_sin_cambio"][j],old_test["mae_modelo"][j])
        complete.append({
            "indicador":DISPLAY[j], "peso_respuesta":weights[j],
            "mae_nuevo":round(n,4),"mae_motor_anterior":round(o,4),
            "mae_conservar_mes_anterior":round(b,4),
            "mejora_frente_anterior":bool(n<o-1e-7),
            "mejora_frente_sin_cambio":bool(n<b-1e-7),
        })
    structural=quick_validation(CalibratedScenarioEngine(data,weights))
    case=CalibratedScenarioEngine(data,weights).simulate(
        "Cape Coral", "2026-06", {0:("pct",10),3:("pct",20)}, ahead=5)
    result={
        "proyecto":"SWFL Escenarios 9 ciudades 14 indicadores, etapa 7",
        "fuente":"306 filas mensuales simuladas/reconstruidas de Redfin v3",
        "metodo":"calibración temporal de intensidad de respuesta por salida; covarianzas regularizadas",
        "calibracion":"2025-11 a 2026-04, modelo entrenado hasta 2025-10",
        "prueba":"2026-05 a 2026-10, modelo reentrenado hasta 2026-04",
        "calibracion_pesos":calibrating,
        "resumen_test":complete,
        "num_mejoran_sobre_motor_anterior":sum(x["mejora_frente_anterior"] for x in complete),
        "num_mejoran_sobre_persistencia":sum(x["mejora_frente_sin_cambio"] for x in complete),
        "estructura":structural,
        "caso_cape_coral":case,
        "limitacion":"No permite validar causalidad ni estimar precisión real de contrafactuales; meses de origen reconstruidos",
    }
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print("Pesos elegidos:",{DISPLAY[k]:w for k,w in weights.items()})
    print("Prueba final, 54 pares ciudad-mes:")
    for x in complete:
        print("%-36s peso %4.2f  nuevo %8.4f  anterior %8.4f  persistir %8.4f" %
              (x["indicador"][:36],x["peso_respuesta"],x["mae_nuevo"],
               x["mae_motor_anterior"],x["mae_conservar_mes_anterior"]))
    print("Mejoras sobre motor anterior:",result["num_mejoran_sobre_motor_anterior"],"de 6")
    print("Mejoras vs persistencia:",result["num_mejoran_sobre_persistencia"],"de 6")
    print("Validación estructural:",structural)
    print("Reporte:",REPORT)


if __name__=="__main__":
    main()
