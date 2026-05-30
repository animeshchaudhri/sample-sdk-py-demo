from support_assistant.db import init_db
from support_assistant.tools.knowledge_base import search_kb
from support_assistant.tools.orders import lookup_order


def test_kb_search_returns_results():
    res = search_kb("refund policy")
    assert isinstance(res, list) and res


def test_kb_search_falls_back_when_no_match():
    res = search_kb("zzzzz nonsense query")
    assert isinstance(res, list) and res


def test_order_lookup_found():
    init_db()
    order = lookup_order("ORD-1001")
    assert order and order["status"] == "shipped"


def test_order_lookup_missing():
    init_db()
    assert lookup_order("ORD-NOPE") is None
