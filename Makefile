.PHONY: setup check test lint types eval-smoke eval serve hello chat scenarios

# macOS may flag uv's editable-install .pth file as hidden, and Python 3.12 then skips it.
# Putting src on the path makes every target independent of that file.
export PYTHONPATH := src

setup:
	uv sync
	uv run pre-commit install || true

lint:
	uv run ruff check .
	uv run ruff format --check .

types:
	uv run mypy

test:
	uv run pytest -q

check: lint types test

# One real, traced call to the configured model (needs ANTHROPIC_API_KEY in .env)
hello:
	uv run python -m reste_a_charge.llm.hello

# Implemented in Phase 5
eval-smoke:
	@echo "eval-smoke: not implemented yet (Phase 5)"

eval:
	@echo "eval: not implemented yet (Phase 5)"

serve:
	uv run python -m reste_a_charge.api.app

# Chat with the agent about a golden quote: make chat CASE=D08
CASE ?= D08
# Run the 10 scripted scenarios against the real model (costs API calls)
TRIALS ?= 1
scenarios:
	uv run python -m reste_a_charge.evals.scenarios --trials $(TRIALS)

chat:
	uv run python -m reste_a_charge.agent.cli --case $(CASE)
