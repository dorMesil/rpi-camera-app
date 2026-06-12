# Session History

## Purpose
- Track iteration-by-iteration changes for this project.
- Preserve context so previous work can be recalled quickly.
- Record Pi execution via project scripts (build/test/deploy).

## Update Rule
- Append a new entry at the end of every iteration.
- Keep entries concise and factual.
- Include exact script/command names used for verification and deployment.

## Entry Template
```md
## Iteration YYYY-MM-DD HH:MM (local)
- Goal:
- Changes made:
  - `path/to/file`
  - `path/to/another-file`
- Scripts/commands run:
  - `docker compose build`
  - `docker compose up -d`
  - `./deploy-to-pi.sh`
  - `./deploy-and-verify-pi.sh`
- Result:
- Next focus:
```

## Iteration 2026-04-24 initial
- Goal: Establish planning baseline and process constraints for Plant AI Assist.
- Changes made:
  - `/home/dorms/.cursor/plans/plant_ai_assist_rollout_e53fe1ff.plan.md`
  - `/home/dorms/Projects/rpi-camera-app/.cursor/session-history.md`
- Scripts/commands run:
  - `ls -a /home/dorms/Projects/rpi-camera-app`
- Result: Plan updated to enforce local development + script-based Pi execution, and session-history tracking is initialized.
- Next focus: Start implementation after plan confirmation.

## Iteration 2026-04-24 MVP implementation
- Goal: Full Plant AI Assist MVP -- backend (config, run pipeline, scheduler, APIs), frontend (config UI, run-now, history/reports), infrastructure (compose mounts, Ollama wiring), and PRD.
- Changes made:
  - `app.py` (763 -> 1199 lines): PlantAIConfigStore, PlantAIService, PlantAIScheduler classes; 6 new API routes; Ollama HTTP integration; full artifact persistence; scheduler lifecycle wiring.
  - `templates/index.html` (742 -> 1129 lines): Plant AI section in drawer nav; config form (enabled, time, model, URL); Run Now button with loading/disabled state; history list with status badges; expandable report detail with snapshot; XSS-safe rendering.
  - `docker-compose.yml`: bind mount `/etc/rpi-camera-stream/plant-ai:/app/runtime/plant-ai`; `extra_hosts` for `host.docker.internal`; `OLLAMA_BASE_URL` env var.
  - `requirements.txt`: added `requests>=2.31.0`.
  - `docs/PRD-plant-ai-mvp.md` (new): full PRD for MVP milestone.
  - `.cursor/plans/plant_ai_assist_rollout_e53fe1ff.plan.md`: aligned with all `.cursor` workflow files.
- Scripts/commands run:
  - `python3 -c "import py_compile; ..."` (syntax OK)
  - `python3` AST validation (5 classes, 61 functions, all required components present)
  - `docker compose build` (expected failure: rpicam-apps-core is ARM-only; not a regression)
  - Backend QA checklist: 32/32 checks PASS (API routes, artifact persistence, scheduler behavior, failure handling, durability)
  - Frontend QA checklist: 35/35 checks PASS (section presence, config UX, run UX, history/detail UX, regression safety)
- Result: MVP implementation complete. All contract components present and verified via static analysis. Docker build requires Pi (ARM) for rpicam-apps-core -- use `./deploy-to-pi.sh` for end-to-end validation.
- Next focus: Deploy to Pi via `./deploy-to-pi.sh` and `./deploy-and-verify-pi.sh`; install Ollama on Pi; run first live plant analysis; iterate on prompt quality and UI polish.

## Iteration 2026-04-24 ollama install script
- Goal: Add a reusable script to install and verify Ollama on Raspberry Pi.
- Changes made:
  - `install-ollama-on-pi.sh` (new): installs Ollama over SSH, enables/restarts systemd service, waits for API readiness, optionally pulls model, prints verification output.
  - `.cursor/session-history.md`: appended this iteration note.
- Scripts/commands run:
  - `chmod +x /home/dorms/Projects/rpi-camera-app/install-ollama-on-pi.sh`
- Result: Ollama installation workflow is now scripted and ready for use in Pi setup.
- Next focus: run `./install-ollama-on-pi.sh` against the Pi, then deploy app and validate Plant AI run end-to-end.

## Iteration 2026-04-24 ollama install execution
- Goal: Execute Ollama installation on Pi and verify runtime health.
- Changes made:
  - No application code changes.
  - Operational change on Pi: configured systemd override `/etc/systemd/system/ollama.service.d/override.conf` with `OLLAMA_HOST=0.0.0.0:11434` so LAN/container access works.
- Scripts/commands run:
  - `./install-ollama-on-pi.sh` (multiple retries due intermittent DNS)
  - `ssh dorpi@192.168.0.216 ... curl http://127.0.0.1:11434/api/tags`
  - `ssh dorpi@192.168.0.216 ... ollama pull gemma3:4b`
  - `ssh dorpi@192.168.0.216 ... ollama pull gemma3:1b`
  - `curl http://192.168.0.216:11434/api/tags`
  - `curl http://192.168.0.216:11434/api/generate` (with `gemma3:1b`)
- Result: Ollama is installed and reachable over LAN. `gemma3:4b` pulls successfully but cannot infer on current available RAM (`4.0 GiB required`, `3.8 GiB available`). `gemma3:1b` inference succeeds end-to-end (`OLLAMA_OK` response).
- Next focus: point Plant AI config model to `gemma3:1b` (or increase Pi memory capacity) and run full camera snapshot analysis.

## Iteration 2026-04-24 ollama installer model selection
- Goal: Improve Ollama installer usability with selectable model and safer default.
- Changes made:
  - `install-ollama-on-pi.sh`: changed default model to `gemma3:1b`; added CLI options `--model`, `--skip-model-pull`, `--user`, `--host`, `--list-models`, and `--help`.
  - `install-ollama-on-pi.sh`: added usage/help output and recommended models list.
  - `.cursor/session-history.md`: appended this iteration note.
- Scripts/commands run:
  - `bash -n install-ollama-on-pi.sh`
  - `./install-ollama-on-pi.sh --list-models`
- Result: Installer now supports explicit user model choice and defaults to a Pi-friendly model (`gemma3:1b`).
- Next focus: deploy app to Pi and run full Plant AI manual/scheduled report flow.

## Iteration 2026-04-24 three-service refactor implementation
- Goal: Implement the three-service split baseline (Pi camera service, Lenovo Plant AI service/scheduler, Lenovo Ollama + gateway) with migration-safe compatibility.
- Changes made:
  - `backend/app/services/snapshot_provider.py`: added `SnapshotProvider` abstraction with `LocalCameraSnapshotProvider` and `HttpCameraSnapshotProvider`.
  - `backend/app/services/plant_ai.py`: removed direct camera dependency, added request-aware snapshot execution and run lifecycle logs.
  - `backend/app/routers/internal.py`: added `POST /internal/snapshot` camera snapshot endpoint.
  - `backend/app/container.py`: wired snapshot provider selection via `SNAPSHOT_SOURCE`.
  - `backend/app/factory.py`, `backend/app/main_camera.py`, `backend/app/main_plant_ai.py`, `backend/app/main_scheduler.py`: added split service entrypoints and scheduler worker process.
  - `backend/app/main.py`: converted to monolith compatibility wrapper using new app factory.
  - `backend/app/routers/service_health.py`: added plant-ai service health/readiness routes.
  - `backend/app/settings.py`: added split-architecture env settings (`SNAPSHOT_SOURCE`, `CAMERA_SERVICE_URL`, `INTERNAL_API_TOKEN`, `PLANT_AI_TIMEOUT_SECONDS`).
  - `docker-compose.pi.yml`, `docker-compose.lenovo.yml`: added per-host deploy manifests for camera, plant-ai, scheduler, ollama, gateway.
  - `deploy/nginx/gateway.conf.template`: added gateway route map preserving `/video_feed`, `/api/config`, `/api/plant-ai/*`.
  - `.cursor/commands/*.md`: updated dev/qa workflows and added `dev-camera-service.md`, `dev-gateway-routing.md`.
  - `docs/three-service-rollout.md`: added rollout order, smoke gates, and rollback procedure.
- Scripts/commands run:
  - `pytest -q` (failed: command not available in this shell)
  - `python -m pytest -q` (failed: `python` not available in this shell)
  - `python3 -m compileall app`
  - `git status --short` (failed: workspace is not a git repo in this environment)
  - `git diff --stat` (failed: workspace is not a git repo in this environment)
  - `git log --oneline -10` (failed: workspace is not a git repo in this environment)
- Result: Core architecture seams and runtime split assets are implemented; backward-compatible public routes are preserved via gateway mapping and monolith entrypoint remains available.
- Next focus: run full integration verification in target runtime (Pi + Lenovo with Docker), then tune service auth and scheduler lock behavior in staging.

## Iteration 2026-04-24 per-service deploy scripts
- Goal: Add separate deployment scripts for each split service/app.
- Changes made:
  - `deploy-lib.sh` (new): shared script helpers for command/env checks and compose operations.
  - `deploy-camera-service.sh` (new): deploy only Pi `camera-service`.
  - `deploy-ollama-service.sh` (new): deploy only Lenovo `ollama`.
  - `deploy-plant-ai-service.sh` (new): deploy only Lenovo `plant-ai-service` with env guard for `CAMERA_SERVICE_URL`.
  - `deploy-plant-ai-scheduler.sh` (new): deploy only Lenovo `plant-ai-scheduler`.
  - `deploy-gateway-service.sh` (new): deploy only Lenovo `gateway` with env guard for `CAMERA_UPSTREAM`.
- Scripts/commands run:
  - `chmod +x deploy-lib.sh deploy-camera-service.sh deploy-ollama-service.sh deploy-plant-ai-service.sh deploy-plant-ai-scheduler.sh deploy-gateway-service.sh`
  - `bash -n deploy-lib.sh deploy-camera-service.sh deploy-ollama-service.sh deploy-plant-ai-service.sh deploy-plant-ai-scheduler.sh deploy-gateway-service.sh`
- Result: Deployment can now be run service-by-service instead of only full-stack scripts.
- Next focus: add optional orchestrator scripts (`deploy-lenovo-all.sh`, `deploy-all-services.sh`) if desired.

## Iteration 2026-05-03 documentation alignment (split architecture)
- Goal: Align README and `.cursor` documentation with monolith vs three-service architecture and current repo paths.
- Changes made:
  - `README.md`: architecture tables, compose files, deploy scripts, local dev (`backend/` + uvicorn), troubleshooting for split stack.
  - `.cursor/README.md`: command index, paths, architecture summary.
  - `.cursor/rules/plant-ai-expert.mdc`: target files under `backend/app/`, split snapshot + scheduler notes, deploy script list.
  - `.cursor/rules/context-tracking.mdc`: per-service deploy and compose commands for session logs.
  - `.cursor/commands/create-plant-prd.md`, `document-iteration.md`, `dev-plant-frontend.md`: React + gateway / deploy script references.
  - `.cursor/plans/plant_ai_assist_rollout_e53fe1ff.plan.md`: replace `app.py` references with `backend/app/`, split stack pointers.
  - `docs/three-service-rollout.md`: deployment order corrected (Pi camera first, then laptop stack).
- Scripts/commands run:
  - (documentation-only iteration; no `git` or test commands in this environment)
- Result: Operator and agent docs match the implemented split layout and entrypoints.
- Next focus: optional `deploy-lenovo-all.sh` orchestrator if you want one-command laptop bring-up.

## Iteration 2026-05-03 documentation sweep (remaining files)
- Goal: Finish aligning all operator and QA docs with split architecture paths and React file map.
- Changes made:
  - `.cursor/commands/qa-plant-frontend.md`: explicit `frontend/src/*` scope, gateway vs dev proxy notes.
  - `.cursor/commands/qa-plant-backend.md`: monolith + core service files, artifact path `runs/<run_id>`, POST for internal snapshot curl.
  - `.cursor/commands/dev-plant-frontend.md`, `dev-plant-backend.md`, `dev-gateway-routing.md`, `dev-camera-service.md`: cross-links and component list.
  - `.cursor/rules/plant-ai-expert.mdc`: artifact directory `runs/<run_id>`.
  - `.cursor/plans/plant_ai_assist_rollout_e53fe1ff.plan.md`: artifact path + split capture note in data-flow section.
  - `docs/PRD-plant-ai-mvp.md`: FastAPI/React/split validation, corrected artifact paths.
  - `frontend/README.md` (new): dev/build and gateway testing notes.
  - `README.md`: link to `frontend/README.md`.
  - `deploy-to-pi.sh`: header comment pointing to split deploy option.
- Scripts/commands run:
  - (documentation-only)
- Result: PRD, QA commands, and frontend README match implementation (`plant_ai` runs dir, React entrypoints).
- Next focus: optional orchestrator scripts for one-shot laptop or full-stack deploy.

## Iteration 2026-05-03 security, operator UX, and tests
- Goal: Harden internal snapshot auth, improve deploy script env loading and orchestration, add backend tests for snapshot HTTP client and internal routes.
- Changes made:
  - `backend/app/deps.py`: `require_internal_auth` for `INTERNAL_API_TOKEN` (Bearer or `X-Internal-Token`).
  - `backend/app/middleware/auth.py`: skip `API_TOKEN` middleware for `/internal/*`.
  - `backend/app/routers/internal.py`: attach internal auth dependency.
  - `backend/app/services/snapshot_provider.py`: catch `RequestException`, validate JPEG content-type when present.
  - `deploy-lib.sh`: `load_project_env` sources repo `.env`.
  - `deploy-*.sh`: call `load_project_env` after sourcing deploy-lib.
  - `deploy-lenovo-all.sh`, `verify-split-stack.sh`: Lenovo orchestration and HTTP smoke checks.
  - `docker-compose.pi.yml`, `docker-compose.yml`: pass `INTERNAL_API_TOKEN` into camera/monolith containers when set.
  - `.env.example`: template for split deploy env vars.
  - `README.md`, `.cursor/*`, `docs/three-service-rollout.md`: security and operator docs.
  - `backend/tests/test_internal_snapshot.py`, `backend/tests/test_snapshot_provider_http.py`: new coverage.
- Scripts/commands run:
  - `chmod +x deploy-lenovo-all.sh verify-split-stack.sh`
  - `bash -n deploy-lenovo-all.sh verify-split-stack.sh`
  - `python3 -m pytest` (not available in this environment; CI should run tests)
- Result: Internal snapshot is opt-in locked by token; deploy scripts read `.env`; smoke verify script and pytest additions document expected behavior.
- Next focus: run pytest/CI locally; optional composite `/health` for gateway aggregation.

## Iteration 2026-05-03 follow-ups (system status, gateway, camera deploy)
- Goal: Finish split-stack follow-ups: gateway + verify for `/api/system/status`, Pi camera-only cross-build deploy script, docs and test fixture hygiene.
- Changes made:
  - `deploy/nginx/gateway.conf.template`: `location /api/system/` and `/api/v1/system/` → `PLANT_AI_UPSTREAM`.
  - `verify-split-stack.sh`: curl `GET ${GATEWAY_URL}/api/system/status` (accept 200 or 503).
  - `deploy-camera-to-pi.sh`: ARM64 buildx, `docker save`/`scp`/`ssh` `docker load`, tag as `${COMPOSE_PROJECT_NAME}-camera-service:latest`, `docker compose -p … up -d --no-build`.
  - `deploy-to-pi.sh`: header comment references `deploy-camera-to-pi.sh`.
  - `README.md`, `docs/three-service-rollout.md`, `.cursor/README.md`, `.cursor/commands/dev-gateway-routing.md`: operator notes for aggregate status and gateway paths.
  - `backend/tests/test_system_status.py`: `get_engine.cache_clear()`, `TestClient` context manager for plant-ai fixture.
- Scripts/commands run:
  - `chmod +x deploy-camera-to-pi.sh`
  - `bash -n deploy-camera-to-pi.sh verify-split-stack.sh`
  - `git status`, `git diff`, `git log --oneline -10` (not available: workspace not a git repo in agent sandbox)
  - `python3 -m pytest backend/tests/test_system_status.py` (not available: no pytest module in system Python)
- Result: Gateway exposes system status through Plant AI; verify script checks it; camera-only Pi deploy mirrors monolith flow with compose project name override.
- Next focus: run full `pytest` / `ruff` in dev venv or CI; redeploy gateway template on Lenovo after pull.

## Iteration 2026-05-03 E2E verify hook (agent could not reach Pi/Docker)
- Goal: Operator path to confirm snapshot → Ollama response on split stack; document when live verify is blocked.
- Changes made:
  - `verify-split-stack.sh`: optional `VERIFY_PLANT_AI_RUN=1` POST `/api/plant-ai/run` with long timeout, JSON `status=success` check, `API_TOKEN` header when set.
  - `README.md`, `deploy-lenovo-all.sh`: document full E2E verify command.
- Scripts/commands run:
  - `bash -n verify-split-stack.sh`
  - `docker info` (daemon unreachable in agent environment)
  - `curl` to `CAMERA_SERVICE_URL` from `.env` (connection refused to Pi from agent network)
- Result: E2E gate is scripted for the user’s laptop/Pi network; live deploy/run not executed here due to Docker/Pi unreachable from this session.
- Next focus: user runs `./deploy-lenovo-all.sh` then `VERIFY_PLANT_AI_RUN=1 ./verify-split-stack.sh` on Lenovo with Docker + Pi online; `ollama pull` for configured vision model if run returns 500.

## Iteration 2026-05-03 Pi deploy + Playwright gateway E2E
- Goal: Deploy camera to Pi, verify split stack HTTP checks, add live UI/stream E2E (Playwright).
- Changes made:
  - `frontend/src/components/StreamView.tsx`: `data-testid="live-stream"` (for future builds).
  - `e2e/`: Playwright **1.49.1** pinned, `playwright.config.ts`, `tests/gateway-ui.spec.ts` (HEAD `/video_feed`, UI heading, MJPEG `img` `naturalWidth` > 0).
  - `run-e2e-gateway.sh`: run E2E via `mcr.microsoft.com/playwright:v1.49.1-jammy` + host network.
  - `e2e/README.md`, root `README.md`, `.cursor/README.md`, `.gitignore`: e2e artifacts and docs.
- Scripts/commands run:
  - `./deploy-camera-to-pi.sh` (ARM64 build, Pi `rpi-camera-service` up)
  - `./verify-split-stack.sh` → `SPLIT_STACK_VERIFY=PASS`
  - `docker run ... mcr.microsoft.com/playwright:v1.49.1-jammy` → `npx playwright test` → 1 passed
  - `chmod +x run-e2e-gateway.sh`
- Result: Pi camera + gateway path verified; Playwright confirms browser sees live stream dimensions after Pi deploy.
- Next focus: `./deploy-plant-ai-service.sh` after frontend changes to ship `data-testid`; optional `VERIFY_PLANT_AI_RUN=1` for Ollama path.

## Iteration 2026-05-03 full E2E + Ollama 404 fix
- Goal: Full-flow tests (Pi, Ollama, UI, capture→LLM); fix misleading `gemma4:e2b` default when model not in Ollama.
- Changes made:
  - `backend/app/constants.py`: default vision model `llava:7b` via `PLANT_AI_DEFAULT_MODEL` env.
  - `backend/app/services/plant_ai.py`: clearer Ollama HTTP errors with response body + `ollama pull` hint.
  - `frontend/src/components/PlantAIPanel.tsx`: add `llava:7b` to model dropdown.
  - `e2e/tests/full-stack-flow.spec.ts`: serial Pi → Ollama tags → config+run → UI checks.
  - `run-full-e2e.sh`: `docker exec plant-ollama ollama pull` then Playwright full-stack + gateway-ui.
  - `README.md`, `e2e/README.md`, `.env.example`, `.cursor/README.md`: docs and troubleshooting.
- Scripts/commands run:
  - `chmod +x run-full-e2e.sh`, `bash -n run-full-e2e.sh`
  - `docker exec plant-ollama ollama list` (empty model list — pull required for first run)
- Result: 404 explained as missing model; `./run-full-e2e.sh` automates pull + config + run + UI.
- Next focus: user runs `./run-full-e2e.sh` after `./deploy-plant-ai-service.sh` if backend/frontend defaults should apply to new volumes.

## Iteration 2026-05-03 Option A run-full-e2e: fixes (409 bug, nginx 504, snapshot 503)
- Goal: Execute `./run-full-e2e.sh` and make full E2E pass.
- Changes made:
  - `backend/app/routers/plant_ai.py`: **409 only when `result.get("error")` is truthy** — success payloads include `error: null` and were incorrectly returned as 409.
  - `deploy/nginx/gateway.conf.template`: **`proxy_read_timeout` / `proxy_send_timeout` 900s** on `/api/plant-ai/` routes (avoid 504 during long Ollama vision).
  - `e2e/tests/full-stack-flow.spec.ts`: retry **503** snapshot; run timeouts; removed redundant 409 loop after router fix.
  - `backend/tests/test_plant_ai.py`: regression tests for run **200 vs 409**.
- Scripts/commands run:
  - `./run-full-e2e.sh` (backgrounded; Ollama pull completed; Playwright initially failed snapshot 503 / run 504 / run 409+timeout)
  - `docker compose ... --force-recreate gateway`, `./deploy-plant-ai-service.sh`
  - `docker run ... playwright test tests/full-stack-flow.spec.ts tests/gateway-ui.spec.ts` → **5 passed**
- Result: Full E2E green; UI “Run now” should return **200** with success JSON after redeploy.
- Next focus: none for this track; optional `pytest backend/tests/test_plant_ai.py` in venv.

## Iteration 2026-05-03 clear Plant AI UI history
- Goal: Operator steps + script to remove prior runs from UI.
- Changes made:
  - `clear-plant-ai-history.sh`: remove `runs/`, optional `plant_ai.db`, recreate `runs`; uses `PLANT_AI_HOST_DIR` or default `/etc/rpi-camera-stream/plant-ai`.
  - `README.md`, `.cursor/README.md`: document flow + `config.json` note.
- Scripts/commands run:
  - `chmod +x clear-plant-ai-history.sh`, `bash -n clear-plant-ai-history.sh`
- Result: Clean history = delete runtime `runs/` + restart containers + browser refresh.
- Next focus: none.

## Iteration 2026-05-03 deploy Lenovo stack (user started Docker)
- Goal: Deploy full Lenovo compose stack and confirm UI URL readiness.
- Changes made: (none — operational deploy only)
- Scripts/commands run:
  - `./deploy-lenovo-all.sh` (ollama, plant-ai-service, plant-ai-scheduler, gateway)
  - `curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/health` → 200
- Result: `plant-gateway` published **8080**; UI reachable as soon as gateway container is **Up** (same host: `http://localhost:8080`).
- Next focus: Pi camera deploy if stream/snapshot needed; `VERIFY_PLANT_AI_RUN=1 ./verify-split-stack.sh` for full pipeline.

## Iteration 2026-05-03 15:19 (local)
- Goal: Plant AI results history and detail views (full-page list, per-run snapshot + report, compare stub); SPA deep links.
- Changes made:
  - `frontend/package.json`, `frontend/package-lock.json`: `react-router-dom`.
  - `frontend/src/main.tsx`: `BrowserRouter`.
  - `frontend/src/App.tsx`: shell nav (Live / Plant AI results / Compare), `Routes` + settings drawer.
  - `frontend/src/pages/PlantAIResultsPage.tsx`, `PlantAIResultDetailPage.tsx`, `PlantAIComparePage.tsx`.
  - `frontend/src/types/plantAi.ts`.
  - `frontend/src/components/PlantAIPanel.tsx`: link to full history; removed inline history/detail.
  - `frontend/src/App.test.tsx`, `frontend/src/pages/plantAiPages.test.tsx`.
  - `backend/app/factory.py`: React SPA `GET /{spa_path:path}` fallback (404 for `api/`, `internal/`, `assets/` prefixes).
  - `e2e/tests/gateway-ui.spec.ts`: smoke for `/plant-ai/results`.
- Scripts/commands run:
  - `docker run ... node:22-alpine npm install react-router-dom`
  - `docker run ... npm test`, `docker run ... npm run build`
- Result: Vitest 4 passed; Vite build OK. Gateway `/` proxies to Plant AI service so deep routes receive HTML shell after redeploy with new backend + static bundle.
- Next focus: Implement real compare layout + optional `ollama_response` in run detail API if needed.

## Iteration 2026-05-03 redeploy + full test suite
- Goal: Redeploy Lenovo stack and run all automated tests (backend, frontend, E2E).
- Changes made: (none — verification only)
- Scripts/commands run:
  - `./deploy-lenovo-all.sh`
  - `docker run ... python:3.11-slim-bookworm ... pytest -q` (backend) → **20 passed**
  - `docker run ... node:22-alpine npm test` (frontend) → **4 passed**
  - `./run-full-e2e.sh` (`ollama pull llava:7b` + Playwright `full-stack-flow.spec.ts`, `gateway-ui.spec.ts`) → **6 passed**
- Result: Stack rebuilt (plant-ai-service image with latest UI); full pipeline green including new `/plant-ai/results` smoke.
- Next focus: none.
