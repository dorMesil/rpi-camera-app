#!/usr/bin/env bash
# HTTP smoke checks for split deployment. Set env vars or use defaults below.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

PI_URL="${PI_URL:-http://192.168.0.216:5000}"
GATEWAY_URL="${GATEWAY_URL:-http://192.168.0.185:8080}"
INTERNAL_TOKEN="${INTERNAL_API_TOKEN:-}"

step() { printf "\n==> %s\n" "$1"; }

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

step "Pi camera: GET ${PI_URL}/health"
code="$(curl -sS -o /tmp/pi-health.json -w '%{http_code}' --max-time 10 "${PI_URL}/health" || echo 000)"
[ "$code" = "200" ] || [ "$code" = "503" ] || fail "Pi /health unexpected HTTP ${code}"
echo "HTTP ${code}"

step "Pi camera: POST ${PI_URL}/internal/snapshot"
if [ -n "$INTERNAL_TOKEN" ]; then
  code="$(curl -sS -o /tmp/pi-snap.bin -w '%{http_code}' --max-time 15 -X POST \
    -H "Authorization: Bearer ${INTERNAL_TOKEN}" \
    "${PI_URL}/internal/snapshot" || echo 000)"
else
  code="$(curl -sS -o /tmp/pi-snap.bin -w '%{http_code}' --max-time 15 -X POST \
    "${PI_URL}/internal/snapshot" || echo 000)"
fi
if [ -n "$INTERNAL_TOKEN" ]; then
  [ "$code" = "200" ] || [ "$code" = "503" ] || fail "Pi snapshot unexpected HTTP ${code} (check camera and INTERNAL_API_TOKEN)"
else
  [ "$code" = "200" ] || [ "$code" = "503" ] || fail "Pi snapshot unexpected HTTP ${code}"
fi
echo "HTTP ${code}"

step "Gateway: GET ${GATEWAY_URL}/health"
code="$(curl -sS -o /tmp/gw-health.json -w '%{http_code}' --max-time 10 "${GATEWAY_URL}/health" || echo 000)"
[ "$code" = "200" ] || fail "Gateway /health expected 200, got ${code}"

step "Gateway: GET ${GATEWAY_URL}/api/plant-ai/config"
code="$(curl -sS -o /tmp/pa-cfg.json -w '%{http_code}' --max-time 10 "${GATEWAY_URL}/api/plant-ai/config" || echo 000)"
[ "$code" = "200" ] || fail "Gateway plant-ai config expected 200, got ${code}"

step "Gateway: GET ${GATEWAY_URL}/api/system/status"
code="$(curl -sS -o /tmp/sys-status.json -w '%{http_code}' --max-time 15 "${GATEWAY_URL}/api/system/status" || echo 000)"
[ "$code" = "200" ] || [ "$code" = "503" ] || fail "Gateway /api/system/status unexpected HTTP ${code}"

step "Gateway: HEAD ${GATEWAY_URL}/video_feed"
code="$(curl -sS -o /dev/null -w '%{http_code}' --max-time 10 -I "${GATEWAY_URL}/video_feed" || echo 000)"
[ "$code" = "200" ] || fail "Gateway /video_feed HEAD expected 200, got ${code}"

if [ "${VERIFY_PLANT_AI_RUN:-0}" = "1" ]; then
  step "Gateway: POST ${GATEWAY_URL}/api/plant-ai/run (E2E: snapshot from Pi + Ollama vision)"
  # Ollama can take several minutes on first run or large models; adjust if needed.
  run_max="${VERIFY_PLANT_AI_RUN_TIMEOUT_SECONDS:-400}"
  auth_hdr=()
  if [ -n "${API_TOKEN:-}" ]; then
    auth_hdr=(-H "Authorization: Bearer ${API_TOKEN}")
  fi
  code="$(curl -sS -o /tmp/pa-run.json -w '%{http_code}' --max-time "${run_max}" -X POST \
    "${auth_hdr[@]}" \
    "${GATEWAY_URL}/api/plant-ai/run" || echo 000)"
  [ "$code" = "200" ] || fail "Plant AI run expected HTTP 200, got ${code} (see /tmp/pa-run.json)"
  if ! python3 - <<'PY'
import json, sys
try:
    d = json.load(open("/tmp/pa-run.json"))
except Exception as e:
    print("invalid JSON from run response:", e, file=sys.stderr)
    sys.exit(1)
if d.get("status") != "success":
    print("run status:", d.get("status"), "error:", d.get("error"), file=sys.stderr)
    sys.exit(1)
PY
  then
    fail "Plant AI run did not return status=success (body in /tmp/pa-run.json)"
  fi
  echo "E2E plant-ai run: success"
fi

step "All checks passed"
echo "SPLIT_STACK_VERIFY=PASS"
