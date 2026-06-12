---
title: Plant AI Service Workflow
description: Implement Lenovo Plant AI API + scheduler with remote Pi camera snapshot integration
tags: [backend, fastapi, plant-ai, scheduler, ollama]
---

# Plant AI Service Development Workflow

You are implementing the Lenovo-hosted Plant AI service in a three-service architecture.

## Primary Files
- `backend/app/main_plant_ai.py`
- `backend/app/main_scheduler.py`
- `backend/app/services/plant_ai.py`
- `backend/app/services/snapshot_provider.py`
- `docker-compose.lenovo.yml`

## Related docs
- [`README.md`](../../README.md)
- [`docs/three-service-rollout.md`](../../docs/three-service-rollout.md)

## Step 1: Confirm Scope
Ask:
- Which slice is in scope now (run pipeline, scheduler, API behavior, persistence, error handling)?
- Are we validating against local camera snapshot mode or remote Pi snapshot mode?

## Step 2: Implement Backend Contracts
In Plant AI service entrypoint and routers, implement or update:
- `GET/POST /api/plant-ai/config`
- `POST /api/plant-ai/run`
- `GET /api/plant-ai/history`
- `GET /api/plant-ai/history/<run_id>`

Ensure validation errors are clear and consistent.

## Step 3: Run Pipeline (Remote Camera + Ollama)
Implement run orchestration:
- Capture snapshot through `SnapshotProvider` (local or remote Pi `/internal/snapshot`).
- Build and save prompt metadata.
- Call Ollama Gemma over HTTP.
- Parse model output into structured report data.
- Persist full run artifacts under `/app/runtime/plant-ai/runs/<run_id>/`.

## Step 4: Scheduler Worker
Implement scheduler as a separate process (`main_scheduler.py`) with safe lifecycle control:
- Respect enabled flag and configured time.
- Avoid duplicate run triggers.
- Do not couple scheduler start/stop to HTTP API lifecycle.

## Step 5: Runtime Configuration
Document and validate:
- `SNAPSHOT_SOURCE` (`local` or `remote`)
- `CAMERA_SERVICE_URL`
- `OLLAMA_BASE_URL`
- `INTERNAL_API_TOKEN` and `API_TOKEN`
- Plant AI runtime mount persistence in `docker-compose.lenovo.yml`

## Step 6: Verify
Run relevant checks and report outcomes:
- manual API trigger with remote Pi snapshot and artifact creation
- scheduler trigger behavior from standalone worker
- Ollama outage handling and camera service outage handling
- restart durability for plant-ai and scheduler services
- gateway path compatibility for `/api/plant-ai/*`
