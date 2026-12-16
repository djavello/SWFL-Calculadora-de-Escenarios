# SWFL Real Estate Data — Scenario Lab

**Can a housing analyst explore a change in inventory or sales when the available observations cover overlapping three-month windows?** Scenario Lab follows that question from data reconstruction to a tested scenario calculator for nine Southwest Florida cities.

The most useful result came from comparing models against a simple benchmark. Ridge regression improved on the first forecast for 8 of 14 indicators, yet beat repeating the last month for only 6. The calculator therefore asks what would change **given a user’s assumptions**. The baseline is hypothetical.

## Scientific architecture

![Six stages from rolling Redfin data to a separate web prototype. Ridge branches from reconstruction. Human oversight and generative AI support research across stages.](docs/architecture/scenario-lab.svg)

**[Open the public SWFL scenario calculator](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/)** · [Portfolio SVG](docs/architecture/scenario-lab.svg) · [Editable Mermaid source](docs/architecture/scenario-lab.mmd)

The dashed lines show [human oversight and generative AI assistance](AI_ASSISTED_DEVELOPMENT.md) across reconstruction, modeling, simulation and structural validation. [Ridge regression](EXPERIMENT_LOG.md) remains an independent experiment. The dashed arrow identifies the separate web prototype. Its connection to the audited Python engine has not been verified.

## Research journey

| Discipline | Question and method | Evidence and decision |
| --- | --- | --- |
| Data analytics | How much monthly information survives aggregation? Inspect 288 rolling records and align 306 estimated city-months. | [All 864 flow totals reconcile](DATA_RECONSTRUCTION.md). Many monthly paths can still fit the same totals. |
| Applied mathematics | How can we choose a plausible path and preserve explicit edits? Combine constrained inversion, smoothing and a regularized covariance model. | [Derivation and worked example](MATHEMATICAL_MODEL.md) explain which responses are inferred and which follow from arithmetic. |
| Machine learning | Can a learned model improve on carrying April forward? Fit 78 pooled Ridge models and compare errors on 54 reconstructed targets across cities and months. | [Experiment log](EXPERIMENT_LOG.md) records the gains, weak outputs and decision to retain a deterministic engine. |
| Generative AI | How did the analyst direct and check AI-assisted work? The analyst set controls and acceptance criteria. ChatGPT assisted exploration and drafting. Codex helped recover and test the source. | [Decision record](AI_ASSISTED_DEVELOPMENT.md) separates human judgment, AI assistance and executable calculations. |
| Validation | Do edits survive rounding and remain consistent across horizons? | [Stage 8](VALIDATION.md) checked 4,185 paths and 20,925 monthly rows. These checks establish internal consistency only. |

[Methodology overview](METHODOLOGY.md) · [Change history](CHANGELOG.md)

## What you can explore

Choose Bonita Springs, Cape Coral, Estero, Fort Myers, Lehigh Acres, Marco Island, Naples, Port Charlotte or Punta Gorda. Adjust one or more of seven controls in November 2026 and compare the monthly paths through February, March or April 2027.

For example, the Stage 7 demonstration raises median sale price by 10% and inventory by 20% in the first month. Compare each subsequent month against its own baseline to see how the adjustment fades.

## Code map

The six core modules and two recovered scripts share one directory because they import each other by name and resolve data paths relative to their own files. The Stage 8 entry point imports the earlier modules directly. No preliminary script runs are required.

| Stage | Module | Role |
| --- | --- | --- |
| 6 | [Simulator](swfl_simulador_etapa6.py) | Read monthly inputs and apply scenario constraints |
| 7 | [Forecast calibration](swfl_forecasting_etapa7.py) | Select baseline methods |
| 7 | [Conditional evaluation](swfl_validacion_escenarios_etapa7.py) | Compare responses with a previous-month benchmark |
| 7 | [Conservative engine](swfl_motor_escenarios_conservador_etapa7.py) | Reduce the response of two unstable outputs |
| 7 | [Horizon extension](swfl_horizonte_4_a_6_meses_etapa7.py) | Construct a six-month baseline |
| 8 | [Final audit](swfl_validacion_final_paso8.py) | Test scenarios and write a local report |

## Recovered research scripts

- [Monthly reconstruction](simulate_redfin_statistically.py) requires SciPy and the original private CSV. See [input and output requirements](DATA_RECONSTRUCTION.md).
- [Stage 7.2 Ridge experiment](swfl_forecasting_ml_etapa7.py) uses the same local v3 workbook and dependencies as the audit. Run it separately to generate a local comparison report and exploratory projection.

Both scripts match the SHA-256 digests in the [source manifest](SOURCE_MANIFEST.md). The core engine runs without either script.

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
