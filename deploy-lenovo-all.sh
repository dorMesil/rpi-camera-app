#!/usr/bin/env bash
# Bring up the full Lenovo stack in dependency order (Ollama → Plant AI → scheduler → gateway).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

require_cmd docker
require_env CAMERA_SERVICE_URL
require_env CAMERA_UPSTREAM

./deploy-ollama-service.sh
./deploy-plant-ai-service.sh
./deploy-plant-ai-scheduler.sh
./deploy-gateway-service.sh

step "Lenovo stack is up"
echo "Open UI via gateway: http://<LENOVO_HOST>:8080"
echo "Smoke: PI_URL=... GATEWAY_URL=... ./verify-split-stack.sh"
echo "Full E2E (snapshot + Ollama): VERIFY_PLANT_AI_RUN=1 PI_URL=... GATEWAY_URL=... ./verify-split-stack.sh"
