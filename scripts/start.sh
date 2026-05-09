#!/bin/sh
set -eu

export SECRET_KEY="${SECRET_KEY:-warehouse-platform-local-secret-change-in-production}"

echo "Starting warehouse backend on port 8000"
cd /app/backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

echo "Starting warehouse frontend on port 3000"
nginx -g "daemon off;" &
NGINX_PID=$!

echo "Warehouse platform is available at http://localhost:3000"

trap 'kill "$BACKEND_PID" "$NGINX_PID" 2>/dev/null || true; wait' INT TERM
while kill -0 "$BACKEND_PID" 2>/dev/null && kill -0 "$NGINX_PID" 2>/dev/null; do
    sleep 1
done

STATUS=0
wait "$BACKEND_PID" 2>/dev/null || STATUS=$?
wait "$NGINX_PID" 2>/dev/null || STATUS=$?
exit "$STATUS"
