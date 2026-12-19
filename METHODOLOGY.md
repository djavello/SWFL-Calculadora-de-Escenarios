# Scenario methodology

## [Production scope · v16](docs/integration/release-v16.md)

The release separates baseline estimation, conditional scenario response and interpretation. Six baseline fields can vary without edits. The original Stage 7 procedure below is retained for reproducibility.

## Research record

## Interpreting and validating scenarios

The calculator holds explicit inputs at intervention, computes months of supply by identity and estimates the remaining responses from historical associations. Compare each simulated value with the baseline for the same month. These differences cannot identify causal effects or guarantee future outcomes.

The [automated reliability protocol](docs/reliability.md) governs validation across all cities and control sets. It separates reconstructed-panel diagnostics from prefix-only temporal evaluation, adjusts for multiple testing and requires joint improvements in MAE and RMSE before replacing the original policy. The six-policy audit is closed. The [offline runner](validation/reliability/run.py) is independent of production calculations.

## Data and units

The original Redfin workbook contains 288 city-period rows. Each period covers three months. Consecutive periods overlap, so summing them would double-count activity.

The simulator reads version 3 of the reconstructed monthly series, with 306 city-month rows from January 2024 through October 2026. The loader checks the header, 14 finite indicator values per record, nine cities and 34 distinct months per city. The reconstruction procedure is outside the supplied stage evidence.

| Role | Indicators | Units |
| --- | --- | --- |
| Editable prices | Median sale price, median new listing price | USD |
| Editable counts | Homes sold, new listings, inventory, pending sales | Whole homes |
| Editable duration | Median days on market | Days |
| Conditional price | Median sale price per square foot | USD/ft² |
| Conditional ratios | Average sale-to-list and sale-to-original-list ratios | Percent |
| Conditional shares | Sold below list, sold above list, inventory over 60 days | Percent |
| Derived measure | Months of supply | Months |

## Construct the baseline

[Forecast calibration](swfl_forecasting_etapa7.py) compares last value, prior-year month, mixed, damped trend and seasonal trend methods. It selects the lowest mean normalized absolute error per indicator except supply, using January–October 2025 origins and leads of one to six months. Targets end in April 2026. The normalization scale uses the entire supplied history for each city and indicator, including later months. This limits the independence of the retrospective test.

[Horizon extension](swfl_horizonte_4_a_6_meses_etapa7.py) starts each future month from October 2026 levels. It applies the selected methods only to homes sold, new listings and pending sales, then reconciles values and recalculates supply. The city-specific supply factor is the median of historical supply times trailing three-month average sales divided by inventory over the last 12 endpoints.

## Apply an edit

1. The [simulator](swfl_simulador_etapa6.py) pools monthly changes across cities through October 2026. It uses log changes for prices, counts and days, and percentage-point differences for ratios and shares. Supply is calculated separately.
2. The model standardizes changes and blends 60% of the sample covariance with 40% of its diagonal. The [conservative engine](swfl_motor_escenarios_conservador_etapa7.py) adds 0.40 to the conditioning matrix diagonal before solving for the response to selected edits.
3. The engine applies weights of 1.00 to four conditional outputs, 0.25 to the below-list and above-list shares, and 0.50 to unedited controls. It caps inferred shifts and restores the requested edits. Counts are rounded and bounds enforced. The weights are modeling choices.
4. Each later month starts with **70% of the previous realized shift** relative to its baseline. This means 30% attenuation per step in transformed space. Rounding and bounds can change the displayed percentage. The engine does not repeat the initial edit every month.

## Recalculate supply

For the audited scenarios, let B denote the baseline and S the adjusted scenario. Sales totals include the current and two preceding months, using shared history before November.

```text
supply_S = supply_B × (inventory_S / inventory_B) × (sales_total_B / sales_total_S)
```

Sales can change alongside inventory. A 10% inventory increase therefore need not produce exactly 10% more supply. Missing withdrawal, return and listing-status flows prevent a complete inventory reconciliation.

The model is deterministic and uses conditional associations. It performs no Monte Carlo sampling. See [Validation](VALIDATION.md) for the limits of the evidence.
