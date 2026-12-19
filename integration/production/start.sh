#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1
exec python -B -m uvicorn integration.production.api:app --host 0.0.0.0 --port "${PORT:?Missing Render port}" --workers 1 --no-access-log --no-proxy-headers
