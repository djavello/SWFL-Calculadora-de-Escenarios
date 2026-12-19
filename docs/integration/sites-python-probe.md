# PB17 | Sites server compatibility | 2026-12-17 UTC

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

The current Sites workflow does not accept a standalone Python ASGI entry point. A remote Python runtime was never reached. The production project reported Cloudflare, version 14 and the same update timestamp before and after the experiment. No deployment or registration occurred.

## Reproduction

Use the local environment from [PB18](local-service.md), Node 24.24.0 and the Sites 1.1.7 plugin. From the repository root run the [probe](../../integration/probe_sites.py) with the absolute paths to Node and the plugin helper.

```text
python -B -m integration.probe_sites NODE_EXECUTABLE PLUGIN_ROOT/skills/sites/scripts/prepare-site-build.cjs
```

Temporary directories contain only the three original engine modules, synthetic test code and build controls. The generator uses seed 17, one fictional city and 34 artificial months. The conservative engine used in Stage 8 receives the synthetic history directly. This bypasses workbook ingestion, forecasting and calibration of the future extension. No test uses the private workbook.

| Experiment | Observed result | Interpretation |
| --- | --- | --- |
| FastAPI and Uvicorn on loopback | Two HTTP 200 responses, four months and 14 indicators each. Both inventory edits verified inside the handler. | Real local server execution without a browser. |
| Sites server build with index.py only as entry | Exit 1, Missing dist/server/index.js | Build rejected before hosting. |
| Same files plus JavaScript fetch handler | Exit 0, worker | Accepted for packaging. Python copied alongside JavaScript. No Python execution established. |
| Static mode plus index.html | Exit 0, static | Python copied into static output. Never use this for private files. |

The helper selects the entry point at lines 103-107. No browser ran Python. Browser WebAssembly would execute on visitors' devices. [Cloudflare Python Workers](https://developers.cloudflare.com/workers/languages/python/how-python-workers-work/) use server-side Pyodide with separate deployment tooling. This experiment does not rule out custom WebAssembly bundles or establish their compatibility with Sites.

## Simplest remote candidate

Keep the current URL and consider a future Sites Worker calling a [Render FastAPI web service](https://render.com/docs/deploy-fastapi) over HTTPS. [Free web services](https://render.com/docs/free) share 750 hours per workspace per month and sleep after 15 inactive minutes. The endpoint is public at the network level. The current loopback adapter cannot be deployed unchanged.

Require authenticated server-to-server calls, reject anonymous requests, limit requests and return only approved outputs. Keep credentials in server secrets. Never serve a static data directory. [Render secret files](https://render.com/docs/configure-environment-variables#secret-files) support up to 1 MB combined plaintext. A future authorized deployment could decode a base64 secret into memory and verify its digest before loading. Base64 is encoding, not encryption. No data transfer is authorized here. Keep the workbook local if third-party processing is prohibited.

See the [local benchmark](render-free.md) for startup time, memory and warm latency. Hosted access controls remain untested. No remote performance or cost guarantee follows from local checks.
