from __future__ import annotations

from typing import Dict, Optional

from sqlalchemy import text

from ..db import engine
from ..observability import observe


@observe("lookup_order")
def lookup_order(order_id: str) -> Optional[Dict[str, object]]:
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT id, customer, status, total FROM orders WHERE id = :id"),
            {"id": order_id},
        ).fetchone()
    if not row:
        return None
    return {"id": row[0], "customer": row[1], "status": row[2], "total": row[3]}
