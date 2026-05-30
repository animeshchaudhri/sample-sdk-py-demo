from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter
from pydantic import BaseModel

import evalkit

from ..agent import run_agent
from ..simulation import run_end_to_end

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    trace_id: str
    tools_used: List[str]


@router.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest) -> ChatResponse:
    result = run_agent(req.message)
    return ChatResponse(
        reply=result.text,
        trace_id=evalkit.current_trace_id(),
        tools_used=[t["name"] for t in result.tool_calls],
    )


@router.post("/simulate")
def simulate_endpoint(count: int = 3) -> Dict[str, Any]:
    """Generate scenarios and run them against the agent — one call does both."""
    return run_end_to_end(count=count)
