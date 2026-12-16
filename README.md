# SWFL Real Estate Data — Scenario Lab

Scenario Lab compares a hypothetical housing market baseline with a user-adjusted path for one Southwest Florida city over four, five or six months. Each path tracks 14 indicators. The Stage 8 audit passed its structural checks. The results do not establish forecast accuracy or causal effects.

**Stage 8 results** · 4,185 paths · 20,925 monthly comparisons · 0 unexpected supply directions

[Methodology](METHODOLOGY.md) · [Validation results](VALIDATION.md) · [Change history](CHANGELOG.md)

## What you can explore

Choose Bonita Springs, Cape Coral, Estero, Fort Myers, Lehigh Acres, Marco Island, Naples, Port Charlotte or Punta Gorda. Adjust one or more of seven controls in November 2026 and compare the monthly paths through February, March or April 2027.

For example, the Stage 7 demonstration raises median sale price by 10% and inventory by 20% in the first month. Compare each subsequent month against its own baseline to see how the adjustment fades.

## Code map

The six original Python modules share one directory because they import each other by name and resolve data paths relative to their own files. The Stage 8 entry point imports the earlier modules directly. No preliminary script runs are required.

| Stage | Module | Role |
| --- | --- | --- |
| 6 | [Simulator](swfl_simulador_etapa6.py) | Read monthly inputs and apply scenario constraints |
| 7 | [Forecast calibration](swfl_forecasting_etapa7.py) | Select baseline methods |
| 7 | [Conditional evaluation](swfl_validacion_escenarios_etapa7.py) | Compare responses with a previous-month benchmark |
| 7 | [Conservative engine](swfl_motor_escenarios_conservador_etapa7.py) | Reduce the response of two unstable outputs |
| 7 | [Horizon extension](swfl_horizonte_4_a_6_meses_etapa7.py) | Construct a six-month baseline |
| 8 | [Final audit](swfl_validacion_final_paso8.py) | Test scenarios and write a local report |

## Reproduce the Stage 8 audit

**Private input required.** The public source tree excludes all workbooks and generated reports. To reproduce the recorded run, place an authorized copy of the reconstructed monthly workbook at this relative path.

```text
outputs/redfin_simulacion_mensual_14_indicadores_v3/SWFL_Redfin_9_Ciudades_14_Indicadores_Simulados_Mensuales_2024-2026_v3.xlsx
```

Expected SHA-256 digest of the audited input is `143acba80a4090a10d3e4618741123a8ce39059adadfcd007e3f5656e0e99e6f`. The original rolling Redfin workbook has a different schema and cannot replace this input.

Run these commands in PowerShell from the directory containing this README. The tested environment used Python 3.14.10, NumPy 2.5.5 and openpyxl 3.1.5. The supplied requirements file leaves versions unpinned.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -X utf8 swfl_validacion_final_paso8.py
```

Keep Python assertions enabled. A successful run writes or replaces `outputs/paso8_auditoria_final/resultados_paso8.json`. Compare the counters in `pruebas` with [the audit results](VALIDATION.md) and confirm that `signos_meses_oferta_inesperados` is empty. The original scripts and JSON field names are in Spanish.
