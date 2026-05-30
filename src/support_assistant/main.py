from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from .config import settings

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

# init_observability() runs before the app modules below are imported, so the SDK
# is active when the agent, tools and DB engine are wired up.
from .observability import init_observability, shutdown_observability, tracing_enabled  # noqa: E402

init_observability()

from fastapi import FastAPI  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

import evalkit  # noqa: E402

from .api.routes import router  # noqa: E402
from .db import init_db  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    shutdown_observability()


app = FastAPI(title="Support Assistant", version=settings.app_version, lifespan=lifespan)
if tracing_enabled():
    app.add_middleware(evalkit.EvalKitMiddleware)
app.include_router(router, prefix="/api")

# Serve the chat + simulation frontend at / (StaticFiles is the fallback after /api routes).
_STATIC = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=str(_STATIC), html=True), name="static")
