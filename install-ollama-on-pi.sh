#!/usr/bin/env bash
set -euo pipefail

USER_NAME="${USER_NAME:-dorpi}"
HOST="${HOST:-192.168.0.216}"
MODEL="${MODEL:-gemma3:1b}"
SKIP_MODEL_PULL="${SKIP_MODEL_PULL:-0}"
OLLAMA_PORT="${OLLAMA_PORT:-11434}"
SSH_OPTS="${SSH_OPTS:-}"
DEFAULT_MODEL="gemma3:1b"
AVAILABLE_MODELS=("gemma3:1b" "gemma3:4b")

usage() {
  cat <<'EOF'
Usage: ./install-ollama-on-pi.sh [options]

Options:
  --user <name>         SSH username (default: env USER_NAME or dorpi)
  --host <ip-or-host>   SSH host (default: env HOST or 192.168.0.216)
  --model <name>        Ollama model to pull (default: gemma3:1b)
  --skip-model-pull     Install/start Ollama without pulling a model
  --list-models         Show recommended model options
  -h, --help            Show this help

Environment equivalents:
  USER_NAME, HOST, MODEL, SKIP_MODEL_PULL, OLLAMA_PORT, SSH_OPTS
EOF
}

step() {
  printf "\n==> %s\n" "$1"
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --user)
      USER_NAME="${2:-}"
      shift 2
      ;;
    --host)
      HOST="${2:-}"
      shift 2
      ;;
    --model)
      MODEL="${2:-}"
      shift 2
      ;;
    --skip-model-pull)
      SKIP_MODEL_PULL="1"
      shift
      ;;
    --list-models)
      printf "Recommended models:\n"
      for m in "${AVAILABLE_MODELS[@]}"; do
        printf "  - %s\n" "$m"
      done
      exit 0
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ -z "$MODEL" ]; then
  MODEL="$DEFAULT_MODEL"
fi

REMOTE_TARGET="${USER_NAME}@${HOST}"

step "Checking local prerequisites"
for cmd in ssh curl; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Missing required command: $cmd" >&2
    exit 1
  fi
done

step "Installing Ollama on Raspberry Pi (${REMOTE_TARGET})"
# shellcheck disable=SC2086
ssh $SSH_OPTS "${REMOTE_TARGET}" "bash -s" <<EOF
set -euo pipefail

if ! command -v curl >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y curl
fi

if ! command -v ollama >/dev/null 2>&1; then
  curl -fsSL https://ollama.com/install.sh | sh
fi

sudo systemctl enable ollama
sudo systemctl restart ollama
sleep 2
sudo systemctl --no-pager --full status ollama | sed -n '1,12p'
EOF

step "Waiting for Ollama HTTP endpoint"
for i in 1 2 3 4 5 6 7 8 9 10; do
  if curl -fsS --max-time 4 "http://${HOST}:${OLLAMA_PORT}/api/tags" >/dev/null 2>&1; then
    echo "Ollama endpoint is reachable."
    break
  fi
  if [ "$i" -eq 10 ]; then
    echo "Ollama endpoint not reachable at http://${HOST}:${OLLAMA_PORT}" >&2
    exit 1
  fi
  sleep 2
done

if [ "$SKIP_MODEL_PULL" != "1" ]; then
  step "Pulling model on Raspberry Pi: ${MODEL}"
  # shellcheck disable=SC2086
  ssh $SSH_OPTS "${REMOTE_TARGET}" "bash -s" <<EOF
set -euo pipefail
ollama pull '${MODEL}'
ollama list
EOF
else
  step "Skipping model pull (SKIP_MODEL_PULL=1)"
fi

step "Verifying Ollama API response"
TAGS_JSON="$(curl -fsS --max-time 8 "http://${HOST}:${OLLAMA_PORT}/api/tags")"
echo "$TAGS_JSON"

step "Ollama installation completed"
printf "Ollama API: http://%s:%s\n" "$HOST" "$OLLAMA_PORT"
printf "Model target: %s\n" "$MODEL"
printf "Next: deploy app with OLLAMA_BASE_URL=http://host.docker.internal:%s\n" "$OLLAMA_PORT"
