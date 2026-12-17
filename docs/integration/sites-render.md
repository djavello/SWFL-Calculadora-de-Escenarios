# PB04 | Private Sites Worker to Render Free | 2026-12-17 UTC

**Partial verification.** The independent owner-only Sites deployment (v1, source 557ccb735062bb33e88847bf990e1d5c5ac3ea5e) reached the [synthetic Render service](render-results.md) over HTTPS. Authenticated execution through the Worker remains unverified. The public calculator stayed at v14 with its existing URL and calculation path.

## Live tests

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

Keep PB04 open until a secure administrative provisioning path is approved, the private Worker is redeployed with its secret binding and authenticated synthetic responses are verified. The direct PB17 results cannot establish Worker authentication. PB05 and public integration remain pending.
