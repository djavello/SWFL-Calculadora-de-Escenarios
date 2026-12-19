# Experiment log

## [Production scope · v16](docs/integration/release-v16.md)

The later baseline comparison retained the existing mixed candidate for two fields. The evaluation window informed selection, so the reported gains are exploratory. Ridge remains outside production.

## Research record

[Research overview](README.md) · [Validation tables](VALIDATION.md) · [Mathematical model](MATHEMATICAL_MODEL.md)

The analyst compared progressively more complex methods against simple alternatives. A lower mean absolute error (MAE) wins within an indicator. The counts below give each indicator one vote, regardless of units or improvement size.

| Test | Design | Result and decision |
| --- | --- | --- |
| [Reconstruction](DATA_RECONSTRUCTION.md) | Compare rolling sums of v3 with the original windows | 864 of 864 matched across three flows. Other indicators need separate assumptions. |
| [Stage 7.1](swfl_forecasting_etapa7.py) | April 2026 origin, May–October targets across nine cities | 3 indicators improved, 5 tied and 6 worsened against April carry-forward. Retain a simple benchmark. |
| [Stage 7.2](swfl_forecasting_ml_etapa7.py) | Pooled Ridge with a model per target and lead | 6 of 14 beat carry-forward and 8 beat Stage 7.1. Keep Ridge experimental. |
| [Conditional evaluation](swfl_validacion_escenarios_etapa7.py) | Supply known monthly control changes, compare against the preceding month | 4 of 6 outputs improved. The conservative engine later downweighted both sale shares to 0.25. |
| [Baseline horizons](swfl_horizonte_4_a_6_meses_etapa7.py) | Compare each lead with April across cities | 2, 4 and 4 of 14 improved at leads 4, 5 and 6. Label the extension hypothetical. |
| [Stage 8](swfl_validacion_final_paso8.py) | Test scenario invariants across nine cities | 4,185 paths and 12,852 first-month control checks. The unchanged scenario reproduced the baseline exactly. |

## How the Ridge comparison works

The fitted target is the change from origin to lead $h$ divided by $s$, the median absolute level over the latest 12 months floored at 1. Eight features encode the following information.

- Differences from the previous month, three- and six-month means, and the level one year earlier, each divided by $s$.
- The prior year's target-month level minus the current level, divided by $s$, and the current level divided by $s$.
- Sine and cosine of the target month on a yearly cycle.

**PooledRidgeForecaster** pools cities and fits 13 targets at each of six leads. Each model has 90–135 training examples with target dates through April 2026. Training means and population standard deviations with floor 0.0001 standardize the features. For the design matrix $X$ including the intercept and normalized response $y$, the code solves

$$
(X^\top X+P)\beta=X^\top y,\qquad P=\operatorname{diag}(0,30,30,30,30,30,30,30,30).
$$

The intercept is unpenalized. Each predicted change is rescaled and clipped to ±35% of the absolute origin level before reconciliation. Supply is derived, which explains how 13 fitted targets produce 14 evaluation metrics. Stage 8 imports the conservative engine independently of Ridge.

## Reproduction checks

With the authorized local v3 workbook, the integration review reran the functions below. The score comparisons used each evaluator's own precision to avoid double rounding.

| Function | Local evidence | Agreement |
| --- | --- | --- |
| **held_out** | Stage 7.1 evaluation workbook | 28 of 28 MAEs at three decimals |
| **evaluate** | Stage 7.2 comparison workbook | 42 of 42 MAEs at four decimals |
| **backtest_horizons** | Stage 7 horizon workbook | All three improvement counts |

The two additional reference files are **SWFL_Etapa7_Evaluacion_Forecasting_14_Indicadores_2026.xlsx** and **SWFL_Etapa7_Comparacion_Machine_Learning_14_Indicadores_2026.xlsx**. The workbooks and generated projections remain private.

All targets are reconstructed. Shared windows, full-series preprocessing and repeated use of the same evaluation period limit independence. A stronger test would freeze preprocessing and model selection before collecting independent monthly observations.
