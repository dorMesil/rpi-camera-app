#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

step "Deploying Lenovo Ollama service"
require_cmd docker
compose_up_service "docker-compose.lenovo.yml" "ollama"
compose_ps_service "docker-compose.lenovo.yml" "ollama"

step "Ollama service deployed"
echo "Check endpoint:"
echo "  - http://<LENOVO_HOST>:11434/api/tags"
