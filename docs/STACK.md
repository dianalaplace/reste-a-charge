# Stack and why it fits Alan

Principle: use the tools an Alan engineer uses every day, so the reviewer reads the code
as "one of ours", and the project transfers to their monorepo with little friction.

## What Alan publicly uses

From Alan's engineering job posts (2025–2026): Python/Flask, TypeScript, React,
React Native; PostgreSQL, Redis, SQLAlchemy, RQ; AWS, GCP, Kubernetes, Terraform,
Datadog, Cloudflare, GitHub Actions; a monorepo with daily deploys. Their tech-foundations
team also works on AI-assisted engineering (agentic development, code assistants, MCP servers).

From Alan's AI write-ups: LLM document pipeline with OCR + multimodal LLM, Pydantic schema
validation, field-weighted backtests; support agents built on their **own orchestration**
(not LangGraph), with playbooks, tools and handoff rules, offline evals and a debug/trace tool.
They simplify tools (few parameters, no UUIDs for the model to type).

## Our choices

| Layer | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12, uv | Alan's backend language; uv for fast, locked installs |
| API | Flask | Alan's web framework (not FastAPI, on purpose) |
| Data models | Pydantic v2 | Same validation approach as Alan's extraction pipeline |
| Storage | SQLAlchemy 2 + PostgreSQL (SQLite in tests) | Alan's database stack |
| LLM | Anthropic SDK behind our own `llm/` interface | Claude by default; swappable (Alan co-founded Mistral) |
| Orchestration | Our own loop, no LangChain/LangGraph | Mirrors Alan's choice; every step is explainable (ADR 0001) |
| Money | `decimal.Decimal` | Exact cents, explicit rounding |
| Tests | pytest, hypothesis | Property tests for the calculator |
| Quality | ruff, mypy strict, pre-commit | Fast feedback for an AI-written codebase |
| CI | GitHub Actions | Alan's CI; runs `make check` + eval smoke |
| Tracing | JSONL traces + small viewer | Like Alan's internal debug tool; no extra SaaS |
| UI | React + TypeScript (Vite) | Alan's front-end stack |
| Synthetic docs | reportlab / Pillow | Generate quotes with ground truth |

## Deliberately not used

- LangChain / LangGraph — hides the loop we need to explain and evaluate.
- Vector DB for coverage lookup — coverage tables are small and structured; exact lookup
  by act type is more reliable. Revisit only if tables grow (ADR if so).
- Real member data of any kind.
