#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

step "Deploying Lenovo gateway service"
require_cmd docker
require_env CAMERA_UPSTREAM
compose_up_service "docker-compose.lenovo.yml" "gateway"
compose_ps_service "docker-compose.lenovo.yml" "gateway"

step "Gateway service deployed"
echo "Gateway URL:"
echo "  - http://<LENOVO_HOST>:8080"
