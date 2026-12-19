# PB17 | Render Free feasibility | 2026-12-17 UTC

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

**Follow-up.** See the [remote measurements](render-results.md) for the subsequent approved pilot.

**Pre-deployment decision.** Local measurements support a synthetic pilot with one worker. Remote CPU performance, platform memory accounting, authentication and cold starts remain unverified. No account, deployment, production change or data transfer was made. See the [Sites build experiment](sites-python-probe.md).

## Reproduce on Windows x64

Use CPython 3.14.10 in a virtual environment at the repository root. No private input is required.

```powershell
python -m pip install -r requirements-api.txt
python -B -u -m integration.benchmark_render
```

The [benchmark](../../integration/benchmark_render.py) copies eight runtime modules from the project into temporary folders. It generates an XLSX from seed 17 with nine fictional cities, 34 months and 14 fields. Only the isolated child redirects the input and digest to its fixture. The original reader, calibration, six-month extension, conservative engine and FastAPI routes run unchanged. Production workbook checks remain intact.

Five fresh engine processes and five fresh single-worker servers used one OpenBLAS thread each. Each trial exercised 9 cities × 3 horizons × 9 edit patterns (baseline, seven individual edits and a combined edit). Each timing series contains 1,215 sequential simulations. HTTP reused one loopback connection after the health check. Timings include response transfer but exclude client JSON decoding. Direct calls include edit mapping and exclude serialization. Engine-only runs separately checked path lengths. This is a performance test, not a statistical accuracy study.

## Local observations

| Measure | Median | Range across five starts |
| --- | ---: | ---: |
| Engine initialization after imports, including XLSX read | 0.506 s | 0.459–0.855 s |
| Server initialization after imports | 0.609 s | 0.563–0.670 s |
| Process launch through successful health response | 2.615 s | 2.511–2.710 s |
| Engine-only peak working set | 45.45 MB | 44.66–45.62 MB |
| Server peak working set including engine | 73.92 MB | 73.58–74.22 MB |
| Mean CPU time per direct simulation within each run | 1.093 ms | 0.965–1.157 ms |

| Sequential latency | Median | p95 | Maximum |
| --- | ---: | ---: | ---: |
| Direct engine | 0.939 ms | 1.847 ms | 3.595 ms |
| FastAPI over loopback | 3.240 ms | 5.455 ms | 12.371 ms |

Peak working set comes from Windows GetProcessMemoryInfo before shutdown. Server memory includes Python, libraries and the engine. Do not add the two peaks. MB uses decimal units. Launch includes the test harness and local fixture setup inside the child. Fixture generation and package installation are excluded. OS file caches may persist. No public network, TLS, concurrent traffic or cloud CPU throttling was simulated.

## File budget

| Component | Observed size |
| --- | ---: |
| Six original scripts and two integration modules listed in MODULES | 62,026 bytes |
| requirements-api.txt | 79 bytes |
| First synthetic workbook | 34,104 bytes |
| Installed unconditional Python dependencies on Windows | 55.19 MB |

Dependency size sums unique installed files from package metadata, excluding bytecode, conditional requirements and the interpreter. It is an estimate, not a Linux image size. XLSX compression and checkout line endings can change file sizes. The benchmark and Sites probe are test-only files. No backup, repository history or dashboard assets are required by the service.

## Render constraints and privacy

- [Free web compute](https://render.com/docs/compute-plans) provides 0.1 CPU and 512 MB. The largest local server peak is about 14.5% of that nominal memory limit. Linux container overhead and throttling require measurement. [Python version selection](https://render.com/docs/python-version) supports pinning the tested interpreter.
- [Free service limits](https://render.com/docs/free) include 750 instance hours per workspace per month, ephemeral storage and sleep after 15 idle minutes. Waking can take about a minute. Check bandwidth and build quotas before provisioning. Free web services have a public network address.
- Start with generated fixtures only. Keep real inputs local until third-party processing and output distribution are authorized. For an authorized private workbook, [secret files](https://render.com/docs/configure-environment-variables#secret-files) accept 1 MB combined plaintext. Check 4 × ceil(bytes / 3) plus all other secret files before using base64. Encoding provides no confidentiality. Decode in memory, validate the digest, fail closed and never log rows or serve the file. An in-memory loader would require adapter work.
- Keep the loopback adapter local. A future deployment needs a separate authenticated entry point. Use TLS and a rotating server-only credential between a Sites Worker and FastAPI. Reject missing or invalid credentials before simulation. Keep secrets out of browser code, URLs and logs. Restrict allowed fields, rate-limit calls and prevent bulk extraction. A shared server credential alone does not authorize public release of results. Disable caching and suppress request bodies and sensitive errors.
- Before approval for real use, test denied access, credential rotation, cold starts, memory under concurrency and warm p95 on the actual plan using synthetic inputs. Never expose the current unrestricted scenario response publicly.
