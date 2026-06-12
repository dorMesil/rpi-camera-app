---
title: Plant AI Frontend Workflow
description: Implement Plant AI UI with gateway-routed multi-service backend
tags: [frontend, ui, plant-ai, gateway]
---

# Plant AI Frontend Development Workflow

You are implementing the Plant AI Assist UI behind a single gateway in a multi-service setup.

## Primary files
- `frontend/src/` (React UI; default `UI_MODE=react` in Docker)
  - `frontend/src/App.tsx`
  - `frontend/src/components/PlantAIPanel.tsx`
  - `frontend/src/components/CameraConfig.tsx`
  - `frontend/src/components/StreamView.tsx`
  - `frontend/src/api.ts`
  - `frontend/vite.config.ts` (dev proxy)
- `templates/index.html` (legacy Jinja UI when not using built SPA)

## Step 1: Confirm UX Slice
Ask:
- Which UI slice is in scope now (config form, run now action, latest status, full history/report detail)?
- Should schedule input be simple local time or include explicit timezone selector?

## Step 2: Add/Update Plant AI Section
In React components under `frontend/src/` and/or `templates/index.html`:
- Add a `plant-ai` section in existing navigation/drawer model.
- Add config controls for enabled, daily run time, model, prompt template version, and timezone mode if required.
- Add manual `Run now` action with clear loading/disabled state.

## Step 3: API Integration
Wire UI to backend endpoints:
- `GET/POST /api/plant-ai/config`
- `POST /api/plant-ai/run`
- `GET /api/plant-ai/history`
- `GET /api/plant-ai/history/<run_id>`

Show clear success and error feedback for each action.

Keep browser URLs unchanged and relative; routing differences must be handled in gateway config.

## Step 4: History and Report UX
- Render run list with status and timestamp.
- Allow selecting a run to display detailed report summary and artifact metadata.
- Handle empty state and failed-run state explicitly.

## Step 5: Regression Safety
Ensure Plant AI additions do not break:
- existing navigation
- streaming-related controls and views
- existing config-related UI behavior

## Step 6: Verify
Validate in browser:
- config save + reload works
- manual run appears in history
- detail panel renders successful and failed runs
- loading and error states are readable
- camera stream still works via `/video_feed` under same gateway host
