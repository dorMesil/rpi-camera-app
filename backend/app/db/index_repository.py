from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import PlantAIRunRow

logger = logging.getLogger(__name__)


class PlantAIRunIndexRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def upsert_from_metadata(self, metadata: dict[str, Any]) -> None:
        run_id = str(metadata.get("run_id", ""))
        if not run_id:
            return
        session: Session = self._session_factory()
        try:
            row = session.scalar(select(PlantAIRunRow).where(PlantAIRunRow.run_id == run_id))
            if row is None:
                row = PlantAIRunRow(run_id=run_id)
                session.add(row)
            row.status = str(metadata.get("status", "unknown"))
            row.trigger = str(metadata.get("trigger", "manual"))
            row.started_at = metadata.get("started_at")
            row.finished_at = metadata.get("finished_at")
            row.summary = metadata.get("summary")
            row.error = metadata.get("error")
            if "has_snapshot" in metadata:
                row.has_snapshot = bool(metadata["has_snapshot"])
            session.commit()
        except Exception:
            session.rollback()
            logger.exception("Failed to upsert Plant AI run index for %s", run_id)
        finally:
            session.close()

    def list_runs(self, limit: int = 500) -> list[dict[str, Any]]:
        session: Session = self._session_factory()
        try:
            rows = session.scalars(
                select(PlantAIRunRow).order_by(PlantAIRunRow.id.desc()).limit(limit)
            ).all()
            out = []
            for r in rows:
                out.append({
                    "run_id": r.run_id,
                    "status": r.status,
                    "trigger": r.trigger,
                    "started_at": r.started_at,
                    "finished_at": r.finished_at,
                    "summary": r.summary or r.error or "",
                    "has_snapshot": r.has_snapshot,
                })
            return out
        finally:
            session.close()

    def update_has_snapshot(self, run_id: str, has_snapshot: bool) -> None:
        session: Session = self._session_factory()
        try:
            row = session.scalar(select(PlantAIRunRow).where(PlantAIRunRow.run_id == run_id))
            if row:
                row.has_snapshot = has_snapshot
                session.commit()
        except Exception:
            session.rollback()
            logger.exception("Failed to update has_snapshot for %s", run_id)
        finally:
            session.close()
