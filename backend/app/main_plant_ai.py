from __future__ import annotations

from app.factory import create_plant_ai_app
from app.settings import get_settings


def create_app():
    return create_plant_ai_app()


if __name__ == "__main__":
    import uvicorn

    s = get_settings()
    uvicorn.run("app.main_plant_ai:create_app", factory=True, host=s.host, port=s.port, workers=1)
