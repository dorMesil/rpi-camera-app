# PRD: Plant AI Assist MVP

## Executive Summary

Add an automated plant health analysis feature to the existing Raspberry Pi camera application. The system captures a daily shelf image, sends it to a vision-capable model via **Ollama**, and produces a detailed health report accessible from the web UI. The backend is **FastAPI** under `backend/app/`; the default UI is the **React** app in `frontend/` (legacy `templates/index.html` remains supported).

## Problem Statement

Monitoring plant health manually is time-consuming and inconsistent. A daily automated visual inspection via local AI provides early detection of issues (wilting, pests, disease) while keeping all data on-premise.

## User Stories

1. As a plant owner, I want to trigger an immediate plant health analysis from the web UI so I can get a quick assessment.
2. As a plant owner, I want to schedule a daily automatic analysis at a specific time so I don't have to remember to check manually.
3. As a plant owner, I want to review historical reports to track my plants' health trends over time.
4. As a plant owner, I want clear actionable recommendations so I know exactly what care steps to take.

## Functional Requirements

### Configuration
- Enable/disable the Plant AI feature.
- Set daily automatic run time (local time, HH:MM).
- Configure Ollama connection URL.
- Select model name (size depends on host; Pi may use smaller models than laptop).
- Set prompt template version.

### Run Pipeline
- Capture a JPEG snapshot (in-process camera in **monolith** mode, or **HTTP snapshot** from Pi camera service when using **split** stack — see `README.md`).
- Send the image with a structured prompt to Ollama via HTTP API.
- Parse the model response into a structured report.
- Persist all run artifacts (image, prompt, request, response, report, metadata).

### Scheduling
- Daily trigger at configured time.
- Missed/failed runs recorded in history with clear status.
- Scheduler must not interfere with camera streaming (**monolith**: in-process loop; **split**: dedicated `main_scheduler` worker).

### History and Reporting
- List all past runs with status and timestamp.
- View full report detail for any run.
- View captured snapshot for any run.
- Failed runs are visible with error details.

## API Requirements

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/plant-ai/config` | GET | Return current Plant AI configuration |
| `/api/plant-ai/config` | POST | Update and persist Plant AI configuration |
| `/api/plant-ai/run` | POST | Trigger a manual analysis run |
| `/api/plant-ai/history` | GET | List all runs (status, timestamp, summary) |
| `/api/plant-ai/history/<run_id>` | GET | Full report and artifact metadata for a run |
| `/api/plant-ai/history/<run_id>/snapshot` | GET | Serve the captured snapshot image |

Same paths exist under `/api/v1/plant-ai/...` where the app mounts v1 routes.

## Data / Artifact Persistence

Each run stores artifacts in **`/app/runtime/plant-ai/runs/<run_id>/`**:
- `snapshot.jpg`
- `prompt.json`
- `ollama-request.json`
- `ollama-response.json`
- `report.json`
- `report.md`
- `run-metadata.json`

Config stored at `/app/runtime/plant-ai/config.json`.

Host durability via Docker bind mounts (see `docker-compose.yml`, `docker-compose.pi.yml`, and `docker-compose.lenovo.yml` in the repo root).

## UI Requirements

- **React**: Plant AI panel in the main app (`frontend/src/components/PlantAIPanel.tsx`) with config, Run Now, history, and snapshot preview.
- **Legacy**: equivalent section in `templates/index.html` when not using the built SPA.
- Config form: enabled toggle, daily time input, model, Ollama URL.
- "Run Now" button with loading/disabled state during execution.
- Run history list with status badges and timestamps.
- Expandable report detail with rendered markdown summary.
- Snapshot thumbnail viewable from report detail.
- Empty-state and error-state handling.

## Non-Functional Requirements

- Ollama unavailability must not crash the app or affect camera streaming.
- Failed runs produce metadata/error artifacts (never silent failures).
- Scheduler lifecycle is safe: **monolith** ties to FastAPI lifespan; **split** uses a separate worker process.
- All artifacts survive container restarts via bind mount.
- Run execution is serialized (no concurrent runs).

## Validation Plan

- Manual run from UI creates full artifact set and visible report.
- Automatic run fires at configured time and appears in history.
- Container restart preserves config and all historical artifacts.
- Ollama downtime path produces clear error report.
- Existing camera streaming and `/api/config` remain unaffected.
- **Monolith Pi**: `deploy-to-pi.sh`, `deploy-and-verify-pi.sh`.
- **Split stack**: `deploy-camera-service.sh`, `deploy-ollama-service.sh`, `deploy-plant-ai-service.sh`, `deploy-plant-ai-scheduler.sh`, `deploy-gateway-service.sh`, and `docs/three-service-rollout.md`.

## Out of Scope (MVP)

- Trend analysis across multiple runs.
- Per-plant tracking or identification database.
- Push notifications (Telegram, email).
- Multiple camera/shelf support.
- Custom prompt editing from UI.
