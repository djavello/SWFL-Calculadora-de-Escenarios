# Statistical reliability audit · Closed

> Audit closed. The [v16 baseline comparison](integration/release-v16.md#evidence-and-limits) concerns time projections. The approved response policy remains unchanged.

The analyst approved retaining the original scenario engine and the unchanged v3 reconstruction. The calculator compares a hypothetical baseline with a multivariate simulation under selected inputs for the same month. Its remaining estimates reflect historical associations. A joint increase in price and sales cannot establish that raising prices causes more sales. Neither series guarantees a future outcome.

## What the calculator measures

Nine cities × seven editable controls × fourteen outputs give 882 cases. For each city and single control, the entered value is fixed at intervention, twelve other outputs receive statistical responses and months of supply follows a mathematical identity. The identity scales baseline supply by the inventory ratio and the inverse ratio of trailing three-month sales. Statistical gains depend on the full set of fixed controls. A coefficient describes the response of the algorithm, not an identified economic elasticity.

The [offline protocol](../validation/reliability/run.py) checks all 127 nonempty control subsets. Across 3,078 edited trajectories all 9,450 explicit values were preserved at intervention. This verifies input handling. It cannot establish the accuracy of the other outputs.

## Six policies compared

All policies used the same evaluation targets. Only the original policy runs in the calculator. The alternatives are isolated in the offline audit.

| Policy | Treatment of statistical responses | Normalized MAE | Normalized RMSE |
| --- | --- | ---: | ---: |
| Original | Refit the original conditional response at each cutoff | **10.1515** | 18.1613 |
| Ridge | Increase conditional regularization from 0.4 to 1.4 | 10.1561 | 18.1559 |
| Half strength | Multiply free responses by 0.5 before clipping | 10.1572 | 18.1531 |
| Sign filter | Suppress contributions without matching local signs in both training halves | 10.1537 | 18.1539 |
| Neutral | Set free statistical shifts to zero and retain explicit inputs and identities | 10.1674 | **18.1495** |
| Adaptive | Choose among the first five by prior resolved first-step MAE | 10.1716 | 18.1753 |

Lower scores are better. Divide each error by the city's training median absolute rolling value for that indicator, floored at one, then scale by 100. Each eligible cell has equal weight, so combined scenarios contribute more cells. These scores are neither percentage errors against actual values nor independent trials.

Neutralization reduced RMSE by 0.065% and increased MAE by 0.156% relative to the original. No alternative improved both measures. The original had the lowest MAE. The small differences provide insufficient support for replacement or city-specific exceptions.

## Reproducible validation protocol

1. Use the complete v3 panel only for descriptive diagnostics and mechanical checks. Separate direct and partial correlations of monthly changes, conditioning on the remaining editable variables except the target. Measure incremental R² and sign stability by halves and rolling windows. Use Bartlett HAC estimates with three lags and sensitivity at one and six. Construct 95% intervals from 2,000 circular block resamples at each of three and six months. Apply Benjamini–Yekutieli at 5% across all 1,512 direct and partial tests together.
2. Reconstruct each training prefix separately from the rolling source. In memory, adapt fixed array dimensions to the available history. Choose smoothing penalties on forward windows 9–12 and flow methods on 14–16, then freeze them. Refit scales, covariance, bounds and supply factors inside each cutoff. Use two warm-up origins before scoring nine monthly origins from August 2025 through April 2026, with outcomes through October 2026.
3. Reveal only the designated contemporaneous controls to each conditional simulation. Compare eligible responses against rolling targets over six months, with 584,658 scored cells per policy. Evaluate individual links at months four through six to avoid overlap with the intervention window. Compare paired errors across origins and check sensitivity to dropping each origin.
4. Keep every entered value and mathematical identity intact. Screen links for adjusted significance, matching model sign, stability in both halves and at least 75% of rolling windows, both block intervals excluding zero and at least one percentage point of incremental R². Require at least 2% improvement on both errors versus neutral and a lower MAE in at least seven of nine origins. Of 756 links, 30 partial tests survived multiplicity correction, 25 passed the combined descriptive screen and two also passed the initial utility test. Neither retained the required improvement after omitting each origin in turn.
5. Apply one replacement rule across cities. Require at least 2% improvement in both errors over both original and neutral for individual and combined edits, no deterioration above 2% by city or control family, and support from paired block intervals and leave-one-origin-out checks. These thresholds were defined during the audit and are exploratory. They trigger no automatic changes.

## Limits of interpretation

The reconstructed 34 months yield 33 monthly changes per city. Overlapping three-month windows, correlated controls and shared coefficients limit effective sample size. Local partial signs differed from the shared model in 249 cases. Median incremental R² was 1.79 percentage points. An inconclusive link may still exist.

The historical export lacks archived publication vintages, so revisions cannot be ruled out. Rolling reconstructions approximate medians with volume weights. The prefix exercise evaluates the procedure, not an exact replay of the full v3 workbook. Original weights reflect prior development. Nine overlapping origins and comparisons among several policies limit precision. Conditional prediction against observed aggregates cannot validate hypothetical causal interventions.

## Local execution only

From the repository root, use a private environment with the two authorized workbooks matching the fingerprints in [prefix.py](../validation/reliability/prefix.py). The recorded environment used Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1 and openpyxl 3.1.5. Keep assertions enabled.

```sh
python -B validation/reliability/run.py --verify-only
python -B validation/reliability/run.py
```

The first command checks existing private outputs and input integrity. The second regenerates the audit and replaces generated files in the ignored directory `outputs/reliability/`. Neither command is part of dashboard startup. Source workbooks, reconstructed records, detailed matrices, per-scenario results and private logs remain local. The published summary contains only aggregate diagnostics.
