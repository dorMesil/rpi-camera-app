---
title: Document Iteration
description: Capture git evidence and append a structured iteration entry to session history
tags: [documentation, context, history]
---

# Document Iteration Workflow

Generate a concise end-of-iteration entry in `.cursor/session-history.md`.

## Step 1: Gather Evidence
Run:

```bash
git status
git diff
git diff --cached
git log --oneline -10
```

If needed, also include:

```bash
git diff --stat
```

## Step 2: Summarize the Iteration
Extract:
- Goal addressed
- Files changed (full paths or repo-relative paths)
- Behavior added/changed
- Scripts/commands executed
- Result and next focus
- Service scope touched (`camera`, `plant-ai`, `gateway`, `ollama`, `scheduler`)

Include exact script names when used, especially:
- `./deploy-to-pi.sh`
- `./deploy-and-verify-pi.sh`
- `./deploy-camera-service.sh`
- `./deploy-ollama-service.sh`
- `./deploy-plant-ai-service.sh`
- `./deploy-plant-ai-scheduler.sh`
- `./deploy-gateway-service.sh`
- `./deploy-lenovo-all.sh`
- `./verify-split-stack.sh`
- `docker compose -f docker-compose.yml ...`
- `docker compose -f docker-compose.pi.yml ...`
- `docker compose -f docker-compose.lenovo.yml ...`

## Step 3: Append History Entry
Append at end of `.cursor/session-history.md` using this structure:

```md
## Iteration YYYY-MM-DD HH:MM (local)
- Goal:
- Changes made:
  - `path/to/file`
- Scripts/commands run:
  - `git status`
- Result:
- Next focus:
```

Do not overwrite previous entries.
