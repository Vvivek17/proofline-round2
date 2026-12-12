#!/usr/bin/env bash
# Local launcher for development (two processes, hot reload).
# For a single-process production build use:  bash scripts/production.sh
set -euo pipefail
cd "$(dirname "$0")"

API_PORT="${API_PORT:-8000}"
WEB_PORT="${WEB_PORT:-3000}"

for port in "$API_PORT" "$WEB_PORT"; do
  if command -v ss >/dev/null && ss -ltn 2>/dev/null | grep -q ":$port "; then
    echo "Port $port is already in use — stop it first." >&2
    exit 1
  fi
done

mkdir -p /tmp
python -m uvicorn backend.main:app --host 0.0.0.0 --port "$API_PORT" > /tmp/proofline-api.log 2>&1 &
API_PID=$!
trap 'kill $API_PID 2>/dev/null || true' EXIT

for _ in $(seq 1 60); do
  if curl -fsS "http://127.0.0.1:$API_PORT/api/health" >/dev/null 2>&1; then break; fi
  sleep 0.5
done

cd frontend
API_INTERNAL_URL="http://127.0.0.1:$API_PORT" npm run dev -- --port "$WEB_PORT"
