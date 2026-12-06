# Reste à charge

**How much will I pay for this dental or optical quote — and why?**
An AI agent that answers in seconds, with every euro computed by deterministic code and
every rule cited to a clause of the coverage table. Plus an open, τ-bench-style evaluation
bench that simulates members and measures whether the agent can be trusted *every time*.

> Status: 🚧 Phase 3 — agent working end to end with scripted tests; golden cases pending sign-off. See [docs/PLAN.md](docs/PLAN.md).

> Not affiliated with Alan. Public coverage tables are used as example data.
> All quotes, members and conversations are synthetic.

## Why

Simple reimbursements are already fast at digital insurers. What still hurts is the long
tail: big dental and optical quotes whose estimate arrives days later, missing supporting
documents, refusals nobody explains. Members ask support, often several things at once —
exactly where support agents struggle most.

## What it does

1. Reads a quote (PDF or photo) into a validated schema.
2. Checks which supporting documents will be needed.
3. Finds the matching clauses in the member's coverage table.
4. Computes the Sécu part, insurer part and out-of-pocket — in code, to the cent.
5. Answers in plain language with citations, or hands off to a human when it cannot be sure.

## Results

| Metric | Value |
| --- | --- |
| Calculator, golden cases exact | 18/18 (pending owner sign-off) |
| Unsupported € figures | — |
| pass^1 / pass^4 | — / — |
| Handoff recall | — |
| Cost / conversation (p50) | — |

## Docs

- [Plan](docs/PLAN.md) · [Evaluation](docs/EVALUATION.md) · [Stack](docs/STACK.md)
- [Domain primer](docs/DOMAIN.md) · [Decisions](docs/adr/) · [Build log](docs/BUILD_LOG.md)
- [How it was built (AI-native)](docs/AI_NATIVE.md) · [Defense](docs/DEFENSE.md)

## Quickstart

```
make setup
cp .env.example .env   # add GEMINI_API_KEY (free tier) or ANTHROPIC_API_KEY
make chat CASE=D08     # talk to the agent about a synthetic quote
make check
make serve
```

## Built AI-native

All code is written by Claude Code under the owner's direction: she owns the spec, domain
rules, golden set, evals and every approval. The prompts, decisions and build log are in the
repo — see [docs/AI_NATIVE.md](docs/AI_NATIVE.md).

## License

MIT
