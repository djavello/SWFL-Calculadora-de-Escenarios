# Local dashboard release candidate

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

The candidate uses the private Stage 8 adapter and its existing v3 digest check. It does not deploy the dashboard, include the workbook or change the public calculator. Keep the server on loopback. A local browser is inside the data boundary. Loopback and same-origin checks do not authenticate other processes on the computer.

## Running locally

Use the project Python environment with requirements-api.txt and the authorized local input. From the repository root run `python -B -m integration.dashboard.server` and open [the local dashboard](http://127.0.0.1:39269/). Stop the server with Ctrl+C. The only browser data request is a same-origin POST to /scenario. There is no static workbook route, remote fallback or result cache.

## Display and interpretation

The seven controls set first-month values. The four KPI cards, fourteen comparisons and interpretations refer to the final returned month. The chart uses the monthly baseline and modified values directly. Ticks use the field's precision. Coincident formatted endpoints share one label. Otherwise labels are separated in a reserved margin. These adjustments affect only the display.

Interpretations are Spanish templates selected in the browser from paired final-month engine outputs. The number of edited inputs describes configuration. It does not determine the direction of a change. The fourteen signal tiles use the displayed precision. Qualitative descriptions retain the existing small-change thresholds for days and supply. They are scenario commentary, not independently estimated forecasts or causal findings.

## Verification

Run `python -B -m integration.verify_contract` and `python -B -m integration.verify_api`. With the candidate running, use a test environment with Playwright and installed Google Chrome and run `python -B -m integration.dashboard.verify`. Keep Python assertions enabled. The checks print counts without individual market values.

- Each suite covered 243 cases, 1,215 months and 34,020 values. The browser compared the two series across all fourteen fields directly with Python. All comparisons were exact, without rounding or tolerance.
- The browser exercised nine cities, three horizons and nine configurations per pair. These covered baseline, seven individual numeric edits and a combined slider edit. It checked the final-month signal values and direction classes and switched between all four tabs.
- For Cape Coral, 168 chart checks covered fourteen fields, three horizons, baseline and combined edits, and two Chrome viewport sizes (1366 × 768 and 1920 × 1200). Checks covered unique vertical labels, text bounds, collisions, path length and endpoint text. A separate visual check covered modified price and inventory.
- These tests establish local integration for the configurations exercised. They do not validate every possible input, viewport, narrative inference or remote deployment.

Public release requires owner approval. Remote use of real data remains pending authorization.
