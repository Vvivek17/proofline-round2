#!/usr/bin/env bash
# Build the static frontend and serve EVERYTHING (UI + API) from one process.
# This is exactly what the deployed service runs.
set -euo pipefail
cd "$(dirname "$0")/.."

PORT="${PORT:-8200}"
# Install only when dependencies are missing; re-running `npm ci` over an
# existing node_modules can fail with ENOTEMPTY on a busy filesystem.
if [ ! -d frontend/node_modules/next ]; then
  (cd frontend && npm ci --no-audit --no-fund)
fi
(cd frontend && NEXT_EXPORT=1 npm run build)
echo "UI bundled into frontend/out — starting single service on :$PORT"
exec python -m uvicorn backend.main:app --host 0.0.0.0 --port "$PORT"
