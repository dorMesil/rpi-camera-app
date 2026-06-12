#!/usr/bin/env bash
# Run gateway UI + MJPEG stream checks via Playwright (Docker image; no local Node required).
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

export PLAYWRIGHT_BASE_URL="${PLAYWRIGHT_BASE_URL:-http://127.0.0.1:8080}"
IMAGE="${PLAYWRIGHT_DOCKER_IMAGE:-mcr.microsoft.com/playwright:v1.49.1-jammy}"

require_cmd docker
docker run --rm --network host \
  -v "${SCRIPT_DIR}/e2e:/e2e" \
  -w /e2e \
  -e "PLAYWRIGHT_BASE_URL=${PLAYWRIGHT_BASE_URL}" \
  "${IMAGE}" \
  bash -c "rm -rf test-results playwright-report 2>/dev/null || true; npm install && npx playwright test"
