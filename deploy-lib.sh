#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="${SCRIPT_DIR}"

step() {
  printf "\n==> %s\n" "$1"
}

require_cmd() {
  local cmd="$1"
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Missing required command: $cmd" >&2
    exit 1
  fi
}

require_env() {
  local var_name="$1"
  if [ -z "${!var_name:-}" ]; then
    echo "Missing required env var: $var_name" >&2
    exit 1
  fi
}

compose_up_service() {
  local compose_file="$1"
  local service_name="$2"
  docker compose -f "$compose_file" up -d --build "$service_name"
}

compose_ps_service() {
  local compose_file="$1"
  local service_name="$2"
  docker compose -f "$compose_file" ps "$service_name"
}

# Load repo-root .env into the shell so deploy scripts and require_env see the same vars as docker compose.
load_project_env() {
  local env_file="${SCRIPT_DIR}/.env"
  if [ -f "$env_file" ]; then
    set -a
    # shellcheck disable=SC1090
    source "$env_file"
    set +a
  fi
}
