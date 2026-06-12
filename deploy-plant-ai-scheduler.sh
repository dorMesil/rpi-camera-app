#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

step "Deploying Lenovo Plant AI scheduler worker"
require_cmd docker
require_env CAMERA_SERVICE_URL
compose_up_service "docker-compose.lenovo.yml" "plant-ai-scheduler"
compose_ps_service "docker-compose.lenovo.yml" "plant-ai-scheduler"

step "Scheduler service deployed"
echo "Scheduler lock path can be controlled with SCHEDULER_LOCK_PATH."
