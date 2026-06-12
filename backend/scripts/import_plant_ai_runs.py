#!/usr/bin/env python3
"""One-shot import of filesystem Plant AI run-metadata.json rows into the SQLite index.

Usage (host or container with same env as the app):
  DATABASE_URL=sqlite:////path/to/plant_ai.db \
  PLANT_AI_RUNTIME_DIR=/app/runtime/plant-ai \
  PYTHONPATH=backend python3 backend/scripts/import_plant_ai_runs.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# Allow running as script
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(_ROOT / "backend"))

from app.db.index_repository import PlantAIRunIndexRepository  # noqa: E402
from app.db.session import ensure_parent_dir_for_sqlite, get_session_factory  # noqa: E402


def main() -> None:
    runs_root = Path(os.environ.get("PLANT_AI_RUNTIME_DIR", "/app/runtime/plant-ai"))
    runs_dir = runs_root / "runs"
    database_url = os.environ.get(
        "DATABASE_URL",
        "sqlite+aiosqlite:////app/runtime/plant-ai/plant_ai.db",
    )
    if not runs_dir.is_dir():
        print(f"Runs directory missing: {runs_dir}", file=sys.stderr)
        sys.exit(1)
    ensure_parent_dir_for_sqlite(database_url)
    factory = get_session_factory(database_url)
    repo = PlantAIRunIndexRepository(factory)
    count = 0
    for entry in sorted(runs_dir.iterdir(), reverse=True):
        if not entry.is_dir():
            continue
        meta_path = entry / "run-metadata.json"
        if not meta_path.exists():
            continue
        try:
            data = json.loads(meta_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        data["has_snapshot"] = (entry / "snapshot.jpg").exists()
        repo.upsert_from_metadata(data)
        count += 1
    print(f"Imported {count} runs into index.")


if __name__ == "__main__":
    main()
