# Three-Service Rollout and Rollback

## Deployment Order
1. Deploy Pi **`camera-service`** (stream, `/api/config`, `POST /internal/snapshot`) so `CAMERA_SERVICE_URL` works from the laptop.
2. Deploy Lenovo **`ollama`**.
3. Deploy Lenovo **`plant-ai-service`** (set `SNAPSHOT_SOURCE=remote`, `CAMERA_SERVICE_URL`, `OLLAMA_BASE_URL` as in `docker-compose.lenovo.yml`).
4. Deploy Lenovo **`plant-ai-scheduler`**.
5. Deploy Lenovo **`gateway`** and send browser traffic to the gateway port (e.g. `:8080`).

## Smoke Gates Per Step
- Stream live: `GET /video_feed` returns multipart stream.
- Camera config: `GET/POST /api/config` succeeds.
- Gateway aggregate: `GET http://<gateway>/api/system/status` returns **200** when Pi `/health` and Ollama `/api/tags` succeed from Plant AI (otherwise **503** with probe details).
- Plant run: `POST /api/plant-ai/run` creates run metadata.
- Scheduler: one scheduled trigger per day.
- History detail: `GET /api/plant-ai/history/{run_id}` includes artifacts.

## Rollback Steps
1. Stop gateway routing switch and route traffic back to monolith.
2. Set `SNAPSHOT_SOURCE=local` in Plant AI service if remote camera calls fail.
3. Stop standalone scheduler and re-enable monolith scheduler.
4. Restore previous compose stack:
   - `docker compose -f docker-compose.yml up -d`
5. Verify legacy health:
   - `GET /health`
   - `GET /api/config`
   - `GET /api/plant-ai/history`

## Go/No-Go Checklist
- API compatibility maintained for `/api` and `/api/v1`.
- Request ID appears in gateway and upstream logs.
- Camera and Ollama failure modes surface actionable errors in UI.
- Runtime artifacts persist across service restarts.
- **`INTERNAL_API_TOKEN`** set in production on Pi + Lenovo services; `POST /internal/snapshot` returns **401** without the token (see root `README.md` Security).
