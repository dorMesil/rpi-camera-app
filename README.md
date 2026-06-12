# Raspberry Pi Camera + Plant AI Assist

Local video streaming with optional **Plant AI** (vision model via Ollama): daily or manual shelf analysis, artifact storage, and history in the web UI.

## Repository layout

| Area | Path |
|------|------|
| FastAPI backend | `backend/app/` (routers, services, `main*.py` entrypoints) |
| React UI (default in Docker) | `frontend/` → built to `frontend/dist/` ([`frontend/README.md`](frontend/README.md)) |
| Legacy Jinja UI | `templates/index.html` |
| Python deps | `backend/requirements.txt` |
| Monolith compose (all-in-one) | `docker-compose.yml` |
| Split: Pi camera only | `docker-compose.pi.yml` |
| Split: Lenovo (Ollama + Plant AI + gateway) | `docker-compose.lenovo.yml` |
| Gateway template | `deploy/nginx/gateway.conf.template` |
| Rollout / rollback | `docs/three-service-rollout.md` |

## Architectures

### A) Monolith (single container on the Pi)

One process serves stream, camera config, Plant AI APIs, UI, and in-process scheduler. Ollama can run on the Pi host and be reached via `host.docker.internal` (see `docker-compose.yml`).

```bash
cd rpi-camera-app
docker compose build
docker compose up -d
```

Open: `http://<raspberry-pi-ip>:5000`

### B) Split stack (recommended for “Pi camera + laptop Ollama + laptop app”)

| Where | What runs | Typical URL |
|-------|-----------|----------------|
| **Raspberry Pi** | Camera service: stream, `/api/config`, `POST /internal/snapshot` | `http://<pi-ip>:5000` |
| **Laptop (Lenovo)** | Ollama, Plant AI API/UI, scheduler worker, Nginx gateway | Gateway: `http://<laptop-ip>:8080` |

- Browser traffic goes to the **gateway** on the laptop. Nginx routes `/video_feed` and `/api/config` to the Pi, and `/`, `/api/plant-ai/*` to Plant AI on the laptop.
- Plant AI uses **`SNAPSHOT_SOURCE=remote`** and **`CAMERA_SERVICE_URL`** to fetch JPEGs from the Pi snapshot endpoint.
- Ollama runs on the laptop (`docker-compose.lenovo.yml` service `ollama`); Plant AI uses **`OLLAMA_BASE_URL`** (e.g. `http://ollama:11434` inside Compose).

Configure laptop-side URLs in a project **`.env`** (Compose reads it automatically):

```env
CAMERA_SERVICE_URL=http://<pi-ip>:5000
CAMERA_UPSTREAM=http://<pi-ip>:5000
```

Optional shared secret for mutating camera APIs / internal calls: set **`INTERNAL_API_TOKEN`** (and **`API_TOKEN`** for public API if used) consistently on Pi camera service and Lenovo Plant AI + scheduler.

Copy **`.env.example`** to **`.env`** and fill in IPs and tokens. Deploy scripts **`source` that file** so you do not need to `export` variables manually.

Per-service deploy scripts (from repo root):

```bash
chmod +x deploy-*.sh deploy-lib.sh verify-split-stack.sh

# Camera on Pi — pick one:
# A) Build ARM64 on your dev machine, copy image to Pi, start camera-service (like ./deploy-to-pi.sh)
./deploy-camera-to-pi.sh
# B) Build/pull on the Pi host and compose up (requires Docker on Pi)
./deploy-camera-service.sh

# On laptop (after .env has CAMERA_* URLs)
./deploy-ollama-service.sh
./deploy-plant-ai-service.sh
./deploy-plant-ai-scheduler.sh
./deploy-gateway-service.sh

# Or one shot on the laptop (runs the four Lenovo scripts in order):
./deploy-lenovo-all.sh
```

HTTP smoke test after deploy (override URLs if needed):

```bash
PI_URL=http://<pi-ip>:5000 GATEWAY_URL=http://<laptop-ip>:8080 ./verify-split-stack.sh
```

End-to-end check (Pi snapshot → Plant AI → Ollama chat, can take minutes on first model load):

```bash
# Ensure Docker is running on the laptop, Lenovo stack is up, Pi camera is reachable, and the
# configured vision model exists in Ollama (see GET /api/plant-ai/config → model; pull with ollama pull …).
VERIFY_PLANT_AI_RUN=1 PI_URL=... GATEWAY_URL=... ./verify-split-stack.sh
# Optional: VERIFY_PLANT_AI_RUN_TIMEOUT_SECONDS=600 if your GPU is slow
# If API_TOKEN is set in .env, the script sends Authorization: Bearer automatically.
```

**Aggregated split-stack status** (camera reachability + Ollama from Plant AI’s perspective): `GET /api/system/status` on Plant AI or through the gateway (same path). Returns **503** when either dependency probe fails; **`/api/system/status-lite`** skips remote probes (config snapshot only).

See **`docs/three-service-rollout.md`** for order, smoke checks, and rollback.

## Security (split stack and internal snapshot)

- When **`INTERNAL_API_TOKEN`** is non-empty, **`POST /internal/snapshot`** requires **`Authorization: Bearer <token>`** or **`X-Internal-Token: <token>`**. The Plant AI service sends this automatically when `INTERNAL_API_TOKEN` is set in its environment.
- **`API_TOKEN`** (via `MutatingAuthMiddleware`) protects other mutating routes (e.g. `POST /api/config`, `POST /api/plant-ai/config`) but **does not** apply to `/internal/*`, so you can use a dedicated internal secret without exposing it to browser clients.
- **Production**: set a strong `INTERNAL_API_TOKEN` on Pi + laptop; restrict Pi port 5000 to your LAN or VPN; consider a reverse proxy allowlist in front of the Pi if it is Internet-facing.
- If `INTERNAL_API_TOKEN` is **unset**, `/internal/snapshot` remains open (development convenience only).

## Deploy to Raspberry Pi (monolith image + remote run)

Legacy flow: build ARM64 image, copy to Pi, run single container (still supported).

```bash
cd rpi-camera-app
chmod +x deploy-to-pi.sh
./deploy-to-pi.sh
```

Overrides example:

```bash
USER_NAME=dorpi HOST=192.168.0.216 PORT=5000 CAMERA_SOURCE=/dev/video0 CAMERA_BACKEND=v4l2 CAMERA_WIDTH=3280 CAMERA_HEIGHT=2464 STREAM_FPS=10 JPEG_QUALITY=70 RETRY_DELAY_SECONDS=0.1 ./deploy-to-pi.sh
```

Verify until checks pass:

```bash
chmod +x deploy-and-verify-pi.sh
./deploy-and-verify-pi.sh
```

Windows: `deploy-to-pi.ps1`.

## Low-latency profile

- `STREAM_FPS=10` (up to `15` if CPU/network allow)
- `JPEG_QUALITY=70` (try `65–75`)
- `RETRY_DELAY_SECONDS=0.1`
- Match **`CAMERA_RESOLUTION`** preset to hardware (see stream settings in UI / `stream.env`).

## Configure stream from web UI

Open the **menu** (top-right), adjust sections (Capture, Stream, Picture, etc.), **Apply** to persist and restart the pipeline.

- In-container path: `/app/runtime/stream.env`
- On Pi host: **`/etc/rpi-camera-stream/stream.env`** (bind mount)
- **`CAPTURE_MODE=rpicam`** for CSI; Docker should mount **`/dev`** and **`/run/udev:/run/udev:ro`** (see compose / deploy scripts).

Reset host config:

```bash
sudo rm -f /etc/rpi-camera-stream/stream.env
sudo touch /etc/rpi-camera-stream/stream.env
```

## Iterative latency test loop

1. Baseline: clock in frame, note median/max delay for 2–3 minutes.  
2. Change one variable (backend, `STREAM_FPS`, `JPEG_QUALITY`, client reconnect).  
3. Redeploy, re-measure CPU and effective FPS.  
4. Keep or roll back single changes.  
5. Stop when latency target met or gains plateau.  
6. Soak: 30 minutes, two clients, confirm delay does not drift.

## Debug camera on the Pi (from dev machine)

```bash
cd rpi-camera-app
chmod +x debug-remote-pi.sh
./debug-remote-pi.sh
```

```bash
USER_NAME=dorpi HOST=192.168.0.216 CONTAINER_NAME=rpi-camera-stream ./debug-remote-pi.sh
```

## Run backend locally (without Docker)

```bash
cd rpi-camera-app
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
export PYTHONPATH=backend
export RUNTIME_CONFIG_PATH=/tmp/stream.env
export PLANT_AI_RUNTIME_DIR=/tmp/plant-ai
# optional: UI_MODE=react STATIC_DIR=frontend/dist after npm run build
uvicorn app.main:create_app --factory --host 0.0.0.0 --port 5000
```

For USB-style capture in dev:

```bash
export CAMERA_SOURCE=/dev/video0
export CAMERA_BACKEND=v4l2
export CAPTURE_MODE=opencv
```

Open `http://localhost:5000` (or from Windows: `http://127.0.0.1:5000` if port-forwarded).

## Useful commands

```bash
docker compose logs -f
docker compose down

docker compose -f docker-compose.pi.yml logs -f
docker compose -f docker-compose.lenovo.yml logs -f
```

## Quick troubleshooting

- Blank stream: camera enabled and correct `CAPTURE_MODE`; CSI needs **`rpicam`** + udev mount.  
- **`CAPTURE_MODE=opencv`**: match **`CAMERA_RESOLUTION`** to device modes.  
- Busy camera: stop other consumers, `docker compose down`, then `up -d`.  
- **Split stack**: confirm Pi reachable from laptop (`curl http://<pi-ip>:5000/health`), `.env` has `CAMERA_SERVICE_URL` / `CAMERA_UPSTREAM`, and gateway port **8080** not blocked.  
- Plant AI snapshot failures: check `POST http://<pi-ip>:5000/internal/snapshot` and `INTERNAL_API_TOKEN` if enabled.
- **Plant AI `404` on Ollama `/api/chat`**: almost always the **model name is not pulled** (`ollama list` empty or missing tag). Pull a vision model, e.g. `docker exec plant-ollama ollama pull llava:7b`, then select it in Plant AI settings or run **`./run-full-e2e.sh`**.
- **`401` on `/internal/snapshot`**: Pi has `INTERNAL_API_TOKEN` set but caller (Plant AI container or `verify-split-stack.sh`) did not send the same token — align env on Pi and laptop or export `INTERNAL_API_TOKEN` before running the verify script.

## Clear Plant AI history (empty “History” in the UI)

History and reports come from **`runs/*`** under the Plant AI runtime directory (on the Lenovo host that path is usually **`/etc/rpi-camera-stream/plant-ai`**, the same folder mounted into **`plant-ai-service`**). There is no separate browser cache for the list.

```bash
chmod +x clear-plant-ai-history.sh
./clear-plant-ai-history.sh
docker restart plant-ai-service plant-ai-scheduler
```

Then **refresh the page** (F5). To also reset saved Plant AI **settings** (model, schedule, etc.), delete or edit **`config.json`** in that same directory instead of only `runs/`. If you use **`USE_SQLITE_INDEX=1`**, the script removes **`plant_ai.db`** when present.

## E2E (Playwright): gateway UI + live stream

After Pi camera + Lenovo gateway are up, browser tests can confirm the MJPEG image shows frames.

See **`e2e/README.md`**. Quick path (Docker, no local npm): **`./run-e2e-gateway.sh`** with **`PLAYWRIGHT_BASE_URL`** (default `http://127.0.0.1:8080`).

### Full stack (Pi + Ollama + capture → LLM → response + UI)

From repo root (pulls **`E2E_OLLAMA_MODEL`** into **`plant-ollama`**, then runs Playwright):

```bash
chmod +x run-full-e2e.sh
./run-full-e2e.sh
```

Requires **`.env`** with **`CAMERA_SERVICE_URL`** or **`PI_URL`**. Overrides: **`E2E_OLLAMA_MODEL`** (default `llava:7b`), **`OLLAMA_PUBLIC_URL`** (default `http://127.0.0.1:11434`), **`PLAYWRIGHT_BASE_URL`**, **`INTERNAL_API_TOKEN`** / **`API_TOKEN`** if you use them.

If **Run now** fails with **404** on **`/api/chat`**, the vision model is usually **not installed** in Ollama (or the name does not exist). Run **`docker exec plant-ollama ollama pull llava:7b`**, pick that model in Plant AI settings (or rely on **`./run-full-e2e.sh`** which sets config before the run test).

## Cursor workflows

Agent rules and slash-style command docs live under **`.cursor/`** (see `.cursor/README.md`).
