# Change history

## [v20 | 2026-12-23 UTC](docs/integration/release-v20.md)

- Statistics now answers edited scenarios for the selected month, including combinations with no historical match. The question reflects the inputs and leaves the outcome open.
- English and Spanish cards compare the scenario with the same month's baseline. The existing projection horizon, engine and v3 source remain unchanged.
- Added two synthetic screenshots and recorded the public checks.

### Earlier milestones since v17

- v19 introduced Statistics and synchronized starting dates across tabs.
- v18 introduced the cross-city Relationships comparison.

## [v17 | 2026-12-23 UTC](docs/integration/release-v17.md)

Added English and Spanish switching across all four tabs, including local interpretations and validation messages. The browser can remember the selection. Existing Gemini responses keep their original language. The public URL and calculation contract are unchanged.

## Visual documentation · v16

- Added [five synthetic browser captures](docs/integration/release-v16.md#visual-walkthrough), including one price edit and the unavailable-analysis state. Reviewed [eight diagrams](docs/diagrams/README.md) against the release. No application changes.

## 2026-12-19 UTC · [Public release 16](docs/integration/release-v16.md)

- Replaced v15 at the existing address after retaining its source. Deployed the [pinned Python revision](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/commit/94fc221d628be63e169ef7e5d439af23774b736c) on Render Free.
- Applied the existing mixed forecast to two additional baseline fields and measured price uncertainty from the reconstructed cutoff.
- Aligned Overview and Interpretation references, month labels, comparison precision and new-listing terminology. Reset restores October 2026. Analyze opens the beginning of the selected month's reading.
- Preserved v3 and the response engine. Recorded 27 local response comparisons and a live Fort Myers check. External Gemini processing remains disabled for real data.

## Earlier milestones

This record follows the supplied stage labels. No release dates or version tags are inferred. Independent documentation for Stages 1–6 was unavailable. The simulator filename identifies a dependency without establishing a development history.

## [Statistical reliability audit closed](docs/reliability.md)

- Retained the original scenario engine and unchanged v3 after comparing six policies.
- Added the offline validation protocol and aggregate decision criteria. Private inputs and generated outputs remain excluded.
- Updated Spanish dashboard interpretations to compare the same month against baseline and explain the limits of historical associations. No public application deployment.

## [Local dashboard release candidate](docs/integration/dashboard-candidate.md)

- Reserved chart label margins, separated endpoints and adjusted vertical ticks to the displayed precision.
- Identified first-month controls and closing-month KPI cards. Removed mockup messages and checked interpretation signals against the closing comparison.
- Chrome matched 34,020 Python values exactly in 243 local cases. All 168 chart layout checks passed. No change to model formulas or public v14.

## PB06 statistical review

2026-12-17 UTC · Analyst approved retaining v3 unchanged for Port Charlotte, Share Sold Above List.

- Across 15 common expanding-window origins and 4–6 month horizons, pooled MAE / RMSE in percentage points were 3.2179 / 3.9292 for λ = 0.1 and 3.2628 / 3.6874 for λ = 10. Both paired block-bootstrap difference intervals included zero. Scores use rolling observations, with overlapping targets and no independent monthly ground truth.
- The tested scenario-minus-baseline response changed by at most 0.01 percentage point at display precision. The evidence does not justify replacement.
- Statistical scope closed. The historical reduced export, intermediate JSON, workbook conversion and original penalty decision remain undocumented. Remote processing and publication rights remain separate, unresolved gates. No underlying observations or workbooks are included.

## 2026-12-17 UTC · [PB05 synthetic numerical comparison](docs/integration/pb05-parity.md)

- Compared 34,020 values per pass across 243 cases through the private Worker. Six modified prices differed by one ULP. All fields agreed at mapped display precision.
- Removed the temporary validation route and restored summary responses. Public Sites v14 remained unchanged.

## 2026-12-17 UTC · [PB04 authenticated synthetic run](docs/integration/sites-render.md)

- Verified all 243 Worker-to-Render cases and both omission controls after rotating the pilot secret. Published timings only. The public calculator remained on v14.

## 2026-12-17 UTC · [PB04 private Worker tests](docs/integration/sites-render.md)

- Confirmed HTTPS reachability and three expected Render denials, including a cold wake. The authenticated path stopped safely without a configured secret. Public v14 remains unchanged.

## 2026-12-17 UTC · [Render Free pilot results](docs/integration/render-results.md)

- Deployed eae45ac separately from Sites v14. Verified 729 authorized synthetic simulations, 18 rejection checks and a 22.547-second wake after inactivity. Recorded process memory in a separate instrumented run.

## 2026-12-17 UTC · [PB17 single-worker pilot](docs/integration/render-pilot.md)

- Added a FastAPI service that generates a temporary synthetic workbook and returns only simulation dimensions. The service requires a runtime secret for simulations.
- Added a single-worker launcher and checks for startup, memory, HTTP latency and unauthorized requests. All 729 simulations in the three recorded local runs passed.
- Published the pilot source and instructions only. Render deployment and remote measurements remain pending. Sites v14 is unchanged.

## 2026-12-17 UTC · [PB17 synthetic tests](docs/integration/render-free.md)

- Recorded the Sites build gate, Windows engine and HTTP measurements, Render Free constraints and privacy requirements. No remote service was provisioned.

## 2026-12-17 UTC · [Sites v14 and local service](docs/integration/local-service.md)

- Removed the unused static dataset and verified anonymous cache responses and dashboard interactions at the existing URL.
- Tested the loopback FastAPI adapter against Stage 8 across 243 paths. Public integration remains pending.

## Integration preparation · 2026-12-16 UTC · [Stage 9.2](docs/integration/stage-9-2.md)

- Verified a private source backup of Sites v13 and flagged an existing static asset exposure for review.
- Aligned 14 indicators and seven controls offline. Checked 243 paths without changing the engine or public site.
- Assessed free hosting options. Remote deployment and browser parity remain pending.

## Project management and dashboard architecture

- Added eleven [management records](docs/project-management/README.md), the evidence register and three management diagrams in SVG and Mermaid.
- Documented the [dashboard architecture](README.md#dashboard-architecture) with three diagrams, editable sources and a screenshot of the illustrative interface.
- Closed documentation review and release screening in the [backlog](docs/project-management/02_PRODUCT_BACKLOG.md). Indicator alignment and engine integration verification remain open.
- Preserved the Python calculations and the hosted application.

## Expanded case study — Mathematics and AI

- Added the [reconstruction analysis](DATA_RECONSTRUCTION.md), [mathematical derivation](MATHEMATICAL_MODEL.md), [experiment log](EXPERIMENT_LOG.md) and [human–AI decision record](AI_ASSISTED_DEVELOPMENT.md).
- Recovered two [hash-verified scripts](SOURCE_MANIFEST.md) and separated the optional SciPy dependency from the core requirements.
- Rechecked 864 rolling totals, 28 baseline MAEs, 42 Ridge comparison MAEs and three horizon scores against private evidence. The original CSV-to-workbook pipeline remains unverified.
- Preserved all six core modules and kept the additional workbooks local.

## Initial public source package

- Kept four evidence workbooks and their source note local under `docs/original/`.
- Documented the local audit procedure, model assumptions, evidence and limitations in English.
- Distinguished the recalibrated validation experiment from the conservative engine used in the final audit.
- Verified all six Python modules against the original archive. Excluded local datasets, reports, credentials and dependencies from version control.

## Stage 8 — Final sensitivity audit

- Tested individual edits and all nonempty control subsets across nine cities and three horizons.
- Checked first-month edits, shared monthly paths, bounds, counts and months of supply.
- Recorded the median response to each +10% edit and the number of unchanged responses. See [audit results](VALIDATION.md).

## Stage 7 — Scenario evaluation and extension

- Compared six conditional outputs with previous-month values on reconstructed data.
- Documented a conservative scenario for June–October 2026 with reduced responses for sales below and above list price.
- Extended the hypothetical baseline through April 2027 and compared four-, five- and six-month horizons with a last-value benchmark.
- Recorded a paired baseline and adjusted example for all nine cities.
