# AI-native: how this project is built

Every line of code is written by Claude Code. Diana does not hand-write code.
That is not a shortcut: it is the method, and it is documented so a reviewer can audit it.

## Roles

| Diana (owner) | Claude Code (builder) |
| --- | --- |
| Chooses the problem and scope | Proposes the plan for each task |
| Writes domain rules and golden cases (with sources) | Turns them into models, code, tests |
| Approves each plan before code | Explains the logic first, then implements |
| Reviews diffs and PRs | Runs checks and shows real output |
| Designs and validates the evals | Builds the bench and reports |
| Decides trade-offs (ADRs) | Drafts ADRs with options |

This mirrors how Alan runs its own agents: domain experts (AI Supervisors) configure,
evaluate and steer them; engineers build the platform
([Alan blog: Meet the people behind our AI agents](https://alan.com/en/blog/discover-alan/a/meet-the-people-behind-our-ai-agents)).

## The loop (also in CLAUDE.md)

Explain → approve → implement → `make check` → report → explain-back → log → commit.

## Evidence kept in the repo

- `prompts/` — the prompts Diana gave, per phase.
- `docs/BUILD_LOG.md` — what was asked, what was decided, what happened.
- `docs/adr/` — design decisions with options and reasons.
- Commit history — small, readable commits.
- Eval reports — numbers, not claims.

## Guardrails for an AI-written codebase

- Strict types, linting and tests in CI: the agent cannot "say" it works.
- Hard gates in evals (calculator exact, zero unsupported €).
- Domain rules only from cited sources; unknowns marked `TODO(domain)`.
- Diana's explain-back after every task, so understanding grows with the code.

## Claude Code setup

- Project memory: `CLAUDE.md`.
- Slash commands in `.claude/commands/`: `/explain`, `/phase`, `/adr`, `/eval`, `/review`.
- Use plan mode for anything touching more than 3 files.
