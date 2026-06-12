#!/usr/bin/env bash
# Deploy monolithic image to Pi (stream + config + Plant AI in one container).
# For split architecture (camera-only on Pi, Plant AI on laptop), see README.md,
# ./deploy-camera-to-pi.sh (cross-build + scp + camera compose), or ./deploy-camera-service.sh
# (compose on the Pi) + docker-compose.pi.yml.
set -euo pipefail

USER_NAME="${USER_NAME:-dorpi}"
HOST="${HOST:-192.168.0.216}"
IMAGE_NAME="${IMAGE_NAME:-rpi-camera-stream}"
TAG="${TAG:-latest}"
PLATFORM="${PLATFORM:-linux/arm64}"
CONTAINER_NAME="${CONTAINER_NAME:-rpi-camera-stream}"
PORT="${PORT:-5000}"
CAPTURE_MODE="${CAPTURE_MODE:-rpicam}"
CAMERA_SOURCE="${CAMERA_SOURCE:-/dev/video0}"
CAMERA_BACKEND="${CAMERA_BACKEND:-v4l2}"
CAMERA_WIDTH="${CAMERA_WIDTH:-640}"
CAMERA_HEIGHT="${CAMERA_HEIGHT:-480}"
STREAM_FPS="${STREAM_FPS:-10}"
JPEG_QUALITY="${JPEG_QUALITY:-70}"
RETRY_DELAY_SECONDS="${RETRY_DELAY_SECONDS:-0.1}"
OLLAMA_BASE_URL="${OLLAMA_BASE_URL:-http://host.docker.internal:11434}"

step() {
  printf "\n==> %s\n" "$1"
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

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

step "Copying image archive to ${REMOTE_TARGET}"
scp "${ARCHIVE_PATH}" "${REMOTE_TARGET}:${REMOTE_ARCHIVE}"

step "Loading image and restarting container on Raspberry Pi"
ssh "${REMOTE_TARGET}" "bash -s" <<EOF
set -euo pipefail
sudo mkdir -p /etc/rpi-camera-stream
sudo touch /etc/rpi-camera-stream/stream.env
sudo mkdir -p /etc/rpi-camera-stream/plant-ai
docker load -i '${REMOTE_ARCHIVE}'
docker rm -f '${CONTAINER_NAME}' >/dev/null 2>&1 || true
docker run -d \
  --name '${CONTAINER_NAME}' \
  --restart unless-stopped \
  --privileged \
  --add-host host.docker.internal:host-gateway \
  -p '${PORT}:5000' \
  -v /dev:/dev \
  -v /run/udev:/run/udev:ro \
  -v /etc/rpi-camera-stream/stream.env:/app/runtime/stream.env \
  -v /etc/rpi-camera-stream/plant-ai:/app/runtime/plant-ai \
  -e UI_MODE=react \
  -e STATIC_DIR=/app/frontend/dist \
  -e TEMPLATES_DIR=/app/templates \
  -e HOST=0.0.0.0 \
  -e PORT=5000 \
  -e CAMERA_INDEX=0 \
  -e CAPTURE_MODE='${CAPTURE_MODE}' \
  -e CAMERA_SOURCE='${CAMERA_SOURCE}' \
  -e CAMERA_BACKEND='${CAMERA_BACKEND}' \
  -e CAMERA_WIDTH='${CAMERA_WIDTH}' \
  -e CAMERA_HEIGHT='${CAMERA_HEIGHT}' \
  -e STREAM_FPS='${STREAM_FPS}' \
  -e JPEG_QUALITY='${JPEG_QUALITY}' \
  -e RETRY_DELAY_SECONDS='${RETRY_DELAY_SECONDS}' \
  -e OLLAMA_BASE_URL='${OLLAMA_BASE_URL}' \
  -e LOG_LEVEL=INFO \
  '${IMAGE_REF}'
rm -f '${REMOTE_ARCHIVE}'
docker ps --filter "name=${CONTAINER_NAME}" --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
EOF

step "Deployment completed"
printf "Open stream at: http://%s:%s\n" "$HOST" "$PORT"
