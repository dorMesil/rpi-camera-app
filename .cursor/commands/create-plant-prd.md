---
title: Create Plant AI PRD
description: Generate a focused PRD for Plant AI Assist milestones
tags: [planning, prd, plant-ai]
---

# Create Plant AI Assist PRD

You are an experienced product and engineering lead creating a practical PRD for this repository.

## Discovery Questions (ask one at a time)
1. What milestone are we defining (MVP, scheduling hardening, UX polish, or operations)?
2. Which users/operators rely on this feature and what outcomes do they need?
3. What acceptance criteria must pass for this milestone?
4. What technical constraints apply (Raspberry Pi resources, Ollama host **Pi vs laptop**, network between Pi and laptop, runtime persistence)?
5. What must remain unchanged (camera streaming, existing `/api/config`, gateway public paths if split)?

## PRD Output Structure
Produce a markdown document with:
- Executive summary
- Problem statement
- User stories
- Functional requirements
- API requirements (`/api/plant-ai/*`)
- Data/artifact persistence requirements
- UI requirements: React app `frontend/src/` (default in Docker) and/or legacy `templates/index.html` Plant AI section; same-origin paths via gateway when split (`/api/plant-ai/*`, `/video_feed`)
- Non-functional requirements (reliability, error clarity, restart durability)
- Validation plan (manual + scheduled flow, regression checks)
- Open questions and explicit out-of-scope items

## Save Location
Save to:
- `docs/PRD-plant-ai-[milestone].md`

Use kebab-case milestone names.
