#!/usr/bin/env bash
# Run on your dev machine (WSL/Linux/macOS). SSHs into the Pi and runs camera/Docker checks.
set -euo pipefail

USER_NAME="${USER_NAME:-dorpi}"
HOST="${HOST:-192.168.0.216}"
CONTAINER_NAME="${CONTAINER_NAME:-rpi-camera-stream}"
# Extra ssh args, e.g. SSH_OPTS="-i ~/.ssh/pi_key" or SSH_OPTS="-p 2222"
SSH_OPTS="${SSH_OPTS:-}"

step() {
  printf "\n\033[1m==> %s\033[0m\n" "$1"
}

REMOTE_TARGET="${USER_NAME}@${HOST}"

step "Checking local prerequisites"
if ! command -v ssh >/dev/null 2>&1; then
  echo "Missing: ssh" >&2
  exit 1
fi

step "Connecting to ${REMOTE_TARGET} (camera / Docker diagnostics)"
# shellcheck disable=SC2086
ssh ${SSH_OPTS} -o BatchMode=no -o ConnectTimeout=15 "${REMOTE_TARGET}" bash -s -- "${CONTAINER_NAME}" <<'REMOTE'
set +e
CONTAINER_NAME="$1"

hr() { printf '\n%s\n' "----------------------------------------"; }
section() { hr; printf '### %s\n' "$1"; hr; }

section "OS / kernel"
uname -a
command -v lsb_release >/dev/null && lsb_release -a 2>/dev/null || true

section "/dev/video*"
if ls /dev/video* 1>/dev/null 2>&1; then
  ls -la /dev/video*
else
  echo "(none — no /dev/video* nodes)"
fi

section "v4l2-ctl --list-devices (install: sudo apt install v4l-utils)"
if command -v v4l2-ctl >/dev/null 2>&1; then
  v4l2-ctl --list-devices
else
  echo "v4l2-ctl not installed"
fi

section "Processes using video devices (sudo fuser; may prompt for password)"
if command -v fuser >/dev/null 2>&1; then
  sudo fuser -v /dev/video* 2>&1 || echo "fuser: no users or permission denied"
else
  echo "fuser not available"
fi

section "rpicam / libcamera (if installed)"
if command -v rpicam-hello >/dev/null 2>&1; then
  rpicam-hello --list-cameras 2>&1 || true
elif command -v libcamera-hello >/dev/null 2>&1; then
  libcamera-hello --list-cameras 2>&1 || true
else
  echo "rpicam-hello / libcamera-hello not in PATH"
fi

section "Recent kernel messages (camera-related)"
dmesg 2>/dev/null | tail -n 60 | grep -iE 'video|camera|bcm2835|imx|csi|libcamera|rp1' || echo "(no matching lines in last 60 dmesg lines)"

section "Docker: container ${CONTAINER_NAME}"
if command -v docker >/dev/null 2>&1; then
  docker ps -a --filter "name=${CONTAINER_NAME}" --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
  CID=$(docker ps -q --filter "name=${CONTAINER_NAME}")
  if [ -n "$CID" ]; then
    section "Docker: last 30 log lines"
    docker logs --tail 30 "$CONTAINER_NAME" 2>&1
    section "Inside container: /dev/video*"
    docker exec "$CONTAINER_NAME" sh -c 'ls -la /dev/video* 2>&1' || true
    section "Inside container: CAPTURE-related env"
    docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$CONTAINER_NAME" 2>/dev/null | grep -E '^(CAPTURE_MODE|CAMERA_|STREAM_FPS|JPEG_QUALITY)=' || true
    CM=$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$CONTAINER_NAME" 2>/dev/null | sed -n 's/^CAPTURE_MODE=//p' | head -1)
    section "Inside container: capture smoke test"
    if docker exec "$CONTAINER_NAME" sh -c 'command -v rpicam-jpeg' 2>/dev/null; then
      echo "(using rpicam-jpeg; CAPTURE_MODE=${CM:-<unset>})"
      if docker exec "$CONTAINER_NAME" sh -c 'rm -f /tmp/dbg-verify.jpg; rpicam-jpeg -n --immediate -o /tmp/dbg-verify.jpg --width 640 --height 480 -t 10000 -q 85 && test -s /tmp/dbg-verify.jpg'; then
        docker exec "$CONTAINER_NAME" sh -c 'wc -c /tmp/dbg-verify.jpg && echo "rpicam-jpeg: OK"'
      else
        echo "rpicam-jpeg: FAILED"
      fi
    else
      echo "rpicam-jpeg not in container"
    fi
    if [ "${CM:-}" != "rpicam" ]; then
      section "Inside container: OpenCV smoke test (CAPTURE_MODE is not rpicam)"
      docker exec "$CONTAINER_NAME" python3 -c 'import os,cv2; src=os.environ.get("CAMERA_SOURCE","/dev/video0"); b=os.environ.get("CAMERA_BACKEND","v4l2").lower(); d={"auto":cv2.CAP_ANY,"any":cv2.CAP_ANY,"v4l2":cv2.CAP_V4L2}; cap=cv2.VideoCapture(src,d.get(b,cv2.CAP_ANY)); w,h=os.environ.get("CAMERA_WIDTH"),os.environ.get("CAMERA_HEIGHT"); (cap.set(cv2.CAP_PROP_FRAME_WIDTH,float(w)),cap.set(cv2.CAP_PROP_FRAME_HEIGHT,float(h))) if w and h else None; print("source",src,"backend",b,"opened",cap.isOpened(),"geom",cap.get(cv2.CAP_PROP_FRAME_WIDTH),cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); ok,frame=cap.read(); print("read",ok,"shape",None if frame is None else frame.shape); cap.release()' || true
    fi
    section "Verification summary"
    OK=1
    if [ "${CM:-}" = "rpicam" ]; then
      docker exec "$CONTAINER_NAME" sh -c 'rm -f /tmp/dbg-verify.jpg; rpicam-jpeg -n --immediate -o /tmp/dbg-verify.jpg --width 640 --height 480 -t 10000 -q 85 && test -s /tmp/dbg-verify.jpg' || OK=0
      if [ "$OK" -eq 1 ]; then
        echo "RESULT=PASS (CAPTURE_MODE=rpicam, rpicam-jpeg produced JPEG)"
      else
        echo "RESULT=FAIL (CAPTURE_MODE=rpicam, rpicam-jpeg did not produce a JPEG)"
      fi
    else
      OUT=$(docker exec "$CONTAINER_NAME" python3 -c 'import os,cv2; src=os.environ.get("CAMERA_SOURCE","/dev/video0"); b=os.environ.get("CAMERA_BACKEND","v4l2").lower(); d={"auto":cv2.CAP_ANY,"any":cv2.CAP_ANY,"v4l2":cv2.CAP_V4L2}; cap=cv2.VideoCapture(src,d.get(b,cv2.CAP_ANY)); w,h=os.environ.get("CAMERA_WIDTH"),os.environ.get("CAMERA_HEIGHT"); (cap.set(cv2.CAP_PROP_FRAME_WIDTH,float(w)),cap.set(cv2.CAP_PROP_FRAME_HEIGHT,float(h))) if w and h else None; ok,frame=cap.read(); cap.release(); print("read",ok)' 2>/dev/null)
      echo "$OUT"
      echo "$OUT" | grep -q 'read True' || OK=0
      if [ "$OK" -eq 1 ]; then
        echo "RESULT=PASS (OpenCV read True)"
      else
        echo "RESULT=FAIL (OpenCV read did not succeed)"
      fi
    fi
  else
    echo "Container not running — start it, then re-run this script."
  fi
else
  echo "docker not installed on Pi"
fi

section "Done"
REMOTE

step "Finished"
printf "Tip: USER_NAME=dorpi HOST=192.168.0.216 ./debug-remote-pi.sh\n"
printf "Tip: SSH_OPTS=\"-i ~/.ssh/id_ed25519\" ./debug-remote-pi.sh\n"
