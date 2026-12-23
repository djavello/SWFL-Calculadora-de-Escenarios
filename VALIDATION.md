# Validation evidence

## [Statistics | v20](docs/integration/release-v20.md#verification-and-limits)

The private suite completed 1,080 checks across nine cities in English and Spanish. Three live Cape Coral scenarios matched their private results. The public checks covered one city. The screenshots use separate synthetic inputs.

## [Language switching | v17](docs/integration/release-v17.md)

Synthetic browser tests covered nine city fixtures. A live Bonita Springs check confirmed that changing language preserved visible numbers and form values. The linked record separates these checks from model validation.

## [Production scope · v16](docs/integration/release-v16.md)

Release verification compared 27 complete local responses and checked Fort Myers in production. The Stage 8 counts below describe structural tests. They do not measure forecast accuracy or establish exhaustive live parity.

## Research record

**Stage 8 passed the structural audit.** The engine reproduced the baseline with no edits and preserved the requested first-month changes under the tested conditions. Predictive performance remains uncertain.

See the [experiment log](EXPERIMENT_LOG.md) for the reproduced Stage 7.1 and 7.2 forecast comparisons and the [reconstruction checks](DATA_RECONSTRUCTION.md) for rolling totals.

## Stage 7 — Conditional estimates

The validation workbook reports 1,512 rule checks. The [evaluation script](swfl_validacion_escenarios_etapa7.py) calibrates on November 2025–April 2026, refits through April 2026 and evaluates May–October 2026 across nine cities. It supplies the seven reconstructed control changes for each target month. This tests conditional estimation with known inputs.

Mean absolute error (MAE) measures average absolute distance from the reconstructed target. Lower values are better. The benchmark carries the preceding month forward.

| Output | Recalibrated MAE | Benchmark MAE | Lower error |
| --- | ---: | ---: | --- |
| Median sale price per ft² (USD) | 4.9425 | 5.2144 | Yes |
| Sale-to-list ratio (pp) | 0.1450 | 0.1481 | Yes |
| Sold below list (pp) | 1.0192 | 0.9841 | No |
| Inventory over 60 days (pp) | 2.2306 | 2.8596 | Yes |
| Sold above list (pp) | 0.2880 | 0.2837 | No |
| Sale-to-original-list ratio (pp) | 0.3963 | 0.4802 | Yes |

Here pp means percentage points. These results apply to the recalibrated experiment with weights of 1.00. The conservative engine later assigns 0.25 to the two weaker shares. Treat both as exploratory. The June–October example contains 45 adjusted city-months with June edits of +10% to median sale price and +20% to inventory.

## Stage 7 — Baseline horizons

The horizon workbook pairs 54 hypothetical baseline rows with 54 adjusted rows for November 2026–April 2027. Its separate retrospective comparison uses April 2026 as the origin.

| Lead | Target month | Indicators with lower MAE than repeating April |
| --- | --- | ---: |
| 4 months | August 2026 | 2 of 14 |
| 5 months | September 2026 | 4 of 14 |
| 6 months | October 2026 | 4 of 14 |

Most indicators did not improve on the benchmark. Each horizon has only one target month. See the [normalization caveat](METHODOLOGY.md). The three horizon counts were reproduced with the local v3 workbook.

## Stage 8 — Reproduced audit

The [audit script](swfl_validacion_final_paso8.py) starts in November 2026. The saved run matches the reference workbook on the headline totals and all seven sensitivity rows.

| Check | Result |
| --- | ---: |
| Preliminary engine checks | 1,566 |
| Maximum difference with no edits | 0.0 |
| Single-control paths, ±10% and ±20% | 756 |
| Control subset paths, fixed alternating ±10% by control position | 3,429 |
| Total paths across three horizons | 4,185 |
| Single-control horizon comparisons | 252 |
| First-month control checks | 12,852 |
| Monthly rows checked and supply recalculated | 20,925 |
| Unexpected supply directions | 0 of 18 |

The subset test covers 127 nonempty subsets per city and horizon, including singletons. It does not enumerate every sign or magnitude combination. Both test groups require four- and five-month paths to match the corresponding prefixes of the six-month path.

The audit checks finite values, integer counts, share bounds, ratio ordering and positive supply. With sales fixed, higher inventory must increase supply. With inventory fixed, higher sales must decrease it. Inspect the unexpected-direction list separately because the script records exceptions without raising an assertion.

### Reading sensitivity

Each row summarizes a +10% first-month edit across nine cities. Entries are median relative changes, including for percentage-valued outputs. The unchanged count covers 9 cities × 13 unedited indicators, including rounding effects.

| Edited control | Supply change | Price per ft² change | Unchanged out of 117 |
| --- | ---: | ---: | ---: |
| Median sale price | +0.102% | +0.584% | 0 |
| Homes sold | −3.226% | +0.030% | 17 |
| New listings | +0.275% | +0.018% | 7 |
| Inventory | +9.986% | +0.100% | 6 |
| Pending sales | +0.143% | +0.026% | 9 |
| Median days on market | −0.557% | −0.188% | 0 |
| Median new listing price | +3.523% | −0.015% | 7 |

## Evidence register

The following filenames identify the local evidence behind the tables. The workbooks remain outside version control. The [reproduction guide](README.md) identifies the required input by SHA-256.

- `SWFL_Etapa7_Escenario_Conservador_9_Ciudades_JunOct2026.xlsx`
- `SWFL_Etapa7_Escenarios_9_Ciudades_14_Indicadores_Nov2026_Abr2027.xlsx`
- `SWFL_Etapa7_Validacion_Escenarios_9_Ciudades_14_Indicadores_2026.xlsx`
- `SWFL_Etapa8_Validacion_Final_Sensibilidad_9_Ciudades_14_Indicadores.xlsx`
