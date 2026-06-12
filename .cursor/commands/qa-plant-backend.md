---
title: Plant AI Backend QA
description: Validate split Plant AI + Camera service behavior, scheduler worker, and persistence
tags: [qa, backend, plant-ai, camera-service, scheduler]
---

# Plant AI Backend QA Workflow

You are verifying backend quality for Plant AI Assist changes.

## Scope
- `backend/app/main.py` (monolith lifespan + scheduler)
- `backend/app/main_plant_ai.py`
- `backend/app/main_camera.py`
- `backend/app/main_scheduler.py`
- `backend/app/services/plant_ai.py`
- `backend/app/services/snapshot_provider.py`
- `backend/app/routers/plant_ai.py`
- `backend/app/routers/internal.py`
- `docker-compose.pi.yml`
- `docker-compose.lenovo.yml`

## Checks

### API Behavior
- `GET /api/plant-ai/config` returns persisted config.
- `POST /api/plant-ai/config` validates bad input and saves good input.
- `POST /api/plant-ai/run` creates a run record and returns status.
- `GET /api/plant-ai/history` returns recent runs with summary.
- `GET /api/plant-ai/history/<run_id>` returns full details or proper 404.
- `POST /internal/snapshot` on camera service returns JPEG or 503 when camera unavailable.

### Artifact Persistence
For each run, verify expected files under `/app/runtime/plant-ai/runs/<run_id>/`:
- `prompt.json`
- `ollama-request.json`
- `report.json`
- `report.md`
- `run-metadata.json`
- plus `snapshot.jpg` and `ollama-response.json` when available

### Scheduler Behavior
- Daily schedule fires once at configured time.
- Disabled mode does not trigger runs.
- Startup/shutdown does not leave orphaned scheduler behavior.
- Only one scheduler worker is active in deployment.

### Failure Handling
- Ollama unreachable produces clear run failure details.
- Camera service unreachable produces clear run failure details.
- Failure path still writes metadata and report/error artifacts.
- Existing camera streaming remains healthy while Plant AI errors occur.

### Durability
- App/container restart preserves config and history.
- Compose mount path keeps prior run artifacts intact.
- Split restart tests: restart one service and verify others keep serving.

## Suggested Verification Commands
- `docker compose -f docker-compose.pi.yml up -d --build`
- `docker compose -f docker-compose.lenovo.yml up -d --build`
- `curl -i -X POST http://<pi-host>:5000/internal/snapshot` (add `-H "Authorization: Bearer $INTERNAL_API_TOKEN"` when token is configured)
- `curl -i http://<gateway-host>:8080/api/plant-ai/history`
- `./verify-split-stack.sh` (set `PI_URL`, `GATEWAY_URL`, `INTERNAL_API_TOKEN` as needed)

## Output
Provide:
- pass/fail per check
- evidence (API responses, run IDs, artifact paths)
- regressions found and exact reproduction steps
