# syntax=docker/dockerfile:1

FROM node:22-bookworm-slim AS frontend-build
WORKDIR /frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend

WORKDIR /app

# Install rpicam-apps on arm64 only. Use the image's dpkg arch (not Dockerfile TARGETARCH):
# native `docker build` on a Pi does not set TARGETARCH, so a previous ARG default broke Pi images.
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl gnupg libglib2.0-0; \
    ARCH="$(dpkg --print-architecture 2>/dev/null || true)"; \
    if [ -z "${ARCH}" ]; then ARCH="$(uname -m)"; fi; \
    if [ "${ARCH}" = "arm64" ] || [ "${ARCH}" = "aarch64" ]; then \
      curl -fsSL https://archive.raspberrypi.org/debian/raspberrypi.gpg.key \
        | gpg --dearmor -o /usr/share/keyrings/raspberrypi-archive-keyring.gpg; \
      echo "deb [signed-by=/usr/share/keyrings/raspberrypi-archive-keyring.gpg] http://archive.raspberrypi.org/debian/ bookworm main" \
        > /etc/apt/sources.list.d/raspberrypi.list; \
      apt-get update; \
      apt-get install -y --no-install-recommends rpicam-apps-core; \
    fi; \
    rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend ./backend
COPY templates ./templates
COPY --from=frontend-build /frontend/dist ./frontend/dist

ENV STATIC_DIR=/app/frontend/dist \
    UI_MODE=react \
    TEMPLATES_DIR=/app/templates

EXPOSE 5000

CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "5000", "--workers", "1"]
