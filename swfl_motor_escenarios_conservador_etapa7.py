"""Motor provisional de escenarios SWFL con protección de salidas débiles.

Siete controles editables, 14 indicadores. No modifica el Excel original.
Las dos cuotas de viviendas vendidas bajo/sobre listado se dejan responder,
pero su sensibilidad se reduce por falta de estabilidad temporal observada.

La intensidad .25 es una política conservadora, NO un parámetro causal
identificado. La comparación de MAE usa un período ya examinado antes;
es exploratoria y no valida impactos reales de escenarios hipotéticos.
"""

import json
from pathlib import Path

import numpy as np

from swfl_simulador_etapa6 import (
    ScenarioEngine, read_data, quick_validation, DISPLAY, CONTROLS,
    INDEX_MODEL, MODEL_COLUMNS,
)
from swfl_validacion_escenarios_etapa7 import test_window


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs/etapa7_escenarios/prueba_motor_conservador.json"
WEIGHTS = {7:1.0, 9:1.0, 10:.25, 11:1.0, 12:.25, 13:1.0}
WEAK = {10, 12}


class ConservativeScenarioEngine(ScenarioEngine):
    def infer(self, changed:dict[int,float]) -> np.ndarray:
        if not changed:
            return np.zeros(len(MODEL_COLUMNS))
        keys=sorted(changed)
        obs=np.asarray([INDEX_MODEL[k] for k in keys])
        normalized=np.asarray([changed[k] for k in keys])/self.std[obs]
        reg=self.cov[np.ix_(obs,obs)]+np.eye(len(obs))*.40
        raw=(self.cov[:,obs] @ np.linalg.solve(reg,normalized))*self.std
        # Las 4 salidas estables conservan toda la señal calibrada; las 2
        # débiles reciben solo un cuarto. Otros controles no editados quedan
        # con la fuerza conservadora .5 ya prevista en etapa 6.
        for j in MODEL_COLUMNS:
            if j not in changed:
                raw[INDEX_MODEL[j]]*=WEIGHTS.get(j,.5)
        raw=np.clip(raw,-self.cap,self.cap)
        for j,value in changed.items():
            raw[INDEX_MODEL[j]]=value  # absoluta prioridad a la elección humana
        return raw


def run():
    data=read_data()
    baseline=ScenarioEngine(data,train_end="2026-04")
    updated=ConservativeScenarioEngine(data,train_end="2026-04")
    original=test_window(data,baseline,"2026-05","2026-10")
    checked=test_window(data,updated,"2026-05","2026-10")
    structural=quick_validation(ConservativeScenarioEngine(data))
    rows=[]
    for i in (7,9,10,11,12,13):
        rows.append({
            "indicador":DISPLAY[i],
            "peso":"0.25 (baja confianza)" if i in WEAK else "1.00",
            "mae_etapa6":round(original["mae_modelo"][i],4),
            "mae_conservador":round(checked["mae_modelo"][i],4),
            "mae_conservar_ultimo_mes":round(checked["mae_sin_cambio"][i],4),
            "supera_ultimo_mes":bool(checked["mae_modelo"][i]<checked["mae_sin_cambio"][i]),
        })
    city_examples={}
    for city in data:
        name=city.split(",")[0]
        city_examples[name]=ConservativeScenarioEngine(data).simulate(
            name,"2026-06",{0:("pct",10),3:("pct",20)},ahead=5)
    report={
        "estado":"Propuesta conservadora exploratoria, dos salidas sin validación predictiva",
        "regla":"el usuario fija exactamente sus controles; otras salidas se estiman con regresión por covarianzas",
        "indicadores_baja_confianza":[DISPLAY[i] for i in sorted(WEAK)],
        "origen":"Excel mensual simulado v3, nueve ciudades, 34 meses",
        "test":"mayo-octubre 2026, 54 ciudad-meses; corte de ajuste abril 2026",
        "advertencia":"El test ya fue examinado en versiones previas y no sirve como confirmación independiente de una corrección posterior",
        "validacion_estadistica":rows,
        "validacion_estructural":structural,
        "ejemplos_nueve_ciudades":city_examples,
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print("Verificaciones:",structural)
    for row in rows:
        print(f"{row['indicador']:35s} MAE conservador {row['mae_conservador']:7.4f} ",
              f"anterior {row['mae_etapa6']:7.4f}  referencia {row['mae_conservar_ultimo_mes']:7.4f}")
    print("Resultado:",OUT)


if __name__=="__main__":
    run()
