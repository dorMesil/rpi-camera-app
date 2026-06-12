# Cursor Workflow Pack for Plant AI Assist

This `.cursor` pack supports implementation and operations for **camera streaming**, **Plant AI Assist**, and the **split (Pi + laptop) architecture**.

## Architecture reference

- **Monolith**: single container on the Pi — `docker-compose.yml`, entrypoint `app.main:create_app`.
- **Split**: Pi camera service (`docker-compose.pi.yml`, `app.main_camera:create_app`) + laptop stack (`docker-compose.lenovo.yml`: Ollama, Plant AI API/UI, scheduler, Nginx gateway). See repo **`README.md`** and **`docs/three-service-rollout.md`**.

## Files

### Rules

- **`rules/plant-ai-expert.mdc`**  
  Domain guardrails: Plant AI APIs, artifacts, scheduler behavior, non-regressions. Paths point at `backend/app/` and compose files.

- **`rules/context-tracking.mdc`**  
  Requires iteration logging in `.cursor/session-history.md` and lists deploy scripts to record when used.

### Commands

| Command doc | Purpose |
|-------------|---------|
| `commands/create-plant-prd.md` | PRD for Plant AI milestones (`docs/PRD-plant-ai-*.md`) |
| `commands/dev-camera-service.md` | Pi-only camera API + `/internal/snapshot` |
| `commands/dev-gateway-routing.md` | Nginx gateway routes and upstream checks |
| `commands/dev-plant-backend.md` | Lenovo Plant AI service + scheduler + remote snapshot |
| `commands/dev-plant-frontend.md` | UI (React + legacy template) behind gateway |
| `commands/qa-plant-backend.md` | API, persistence, split-service failure modes |
| `commands/qa-plant-frontend.md` | UX + gateway same-origin checks |
| `commands/document-iteration.md` | Append `.cursor/session-history.md` with evidence |

## Recommended loop

1. **`/create-plant-prd`** when starting a major milestone.  
2. **`/dev-camera-service`** or **`/dev-plant-backend`** + **`/dev-plant-frontend`** depending on slice.  
3. **`/qa-plant-backend`** and **`/qa-plant-frontend`**.  
4. **`/document-iteration`**.

For split deployments, also follow **`/dev-gateway-routing`** after stack changes.

## Repository paths used by commands

- **Backend**: `backend/app/` (`main.py`, `main_camera.py`, `main_plant_ai.py`, `main_scheduler.py`, `factory.py`, `routers/`, `services/`)
- **Frontend**: `frontend/src/`, `frontend/dist/` (built UI)
- **Legacy UI**: `templates/index.html`
- **Deps**: `backend/requirements.txt`
- **Compose**: `docker-compose.yml`, `docker-compose.pi.yml`, `docker-compose.lenovo.yml`
- **Gateway**: `deploy/nginx/gateway.conf.template`
- **Docs**: `docs/three-service-rollout.md`, `docs/PRD-plant-ai-*.md`
- **Deploy**: `deploy-to-pi.sh`, `deploy-and-verify-pi.sh`, `deploy-camera-to-pi.sh`, `deploy-camera-service.sh`, `deploy-ollama-service.sh`, `deploy-plant-ai-service.sh`, `deploy-plant-ai-scheduler.sh`, `deploy-gateway-service.sh`, `deploy-lenovo-all.sh`, `verify-split-stack.sh`, `run-e2e-gateway.sh`, `run-full-e2e.sh`, `clear-plant-ai-history.sh`, `deploy-lib.sh`
- **Env template**: `.env.example` (copy to `.env` for compose + `load_project_env` in deploy scripts)
- **History**: `.cursor/session-history.md`
- **Plan**: `.cursor/plans/plant_ai_assist_rollout_e53fe1ff.plan.md`
