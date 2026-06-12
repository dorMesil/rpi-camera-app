# Plant AI Assist + Camera — React frontend

This package builds the default web UI served by the FastAPI app when `UI_MODE=react` and `STATIC_DIR` points at `frontend/dist`.

## Layout

| File | Role |
|------|------|
| `src/App.tsx` | App shell; mounts stream, camera config, Plant AI |
| `src/components/StreamView.tsx` | MJPEG stream (`/video_feed`) |
| `src/components/CameraConfig.tsx` | Camera/stream settings (`/api/config`) |
| `src/components/PlantAIPanel.tsx` | Plant AI config, run, history, snapshot |
| `src/api.ts` | JSON helpers using **relative** API paths |
| `vite.config.ts` | Dev server proxy to backend (see `server.proxy`) |

## Local development

From repo root (with backend running on port 5000):

```bash
cd frontend
npm install
npm run dev
```

Vite proxies `/api`, `/video_feed`, `/health`, and `/ready` to the backend — see `vite.config.ts`.

## Production build

Dockerfile builds this automatically. Manual build:

```bash
cd frontend
npm ci
npm run build
```

Output: `frontend/dist/`.

## Split architecture (gateway on laptop)

Use the **gateway** URL in the browser (e.g. `http://<laptop-ip>:8080`) so `/video_feed` and `/api/plant-ai/*` resolve correctly. Hitting only the Plant AI container directly skips camera routes unless you proxy manually.

See repo root [`README.md`](../README.md) and [`docs/three-service-rollout.md`](../docs/three-service-rollout.md).
