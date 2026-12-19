# Scenario Lab · Production release 16

[Open the calculator](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/) · [Project record](../project-management/README.md) · [Validation](../../VALIDATION.md)

## Release identity

| Component | Verified state |
| --- | --- |
| ChatGPT Sites | Public v16. Successful deployment recorded 2026-12-19 06:28:03 UTC / 01:28:03 EST in Florida. The URL was retained. |
| Sites source | Private revision `cc2f3a33fea4a65684c7a8fe08cf2c65509984e9`. A separate v15 source backup was retained locally. |
| Python | [Render release 94fc221](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/commit/94fc221d628be63e169ef7e5d439af23774b736c) on `integration-synthetic`. The branch name dates from the pilot. The deployed service uses verified v3. |
| Hosting | Render Free, one Python worker. The build checks the exact Git revision. No paid upgrade was activated. Cold starts can delay the first request. |
| Data | Private reconstructed monthly v3, with October 2026 as the last reconstructed month. Neither the workbook nor per-city result files are included here. |
| Analysis | Interpretation uses the selected month's computed results. External analysis of real data remains disabled. |

The public repository records research and release evidence. The deployed [Python adapter](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/blob/94fc221d628be63e169ef7e5d439af23774b736c/integration/production/api.py) and private Sites revision above identify the runtime. Checking out main alone does not reproduce the hosted system.

![Production request and response path](../diagrams/04-production-v16.svg)

[Editable Mermaid diagram](../diagrams/04-production-v16.mmd)

## How to read the calculator

Select one of nine cities, a starting month and a horizon of four, five or six months. July through October 2026 are reconstructed months. November 2026 through March 2027 are estimates. The starting month is separate from the subsequent projection months.

| View | What it answers |
| --- | --- |
| Panorama | The comparison panel shows the selected month. KPI cards show the projection endpoint and starting values. The monthly chart separates reconstructed history, baseline and scenario. |
| Interpretación | The main reading explains activity, competing listings, pending purchases and implications for buyers and sellers. Cards, group summaries and all 14 fields use the same reference as Panorama. |
| 14 indicadores | Starting values and projected closing values for each indicator. |
| Relaciones | Optional analysis. Gemini Free still requires synthetic evaluation. The simulator works without it. |

**Without edits**, an estimated month is compared with October 2026. The first figure is reconstructed and the second is estimated. For a reconstructed starting month without edits, its baseline and scenario coincide.

**With edits**, both figures refer to the selected month. The comparison isolates the difference between its baseline and the modified scenario. A positive change describes direction, not a benefit. A flat field can reflect a deliberate carry-forward or rounding.

**Ver análisis del escenario** applies the inputs and opens the top of Interpretación. **Restablecer** clears edits and returns to October 2026 while preserving the city and horizon.

The seven controls cover median sale price, homes sold, new listings, inventory, pending sales, median days on market and median price of new listings. New listings enter the market during the month. Inventory measures available homes. Pending sales are under contract and may not close. The other seven fields cover months of supply, price per square foot, average sale-to-list ratio, shares sold above and below list, inventory over 60 days and average sale-to-original-list ratio.

## Visual walkthrough

These are desktop browser screenshots of the v16 dashboard from the retained Sites artifact, served locally with the [synthetic fixture](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/blob/94fc221d628be63e169ef7e5d439af23774b736c/integration/benchmark_render.py) and release Python adapter. Test0 is a fictional location. The interface retains its Spanish labels and release badge. No v3 workbook, real market values, account screens or credentials were used for the gallery.

### 1. Overview

The October 2026 cutoff and January 2027 estimate are the two columns in the upper panel. The four cards refer to July, six months after January. The price paths coincide before any edit.

[![Overview · Compare the January estimate with the October cutoff](../screenshots/v16/overview.jpg)](../screenshots/v16/overview.jpg)

### 2. Interpretation

The narrative describes January. The synthetic example has fewer closed sales than in October and more pending sales. Within January, pending sales still fall short of completed sales. These two comparisons answer different questions.

[![Interpretation · Read the selected month and the implications for buyers and sellers](../screenshots/v16/interpretation.jpg)](../screenshots/v16/interpretation.jpg)

### 3. 14 indicators

Each card pairs a January value with a July value. The starting month is separate from the six subsequent months. An unchanged price can coexist with a change in sales.

[![14 indicators · Compare January starting values with July endpoints](../screenshots/v16/indicators.jpg)](../screenshots/v16/indicators.jpg)

### 4. Relationships

The local capture session returned an unavailable status for external analysis. The tab offers a retry and preserves the current inputs. No Gemini request was sent. This screenshot documents fallback behavior only.

[![Relationships · See the fallback when external analysis is unavailable](../screenshots/v16/relationships.jpg)](../screenshots/v16/relationships.jpg)

### 5. Modified scenario

Keep Test0, January 2027 and six months selected. Change only the median sale price from **$103,497 to $110,000**. The upper panel switches to the January baseline versus the edited January scenario (+6.3%). The July scenario ends at **$104,242**, about 0.7% above the July baseline of $103,497. The smaller gap reflects the simulator’s propagation rule. It provides no evidence of real-world price appreciation.

[![Modified scenario · Change the January median sale price while keeping all other inputs fixed](../screenshots/v16/modified.jpg)](../screenshots/v16/modified.jpg)

## Baseline and uncertainty

The release adapter extends the Stage 7 baseline. The Stage 8 multivariate response engine, explicit user edits and v3 workbook are preserved. The original research scripts remain the reference for the earlier experiments.

| Baseline treatment | Fields |
| --- | --- |
| Existing Stage 7 flow forecasts | Homes sold, new listings, pending sales |
| Existing mixed rule | Days on market and share of inventory over 60 days |
| Derived quantity | Months of supply, using inventory, recent sales and the existing reconciliation factor |
| Carry-forward | Median sale price, inventory, price per square foot, median price of new listings, both sale-to-list ratios and shares sold above and below list |

Within a six-month block, the mixed rule uses 45% of the block's starting value and 55% of the corresponding month one year earlier. When a second block is required, its starting value can itself be projected. Six fields can vary over time without edits. This is not a fixed count of fields that may respond to a user intervention.

The price band uses the 80th percentile of absolute historical price changes for the elapsed lead from the reconstructed cutoff. Ten historical origins from January through October 2025 are required for each lead. An estimated January 2027 start with a six-month horizon ends nine months after October 2026. The corresponding October start ends six months after cutoff. Equal widths are possible. The band does not guarantee coverage or establish the probability of an individual sale.

## Evidence and limits

| Check | Result | Scope |
| --- | --- | --- |
| Earlier [PB05](pb05-parity.md) | 34,020 synthetic values compared | Private pilot, separate from v16 |
| Release adapter versus approved preview | Exact equality of 27 complete parsed responses | Local checks across nine cities for October without edits at four months, January without edits at six months and January with a listings edit at five months |
| Comparison logic | 27 checks passed across nine cities | Local rendering functions for October, January and edited January. A rounding mismatch in Naples was corrected before release. |
| Public verification | Six of 14 fields differed between October and estimated January in Fort Myers. Panorama and Interpretación agreed. | Live browser and production response, six-month horizon. No exhaustive public parity claim. |

The mixed rule was compared with repeating April 2026 over May–October 2026 across nine cities (54 city-month pairs per field). Errors are aggregated on the reconstructed series.

| Field and unit | MAE, carry → mixed | RMSE, carry → mixed | Cities with lower MAE |
| --- | ---: | ---: | ---: |
| Median days on market, days | 11.64 → 9.54 | 17.32 → 13.90 | 4/9 |
| Inventory over 60 days, percentage points | 4.23 → 3.92 | 5.99 → 5.23 | 5/9 |

These results informed selection. They are retrospective comparisons on a reused evaluation window, not independent confirmation of future performance. Aggregate improvement did not extend to every city. The closed [reliability audit](../reliability.md) addressed response policies. It did not validate this later baseline change.

## Operational boundaries

The browser submits scenario parameters to a same-origin Sites Worker. The Worker authenticates to FastAPI on Render. The workbook and credentials stay on the server. The public application displays calculated results. No API key, workbook, private request log or stored interpretation belongs in the public repository.

When deploying another backend revision, update the pinned commit check to the reviewed revision. Verify the service before activating the matching Sites version. A frontend rollback alone cannot restore earlier Python behavior. For v15 recovery, pair the retained Sites source with [the previous backend](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/commit/852d81d49efaaf9fb2d89d5b7e897ccc5e4e8d23) and recheck both layers. No rollback exercise was performed.

**Remaining check.** Once free quota is available, evaluate Gemini Flash on synthetic scenarios only. Check numerical support, plain-language interpretation, latency, cache behavior and fallback. Real-data processing requires separate authorization. No date or performance result is assumed.
