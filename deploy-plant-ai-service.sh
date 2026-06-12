#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

step "Deploying Lenovo Plant AI API/UI service"
require_cmd docker
require_env CAMERA_SERVICE_URL
compose_up_service "docker-compose.lenovo.yml" "plant-ai-service"
compose_ps_service "docker-compose.lenovo.yml" "plant-ai-service"

step "Plant AI service deployed"
echo "Check endpoints:"
echo "  - http://<LENOVO_HOST>:5000/health"
echo "  - http://<LENOVO_HOST>:5000/api/plant-ai/config"
