from __future__ import annotations

from typing import Any, Dict

import evalkit

from .agent import SYSTEM_PROMPT, simulate_entrypoint
from .config import settings
from .db import init_db
from .tools import TOOLS


def _byok() -> Dict[str, str]:
    """Use the configured OpenAI key for generation (BYOK). Without it, the backend
    falls back to hosted generation, which needs a server-side model key."""
    if settings.openai_api_key:
        return {"model": settings.model, "provider": settings.llm_provider, "api_key": settings.openai_api_key}
    return {}


def run_end_to_end(count: int = 3) -> Dict[str, Any]:
    """Generate scenarios from the agent spec, then run them against the real agent.

    One call does everything: generate → simulate → score. Returns the generated
    scenarios and the simulation summary (per-scenario status + offline scores).
    """
    init_db()
    scenarios = evalkit.generate_scenarios(
        agent_instructions=SYSTEM_PROMPT,
        tools=TOOLS,
        count=count,
        **_byok(),
    )
    simulation = evalkit.simulate_user(
        simulate_entrypoint,
        scenarios,
        tags=["support-assistant", "e2e"],
        metrics=["tool_f1", "response_match", "constraint_compliance"],
    )
    return {"scenarios": scenarios, "simulation": simulation}
