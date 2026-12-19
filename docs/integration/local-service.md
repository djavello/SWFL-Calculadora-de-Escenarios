# Stage 9.2.3 · Local Python service

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

## PB16 · Public site remediation

Sites recorded v14 on 2026-12-17 at 05:57:01 UTC (00:57:01 EST). Source revision `1d7506514496b9c49fd52b0da45c8cd01cfdd0da` removes one unused data asset from the [v13 checkpoint](stage-9-2.md). Only index.html and scenario-model.js remain in the static directory. Both matched the previous source after line-ending normalization. Keep the full v13 backup private and never republish it as a rollback.

Anonymous requests to the former location, including a cache hit and fresh query variants, returned HTTP 200 with the HTML fallback instead of the dataset. Check the body and content type on subsequent releases. This cannot revoke copies previously downloaded by others.

The [original URL](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/) retained its dashboard layout. Browser checks covered Cape Coral and Fort Myers, all three horizons, seven sliders, the trend selector, an inventory edit and reset. The public demonstration remains independent of Python.

## PB18 · Reproduce the local check

Use a trusted single-user machine with Python 3.14 and the authorized monthly v3 workbook at the SOURCE path in [Stage 6](../../swfl_simulador_etapa6.py). Startup checks its SHA-256 against E01. A clean public checkout alone cannot run simulations.

From the repository root on Windows run the following commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt
.\.venv\Scripts\python.exe -B -m integration.verify_api
.\.venv\Scripts\python.exe -B -m integration.local_api
```

The [adapter](../../integration/local_api.py) listens on 127.0.0.1 port 8000 until Ctrl+C. GET /health reports readiness. POST /scenario takes a JSON object with a city name without the state suffix, an integer horizon of 4, 5 or 6 and optional edits keyed by [control name](../../integration/indicator_contract.py). Supply positive absolute values and whole home counts. Omitted edits preserve the baseline. Each month includes city, month, baseline and scenario with 14 fields per series.

The adapter uses the original calibration, six-month extension, October 2026 training cutoff and conservative engine. November 2026 is the first scenario month. No public frontend calls this service. Responses are private. Keep them out of logs and version control. Browser Origin headers are rejected. Loopback does not authenticate other local processes. Do not proxy, tunnel or expose this service.

The [HTTP check](../../integration/verify_api.py) starts and stops an ephemeral server. Direct engine calls and HTTP responses matched exactly for nine cities × three horizons × nine edit patterns (baseline, seven single edits and all seven together). All 243 paths, 1,215 monthly rows and 34,020 numeric values matched. Eight invalid requests, foreign host and origin headers and the disabled schema route were checked. These tests establish local transport fidelity only. Synthetic resource benchmarks, distribution rights review and live browser parity remain open.
