---
name: Plant AI Assist rollout
overview: Add a configurable Plant AI Assist feature that captures a daily shelf image, runs local Gemma via Ollama, stores all generated artifacts, and exposes manual + scheduled execution with report/history in the web UI.
todos:
  - id: prd-per-milestone
    content: Create milestone PRD in docs/PRD-plant-ai-[milestone].md before major milestone implementation
    status: pending
  - id: confirm-iteration-slice
    content: At start of each iteration, confirm backend/frontend scope slice and timezone UX scope
    status: pending
  - id: add-plant-ai-config-and-apis
    content: Add Plant AI config schema, endpoints, and validation in backend/app (routers + stores)
    status: pending
  - id: implement-run-pipeline
    content: Implement snapshot capture, Ollama Gemma call, report generation, and full artifact persistence
    status: pending
  - id: add-daily-scheduler
    content: Implement automatic daily trigger loop with startup/shutdown safety
    status: pending
  - id: build-ui-plant-ai-section
    content: Add Plant AI page section in index.html for config, manual run, and status
    status: pending
  - id: build-history-report-view
    content: Add history/report listing and details panel in UI backed by new APIs
    status: pending
  - id: persist-runtime-data
    content: Update compose/runtime mount paths so Plant AI artifacts survive restarts
    status: pending
  - id: verify-regressions
    content: Validate streaming still works and test manual + scheduled plant report flows
    status: pending
  - id: qa-backend-and-frontend
    content: Run backend and frontend QA workflow checks for Plant AI behavior and UX states
    status: pending
  - id: capture-qa-evidence
    content: Record pass/fail plus API/UI evidence and reproduction steps for any regression found
    status: pending
  - id: document-each-iteration
    content: Append iteration evidence and outcomes to .cursor/session-history.md after every cycle
    status: pending
isProject: false
---

# Plant AI Assist Implementation Plan

## Scope Agreed
- Run vision models via **Ollama** (monolith: often on Pi host; split stack: typically on **laptop** with Pi providing camera-only snapshots).
- Support both **manual run** and **automatic daily run**.
- Add a dedicated UI area to configure schedule and operate the feature.
- Persist **all generated artifacts** (image, prompts, model outputs, metadata, reports) for future analysis.
- Perform development on the local laptop; use project build/test/deploy scripts to run and validate on Raspberry Pi.
- Maintain an iteration history document in `.cursor` and update it every work iteration.
- Follow the repository `.cursor` workflow pack loop for milestone execution: PRD (when needed) -> backend dev -> frontend dev -> backend QA -> frontend QA -> iteration documentation.

## Workflow Sources Incorporated
- [`/home/dorms/Projects/rpi-camera-app/.cursor/README.md`](/home/dorms/Projects/rpi-camera-app/.cursor/README.md)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/rules/plant-ai-expert.mdc`](/home/dorms/Projects/rpi-camera-app/.cursor/rules/plant-ai-expert.mdc)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/rules/context-tracking.mdc`](/home/dorms/Projects/rpi-camera-app/.cursor/rules/context-tracking.mdc)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/commands/create-plant-prd.md`](/home/dorms/Projects/rpi-camera-app/.cursor/commands/create-plant-prd.md)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/commands/dev-plant-backend.md`](/home/dorms/Projects/rpi-camera-app/.cursor/commands/dev-plant-backend.md)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/commands/dev-plant-frontend.md`](/home/dorms/Projects/rpi-camera-app/.cursor/commands/dev-plant-frontend.md)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/commands/qa-plant-backend.md`](/home/dorms/Projects/rpi-camera-app/.cursor/commands/qa-plant-backend.md)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/commands/qa-plant-frontend.md`](/home/dorms/Projects/rpi-camera-app/.cursor/commands/qa-plant-frontend.md)
- [`/home/dorms/Projects/rpi-camera-app/.cursor/commands/document-iteration.md`](/home/dorms/Projects/rpi-camera-app/.cursor/commands/document-iteration.md)

## PRD Requirement
- For each major milestone (MVP, scheduling hardening, UX polish, operations), create a focused PRD at `docs/PRD-plant-ai-[milestone].md` before implementation of that milestone.
- PRD discovery should explicitly cover users/outcomes, acceptance criteria, Pi/Ollama constraints, and non-regression requirements.

## Architecture Changes
- Extend backend under [`backend/app/`](/home/dorms/Projects/rpi-camera-app/backend/app/) with a Plant AI service layer (`services/plant_ai.py`, `routers/plant_ai.py`):
  - one-shot capture via **`SnapshotProvider`** (in-process camera in monolith, or **`POST /internal/snapshot`** on Pi in split mode)
  - Ollama HTTP call wrapper (vision chat flow)
  - artifact writer and run index manager
  - scheduler: in-process in monolith (`main.py` lifespan) or **worker process** `main_scheduler.py` in split stack
- Extend UI in [`frontend/src/`](/home/dorms/Projects/rpi-camera-app/frontend/src/) (React) and optionally [`templates/index.html`](/home/dorms/Projects/rpi-camera-app/templates/index.html) (legacy):
  - Plant AI section, schedule config, manual `Run now`, history/detail
- Persist Plant AI runtime: [`docker-compose.yml`](/home/dorms/Projects/rpi-camera-app/docker-compose.yml), [`docker-compose.pi.yml`](/home/dorms/Projects/rpi-camera-app/docker-compose.pi.yml), [`docker-compose.lenovo.yml`](/home/dorms/Projects/rpi-camera-app/docker-compose.lenovo.yml) as applicable.
- HTTP client dependency in [`backend/requirements.txt`](/home/dorms/Projects/rpi-camera-app/backend/requirements.txt).
- **Split stack** (optional): Pi camera app entrypoint [`backend/app/main_camera.py`](/home/dorms/Projects/rpi-camera-app/backend/app/main_camera.py), laptop Plant AI [`main_plant_ai.py`](/home/dorms/Projects/rpi-camera-app/backend/app/main_plant_ai.py), gateway [`deploy/nginx/gateway.conf.template`](/home/dorms/Projects/rpi-camera-app/deploy/nginx/gateway.conf.template) — see [`README.md`](/home/dorms/Projects/rpi-camera-app/README.md) and [`docs/three-service-rollout.md`](/home/dorms/Projects/rpi-camera-app/docs/three-service-rollout.md).

## Proposed Data Flow
```mermaid
flowchart TD
  uiConfig[UI PlantAIConfig] --> saveSchedule[POST ScheduleAPI]
  saveSchedule --> runtimeConfig[RuntimeConfigStore]
  scheduler[DailySchedulerLoop] --> triggerRun[PlantAIRun]
  manualRun[ManualRunButton] --> triggerRun
  triggerRun --> capture[CaptureSnapshot]
  capture --> artifactStore[WriteArtifactsToDisk]
  capture --> ollamaCall[CallOllamaGemma]
  ollamaCall --> parseReport[BuildStructuredReport]
  parseReport --> artifactStore
  artifactStore --> historyApi[HistoryReportAPIs]
  historyApi --> uiHistory[UI ReportHistory]
```

In the **split** deployment, `capture` may call the Pi camera service `POST /internal/snapshot` instead of opening the camera inside the Plant AI process (see `SnapshotProvider` in `backend/app/services/snapshot_provider.py`).

## API + Persistence Design
- Backend endpoints in [`backend/app/routers/plant_ai.py`](/home/dorms/Projects/rpi-camera-app/backend/app/routers/plant_ai.py) (mounted under `/api` and `/api/v1`):
  - `GET/POST /api/plant-ai/config` (enabled, daily time, timezone, model, prompt template version)
  - `POST /api/plant-ai/run` (manual trigger)
  - `GET /api/plant-ai/history` (runs list with status/summary)
  - `GET /api/plant-ai/history/<run_id>` (full report + artifact metadata)
- Artifact layout (inside container): `/app/runtime/plant-ai/runs/<run_id>/`
  - `snapshot.jpg`
  - `prompt.json`
  - `ollama-request.json`
  - `ollama-response.json`
  - `report.json`
  - `report.md`
  - `run-metadata.json`
- Host durability via bind mount in compose, similar to existing runtime env mount.
- Failure runs are first-class history entries and must still produce metadata/report artifacts with actionable error details.

## Execution Phases
1. Milestone framing: write/update milestone PRD in `docs/PRD-plant-ai-[milestone].md` when entering a major milestone.
2. Iteration scope check: explicitly confirm active slice (config API, run pipeline, scheduler, history, UI slice) and timezone mode before coding each iteration.
3. Backend implementation: config APIs, run pipeline, scheduler safety, persistence contracts in `backend/app/`, plus dependency/runtime updates.
4. Frontend implementation: Plant AI UX in `frontend/src/` and/or `templates/index.html` (config, run-now, history/detail).
5. Backend QA: API behavior, artifact persistence, scheduler behavior, failure handling, durability checks.
6. Frontend QA: section reachability, config UX, run-now loading/error states, history/detail/empty/failed states, no stream/config regressions.
7. Iteration documentation: append `.cursor/session-history.md` with git evidence and executed scripts/commands.

## Validation Plan
- Manual run from UI creates full artifact set and visible report.
- Automatic run fires at configured time and appears in history.
- Restart app/container preserves config and historical artifacts.
- Ollama downtime produces clear error report without crashing streaming.
- Existing camera streaming and `/api/config` behavior remains unaffected.
- Raspberry Pi verification: `deploy-to-pi.sh`, `deploy-and-verify-pi.sh`, `deploy-camera-service.sh`, and `debug-remote-pi.sh` as appropriate; split laptop stack via `docker-compose.lenovo.yml` and per-service `deploy-*.sh` scripts.
- Frontend verification explicitly covers loading/disabled/error states and successful/failed run detail rendering.
- Backend verification explicitly covers scheduler de-duplication safety and API validation consistency.
- Backend QA output includes pass/fail per check, API/run evidence, artifact paths, and exact regression reproduction steps.
- Frontend QA output includes pass/fail checklist, state evidence (textual or screenshots), and exact UX regression reproduction steps.

## Open Item to Confirm During Implementation
- The exact daily schedule input format and timezone UX (simple local-time dropdown vs explicit timezone selector) will be implemented first as a simple local-time configuration unless you choose otherwise.

## Iteration Logging Rule
- Keep a running markdown log at [`/home/dorms/Projects/rpi-camera-app/.cursor/session-history.md`](/home/dorms/Projects/rpi-camera-app/.cursor/session-history.md).
- Update it at the end of each implementation iteration with:
  - date/time
  - files changed
  - behavior added/changed
  - scripts/tests/deploy commands executed
  - result and next iteration focus
- Include evidence links/notes for backend QA and frontend QA outcomes in each iteration entry.
- Use git evidence as source of truth while documenting each iteration:
  - `git status`
  - `git diff`
  - `git diff --cached`
  - `git log --oneline -10`
