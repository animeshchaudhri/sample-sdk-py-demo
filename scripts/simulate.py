"""End-to-end scenario test: generate scenarios AND run them against the real agent.

This does everything in one go — generate → simulate → score → report. No separate
step needed. Run: python scripts/simulate.py
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from support_assistant.observability import init_observability, shutdown_observability  # noqa: E402
from support_assistant.simulation import run_end_to_end  # noqa: E402


def main() -> int:
    if not init_observability():
        print("Set EVALKIT_KEY in .env (or config.py) first.")
        return 1

    result = run_end_to_end(count=3)

    print("=== Generated scenarios ===")
    print(json.dumps(result["scenarios"], indent=2))
    print("\n=== Simulation results ===")
    print(json.dumps(result["simulation"], indent=2))

    shutdown_observability()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
