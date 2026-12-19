# Mathematics of a conditional scenario

## [Production scope · v16](docs/integration/release-v16.md)

The production adapter applies the existing mixed rule to days on market and the share of inventory over 60 days before scenario propagation. The response equations below are unchanged.

## Research record

[Model inputs](METHODOLOGY.md) · [Reconstruction](DATA_RECONSTRUCTION.md) · [Forecast comparison](EXPERIMENT_LOG.md)

## From 14 indicators to 13 modeled changes

The [simulator](swfl_simulador_etapa6.py) sets supply aside. For prices, counts and days it uses log ratios with each level floored at $10^{-9}$. Ratios and shares use percentage-point differences. Nine cities with 34 reconstructed months yield 297 pooled transitions through October 2026. Overlap and regional shocks reduce independence.

Let $D$ contain sample standard deviations floored at $10^{-5}$. Center and standardize the changes, compute their sample covariance $C$, then shrink cross-covariances.

$$
S=0.6C+0.4\operatorname{diag}(\operatorname{diag}(C)).
$$

For edited indices $O$ and transformed edits $d_O$, the [conservative engine](swfl_motor_escenarios_conservador_etapa7.py) solves for $z$ and forms the raw response $r$.

$$
(S_{O,O}+0.40I)z=D_O^{-1}d_O,\qquad r=D S_{:,O}z.
$$

The historical mean centers covariance estimation. It is never added to a zero-shock response. Stage 6 halves inferred responses. The conservative version uses weights of 1 for four conditional outputs, 0.25 for above- and below-list shares, and 0.5 for unedited controls.

For each modeled variable, the absolute cap on the weighted shift is the larger of $10^{-4}$ and twice the historical 95th percentile of absolute changes. The engine restores the specified shifts after clipping. It exponentiates log shifts, adds point shifts, restores requested levels and enforces bounds. Percentage edits to counts round to whole homes. The weights and regularization encode assumptions about associations.

## Persistence and supply

The [baseline](swfl_horizonte_4_a_6_meses_etapa7.py) projects sales, new listings and pending sales, carries other levels forward and recalculates supply. Later scenario months retain 70% of the previous realized transformed shift. In a synthetic example, a +10% price edit gives a log shift of 0.09531. Without other constraints the next two relative changes are $1.1^{0.7}-1$ and $1.1^{0.49}-1$, approximately 6.90% and 4.78%.

For audited paths, let $M$ denote months of supply, $I$ inventory and $T$ the sum of the most recent three monthly sales counts. Subscripts $B$ and $S$ identify baseline and scenario.

$$
M_S=M_B\frac{I_S}{I_B}\frac{T_B}{T_S}.
$$

A synthetic 20% increase in inventory coupled with 5% higher trailing sales changes supply by $1.20/1.05-1$, or 14.29%. This adjustment differs from the historical supply calibration in [reconstruction](DATA_RECONSTRUCTION.md).

## What the tests measure

Forecast comparisons use mean absolute error, $\mathrm{MAE}=\frac{1}{n}\sum_i|\hat y_i-y_i|$. Conditional estimation supplies known controls. Forecasting must estimate future levels from the origin. Both evaluations use reconstructed targets.

The [structural audit](swfl_validacion_final_paso8.py) uses 127 nonempty subsets with fixed alternating signs and 28 single-control edits per city. Across nine cities and three horizons this gives 3,429 subset paths and 756 individual paths. Counting their monthly rows gives $(127+28)\times9\times(4+5+6)=20{,}925$. The checks cover selected perturbations and establish [implementation consistency](VALIDATION.md).
