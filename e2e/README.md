# Gateway E2E (Playwright)

Verifies the split-stack **gateway** URL: UI shell loads and the live MJPEG **`/video_feed`** is visible (image `naturalWidth` > 0).

**Full pipeline** (Pi health + snapshot, Ollama tags, `POST /api/plant-ai/config` to set the vision model, `POST /api/plant-ai/run` until `status: success`, then UI stream): from repo root run **`./run-full-e2e.sh`** (see root **`README.md`**).

## Prerequisites

- Lenovo stack up (`./deploy-lenovo-all.sh`), gateway on port **8080** by default.
- Pi camera service reachable from the laptop (same URLs as in repo **`.env`**: `CAMERA_UPSTREAM` / `CAMERA_SERVICE_URL`).

## Run

**`@playwright/test` is pinned to 1.49.1** so it matches the browsers inside **`mcr.microsoft.com/playwright:v1.49.1-jammy`**. If you upgrade the package, use the same Playwright version tag for Docker.

### Option A — no local Node (recommended)

From repo root (uses Docker; hits gateway on the host network):

```bash
chmod +x run-e2e-gateway.sh
PLAYWRIGHT_BASE_URL=http://127.0.0.1:8080 ./run-e2e-gateway.sh
```

Another host:

```bash
PLAYWRIGHT_BASE_URL=http://192.168.0.185:8080 ./run-e2e-gateway.sh
```

### Option B — local Node

```bash
cd e2e
npm install
npx playwright install chromium
PLAYWRIGHT_BASE_URL=http://127.0.0.1:8080 npm test
```

Optional: set **`API_TOKEN`** in the environment if your gateway stack requires it for mutating routes (these tests only **GET** `/` and `/video_feed`).
