#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

step "Deploying Pi camera service"
require_cmd docker
compose_up_service "docker-compose.pi.yml" "camera-service"
compose_ps_service "docker-compose.pi.yml" "camera-service"

step "Camera service deployed"
echo "Check endpoints on Pi host:"
echo "  - http://<PI_HOST>:5000/health"
echo "  - http://<PI_HOST>:5000/video_feed"
