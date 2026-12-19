# PB17 | Synthetic pilot | 2026-12-17 UTC

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

**Local and remote checks complete.** See the [Render Free results](render-results.md) for deployment details and test boundaries. Production Sites v14 is outside this test.

## Isolation and startup

[FastAPI](../../integration/render_pilot.py) generates the seeded nine-city workbook in a temporary directory, calls the original reader with that explicit path, removes the workbook, then runs the Stage 8 initialization sequence. It accepts only 243 fixed cases. There is no input path, upload or private API import. The original statistical files are unchanged.

GET /health reports readiness and synthetic mode. POST /simulate/0 through /simulate/242 require a Bearer credential and an empty body. The response contains only the synthetic flag and counts of months and indicators. Schema endpoints are disabled. Use a new 64-character random hexadecimal token kept solely in the service environment and an authorized operator's password manager. Never paste it into chat, Git, command arguments or a browser URL.

## Windows reproduction

From the project root with the dependencies from requirements-api.txt installed in a Python 3.14.10 virtual environment, run the [checker](../../integration/check_pilot.py).

```powershell
.\.venv\Scripts\python.exe -B -m integration.check_pilot
```

Fresh isolated directories contain only the test and engine modules. A random credential exists for each local run. A Windows venv launcher reading was discarded. Measurements below use the actual Uvicorn PID, one worker and one OpenBLAS thread.

| Run | Process to health (s) | Peak working set (MB) | HTTP median (ms) | p95 (ms) | Max (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 3.122 | 71.66 | 2.572 | 5.442 | 9.735 |
| 2 | 4.130 | 71.72 | 2.549 | 4.138 | 6.403 |
| 3 | 3.139 | 71.18 | 2.389 | 3.862 | 5.029 |

All 729 sequential simulations passed the response shape checks. Each run rejected startup without a token. Missing credentials, a wrong token and the wrong authorization scheme returned 401. Browser Origin returned 403 with valid credentials. An unknown case and a nonempty body returned 400. Errors did not echo the credential. Local timings exclude TLS and WAN traffic. The pilot returns less data than the full local API.

The peak represents 14% of the [512 MB Free allocation](https://render.com/docs/compute-plans). Windows working set differs from Linux container memory. Neither 0.1 CPU nor the platform wake cycle was emulated. See the [previous feasibility study](render-free.md).

## Approval and deployment checklist

1. The owner authorized publication of the reviewed pilot code and documentation only. Verify the selected Git revision contains no workbooks, private files or credentials. Keep the current production frontend disconnected.
2. The owner signs in or registers at [Render](https://dashboard.render.com/), handles verification and terms, and chooses a free workspace. Stop on billing prompts. Under [New > Web Service](https://render.com/docs/web-services), authorize GitHub access only to the calculator repository if needed.
3. Choose a separate Python web service, the approved branch, repository root, Free instance and automatic deployment off. Set PYTHON_VERSION to 3.14.10. Set PILOT_TOKEN privately. Set the health check path to /health. Build with `python -m pip install -r requirements-api.txt`. Start with `sh integration/start_pilot.sh` using the [single-worker launcher](../../integration/start_pilot.sh). Review pricing and obtain explicit approval before creating the service.
4. Record the deployment revision and startup time. Verify its assigned hostname in the dashboard. Run the checker from a trusted interactive terminal with `--host YOUR-SERVICE.onrender.com`. Enter the pilot credential only at the hidden prompt. The checker sends HTTPS requests to that host without redirects. Compare peak memory and CPU in Render Metrics against the free quota. Confirm 729 cases across three runs and the expected rejection codes. Do not send private fixtures.
5. After [15 minutes of inactivity](https://render.com/docs/free), confirm suspension in the dashboard and repeat the check without prewarming. Record first health latency separately from warm requests. If the platform returns an intermediate page, record status and time until the first valid health response. Check for throttling, restarts and memory exhaustion. Stop the pilot and revoke the credential after testing with owner approval.

No performance target, production release or authorization to process restricted inputs is implied.
