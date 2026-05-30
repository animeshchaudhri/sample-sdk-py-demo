.PHONY: install dev run scenarios simulate eval test

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt

run:
	PYTHONPATH=src python -m uvicorn support_assistant.main:app --host $${HOST:-0.0.0.0} --port $${PORT:-8088} --reload

# Alias: open http://localhost:8088 for the chat + scenario-simulation UI.
demo: run

scenarios:
	PYTHONPATH=src python scripts/generate_scenarios.py

# End-to-end: generates scenarios AND runs them against the agent in one go.
simulate:
	PYTHONPATH=src python scripts/simulate.py

eval:
	PYTHONPATH=src python scripts/evaluate_offline.py

test:
	pytest
