"""Reconstrucción mensual de 14 indicadores para 9 ciudades SWFL.

SOLO usa el CSV original descargado de Redfin; no incorpora observaciones
inventadas de otras fuentes. Las estimaciones mensuales no son datos reales.

Diseño:
- Tres conteos: inversión EXACTA de sumas móviles de tres meses, sujetos a
  conteos enteros no negativos y mínima curvatura.
- Inventario: indicador de stock observado al fin de las ventanas móviles;
  anclaje al cierre para mar-2024/oct-2026, extrapolación prudente para dos
  meses iniciales sin instantánea disponible.
- Porcentaje inventario > 60 días: se toma como indicador del stock al final
  del período, igual que inventario, con extrapolación inicial.
- Medianas y ratios: interpolación mensual regularizada. Para promedios y
  shares, las observaciones móviles se comparan con promedios ponderados por
  los volúmenes mensuales pertinentes. En MEDIANAS es explícitamente una
  APROXIMACIÓN: la mediana combinada no es promedio de medianas mensuales.
  Penalización de curvatura seleccionada por CV de bloques temporales; no es
  una prueba de exactitud de las medianas mensuales reales.
- Meses de oferta: inventario / ritmo de ventas medio de tres meses, con pequeño
  factor de escala por ciudad calibrado al indicador original de Redfin. Este
  indicador es un ratio de stock/velocidad y no debe fluctuar como el cociente
  de inventario y una venta individual de un mes atípico.
- Restricciones: porcentajes entre 0 y 100; shares above+below<=100;
  ratio venta/precio lista original <= ratio venta/lista final; conteos enteros;
  valores positivos; sin saltos espurios extremos en variables suavizadas.
"""

from collections import defaultdict
from pathlib import Path
import csv
import json

import numpy as np
from scipy.optimize import lsq_linear


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Redfin_SWFL_9_Ciudades_14_Indicadores_2024-2026.csv"
OUTPUT = ROOT / "redfin_simulacion_14_indicadores_validacion.json"

FLOW = {"HOMES SOLD", "NEW LISTINGS", "PENDING SALES"}
STOCK = {"INVENTORY", "PERCENT INVENTORY OVER 60 DAYS (%)"}
PERCENT = {"SHARE SOLD BELOW LIST (%)", "SHARE SOLD ABOVE LIST (%)",
           "PERCENT INVENTORY OVER 60 DAYS (%)"}
RATIO = {"AVERAGE SALE TO LIST RATIO (%)", "AVERAGE SALE TO ORIGINAL LIST RATIO (%)"}
AVERAGE = PERCENT | RATIO
MEDIAN = {"MEDIAN SALE PRICE NSA ($)", "MEDIAN DAYS ON MARKET (DAYS)",
          "MEDIAN SALE PRICE PER SQ.FT. ($)", "MEDIAN NEW LISTING PRICE ($)"}
SUPPLY = "MONTHS OF SUPPLY"
WEIGHTS = {
    "MEDIAN SALE PRICE NSA ($)": "HOMES SOLD",
    "MEDIAN DAYS ON MARKET (DAYS)": "PENDING SALES",
    "MEDIAN SALE PRICE PER SQ.FT. ($)": "HOMES SOLD",
    "MEDIAN NEW LISTING PRICE ($)": "NEW LISTINGS",
    "AVERAGE SALE TO LIST RATIO (%)": "HOMES SOLD",
    "SHARE SOLD BELOW LIST (%)": "HOMES SOLD",
    "SHARE SOLD ABOVE LIST (%)": "HOMES SOLD",
    "AVERAGE SALE TO ORIGINAL LIST RATIO (%)": "HOMES SOLD",
}
LAMBDAS = [.003, .01, .03, .1, .3, 1., 3., 10.]
FOLDS = [np.arange(4, 9), np.arange(11, 16), np.arange(18, 23), np.arange(25, 30)]


def increment_month(ym, n):
    year, month = map(int, ym[:7].split("-"))
    ix = year * 12 + month - 1 + n
    return f"{ix//12:04d}-{ix%12+1:02d}-01"


def exact_flow(y):
    """34 meses + 32 sumas, 2 grados libres: mínima curvatura entera."""
    from scipy.optimize import linprog, minimize, LinearConstraint
    n = len(y) + 2
    basis = np.zeros((n, 2))
    fixed = np.zeros(n)
    basis[0, 0] = 1
    basis[1, 1] = 1
    for i, val in enumerate(y):
        fixed[i + 2] = val - fixed[i] - fixed[i + 1]
        basis[i + 2] = -basis[i] - basis[i + 1]
    feas = linprog([0., 0.], A_ub=-basis, b_ub=fixed,
                   bounds=[(None, None)] * 2, method="highs")
    if not feas.success:
        raise ValueError("Una serie de sumas móviles no tiene solución no negativa.")
    d1 = np.diff(np.eye(n), axis=0)
    d2 = np.diff(np.eye(n), n=2, axis=0)
    p = np.vstack([d2, .08*d1])
    h, z = p@basis, p@fixed
    guess = np.linalg.lstsq(h, -z, rcond=None)[0]
    fit = minimize(lambda v: float(np.sum((h@v+z)**2)), guess,
                   jac=lambda v: 2*h.T@(h@v+z), method="SLSQP",
                   constraints=[LinearConstraint(basis, -fixed, np.inf)],
                   options={"maxiter": 900, "ftol": 1e-10})
    center = np.rint(fit.x if fit.success else feas.x).astype(int)
    best = None
    for radius in (3, 12, 50):
        for v1 in range(-radius, radius+1):
            for v2 in range(-radius, radius+1):
                u = center + [v1, v2]
                x = np.rint(fixed + basis@u).astype(int)
                if x.min() < 0:
                    continue
                loss = float(np.sum((p@x)**2))
                if best is None or loss < best[0]:
                    best = (loss, x)
        if best is not None:
            break
    if best is None:
        raise ValueError("No fue posible encontrar la distribución entera exacta.")
    x = best[1]
    if max(abs(sum(x[i:i+3])-y[i]) for i in range(32)) > 1e-7:
        raise ValueError("No se conserva la suma exacta de tres meses.")
    return x.astype(float)


def exposure_matrix(monthly_volumes):
    a = np.zeros((32, 34))
    for i in range(32):
        vol = monthly_volumes[i:i+3]
        if vol.sum() <= 0:
            raise ValueError("Volumen total no positivo.")
        a[i, i:i+3] = vol / vol.sum()
    return a


def penalized_smooth(a, y, lam, train=None, bounds=(0., np.inf)):
    """Inversión Tikhonov con penalización de segundo orden y cotas físicas."""
    n = 34
    p = np.median(np.abs(y)) or 1.
    if train is None:
        train = np.arange(len(y))
    d1 = np.diff(np.eye(n), axis=0)
    d2 = np.diff(np.eye(n), n=2, axis=0)
    lhs = np.vstack([a[train], np.sqrt(lam)*d2, np.sqrt(lam*.025)*d1])
    rhs = np.r_[y[train]/p, np.zeros(n-2), np.zeros(n-1)]
    lo, hi = bounds
    lo_n = lo/p
    hi_n = hi/p if np.isfinite(hi) else np.inf
    res = lsq_linear(lhs, rhs, bounds=(lo_n, hi_n), tol=1e-8, max_iter=300)
    if not res.success:
        raise RuntimeError("No convergió la estimación regularizada.")
    return res.x * p


def choose_penalty(y_by_city, a_by_city, bounds):
    """CV por bloques; se predicen agregados omitidos, no los meses reales."""
    candidates = []
    for lam in LAMBDAS:
        total = 0.
        for city, y in y_by_city.items():
            for test in FOLDS:
                train = np.setdiff1d(np.arange(32), test)
                x = penalized_smooth(a_by_city[city], y, lam, train, bounds)
                predicted = a_by_city[city][test]@x
                scale = max(np.median(abs(y)), 1.)
                total += float(np.mean(((predicted-y[test])/scale)**2))
        candidates.append((total, lam))
    return min(candidates)[1], {str(lam):round(error, 6) for error, lam in candidates}


def backward_2_months(observed):
    """Dos meses anteriores estimados con tendencia inicial limitada a ±8%/mes."""
    series = np.asarray(observed, dtype=float)
    changes = np.diff(series[:5]) / np.maximum(series[:4], 1)
    slope = float(np.clip(np.median(changes), -0.08, 0.08))
    january = series[0]/(1.+slope)**2
    february = series[0]/(1.+slope)
    return np.r_[january, february, series]


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        source = list(csv.DictReader(f))
    if len(source) != 288:
        raise ValueError(f"Se esperaban 288 registros originales, llegaron {len(source)}")
    fields = [key for key in source[0] if key not in ("REGION NAME", "PERIOD BEGIN", "PERIOD END")]
    assert len(fields)==14
    by_city = defaultdict(list)
    for row in source:
        by_city[row["REGION NAME"]].append(row)
    assert len(by_city)==9
    for city in by_city:
        by_city[city].sort(key=lambda r: r["PERIOD BEGIN"])
        assert len(by_city[city])==32
        assert all(row["PERIOD BEGIN"]==increment_month("2024-01",i) for i,row in enumerate(by_city[city]))

    month_volume = {}
    simulated = defaultdict(dict)
    for city, rows in by_city.items():
        month_volume[city] = {}
        for col in FLOW:
            y = np.array([float(r[col]) for r in rows])
            x = exact_flow(y)
            month_volume[city][col] = x
            simulated[city][col] = x

    # En la definición de Redfin, el inventario es un STOCK al cierre de la ventana.
    for city, rows in by_city.items():
        for col in STOCK:
            y = np.array([float(row[col]) for row in rows])
            x = backward_2_months(y)
            x = np.clip(x, 0, 100 if col in PERCENT else np.inf)
            if col == "INVENTORY":
                x = np.rint(x)
            simulated[city][col] = x

    choices = {}
    diagnostics = {}
    for col in fields:
        if col not in WEIGHTS:
            continue
        ref = WEIGHTS[col]
        ys = {city:np.array([float(r[col]) for r in rows]) for city,rows in by_city.items()}
        mats = {city:exposure_matrix(month_volume[city][ref]) for city in by_city}
        upper = 100. if col in PERCENT else 150. if col in RATIO else np.inf
        bounds = (0., upper)
        lam, cv = choose_penalty(ys, mats, bounds)
        choices[col] = {'regularization': lam, 'cv_error_proxy': cv,
                        'method': 'ponderación volumen + suavidad; MEDIANAS aproximadas' if col in MEDIAN else 'ponderación volumen + suavidad'}
        reconstruction = []
        for city in by_city:
            x = penalized_smooth(mats[city], ys[city], lam, bounds=bounds)
            simulated[city][col] = x
            residual = (mats[city]@x - ys[city]) / np.maximum(abs(ys[city]), 1.) * 100
            reconstruction.extend(abs(residual))
        diagnostics[col] = {
            'mean_proxy_error_pct':round(float(np.mean(reconstruction)), 3),
            'p95_proxy_error_pct':round(float(np.percentile(reconstruction,95)), 3),
        }

    # Meses de oferta depende del stock y del ritmo de ventas. El coeficiente
    # histórico corrige pequeñas diferencias de definiciones Redfin; no se
    # estima dividiendo dos medianas ni promediando ratios.
    for city, rows in by_city.items():
        old_supply = np.array([float(r[SUPPLY]) for r in rows])
        old_stock = np.array([float(r['INVENTORY']) for r in rows])
        old_sales = np.array([float(r['HOMES SOLD']) for r in rows])
        observed_factor = old_supply / np.maximum(old_stock * 3 / old_sales, .01)
        factor = float(np.clip(np.median(observed_factor), .75, 1.25))
        sales = simulated[city]['HOMES SOLD']
        stock = simulated[city]['INVENTORY']
        pace = np.empty(34)
        for t in range(34):
            # Tasa de absorción: promedio de ventas en la ventana completa;
            # para ene/feb-2024, sin meses anteriores, primera ventana disponible.
            pace[t] = np.mean(sales[max(0,t-2):t+1]) if t >= 2 else np.mean(sales[:3])
        simulated[city][SUPPLY] = np.clip(factor*stock / np.maximum(pace, 1), .1, 36.)
        choices.setdefault(SUPPLY,{})[city] = {'factor':round(factor, 5), 'observed_factor_min_max':(round(float(np.min(observed_factor)),3), round(float(np.max(observed_factor)),3))}

    for city in by_city:
        below = simulated[city]['SHARE SOLD BELOW LIST (%)']
        above = simulated[city]['SHARE SOLD ABOVE LIST (%)']
        bad = below + above > 100
        if bad.any():
            above[bad] = 100-below[bad]
        final = simulated[city]['AVERAGE SALE TO LIST RATIO (%)']
        original = simulated[city]['AVERAGE SALE TO ORIGINAL LIST RATIO (%)']
        simulated[city]['AVERAGE SALE TO ORIGINAL LIST RATIO (%)'] = np.minimum(original,final)

    monthly = []
    for city in sorted(by_city):
        for t in range(34):
            vals = []
            for col in fields:
                value = float(simulated[city][col][t])
                if col in FLOW or col == 'INVENTORY':
                    vals.append(int(round(value)))
                elif col == 'MEDIAN DAYS ON MARKET (DAYS)':
                    vals.append(round(value,1))
                elif col == 'MONTHS OF SUPPLY':
                    vals.append(round(value,2))
                else:
                    vals.append(round(value,2))
            monthly.append([city,increment_month('2024-01',t), *vals])

    assert len(monthly)==306
    values=np.array([row[2:] for row in monthly])
    assert np.isfinite(values).all() and (values>0).all()
    assert not any(monthly[i][0]==monthly[j][0] and monthly[i][1]==monthly[j][1]
                   for i in range(len(monthly)) for j in range(i+1,len(monthly)))
    i_below = fields.index('SHARE SOLD BELOW LIST (%)')
    i_above = fields.index('SHARE SOLD ABOVE LIST (%)')
    assert max(r[2+i_below]+r[2+i_above] for r in monthly) <= 100.000001
    idxorig = fields.index('AVERAGE SALE TO ORIGINAL LIST RATIO (%)')
    idxcurrent = fields.index('AVERAGE SALE TO LIST RATIO (%)')
    assert max(r[2+idxorig]-r[2+idxcurrent] for r in monthly) <=1e-8
    for col in PERCENT:
        ix=fields.index(col)
        assert np.max(values[:,ix])<=100.0001

    volatility={}
    for col in fields:
        if col in FLOW:
            continue
        out=[]
        for city in by_city:
            v=np.asarray(simulated[city][col],float)
            out.extend(abs(np.diff(v)/np.maximum(v[:-1],.01)*100))
        volatility[col]={'p95_monthly_change_pct':round(float(np.percentile(out,95)),2),
                         'max_monthly_change_pct':round(float(np.max(out)),2)}

    with OUTPUT.open('w',encoding='utf-8') as f:
        json.dump({'metrics': fields,'monthly':monthly,'weights_cv':choices,
                   'fit_proxy':diagnostics,'volatility':volatility,
                   'counts':{'cities':9,'months':34,'rows':306},
                   'method_summary':'Inversión exacta de 3 sumas móviles; stocks de cierre anclados; otras medianas estimadas mediante modelos regularizados ponderados (no recuperan medianas reales con certeza); meses de oferta = inventario/ventas mensuales calibrado.'},f,ensure_ascii=False)
    print('Generado',OUTPUT)
    print('LAMBDAS', {k:v['regularization'] for k,v in choices.items() if 'regularization' in v})
    print('AJUSTE-PROXY',diagnostics)
    print('VOLATILIDAD',volatility)


if __name__=='__main__':
    main()
