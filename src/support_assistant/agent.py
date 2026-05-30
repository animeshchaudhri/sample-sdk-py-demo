from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .llm import chat
from .observability import tool_span
from .tools import DISPATCH, TOOLS

log = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful customer-support assistant for an online store. "
    "Use the available tools to look up orders, search the knowledge base, "
    "and check the weather when relevant. Be concise and accurate."
)


@dataclass
class AgentResult:
    text: str
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    retrieved_context: List[str] = field(default_factory=list)


def _exec_tool(name: str, args: Dict[str, Any]) -> Any:
    fn = DISPATCH.get(name)
    if not fn:
        return {"error": f"unknown tool {name}"}
    try:
        with tool_span(name, args):
            return fn(**args)
    except Exception as exc:
        log.warning("tool %s failed: %s", name, exc)
        return {"error": str(exc)}


def run_agent(message: str, history: Optional[List[Dict[str, str]]] = None, max_steps: int = 4) -> AgentResult:
    messages: List[Dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": message})

    tool_calls_made: List[Dict[str, Any]] = []
    retrieved: List[str] = []

    for _ in range(max_steps):
        resp = chat(messages, tools=TOOLS)
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return AgentResult(text=msg.content or "", tool_calls=tool_calls_made, retrieved_context=retrieved)

        messages.append(
            {
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ],
            }
        )

        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            result = _exec_tool(tc.function.name, args)
            tool_calls_made.append({"name": tc.function.name, "args": args})
            if tc.function.name == "search_kb" and isinstance(result, list):
                retrieved.extend(result)
            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result, default=str)}
            )

    final = chat(messages)
    return AgentResult(
        text=final.choices[0].message.content or "",
        tool_calls=tool_calls_made,
        retrieved_context=retrieved,
    )


def simulate_entrypoint(ctx: Any) -> Any:
    """Entrypoint for evalkit.simulate_user — runs the real agent for one turn and
    returns an AgentTurnResult so tool calls and context feed the scenario scoring."""
    from evalkit import AgentTurnResult

    result = run_agent(ctx.message)
    return AgentTurnResult(
        text=result.text,
        tool_calls=result.tool_calls,
        retrieved_context=result.retrieved_context,
    )
