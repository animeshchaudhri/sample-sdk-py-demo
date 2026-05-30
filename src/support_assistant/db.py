from __future__ import annotations

import logging

from sqlalchemy import create_engine, text

import evalkit

from .config import settings
from .observability import tracing_enabled

log = logging.getLogger(__name__)

engine = create_engine(settings.database_url, future=True)

_SEED = [
    {"id": "ORD-1001", "customer": "alice", "status": "shipped", "total": 129.99},
    {"id": "ORD-1002", "customer": "bob", "status": "processing", "total": 59.50},
    {"id": "ORD-1003", "customer": "carol", "status": "delivered", "total": 14.00},
]


def init_db() -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE IF NOT EXISTS orders ("
                "id TEXT PRIMARY KEY, customer TEXT, status TEXT, total REAL)"
            )
        )
        count = conn.execute(text("SELECT COUNT(*) FROM orders")).scalar() or 0
        if count == 0:
            conn.execute(
                text(
                    "INSERT INTO orders (id, customer, status, total) "
                    "VALUES (:id, :customer, :status, :total)"
                ),
                _SEED,
            )

    if tracing_enabled():
        try:
            evalkit.patch_sqlalchemy_engine(engine)
            log.info("SQLAlchemy engine patched for tracing")
        except Exception:
            log.debug("patch_sqlalchemy_engine failed", exc_info=True)
