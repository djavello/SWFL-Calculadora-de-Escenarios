# SWFL Real Estate Data — Scenario Lab

**[Open Scenario Lab · public v20](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/)** · [User guide and release evidence](docs/integration/release-v20.md) · [Change history](CHANGELOG.md)

Choose **EN** for English or **ES** for Spanish in the header. Switching languages keeps your scenario and active tab. The browser remembers your language when local storage is available.

Nine cities, seven controls, fourteen indicators and four-, five- or six-month projections. Without edits, estimated months are compared with October 2026. After an edit, both values refer to the selected month. Interpretation runs independently of Gemini. Relationships compares cities. Statistics answers questions for the selected city and month.

**Can a housing analyst explore a change in inventory or sales when the available observations cover overlapping three-month windows?** Scenario Lab follows that question from data reconstruction to a tested scenario calculator for nine Southwest Florida cities.

**[Statistical reliability audit · closed](docs/reliability.md)** — The original engine and v3 remain in use. Edited scenarios compare the same month using historical associations. Simulated differences do not establish causal effects or guarantee future outcomes.

The most useful result came from comparing models against a simple benchmark. Ridge regression improved on the first forecast for 8 of 14 indicators, yet beat repeating the last month for only 6. The calculator therefore asks what would change **given a user’s assumptions**. The baseline is hypothetical.

## Statistics in v20

**What changes when you edit a second or third input?** Select a city and month, change a starting value and open [Statistics](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/#estadisticas). The highlighted question uses the values you set and asks about an outcome you left open. The comparison stays in that month, even when the chart projects six months ahead.

| One adjustment | Three adjustments |
| --- | --- |
| [![Price edit with sales as the outcome](docs/screenshots/v20/single.png)](docs/screenshots/v20/single.png) | [![Price, sales and new listings with inventory as the outcome](docs/screenshots/v20/combined.png)](docs/screenshots/v20/combined.png) |

These local Chrome captures use synthetic **Test0** inputs in the English v20 interface. In the second example, 138 homes remain available, yet supply falls from 2.60 to 2.49 months because the simulated sales pace is higher. [Read the example and production checks](docs/integration/release-v20.md).

## Archived walkthrough from v16

These browser captures use **synthetic Test0 inputs** in the release 16 interface. The Spanish labels match the product. No real city records appear. Select an image to inspect it at full size.

[![Overview · Compare the January estimate with the October cutoff](docs/screenshots/v16/overview.jpg)](docs/screenshots/v16/overview.jpg)

| Interpretation · selected month | 14 indicators · start and endpoint |
| --- | --- |
| [![Interpretation · Read the selected month and the implications for buyers and sellers](docs/screenshots/v16/interpretation.jpg)](docs/screenshots/v16/interpretation.jpg) | [![14 indicators · Compare January starting values with July endpoints](docs/screenshots/v16/indicators.jpg)](docs/screenshots/v16/indicators.jpg) |

| Relationships · offline fallback | Modified scenario · one price edit |
| --- | --- |
| [![Relationships · See the fallback when external analysis is unavailable](docs/screenshots/v16/relationships.jpg)](docs/screenshots/v16/relationships.jpg) | [![Modified scenario · Change the January median sale price while keeping all other inputs fixed](docs/screenshots/v16/modified.jpg)](docs/screenshots/v16/modified.jpg) |

[Follow the synthetic example](docs/integration/release-v16.md#visual-walkthrough) to see why a January price edit and the July projection differ. [Review all eight diagrams](docs/diagrams/README.md).

## Scientific architecture

![Six stages from rolling Redfin data to the deployed web calculator. Ridge branches from reconstruction. Human oversight and generative AI support research across stages.](docs/architecture/scenario-lab.svg)

**[Open the public SWFL scenario calculator](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/)** · [Portfolio SVG](docs/architecture/scenario-lab.svg) · [Editable Mermaid source](docs/architecture/scenario-lab.mmd)

The dashed lines show [human oversight and generative AI assistance](AI_ASSISTED_DEVELOPMENT.md) across reconstruction, modeling, simulation and structural validation. [Ridge regression](EXPERIMENT_LOG.md) remains an independent experiment. The solid path leads to the public application. Runtime AI is optional and separate from the engine.

## Dashboard Architecture

![Production architecture at release 16](docs/diagrams/04-production-v16.svg)

[Current release and runtime scope](docs/integration/release-v20.md) · [Editable source](docs/diagrams/04-production-v16.mmd)

The next three diagrams explain the user workflow, Python calculation and desktop layout in release 16.

### 1. Dashboard Functional Architecture

![Scenario controls, the authenticated service and 14 outputs.](docs/diagrams/01-functional-architecture.svg)

[Open SVG](docs/diagrams/01-functional-architecture.svg) · [Editable Mermaid source](docs/diagrams/01-functional-architecture.mmd)

Choose one city and a starting month. The seven fields change that month. The horizon determines the number of subsequent monthly results. The [release record](docs/integration/release-v16.md) distinguishes production checks from synthetic pilot tests.

### 2. Scenario Calculation and Data Flow

![The Python model applies first-month edits and repeats consistency checks, supply calculation and result recording at each subsequent month.](docs/diagrams/02-scenario-flow.svg)

[Open SVG](docs/diagrams/02-scenario-flow.svg) · [Editable Mermaid source](docs/diagrams/02-scenario-flow.mmd)

The [conservative engine](swfl_motor_escenarios_conservador_etapa7.py) estimates conditional shifts. The [simulator](swfl_simulador_etapa6.py) preserves the requested edits, checks bounds and calculates supply using inventory and up to three months of sales. Each later month retains 70% of the prior realized shift in transformed space. The [structural audit](VALIDATION.md) covers these Python paths.

### 3. Dashboard UI Layout

![Desktop overview with two groups of seven comparisons, four KPI cards and a monthly chart on the left, and the scenario controls on the right.](docs/diagrams/03-ui-layout.svg)

[Open SVG](docs/diagrams/03-ui-layout.svg) · [Editable Mermaid source](docs/diagrams/03-ui-layout.mmd)

The desktop diagram translates the Spanish Overview labels into English. The [archived captures](#archived-walkthrough-from-v16) show the four original tabs. [Statistics](#statistics-in-v20) is the fifth tab. The [archived prototype](docs/diagrams/dashboard.jpg) is retained only as historical evidence.

## Project Management

[Management index and evidence register](docs/project-management/README.md) · [Product backlog](docs/project-management/02_PRODUCT_BACKLOG.md) · [Acceptance criteria](docs/project-management/09_ACCEPTANCE_CRITERIA.md)

The eleven records distinguish verified events from retrospective analysis. The analyst sets priorities and approves increments. The [offline indicator contract](docs/integration/stage-9-2.md) maps all 14 fields. [Sites v14 and the local FastAPI tests](docs/integration/local-service.md) document the removal of an unused static dataset and exact local agreement with Stage 8. The [v16 verification record](docs/integration/release-v16.md#evidence-and-limits) distinguishes local parity from live smoke tests.

| Scope | History | Milestones |
| --- | --- | --- |
| [Work breakdown](docs/project-management/03_WORK_BREAKDOWN_STRUCTURE.md) | [Project timeline](docs/project-management/04_PROJECT_TIMELINE.md) | [Gantt chart](docs/project-management/05_GANTT_CHART.md) |
| [![Work breakdown](docs/project-management/diagrams/work-breakdown-structure.svg)](docs/project-management/diagrams/work-breakdown-structure.svg) | [![Verified events](docs/project-management/diagrams/project-timeline.svg)](docs/project-management/diagrams/project-timeline.svg) | [![Milestone chart](docs/project-management/diagrams/gantt-chart.svg)](docs/project-management/diagrams/gantt-chart.svg) |
| [Mermaid source](docs/project-management/diagrams/work-breakdown-structure.mmd) | [Mermaid source](docs/project-management/diagrams/project-timeline.mmd) | [Mermaid source](docs/project-management/diagrams/gantt-chart.mmd) |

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

Choose Bonita Springs, Cape Coral, Estero, Fort Myers, Lehigh Acres, Marco Island, Naples, Port Charlotte or Punta Gorda. Select a starting month from July 2026 through March 2027. The last reconstructed month is October 2026. Choose a four-, five- or six-month horizon to explore the monthly paths. Select **Ver análisis del escenario** for the starting month or **Restablecer** to return to October without edits.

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
