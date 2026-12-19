# PB05 | Synthetic numerical comparison | 2026-12-17 UTC

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

**All 34,020 values agreed at the mapped display precision.** Before rounding, 34,014 were numerically equal and six differed by one unit in the last place (ULP). Exact numerical identity did not hold. This finding applies only to the synthetic pilot.

## Evidence and controls

- Render ran [eae45ac](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/commit/eae45acf60349a09b4c38c3cc32ce12a6908f27c) with one worker. The local comparison used the same Python sources at 9eef3d2. No Python files differed between these revisions. Both used one OpenBLAS thread.
- The private Sites Worker revision 537144e9502dab4a333edbbdeb93ea58a91acc47 forwarded authenticated requests to a temporary FastAPI route. It returned the original JSON text to the private test client without reformatting numbers. No full results were displayed on the dashboard. Anonymous requests to both services returned 401. A missing or incorrect test header was blocked by the Worker (403 observed with an incorrect header).
- Each process independently generated the [seed 17 fixture and ordered cases](../../integration/benchmark_render.py). The SHA-256 digest of the parsed history matched on every response. The digest covers sorted-key Python JSON of city, month and numeric arrays, before calibration. It was `2545c3569852f157e51599457a0d596ad46e5caa34dd0e8ebcc48b704d142f5d`. No source or reconstructed market workbook was used.
- Both engines executed calibration, six-month extension and the conservative simulator with the October 2026 cutoff. For each ID, the client verified the city, horizon, November 2026 start and indexed edits. It then matched the local simulator's raw base and scenario dictionaries to the remote monthly records by city, month, series and [indicator mapping](../../integration/indicator_contract.py). It required all 14 fields and finite numbers. Three local perturbation checks each detected a deliberately changed value.
- Two complete passes ran at 21:20:40–21:21:29 and 21:21:54–21:22:45 UTC. Counts below are per pass. Both produced identical counts and maxima. The second pass recorded individual coordinates.

## Numerical results

Nine synthetic cities × three horizons × nine edit patterns produced 243 scenarios. The 81 cases per horizon yielded 1,215 monthly records. Every record supplied 14 baseline and 14 modified values.

| Series | Compared | Equal before rounding | Different | Maximum absolute error | Maximum relative error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 17,010 | 17,010 | 0 | 0 | 0 |
| Modified | 17,010 | 17,004 | 6 | 1.4551915228366852e-11 USD | 1.3563176166787957e-16 |
| Total | 34,020 | 34,014 | 6 | 1.4551915228366852e-11 USD | 1.3563176166787957e-16 |

Absolute error is |remote − local|. Relative error divides by |local| and is dimensionless. Two zeros give zero error. A nonzero result against a zero reference would give infinite relative error. Exact comparison used no tolerance. The separate display check used Python round with the decimal count in the field contract, without assuming any browser formatting behavior.

All six differences affected the modified median sale price for Test5 under the single asking-price edit. Each remote value exceeded its local counterpart by exactly one binary64 ULP at that magnitude. The underlying cause was not isolated.

| Case ID | Horizon | Months with a difference |
| ---: | ---: | --- |
| 142 | 4 | February 2027 |
| 151 | 5 | February and March 2027 |
| 160 | 6 | February, March and April 2027 |

## Closure

The temporary data route was withdrawn. The private Worker returned 404 on that path after rollback. Render resumed its original summary launcher and the restored Worker verified case 142 through the normal summary route. The production calculator remained on v14. This test does not validate production UI parity, real data or predictive accuracy.
