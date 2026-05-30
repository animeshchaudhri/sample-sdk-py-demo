from __future__ import annotations

from typing import Any, Callable, Dict, List

from .knowledge_base import search_kb
from .orders import lookup_order
from .weather import get_weather

TOOLS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "search_kb",
            "description": "Search the support knowledge base for policies and how-to answers.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Look up an order by its ID, e.g. ORD-1001.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
]

DISPATCH: Dict[str, Callable[..., Any]] = {
    "search_kb": search_kb,
    "lookup_order": lookup_order,
    "get_weather": get_weather,
}
