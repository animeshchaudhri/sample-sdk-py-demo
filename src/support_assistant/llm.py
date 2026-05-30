from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List, Optional

from .config import settings


@lru_cache(maxsize=1)
def _client():
    from openai import OpenAI

    return OpenAI(api_key=settings.openai_api_key or None)


def chat(messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None) -> Any:
    kwargs: Dict[str, Any] = {"model": settings.model, "messages": messages}
    if tools:
        kwargs["tools"] = tools
    return _client().chat.completions.create(**kwargs)
