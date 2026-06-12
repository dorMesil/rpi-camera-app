---
title: Gateway Routing Workflow
description: Configure and verify single-entrypoint routing across camera and plant-ai services
tags: [gateway, nginx, deployment, routing]
---

# Gateway Routing Development Workflow

You are implementing gateway routing so clients keep existing URLs in the split architecture.

## Primary Files
- `deploy/nginx/gateway.conf.template`
- `docker-compose.lenovo.yml`

## Related docs
- [`README.md`](../../README.md) — architecture overview and `.env` variables (`CAMERA_UPSTREAM`, etc.)
- [`docs/three-service-rollout.md`](../../docs/three-service-rollout.md) — deploy order and rollback
- [`deploy-gateway-service.sh`](../../deploy-gateway-service.sh) — deploy only the gateway service

## Step 1: Confirm Upstreams
- `CAMERA_UPSTREAM` points to Pi camera service base URL.
- `PLANT_AI_UPSTREAM` points to Lenovo plant-ai service URL.

## Step 2: Preserve Client Paths
Maintain:
- `/video_feed` -> camera service
- `/api/config` and `/api/v1/config` -> camera service
- `/api/plant-ai/*` and `/api/v1/plant-ai/*` -> plant-ai service
- `/api/system/*` and `/api/v1/system/*` -> plant-ai service (aggregate status probes camera + Ollama)
- `/` and static assets -> plant-ai service

## Step 3: Traceability
- Forward `X-Request-Id` header to both upstream services.
- Verify response includes request ID for debugging.

## Step 4: Verify
- Open UI via gateway and confirm stream/config/plant-ai all work.
- Run curl checks for each route family and record status codes.
- Validate timeout behavior for stream route and no buffering issues.
