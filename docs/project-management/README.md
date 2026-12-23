# Project Management · SWFL-Calculadora-de-Escenarios

**[Current release · v20](../integration/release-v20.md)** · Public calculator operational. [Backlog](02_PRODUCT_BACKLOG.md) lists the deferred synthetic Gemini pilot. The [visual register](../diagrams/README.md) covers the v16 diagrams. Earlier status tables retain their original evidence dates.

**Evidence baseline [adcf4c6](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/tree/adcf4c6)**

The analyst approved the preliminary evidence inventory. This expanded register connects its sources to eleven retrospective and working documents. The calculator is the sole product in scope. No raw conversations, source records or local spreadsheets are included.

## Management documents

| Document | Use |
| --- | --- |
| [Project Charter](01_PROJECT_CHARTER.md) | Purpose, boundaries and individual Scrum practice |
| [Product Backlog](02_PRODUCT_BACKLOG.md) | Ordered queue and current status |
| [Work Breakdown Structure](03_WORK_BREAKDOWN_STRUCTURE.md) | Deliverable hierarchy and backlog mapping |
| [Project Timeline](04_PROJECT_TIMELINE.md) | Verified events in UTC and Florida EST |
| [Gantt Chart](05_GANTT_CHART.md) | Milestones without inferred durations |
| [Risk Register](06_RISK_REGISTER.md) | Issues, risks and response triggers |
| [Decision Log](07_DECISION_LOG.md) | Recorded choices and date confidence |
| [Sprint Log](08_SPRINT_LOG.md) | Coverage gaps and future recording protocol |
| [Acceptance Criteria](09_ACCEPTANCE_CRITERIA.md) | Checks, evidence and approval conditions |
| [Lessons Learned](10_LESSONS_LEARNED.md) | Evidence-based findings and follow-up |
| [Version History](11_VERSION_HISTORY.md) | Separate site, Git and dataset histories |

## Evidence register

| ID | Evidence and locator | Scope |
| --- | --- | --- |
| E01 | Local Scenario_Lab_Codex.zip · [input specification](../../README.md) · v3 hash in [version history](11_VERSION_HISTORY.md) | Original rolling workbook, reconstructed monthly input and simulator package |
| E02 | [Reconstruction script](../../simulate_redfin_statistically.py) and [reconciliation](../../DATA_RECONSTRUCTION.md), G02 | 864 verified sums. Exact regeneration remains undocumented. |
| E03 | [Simulator](../../swfl_simulador_etapa6.py), [conservative engine](../../swfl_motor_escenarios_conservador_etapa7.py), [horizons](../../swfl_horizonte_4_a_6_meses_etapa7.py), G01 | Input controls, conditional response and temporal propagation |
| E04 | [Forecasting](../../swfl_forecasting_etapa7.py), [Ridge](../../swfl_forecasting_ml_etapa7.py), [conditional tests](../../swfl_validacion_escenarios_etapa7.py), [experiment log](../../EXPERIMENT_LOG.md), G01–G02 | Stage 7 comparisons and limitations |
| E05 | [Audit](../../swfl_validacion_final_paso8.py), [validation record](../../VALIDATION.md), G01 · local resultados_paso8.json | Structural checks and reported acceptance. Signed acceptance date unavailable. |
| E06 | [Decision summary](../../AI_ASSISTED_DEVELOPMENT.md), [manifest](../../SOURCE_MANIFEST.md), G02 · local SWFL_Mathematics_AI_Documentation_v2.zip | Retrospective decisions and source integrity. Early stage history incomplete. |
| E07 | [Sites project](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/) · v1–v13 publish records and public policy metadata in [timeline](04_PROJECT_TIMELINE.md) and [version history](11_VERSION_HISTORY.md) | Site milestones and audience. Feature changes per version unknown. |
| E08 | Public v13, Overview control panel · [dashboard screenshot](../diagrams/dashboard.jpg) and 01-functional-architecture, 02-scenario-flow, 03-ui-layout Mermaid/SVG pairs | Observed illustrative behavior. See [Dashboard Architecture](../../README.md#dashboard-architecture). |
| E09 | Approved preliminary inventory at docs/project-management/README.md, expanded here · [scientific architecture](../architecture/scenario-lab.svg), G03–G04 | Documentation scope and review baseline |
| E10 | [Stage 9.2 integration record](../integration/stage-9-2.md) · 2026-12-16 UTC | v13 backup verification, field contract, local checks and hosting assessment |
| E20 | [Statistics and five-tab guide](../integration/release-v20.md) · 2026-12-23 UTC | Published v20, bilingual checks, two synthetic captures and live scenario comparisons |
| E17 | [Bilingual release](../integration/release-v17.md) · 2026-12-23 UTC | Sites deployment, synthetic browser checks and live language switching |
| E16 | [Public release 16](../integration/release-v16.md) · 2026-12-19 UTC | Sites deployment, Python revision, comparison tests and pending Gemini scope |
| E15 | [Numerical comparison](../integration/pb05-parity.md) · 2026-12-17 UTC | PB05 synthetic values, error maxima and six discrepancy locations |
| E14 | [Private Worker experiment](../integration/sites-render.md) · 2026-12-17 UTC | PB04 authenticated execution, denial controls, cold wake and [243 timings](../integration/pb04-timings.md) |
| E13 | [Render pilot results](../integration/render-results.md) · 2026-12-17 UTC · eae45ac | Synthetic HTTPS tests and Linux process measurements only |
| E12 | [Synthetic service benchmark](../integration/render-free.md) and [Sites probe](../integration/sites-python-probe.md) · 2026-12-17 UTC | PB17 local resource measurements and deployment constraints |
| E11 | [Sites v14 and local HTTP checks](../integration/local-service.md) · 2026-12-17 UTC | PB16 removal and PB18 local parity. No live Python integration. |
| G01–G04 | [Four Git commits](11_VERSION_HISTORY.md) · 22 tracked files at the historical baseline | Repository events only |

The local package Calculadora_Escenarios_Documentacion.zip supplies three Stage 7 workbooks and the Stage 8 reference listed in [Validation](../../VALIDATION.md). Two further Stage 7 filenames appear in the [experiment log](../../EXPERIMENT_LOG.md). The duplicate audit workbook counts once. These six evidence workbooks and two data workbooks lack core creation and modification timestamps. Market dates, simulation horizons and file extraction times cannot date work.

## Reading the records

**Completed** requires a named artifact or recorded check. **In progress** includes drafts awaiting review. **Pending** describes a proposed action. **Pending verification** indicates that evidence is insufficient to claim integration. **Pending evidence** describes a missing historical record and does not imply that the work was never done.

Use UTC for event ordering. Florida EST is UTC−05:00 for these dates. Missing dates stay unknown. Recover dated calculator-specific design notes, early artifacts, approval records, release notes and sprint records only if they exist. The proposed operating practice does not establish that formal Scrum was used historically.
