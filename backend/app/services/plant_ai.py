from __future__ import annotations

import base64
import json
import logging
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Optional, TYPE_CHECKING

import requests as http_requests

from app.constants import PLANT_AI_PROMPTS, PLANT_AI_PROMPT_V1
from app.exceptions import SnapshotCaptureError
from app.services.snapshot_provider import SnapshotProvider
from app.stores.plant_ai_config import PlantAIConfigStore

if TYPE_CHECKING:
    from app.db.index_repository import PlantAIRunIndexRepository

logger = logging.getLogger(__name__)


class PlantAIService:
    def __init__(
        self,
        plant_config: PlantAIConfigStore,
        snapshot_provider: SnapshotProvider,
        runs_dir: Path,
        on_run_finished: Callable[[dict[str, Any]], None] | None = None,
        index_repo: PlantAIRunIndexRepository | None = None,
    ) -> None:
        self.plant_config = plant_config
        self.snapshot_provider = snapshot_provider
        self.runs_dir = runs_dir
        self.on_run_finished = on_run_finished
        self.index_repo = index_repo
        self.run_lock = threading.Lock()
        self._running_run_id: Optional[str] = None

    @staticmethod
    def _generate_run_id() -> str:
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        suffix = uuid.uuid4().hex[:4]
        return f"{ts}-{suffix}"

    def _run_dir(self, run_id: str) -> Path:
        return self.runs_dir / run_id

    def _call_ollama(self, image_b64: str, prompt: str, cfg: dict[str, Any]) -> dict[str, Any]:
        url = cfg["ollama_url"] + "/api/chat"
        payload = {
            "model": cfg["model"],
            "messages": [
                {"role": "user", "content": prompt, "images": [image_b64]},
            ],
            "stream": False,
        }
        resp = http_requests.post(url, json=payload, timeout=300)
        if not resp.ok:
            body = (resp.text or "")[:1200]
            raise http_requests.HTTPError(
                f"Ollama HTTP {resp.status_code} for {url!r} (model={cfg.get('model')!r}). "
                f"Pull the model on the Ollama host, e.g. `ollama pull {cfg.get('model')}`. Body: {body!r}",
                response=resp,
            )
        return resp.json()

    def execute_run(self, trigger: str = "manual", request_id: str | None = None) -> dict[str, Any]:
        if not self.run_lock.acquire(blocking=False):
            return {"error": "A run is already in progress", "run_id": self._running_run_id}

        run_id = self._generate_run_id()
        self._running_run_id = run_id
        run_dir = self._run_dir(run_id)
        run_dir.mkdir(parents=True, exist_ok=True)

        metadata: dict[str, Any] = {
            "run_id": run_id,
            "trigger": trigger,
            "started_at": datetime.now().isoformat(),
            "status": "running",
            "error": None,
        }

        try:
            logger.info("plant_ai_run_started run_id=%s trigger=%s request_id=%s", run_id, trigger, request_id)
            cfg = self.plant_config.snapshot()
            prompt_version = cfg.get("prompt_template_version", "v1")
            prompt_text = PLANT_AI_PROMPTS.get(prompt_version, PLANT_AI_PROMPT_V1)

            try:
                jpeg = self.snapshot_provider.capture_snapshot(request_id=request_id)
            except SnapshotCaptureError as exc:
                metadata["status"] = "failed"
                metadata["error"] = str(exc)
                return metadata
            if jpeg is None:
                metadata["status"] = "failed"
                metadata["error"] = "Camera capture failed (no frame)"
                return metadata

            (run_dir / "snapshot.jpg").write_bytes(jpeg)
            image_b64 = base64.b64encode(jpeg).decode("ascii")

            prompt_data = {"version": prompt_version, "text": prompt_text}
            (run_dir / "prompt.json").write_text(json.dumps(prompt_data, indent=2), encoding="utf-8")

            ollama_req = {
                "model": cfg["model"],
                "ollama_url": cfg["ollama_url"],
                "prompt_version": prompt_version,
                "image_size_bytes": len(jpeg),
            }
            (run_dir / "ollama-request.json").write_text(json.dumps(ollama_req, indent=2), encoding="utf-8")

            try:
                ollama_resp = self._call_ollama(image_b64, prompt_text, cfg)
                (run_dir / "ollama-response.json").write_text(
                    json.dumps(ollama_resp, indent=2, default=str), encoding="utf-8"
                )
            except http_requests.RequestException as exc:
                metadata["status"] = "failed"
                metadata["error"] = f"Ollama request failed: {exc}"
                error_resp = {"error": str(exc), "type": type(exc).__name__}
                (run_dir / "ollama-response.json").write_text(
                    json.dumps(error_resp, indent=2), encoding="utf-8"
                )
                return metadata

            report_text = ""
            if "message" in ollama_resp and "content" in ollama_resp["message"]:
                report_text = ollama_resp["message"]["content"]

            report_data = {
                "model": cfg["model"],
                "prompt_version": prompt_version,
                "report_text": report_text,
                "generated_at": datetime.now().isoformat(),
            }
            (run_dir / "report.json").write_text(json.dumps(report_data, indent=2), encoding="utf-8")
            (run_dir / "report.md").write_text(report_text, encoding="utf-8")

            metadata["status"] = "success"
            metadata["summary"] = report_text[:200] + ("..." if len(report_text) > 200 else "")

        except Exception as exc:
            logger.exception("Plant AI run %s failed unexpectedly request_id=%s", run_id, request_id)
            metadata["status"] = "failed"
            metadata["error"] = str(exc)
        finally:
            metadata["finished_at"] = datetime.now().isoformat()
            metadata["has_snapshot"] = (run_dir / "snapshot.jpg").exists()
            self._write_metadata(run_dir, metadata)
            self._notify_index(metadata)
            logger.info(
                "plant_ai_run_finished run_id=%s status=%s request_id=%s",
                run_id,
                metadata.get("status"),
                request_id,
            )
            self._running_run_id = None
            self.run_lock.release()

        return metadata

    def _notify_index(self, metadata: dict[str, Any]) -> None:
        meta = dict(metadata)
        if self.index_repo is not None:
            try:
                self.index_repo.upsert_from_metadata(meta)
            except Exception:
                logger.exception("SQLite index upsert failed")
        if self.on_run_finished:
            try:
                self.on_run_finished(meta)
            except Exception:
                logger.exception("on_run_finished callback failed")

    @staticmethod
    def _write_metadata(run_dir: Path, metadata: dict[str, Any]) -> None:
        (run_dir / "run-metadata.json").write_text(
            json.dumps(metadata, indent=2, default=str) + "\n", encoding="utf-8"
        )

    def get_history(self) -> list[dict[str, Any]]:
        if self.index_repo is not None:
            return self.index_repo.list_runs()
        if not self.runs_dir.exists():
            return []
        runs = []
        for entry in sorted(self.runs_dir.iterdir(), reverse=True):
            meta_path = entry / "run-metadata.json"
            if not meta_path.exists():
                continue
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                runs.append({
                    "run_id": meta.get("run_id", entry.name),
                    "status": meta.get("status", "unknown"),
                    "trigger": meta.get("trigger", "unknown"),
                    "started_at": meta.get("started_at"),
                    "finished_at": meta.get("finished_at"),
                    "summary": meta.get("summary", meta.get("error", "")),
                    "has_snapshot": (entry / "snapshot.jpg").exists(),
                })
            except (json.JSONDecodeError, OSError):
                continue
        return runs

    def get_run_detail(self, run_id: str) -> Optional[dict[str, Any]]:
        run_dir = self._run_dir(run_id)
        meta_path = run_dir / "run-metadata.json"
        if not meta_path.exists():
            return None
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None

        detail: dict[str, Any] = dict(meta)
        detail["has_snapshot"] = (run_dir / "snapshot.jpg").exists()

        report_path = run_dir / "report.json"
        if report_path.exists():
            try:
                detail["report"] = json.loads(report_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass

        report_md = run_dir / "report.md"
        if report_md.exists():
            try:
                detail["report_md"] = report_md.read_text(encoding="utf-8")
            except OSError:
                pass

        artifacts = []
        for f in sorted(run_dir.iterdir()):
            if f.is_file():
                artifacts.append({"name": f.name, "size_bytes": f.stat().st_size})
        detail["artifacts"] = artifacts
        return detail

    def get_snapshot_path(self, run_id: str) -> Optional[Path]:
        snap = self._run_dir(run_id) / "snapshot.jpg"
        return snap if snap.exists() else None
