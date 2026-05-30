"""Offline (no-LLM) evaluation metrics demo.

evalkit.evaluate computes metrics locally from ground truth and, when the SDK is
initialised, also pushes an evaluation span. Run: python scripts/evaluate_offline.py
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import evalkit  # noqa: E402

from support_assistant.observability import init_observability  # noqa: E402


def grade_impl(output, expected_tools, tool_calls, required_terms):
    return evalkit.evaluate(
        output=output,
        expected_tools=expected_tools,
        tool_calls=tool_calls,
        constraints={"required_terms": required_terms},
    )


def main() -> int:
    enabled = init_observability()
    grade = evalkit.trace_function("offline-eval-demo")(grade_impl) if enabled else grade_impl

    scores = grade(
        output="Your order ORD-1001 has shipped and refunds take 5-7 business days.",
        expected_tools=["lookup_order", "search_kb"],
        tool_calls=[{"name": "lookup_order"}, {"name": "search_kb"}],
        required_terms=["ORD-1001", "shipped"],
    )

    print(json.dumps(scores, indent=2))
    if enabled:
        evalkit.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
