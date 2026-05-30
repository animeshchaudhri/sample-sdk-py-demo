# Support Assistant — EvalKit Python SDK reference app

A small, production-shaped FastAPI service that exercises **every feature** of the
EvalKit Python SDK (`evalkit`): automatic tracing, distributed (cross-service)
trace propagation, offline evaluation, scenario generation, and client-side user
simulation.

It is a customer-support assistant: an OpenAI tool-calling agent backed by a
knowledge base, an orders database, and a weather lookup.

## Project layout

```
sdk-py-demo/
├── pyproject.toml            # package + deps (src layout)
├── requirements.txt          # vendored evalkit wheel + editable install
├── vendor/                   # evalkit wheel (kept fresh by scripts/rebuild-sdk.sh)
├── src/support_assistant/
│   ├── config.py             # env-driven settings (pydantic-settings)
│   ├── observability.py      # evalkit.init / flush + import-safe span decorator
│   ├── db.py                 # SQLAlchemy engine + patch_sqlalchemy_engine
│   ├── llm.py                # OpenAI client (auto-traced by init)
│   ├── tools/                # KB (threads), orders (SQL), weather (httpx)
│   ├── agent.py              # tool-calling loop + simulate_user entrypoint
│   ├── simulation.py         # run_end_to_end(): generate + simulate in one call
│   ├── api/routes.py         # /chat, /health, /simulate
│   ├── static/index.html     # chat + scenario-simulation frontend
│   └── main.py               # FastAPI app + EvalKitMiddleware + static UI
├── scripts/
│   ├── generate_scenarios.py # evalkit.generate_scenarios (standalone)
│   ├── simulate.py           # end-to-end: generate + simulate + score
│   └── evaluate_offline.py   # evalkit.evaluate + trace_function
└── tests/                    # offline metric + tool/config tests (no network)
```

## Setup

```bash
cd apps/sdk-py-demo
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt        # installs the vendored evalkit wheel + app
cp .env.example .env                        # fill in EVALKIT_KEY and OPENAI_API_KEY
```

## Run

```bash
make run          # FastAPI + UI on :8088 — every request is auto-traced
make simulate     # end-to-end: generate scenarios AND run them against the agent
make eval         # offline metrics demo
make test         # offline unit tests (no network / no key needed)
```

Then open **http://localhost:8088** for the UI: a chat box (live tool-calling agent,
auto-traced) and a **Generate & run scenarios** button that does the whole scenario
flow in one click.

Or use the API directly:

```bash
curl -s localhost:8088/api/chat -H 'content-type: application/json' \
  -d '{"message":"Where is my order ORD-1001 and what is the refund policy?"}'
# -> { "reply": "...", "trace_id": "...", "tools_used": ["lookup_order","search_kb"] }

curl -s -X POST 'localhost:8088/api/simulate?count=3'   # generate + simulate in one call
```

Open the returned `trace_id` in the EvalKit dashboard to see the waterfall:
HTTP request → LLM calls → tool spans (`orders.lookup` with its SQL child,
`kb.search` with threaded shards) → the agent's final answer.

**Scenario generation uses your `OPENAI_API_KEY` (BYOK)** when set — generation and
simulation run together automatically; no separate steps.

## SDK features exercised

| Feature | Where |
| --- | --- |
| `evalkit.init()` (auto-instruments OpenAI, httpx, requests, logging, threads) | `observability.py` |
| `EvalKitMiddleware` (FastAPI request spans) | `main.py` |
| Distributed tracing via incoming `traceparent` | `main.py` middleware (calls into model-runner stay one trace) |
| `current_trace_id()` | `api/routes.py` |
| Custom spans via `start_span` | `observability.observe` → all tools |
| `patch_sqlalchemy_engine()` (SQL spans) | `db.py` + `tools/orders.py` |
| Auto httpx tracing | `tools/weather.py` |
| Thread context propagation | `tools/knowledge_base.py` (ThreadPoolExecutor) |
| Auto LLM + tool-call spans | `agent.py` (OpenAI tool calling) |
| `evaluate()` (offline metrics) | `scripts/evaluate_offline.py`, `tests/test_evaluate.py` |
| `trace_function()` decorator | `scripts/evaluate_offline.py` |
| `generate_scenarios()` (BYOK) + `simulate_user()` together | `simulation.run_end_to_end` (used by `scripts/simulate.py` and `POST /api/simulate`) |
| `simulate_user()` + `SimContext` / `AgentTurnResult` | `agent.simulate_entrypoint` |
| `flush()` | `observability.shutdown_observability` |
| Frontend (chat + one-click scenario simulation) | `static/index.html` served by `main.py` |

## Notes

- All scenario logic (personas, coverage, JSON shape) lives in the EvalKit backend;
  the SDK only sends the agent instructions and tool schemas.
- `simulate_user` is fully client-side: it runs *your* agent code and pushes tagged
  traces — there is no per-turn backend call.
- The vendored `evalkit` wheel is refreshed by `scripts/rebuild-sdk.sh` at repo root.
