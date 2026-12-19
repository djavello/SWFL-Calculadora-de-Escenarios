# PB04 | Private Sites Worker to Render Free | 2026-12-17 UTC

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

**PB04 completed for the private synthetic path.** The owner-only Sites v1 Worker at source 557ccb735062bb33e88847bf990e1d5c5ac3ea5e called the [Render pilot](render-results.md) at eae45ac. Public Sites v14 stayed independent.

## Authenticated run

The pilot credential was rotated without exporting the previous value. The first configuration returned 401 on the positive control and the run stopped. After verifying the new credential fingerprint in the administrative form, Render applied the updated environment to the same build. Sites runtime revision 2 marked the binding secret and returned a null value on readback. The delivered HTML contained no pilot credential or direct Render URL.

A client with private Sites access sent sequential POST requests through the deployed Worker. The Worker alone added Render authorization. All [243 unique cases](pb04-timings.md) from 0 to 242 returned HTTP 200 from Render and Sites. Each horizon had 81 cases. The Worker verified synthetic mode, expected month count and 14 indicators. The client checked the allowed response fields, status, success message and month count. Omission controls for cases 0 and 242 returned upstream 401 before and after the run (141 and 100 ms respectively).

| Round trip | Minimum ms | Median ms | p95 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: |
| Worker to Render | 93 | 109 | 139 | 398 |
| Client to Sites including Render | 133 | 179 | 263 | 593 |

The nearest-rank p95 is observation 231 of 243 in ascending order. Timings exclude the negative controls and earlier setup failures.

### Execution evidence

The [case generator](../../integration/benchmark_render.py) covers nine synthetic cities, three horizons and nine edit patterns. For example, case 0 selects Test0, four months and no edits. The [deployed handler](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/blob/eae45acf60349a09b4c38c3cc32ce12a6908f27c/integration/render_pilot.py#L62-L72) calls the conservative engine and aligns the returned rows before reporting their dimensions. Case 0 returned four months and 14 fields. Across all cases the returned lengths totaled 1,215 months. The handler uses no-store and exposes only dimensions and a synthetic flag. The evidence combines the deployed code path and live responses. No numerical series were returned, so numerical parity and production dashboard integration remain outside this result. [PB05](pb05-parity.md) subsequently compared synthetic values through a temporary route. The automated client exercised the live Worker routes directly, without a signed-in browser interaction test.

## Earlier connectivity and cold wake checks

The browser encountered the private sign-in gate. A test client with Sites access exercised the deployed Worker directly. The Worker accepts same-origin POST requests with a test header, a fixed mode and a case ID from 0 through 242. It constructs a new outbound request to the fixed Render endpoint, disables redirect following and returns only selected status and timing information. The omission test deliberately sends no Render authorization header.

| Synthetic case | State | Render HTTP | Worker to Render and back | Client to Sites and back |
| --- | --- | ---: | ---: | ---: |
| 0 | After suspension | 401 | 27,226 ms | 28,014 ms |
| 121 | Warm | 401 | 146 ms | 421 ms |
| 242 | Warm | 401 | 142 ms | 530 ms |

Render logged shutdown at 19:42:27 UTC, launcher startup at 20:50:23 and application readiness at 20:50:38. The outer HTTP 200 acknowledged the expected denial. These measurements cover rejected requests only. No simulation ran on Render in this experiment. Two warm samples cannot establish typical simulation latency.

## Credential boundary and remaining work

Sites supports secret runtime bindings with redacted readback. The private deployment had no pilot secret. The authenticated route returned HTTP 503 for case 0 before contacting Render (619 ms client elapsed). The available provisioning path did not establish a direct server-only transfer of the existing credential. No credential was added to client code, static assets or GitHub.

An isolated local test replaced outbound fetch with a stub and used a disposable random value. All 243 synthetic IDs passed simulated success and denial branches. Missing configuration, cross-origin requests and out-of-range IDs were blocked. The HTML check found no credential, authorization header or direct Render URL. These are local contract checks only.
