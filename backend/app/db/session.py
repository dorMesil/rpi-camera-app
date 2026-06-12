from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.db.models import Base


def _normalize_sqlite_url(url: str) -> str:
    if url.startswith("sqlite+aiosqlite"):
        return url.replace("sqlite+aiosqlite:", "sqlite:", 1)
    return url


@lru_cache
def get_engine(database_url: str) -> Engine:
    url = _normalize_sqlite_url(database_url)
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    engine = create_engine(url, connect_args=connect_args, future=True)
    return engine


def init_db(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)


def get_session_factory(database_url: str) -> sessionmaker:
    engine = get_engine(database_url)
    init_db(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def ensure_parent_dir_for_sqlite(database_url: str) -> None:
    url = _normalize_sqlite_url(database_url)
    if url.startswith("sqlite:///") and "///" in url:
        path_part = url.split("sqlite:///", 1)[-1]
        if path_part and not path_part.startswith(":memory:"):
            Path(path_part).parent.mkdir(parents=True, exist_ok=True)
