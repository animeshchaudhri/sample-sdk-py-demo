from __future__ import annotations

import functools
import json
import logging
from contextlib import contextmanager
from typing import Any, Callable, Dict, Iterator, Optional

import evalkit

from .config import settings

log = logging.getLogger(__name__)
_enabled = False


def init_observability() -> bool:
    global _enabled
    print("Initializing EvalKit observability with settings:", settings.dict())
    evalkit.init(
        subscription_key=settings.evalkit_key,
        base_url=settings.evalkit_url,
        api_url=settings.evalkit_url,
        service_name=settings.service_name,
        environment=settings.environment,
        app_version=settings.app_version,
        debug=True,
    )
    _enabled = True
    log.info("EvalKit tracing initialised: service=%s env=%s", settings.service_name, settings.environment)
    return True


def tracing_enabled() -> bool:
    return _enabled


def shutdown_observability() -> None:
    if not _enabled:
        return
    try:
        evalkit.flush()
    except Exception:
        log.debug("evalkit flush failed", exc_info=True)


def _io(value: Any) -> str:
    try:
        return json.dumps(value, default=str)[:2000]
    except Exception:
        return str(value)[:2000]


def observe(
    name: Optional[str] = None,
    attributes: Optional[Dict[str, Any]] = None,
    span_type: str = "function_call",
    capture_io: bool = True,
) -> Callable:
    """Wrap a function in an EvalKit span. Sets the span as the current context for the
    duration of the call so nested spans (and spans created in worker threads) nest
    under it, tags the span type, and (by default) records the call's inputs and output."""

    def decorator(fn: Callable) -> Callable:
        span_name = name or fn.__name__

        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            attrs = {"evalkit.span_type": span_type, **(attributes or {})}
            if capture_io:
                if args:
                    attrs["function.args"] = _io(list(args))
                if kwargs:
                    attrs["function.kwargs"] = _io(kwargs)
            try:
                end_span, ctx = evalkit.start_span(span_name, attrs)
            except Exception:
                return fn(*args, **kwargs)
            try:
                with evalkit.with_trace(ctx):
                    result = fn(*args, **kwargs)
            except Exception:
                end_span("ERROR")
                raise
            if capture_io:
                attrs["function.result"] = _io(result)  # read by start_span's end (same dict)
            end_span("OK")
            return result

        return wrapper

    return decorator


@contextmanager
def tool_span(name: str, args: Dict[str, Any]) -> Iterator[None]:
    """Wrap a tool execution in a tool_call span so it shows as a tool in the trace and
    its downstream DB / HTTP calls nest under it."""
    attrs = {
        "evalkit.span_type": "tool_call",
        "tool.name": name,
        "tool.arguments": json.dumps(args, default=str)[:2000],
    }
    try:
        end_span, ctx = evalkit.start_span(f"tool:{name}", attrs)
    except Exception:
        yield
        return
    try:
        with evalkit.with_trace(ctx):
            yield
    except Exception:
        end_span("ERROR")
        raise
    end_span("OK")
