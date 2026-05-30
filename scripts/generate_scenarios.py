"""Generate test scenarios for the support assistant via the EvalKit backend.

The backend builds the personas, coverage categories and JSON; the SDK only sends
the agent instructions + tool schemas. Run: python scripts/generate_scenarios.py
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import evalkit  # noqa: E402

from support_assistant.agent import SYSTEM_PROMPT  # noqa: E402
from support_assistant.config import settings  # noqa: E402
from support_assistant.observability import init_observability  # noqa: E402
from support_assistant.tools import TOOLS  # noqa: E402


def main() -> int:
    if not init_observability():
        print("Set EVALKIT_KEY in .env first.")
        return 1

    byok = (
        {"model": settings.model, "provider": settings.llm_provider, "api_key": settings.openai_api_key}
        if settings.openai_api_key else {}
    )
    scenarios = evalkit.generate_scenarios(
        agent_instructions=SYSTEM_PROMPT,
        tools=TOOLS,
        count=5,
        **byok,
    )

    with open("scenarios.json", "w") as f:
        json.dump(scenarios, f, indent=2)

    print(json.dumps(scenarios, indent=2))
    print(f"\nWrote {len(scenarios)} scenarios to scenarios.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
