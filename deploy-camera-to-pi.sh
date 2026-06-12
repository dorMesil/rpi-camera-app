#!/usr/bin/env bash
# Build ARM64 image locally, push to Pi, tag for docker-compose, run camera-service only (split stack).
# Prereq: docker buildx, ssh, scp. Pi: Docker Engine + Compose v2.
# Override project name so the tagged image matches compose: COMPOSE_PROJECT_NAME=rpi-camera-app docker compose config --images
set -euo pipefail

USER_NAME="${USER_NAME:-dorpi}"
HOST="${HOST:-192.168.0.216}"
IMAGE_NAME="${IMAGE_NAME:-rpi-camera-stream}"
TAG="${TAG:-latest}"
PLATFORM="${PLATFORM:-linux/arm64}"
PORT="${PORT:-5000}"
COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-rpi-camera-app}"
CAMERA_SERVICE_IMAGE="${COMPOSE_PROJECT_NAME}-camera-service:latest"
REMOTE_DEPLOY_DIR="${REMOTE_DEPLOY_DIR:-/tmp/rpi-camera-split}"

step() {
  printf "\n==> %s\n" "$1"
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
source "${SCRIPT_DIR}/deploy-lib.sh"
load_project_env

IMAGE_REF="${IMAGE_NAME}:${TAG}"
ARCHIVE_NAME="${IMAGE_NAME}_${TAG}_arm64.tar"
ARCHIVE_PATH="${SCRIPT_DIR}/${ARCHIVE_NAME}"
REMOTE_ARCHIVE="/tmp/${ARCHIVE_NAME}"
REMOTE_TARGET="${USER_NAME}@${HOST}"

step "Checking local prerequisites"
for cmd in docker scp ssh; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Missing required command: $cmd" >&2
    exit 1
  fi
done

step "Ensuring buildx builder exists"
if ! docker buildx inspect pi-builder >/dev/null 2>&1; then
  docker buildx create --name pi-builder --use >/dev/null
fi
docker buildx use pi-builder >/dev/null
docker buildx inspect --bootstrap >/dev/null

step "Building ARM64 image: ${IMAGE_REF}"
docker buildx build --platform "${PLATFORM}" -t "${IMAGE_REF}" --load .

step "Saving image archive: ${ARCHIVE_PATH}"
rm -f "${ARCHIVE_PATH}"
docker save -o "${ARCHIVE_PATH}" "${IMAGE_REF}"

step "Preparing remote directory ${REMOTE_DEPLOY_DIR}"
ssh "${REMOTE_TARGET}" "mkdir -p '${REMOTE_DEPLOY_DIR}'"

step "Copying image and compose file to ${REMOTE_TARGET}"
scp "${ARCHIVE_PATH}" "${REMOTE_TARGET}:${REMOTE_ARCHIVE}"
scp "${SCRIPT_DIR}/docker-compose.pi.yml" "${REMOTE_TARGET}:${REMOTE_DEPLOY_DIR}/docker-compose.pi.yml"

step "Loading image and starting camera-service on Raspberry Pi"
ssh "${REMOTE_TARGET}" "bash -s" <<EOF
set -euo pipefail
sudo mkdir -p /etc/rpi-camera-stream
sudo touch /etc/rpi-camera-stream/stream.env
docker load -i '${REMOTE_ARCHIVE}'
docker tag '${IMAGE_REF}' '${CAMERA_SERVICE_IMAGE}'
cd '${REMOTE_DEPLOY_DIR}'
export INTERNAL_API_TOKEN='${INTERNAL_API_TOKEN:-}'
docker compose -p '${COMPOSE_PROJECT_NAME}' -f docker-compose.pi.yml up -d --no-build
rm -f '${REMOTE_ARCHIVE}'
docker compose -p '${COMPOSE_PROJECT_NAME}' -f docker-compose.pi.yml ps
EOF

rm -f "${ARCHIVE_PATH}"

step "Camera service deployment completed"
printf "Camera API: http://%s:%s\n" "$HOST" "$PORT"
printf "Compose project: %s (image %s)\n" "${COMPOSE_PROJECT_NAME}" "${CAMERA_SERVICE_IMAGE}"
