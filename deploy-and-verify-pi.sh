#!/usr/bin/env bash
# Deploy to the Pi, print remote diagnostics, then verify HTTP endpoints.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

MAX_ATTEMPTS="${MAX_ATTEMPTS:-4}"
USER_NAME="${USER_NAME:-dorpi}"
HOST="${HOST:-192.168.0.216}"
PORT="${PORT:-5000}"
attempt=1

check_http_endpoints() {
  local base_url="http://${HOST}:${PORT}"
  local ok=1

  echo "Checking ${base_url}/health"
  if ! HEALTH_BODY="$(curl -fsS --max-time 8 "${base_url}/health")"; then
    echo "Health endpoint request failed" >&2
    return 1
  fi
  echo "$HEALTH_BODY"
  if ! echo "$HEALTH_BODY" | grep -Eq '"status"[[:space:]]*:[[:space:]]*"ok"'; then
    echo "Health endpoint did not report status=ok" >&2
    ok=0
  fi

  echo "Checking ${base_url}/ready"
  curl -fsS --max-time 8 "${base_url}/ready" >/dev/null || true

  echo "Checking ${base_url}/api/v1/config"
  if ! curl -fsS --max-time 8 "${base_url}/api/v1/config" >/dev/null; then
    echo "Optional v1 config check failed (legacy /api/config may still work)" >&2
  fi

  echo "Checking ${base_url}/video_feed headers (HEAD)"
  # Prefer HEAD; fall back to a short GET if the server only implements GET.
  if ! FEED_HEADERS="$(curl -sS -I --max-time 8 "${base_url}/video_feed")"; then
    echo "HEAD failed, trying GET (first response line + headers only)" >&2
    if ! FEED_HEADERS="$(curl -sS -D - -o /dev/null --max-time 8 "${base_url}/video_feed" | head -40)"; then
      echo "Failed to fetch /video_feed headers" >&2
      return 1
    fi
  fi
  echo "$FEED_HEADERS"
  echo "$FEED_HEADERS" | grep -Eqi '^cache-control:.*no-store' || ok=0
  echo "$FEED_HEADERS" | grep -Eqi '^x-accel-buffering:[[:space:]]*no' || ok=0

  if [ "$ok" -eq 1 ]; then
    echo "HTTP_CHECK=PASS"
    return 0
  fi

  echo "HTTP_CHECK=FAIL" >&2
  return 1
}

while [ "$attempt" -le "$MAX_ATTEMPTS" ]; do
  printf '\n\033[1m--- Attempt %s / %s ---\033[0m\n' "$attempt" "$MAX_ATTEMPTS"
  ./deploy-to-pi.sh
  if OUT=$(./debug-remote-pi.sh 2>&1); then
    :
  else
    echo "$OUT"
    echo "debug-remote-pi.sh exited non-zero" >&2
  fi
  echo "$OUT"
  if check_http_endpoints; then
    printf '\n\033[1mSUCCESS: verification passed.\033[0m\n'
    exit 0
  fi
  attempt=$((attempt + 1))
  sleep 3
done

printf '\n\033[1mFAILED: no RESULT=PASS after %s attempts.\033[0m\n' "$MAX_ATTEMPTS" >&2
exit 1
