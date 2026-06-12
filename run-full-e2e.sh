#!/usr/bin/env bash
# Full split-stack E2E: pull vision model into Ollama, then Playwright (Pi + Ollama + config + run + UI).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

export E2E_OLLAMA_MODEL="${E2E_OLLAMA_MODEL:-llava:7b}"
export PI_URL="${PI_URL:-${CAMERA_SERVICE_URL:-}}"
export PLAYWRIGHT_BASE_URL="${PLAYWRIGHT_BASE_URL:-http://127.0.0.1:8080}"
export OLLAMA_PUBLIC_URL="${OLLAMA_PUBLIC_URL:-http://127.0.0.1:11434}"
IMAGE="${PLAYWRIGHT_DOCKER_IMAGE:-mcr.microsoft.com/playwright:v1.49.1-jammy}"

require_cmd docker

if [[ -z "${PI_URL}" ]]; then
  echo "Set PI_URL or CAMERA_SERVICE_URL in .env (Pi base URL, e.g. http://192.168.0.216:5000)" >&2
  exit 1
fi

step "Pull vision model into Ollama container (plant-ollama): ${E2E_OLLAMA_MODEL}"
docker exec plant-ollama ollama pull "${E2E_OLLAMA_MODEL}"

step "Run Playwright full-stack + gateway UI specs"
docker run --rm --network host \
  -v "${SCRIPT_DIR}/e2e:/e2e" \
  -w /e2e \
  -e "PI_URL=${PI_URL}" \
  -e "CAMERA_SERVICE_URL=${CAMERA_SERVICE_URL:-}" \
  -e "OLLAMA_PUBLIC_URL=${OLLAMA_PUBLIC_URL}" \
  -e "PLAYWRIGHT_BASE_URL=${PLAYWRIGHT_BASE_URL}" \
  -e "E2E_OLLAMA_MODEL=${E2E_OLLAMA_MODEL}" \
  -e "INTERNAL_API_TOKEN=${INTERNAL_API_TOKEN:-}" \
  -e "API_TOKEN=${API_TOKEN:-}" \
  "${IMAGE}" \
  bash -c "rm -rf test-results playwright-report 2>/dev/null || true; npm install && npx playwright test tests/full-stack-flow.spec.ts tests/gateway-ui.spec.ts"

step "Full E2E finished OK"
