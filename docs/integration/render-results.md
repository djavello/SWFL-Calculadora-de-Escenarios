# PB17 | Render Free results | 2026-12-17 UTC

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

Render served [eae45ac](https://github.com/djavello/SWFL-Calculadora-de-Escenarios/commit/eae45acf60349a09b4c38c3cc32ce12a6908f27c) on the Free Python web service swfl-scenario-pilot in Oregon. The build checked the full Git SHA before installing requirements-api.txt. Automatic deployments were disabled. The [launcher](../../integration/start_pilot.sh) used one Uvicorn worker. Sites v14 remained separate. Only synthetic cases were exercised.

## Remote HTTPS tests

The [checker](../../integration/check_pilot.py) ran cases 0–242 sequentially on an HTTPS connection after health and rejection checks. Values include internet transit and server processing. They exclude JSON decoding. All 729 authorized responses matched the expected synthetic flag, horizon and indicator count. These tests assess transport and access control. No market values were returned or compared.

| Run | End UTC | Median ms | p95 ms | Maximum ms |
| --- | --- | ---: | ---: | ---: |
| 1 | 19:01:46 | 140.019 | 209.183 | 478.914 |
| 2 | 19:02:20 | 125.372 | 185.533 | 426.959 |
| 3 after wake | 19:19:44 | 113.407 | 161.368 | 423.108 |

All 18 rejection checks passed. Each round returned 401 for missing, invalid and wrong-scheme credentials, 403 for a browser Origin with valid authentication and 400 for an invalid case and a nonempty body. Responses specified no-store. GET /health intentionally requires no authentication.

## Cold wake

The client paused for 990 seconds after run 2. Render logs recorded shutdown at 19:17:20 UTC. A fresh HTTPS GET /health at 19:18:50.852 UTC triggered a new process. The launcher ran at 19:18:54, Uvicorn started at 19:19:06 and initialization completed at 19:19:08 UTC. The first valid response took **22.547 seconds**. The next fresh connection returned health in **0.186 seconds**. This single wake observation includes network and platform startup. It is independent of the three warm POST distributions.

## Process memory

The Free dashboard restricted application memory charts to paid compute. No upgrade was made. An initial shell sampler yielded no usable measurement. A separate run of the same commit used a temporary Python launch command with one worker, one OpenBLAS thread and a sampling thread. It logged only the Linux process high-water mark from resource.getrusage(resource.RUSAGE_SELF).ru_maxrss every 15 seconds.

The samples at 19:25:00, 19:25:15, 19:25:30 and 19:25:45 UTC each reported **84,992 KiB (83 MiB)**. This is a cumulative peak for the Python process including instrumentation. It does not measure total container memory or instantaneous usage. The additional 243-case series (19:25:09–19:25:42 UTC) passed six rejection checks and all simulations. Median, p95 and maximum HTTPS latency were 115.608, 184.540 and 402.602 ms. These results are separate from the three primary runs. The original launcher was restored.

## Decision

The Free instance supported this sequential synthetic workload. A future client would need a visible wake-up state and a timeout that accommodates cold starts. Concurrent load, full payloads, real-data authorization and integration with the dashboard remain outside the evidence. The public health route can wake the service. Keep the simulation credential server-side and review data rights before any change of scope.
