.PHONY: setup check test lint types eval-smoke eval serve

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

# Implemented in Phase 5
eval-smoke:
	@echo "eval-smoke: not implemented yet (Phase 5)"

eval:
	@echo "eval: not implemented yet (Phase 5)"

# Implemented in Phase 3
serve:
	@echo "serve: not implemented yet (Phase 3)"
