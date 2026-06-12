"""
Legacy entrypoint: prefer `uvicorn app.main:create_app --factory` with PYTHONPATH=backend
or run the Docker image (see Dockerfile).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    backend = root / "backend"
    sys.path.insert(0, str(backend))
    import uvicorn
    from app.settings import get_settings

    s = get_settings()
    port = int(os.getenv("PORT", str(s.port)))
    uvicorn.run(
        "app.main:create_app",
        factory=True,
        host=os.getenv("HOST", s.host),
        port=port,
        workers=1,
    )


if __name__ == "__main__":
    main()
