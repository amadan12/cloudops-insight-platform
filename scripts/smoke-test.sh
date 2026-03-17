#!/usr/bin/env bash
set -euo pipefail

BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"
FRONTEND_URL="${FRONTEND_URL:-http://localhost:3000}"

echo "Checking backend health..."
curl -fsS "${BACKEND_URL}/health"

echo "Creating job..."
curl -fsS -X POST "${BACKEND_URL}/jobs" \
  -H "Content-Type: application/json" \
  -d '{"name":"smoke-test-job"}'

echo "Checking frontend..."
curl -fsS "${FRONTEND_URL}" >/dev/null

echo "Smoke tests passed."