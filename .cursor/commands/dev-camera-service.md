---
title: Camera Service Workflow
description: Develop and validate Raspberry Pi camera API service and internal snapshot endpoint
tags: [backend, camera, raspberry-pi, streaming]
---

# Camera Service Development Workflow

You are implementing the Raspberry Pi camera service in the split architecture.

## Primary Files
- `backend/app/main_camera.py`
- `backend/app/routers/stream.py`
- `backend/app/routers/camera_config.py`
- `backend/app/routers/internal.py`
- `backend/app/routers/health.py`
- `docker-compose.pi.yml`

## Related docs
- [`README.md`](../../README.md) — Pi vs laptop roles and ports
- [`deploy-camera-service.sh`](../../deploy-camera-service.sh) — one-command deploy for this stack

## Step 1: Confirm Camera Mode
Ask:
- Is target hardware CSI/libcamera (`CAPTURE_MODE=rpicam`) or USB webcam (`CAPTURE_MODE=opencv`)?
- Is internal snapshot endpoint protected with `API_TOKEN` in this environment?

## Step 2: Implement Camera APIs
Maintain and verify:
- `GET/HEAD /video_feed`
- `GET/POST /api/config`
- `GET/POST /api/v1/config`
- `POST /internal/snapshot`
- `GET /health`
- `GET /ready`

## Step 3: Internal Snapshot Contract
- Snapshot endpoint returns `image/jpeg` bytes on success.
- Returns `503` when camera cannot produce frame.
- Propagates `X-Request-Id` for traceability.

## Step 4: Hardware Safety
- Keep `/dev` and `/run/udev` requirements in deployment docs.
- Ensure camera restarts and config changes do not hang stream endpoint.

## Step 5: Verify
- `curl -I http://<pi-host>:5000/video_feed`
- `curl -i http://<pi-host>:5000/health`
- `curl -i -X POST http://<pi-host>:5000/internal/snapshot`
