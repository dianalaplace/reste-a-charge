# Build log

One entry per task. Written by Claude Code, checked by Diana. Newest at the bottom.

Format:

```
## YYYY-MM-DD — Phase N — short task name
Prompt (summary): what Diana asked
Plan approved: yes / changed (how)
Decision: key choice and why (link ADR if any)
Result: files changed, `make check` result, eval delta if any
Explain-back: the 2 questions and whether the answers were solid
Claude mistakes caught: what was wrong and how it was caught (or "none")
```

## 2026-12-05 — Phase −1 — Research and repo setup
Prompt (summary): research Alan's pain points; choose the project; prepare the repo.
Decision: quote-to-reimbursement agent + τ-bench-style eval bench; own orchestration (ADR 0001).
Result: repo skeleton, CLAUDE.md, plan, evaluation criteria, stack, defense, prompts.

## 2026-12-05 — Phase 0 — Python env and quality checks (0.1)
Prompt (summary): kickoff; set up uv env, pre-commit and a green `make check`, fast.
Plan approved: yes.
Decision: pre-commit runs only ruff via local `uv run` hooks (fast, no hook downloads);
mypy and pytest run in `make check` / CI. Smoke test added because pytest exits with
code 5 when no tests are collected, which would make `make check` fail.
Result: `uv.lock`, `.pre-commit-config.yaml`, `tests/test_smoke.py`, `__version__`.
`make check`: ruff ok, mypy ok (1 file), pytest 1 passed.
Explain-back: pending.
Claude mistakes caught: none.
