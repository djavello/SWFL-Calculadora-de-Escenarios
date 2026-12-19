# Reconstructing monthly housing indicators

## [Production scope · v16](docs/integration/release-v16.md)

October 2026 is the final reconstructed month. Later estimates are generated at runtime and are never written back to v3.

## Research record

[Recovered implementation](simulate_redfin_statistically.py) · [Experiment log](EXPERIMENT_LOG.md) · [Scenario mathematics](MATHEMATICAL_MODEL.md)

Redfin supplies overlapping three-month periods. In this case, 32 periods per city span 34 months from January 2024 through October 2026. Adding adjacent periods would count two months twice. The reconstruction uses different assumptions for flows, stocks and distribution summaries.

## Three flows with exact aggregate constraints

For homes sold, new listings and pending sales, each rolling total constrains three unknown counts. Once the first two months are chosen, the remaining months follow recursively.

$$
x_{i+2}=y_i-x_i-x_{i+1},\qquad x_i\in\mathbb{Z}_{\ge 0}.
$$

The function **exact_flow** checks nonnegative feasibility by linear programming, then uses SLSQP on the continuous problem. With first and second difference operators $D_1,D_2$, its stacked penalty gives

$$
J(x)=\lVert D_2x\rVert_2^2+0.0064\lVert D_1x\rVert_2^2.
$$

The coefficient is $0.08^2$. The search checks integer starting pairs around the rounded continuous solution, falling back to the feasible point if optimization fails. It stops at the first radius among 3, 12 and 50 with a feasible candidate. It checks every rolling sum within $10^{-7}$. Neither uniqueness nor global integer optimality follows.

**Independent consistency check.** For each city and window endpoint, summing the three corresponding months in the local v3 workbook reproduced all 9 × 32 × 3 = 864 original flow totals. This checks an invariant of the existing workbook. The original CSV and the exact JSON-to-Excel export chain were unavailable, so end-to-end regeneration remains unverified.

## Two stocks and eight smoothed indicators

Inventory and its share over 60 days use closing observations. **backward_2_months** takes the median of the first four relative changes with denominator floor 1, clips the rate to ±8%, and divides the first observation by one or two powers of one plus that rate. Inventory is rounded and the share is bounded.

For each window, **exposure_matrix** divides monthly volumes by the three-month total. Median days on market uses pending sales. Median new listing price uses new listings. Sale price, price per square foot, both sale-to-list ratios and both sale shares use homes sold. A weighted mean of medians is an approximation to a pooled median.

**penalized_smooth** scales by $p$, the median absolute observation or 1 if zero. For $u=x/p$ and training rows $T$, it solves

$$
\min_u \lVert A_Tu-y_T/p\rVert_2^2+\lambda\lVert D_2u\rVert_2^2+0.025\lambda\lVert D_1u\rVert_2^2.
$$

Levels are nonnegative. The two shares have upper bounds of 100 and the two ratios 150 before rescaling the bounds. **choose_penalty** selects one value per indicator across cities from 0.003, 0.01, 0.03, 0.1, 0.3, 1, 3 and 10. It minimizes summed normalized mean squared errors over four omitted five-window blocks starting at zero-based indices 4, 11, 18 and 25. Scaling uses the full series and neighboring windows overlap. This tests withheld aggregates, with limited independence.

## Supply and reconciliation

For each original window let $M$ be months of supply, $I$ closing inventory and $Y$ three-month sales. The historical city factor is

$$
k=\operatorname{clip}\left(\operatorname{median}\frac{M}{\max(3I/Y,0.01)},0.75,1.25\right).
$$

Monthly supply is $k$ times monthly inventory divided by trailing mean sales floored at 1, clipped to [0.1, 36]. The first two months use the first complete three-month average. The later scenario engine uses a separate relative adjustment.

After fitting, the reconstruction lowers the above-list share if the two sale shares exceed 100 and caps the original-list ratio at the final-list ratio. It checks finite positive rounded values, unique city-months and logical bounds. These corrections can change the earlier proxy residuals.

## Reproduction boundary

The script expects a local file named **Redfin_SWFL_9_Ciudades_14_Indicadores_2024-2026.csv** alongside the source. It writes **redfin_simulacion_14_indicadores_validacion.json**. Both stay local. Install the [optional requirements](requirements-reconstruction.txt) only for this numerical workflow. No language model supplies observations.
