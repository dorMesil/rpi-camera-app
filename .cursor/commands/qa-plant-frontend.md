---
title: Plant AI Frontend QA
description: Validate Plant AI UI behavior behind gateway in multi-service architecture
tags: [qa, frontend, plant-ai, gateway]
---

# Plant AI Frontend QA Workflow

You are verifying frontend quality for Plant AI Assist UI changes.

## Scope (verify the surfaces your change touches)

**React (default in Docker, `UI_MODE=react`)**
- `frontend/src/App.tsx` — shell; mounts stream, camera config, Plant AI panel
- `frontend/src/components/PlantAIPanel.tsx` — Plant AI config, run, history, snapshot URL
- `frontend/src/components/CameraConfig.tsx` — stream/camera settings → `/api/config`
- `frontend/src/components/StreamView.tsx` — live stream → `/video_feed`
- `frontend/src/api.ts` — shared `fetch` helpers (relative URLs)
- `frontend/vite.config.ts` — dev proxy to backend (`/api`, `/video_feed`, `/health`, `/ready`)

**Legacy**
- `templates/index.html` — same API paths when monolith/legacy UI mode is used

**Split / gateway testing**
- Open UI at **`http://<laptop-ip>:8080`** (gateway) so same-origin routing matches production; or test direct `plant-ai-service:5000` only for isolated API checks (paths differ without gateway).

## Checks

### Plant AI Section Presence
- Plant AI area is reachable from existing navigation/drawer.
- Section does not break existing layout.

### Configuration UX
- Config values load from backend on page load/open.
- Save action sends valid payload and shows success feedback.
- Invalid input shows clear validation message.

### Manual Run UX
- `Run now` button triggers `POST /api/plant-ai/run`.
- Loading state appears while request is in flight.
- Duplicate clicks are prevented during active request.
- Success/failure result is surfaced to the user.

### History and Detail UX
- History list shows recent runs with clear status.
- Selecting a run loads detail via `GET /api/plant-ai/history/<run_id>`.
- Report and artifact metadata display correctly.
- Empty-state and failed-run states are readable.

### Regression Checks
- Existing camera streaming controls and view still work.
- Existing config UI flow remains unaffected.
- No major console errors in normal path.
- Paths remain same-origin (`/video_feed`, `/api/config`, `/api/plant-ai/*`) after service split.

### Outage UX Checks
- When camera service is unavailable, run-now shows actionable error.
- When Ollama is unavailable, run-now shows actionable error.
- Frontend remains usable for history/config even when one backend dependency is degraded.

## Suggested Runtime Checks
- Start gateway + backends (see `README.md` and `docs/three-service-rollout.md`) or local `uvicorn` + `npm run dev` with Vite proxy; then run through full UI flow.
- Trigger one successful manual run and one expected failure run.
- Reload page and verify persisted history/config still show correctly.

## Output
Provide:
- checklist with pass/fail
- screenshots or textual evidence of key states
- any UX regressions with reproduction steps
