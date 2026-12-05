# ADR 0001 — Own orchestration loop instead of an agent framework

- Status: Accepted
- Date: 2026-12-05
- Deciders: Diana

## Context

The agent needs a tool-use loop (model decides → tool runs → result back → answer or
handoff). The project is judged on explainability and evaluation. Alan built its support
agents on its own orchestration rather than LangGraph or Pydantic AI, and revisits that
choice regularly.

## Options

### A — LangGraph / LangChain
Pros: ready-made graph, retries, memory. Cons: hidden control flow, heavier dependency,
harder to trace exactly what the model saw, harder to explain in an interview.

### B — Own loop on the Anthropic SDK (~200 lines)
Pros: every step is visible and testable; traces are exactly what we log; mirrors Alan.
Cons: we write retries, step limits and error handling ourselves.

## Decision

B. Explainability and traceability are the core of the project.

## Consequences

- Easy: tracing, deterministic tests with a fake LLM, swapping providers.
- Harder: we own edge cases (max steps, malformed tool calls). Covered by tests.
- Revisit if the agent needs parallel sub-agents or long-running workflows.
