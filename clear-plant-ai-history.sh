#!/usr/bin/env bash
# Remove all Plant AI run folders (and optional SQLite index) so the UI history list is empty.
# Split stack (default): host dir mounted as /app/runtime/plant-ai in compose → /etc/rpi-camera-stream/plant-ai
# Override: PLANT_AI_HOST_DIR=/path/to/runtime ./clear-plant-ai-history.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

RUNTIME="${PLANT_AI_RUNTIME_DIR:-}"
HOST_DIR="${PLANT_AI_HOST_DIR:-}"
if [[ -z "${HOST_DIR}" ]]; then
  if [[ -n "${RUNTIME}" && "${RUNTIME}" != /app/* ]]; then
    HOST_DIR="${RUNTIME}"
  else
    HOST_DIR="/etc/rpi-camera-stream/plant-ai"
  fi
fi

step "Clearing Plant AI history under: ${HOST_DIR}"
if [[ ! -d "${HOST_DIR}" ]]; then
  echo "Directory does not exist: ${HOST_DIR}" >&2
  echo "Set PLANT_AI_HOST_DIR to your runtime dir (same as the compose host mount for plant-ai)." >&2
  exit 1
fi

rm_rf() {
  local target="$1"
  if [[ -e "${target}" ]] || [[ -L "${target}" ]]; then
    if rm -rf "${target}" 2>/dev/null; then
      return 0
    fi
    if command -v sudo >/dev/null 2>&1; then
      sudo rm -rf "${target}"
    else
      echo "Cannot remove ${target} (permission denied and no sudo)." >&2
      exit 1
    fi
  fi
}

rm_rf "${HOST_DIR}/runs"
if mkdir -p "${HOST_DIR}/runs" 2>/dev/null; then
  :
elif command -v sudo >/dev/null 2>&1; then
  sudo mkdir -p "${HOST_DIR}/runs"
else
  echo "Cannot recreate ${HOST_DIR}/runs" >&2
  exit 1
fi

# Only created when USE_SQLITE_INDEX=1
rm_f() {
  local f="$1"
  [[ -f "$f" ]] || return 0
  rm -f "$f" 2>/dev/null || sudo rm -f "$f"
}
rm_f "${HOST_DIR}/plant_ai.db"

step "Done. Restart Plant AI (and scheduler) so in-memory state matches disk:"
echo "  docker restart plant-ai-service plant-ai-scheduler"
echo "Then refresh the browser (F5)."
