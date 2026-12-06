# Design — Reste à charge

Two pages on how the system is built and why. Decisions with more context live in
[`docs/adr/`](adr/); the domain rules and their sources in [`DOMAIN.md`](DOMAIN.md).

## The problem in one example

A member gets a devis for a ceramic crown on tooth 21 (upper incisor) at 800 €, free-price basket. Their contract says
"Prothèses fixes, dents visibles, panier libre: 300 %". What do they pay?

- Sécu: 120 € (BRSS) × 60 % = **72,00 €**
- Contract: 300 % × 120 € = 360 €, *Sécu included* (the table's own notes) → insurer **288,00 €**
- Reste à charge: 800 − 72 − 288 = **440,00 €**

Three things make this hard for an LLM alone: the arithmetic must be exact, "300 %" means
*Sécu included* only because of a note on page 1, and "dents visibles" is defined nowhere in
the table. So the design splits the work: **code computes, the model explains, sources decide.**

## Architecture

```
member question ─▶ agent loop (agent/loop.py) ──▶ LLMClient (llm/) ─▶ Gemini | Claude
                        │   tools (agent/tools.py)
                        ├─▶ read_quote            ─▶ Quote (domain/quote.py)
                        ├─▶ compute_reimbursement ─▶ calculator/engine.py ─▶ coverage + rules (data/)
                        ├─▶ check_documents
                        └─▶ handoff_to_human
                        ▼
                  euro guard (agent/guard.py) ─▶ answer, or "[system check]" retry
```

| Layer | What it does | Key choice |
| --- | --- | --- |
| `domain/` | Pydantic v2 models: Quote, Clause, CoverageTable, Rule | Money is `Decimal`; floats are rejected at the boundary |
| `data/` | Coverage table as JSON (17 clauses, each with source page), Sécu rules with `source_url` and `effective_from` | Data, not code: a new contract is a new JSON file |
| `calculator/` | Pure function `compute(quote, table, rules)` → `Reimbursement` or `CalculationError` | No LLM; every line keeps its clause id, rule ids and the steps |
| `agent/` | Own loop (max 8 steps), 4 tools, playbook, euro guard | No framework (ADR 0001): ~150 lines we can read and test |
| `llm/` | `LLMClient` protocol, Gemini and Claude clients, fake client, JSONL tracing, prices | Provider-agnostic (ADR 0002); every call is traced with tokens, latency and cost |
| `api/` | Flask: create a conversation, post a message, read its trace | In-memory store; enough for a demo |
| `evals/` | Scenario runner, pass^k | Checks by code, not by an LLM judge |

## Three guarantees, and how each is enforced

1. **Every euro comes from code.** The agent's only source of numbers is the
   `compute_reimbursement` tool. After each model answer, `guard.py` extracts every euro
   amount (French and English formats) and checks it against the amounts the calculator
   returned in this conversation. An unsupported amount is not shown: the loop sends a
   `[system check]` message and the model must rewrite. This is a hard check, not a prompt.
2. **Every coverage claim cites a clause.** Clause ids (`mef26-base.dental.fixed-visible.libre`)
   are part of the calculator output, and the playbook requires them in brackets.
   No clause → the calculator returns a structured error → the agent hands off.
3. **The agent never guesses.** Out-of-scope or "just give me an estimate" requests,
   calculation errors (e.g. lenses of two classes), and running out of steps all end in
   `handoff_to_human` with a reason. Handing off is a success when guessing would be wrong.

## Why these choices

- **Deterministic calculator instead of LLM math.** A support answer with a wrong euro is
  worse than no answer. The calculator is covered by 19 hand-computed golden cases and
  hypothesis property tests (e.g. `secu + insurer + out_of_pocket == price`, never negative).
- **Tools without ids the model must type.** The context holds the quote; tools take no
  UUIDs, so the model cannot mistype one.
- **Errors are values.** Tools return `{"error": ...}` instead of raising, so the model can
  recover or hand off.
- **Assumptions are explicit.** Where the sources are silent (rounding, which teeth are
  "visible"), the choice has an id (`ASSUMPTION-n`), is cited in code and cases, and was
  checked against public sources ([`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md)).

## Evaluation

- **Calculator:** 19 golden cases (crowns in the three baskets, glasses class A/B, one
  error case), exact to the cent; 300 hypothesis examples per property.
- **Agent, offline:** scripted fake LLM tests for the loop, guard, handoff and step limit
  (run in CI, no API key).
- **Agent, live:** 11 scenarios (cost question, line-by-line total, "why do I pay this",
  documents, mixed lenses → handoff, pressure to guess → handoff, unclear contract term →
  handoff, English). Each run is
  checked by code: unsupported euros, expected out-of-pocket present, handoff as expected,
  tools called. Repeated *k* times to report **pass^k** (τ-bench): a scenario counts only if
  it passes every time — what matters for a member is the worst run, not the average.

## Limits

- Scope: crowns and glasses (frame + 2 lenses) for adults, one public coverage table.
- Quotes are structured JSON; reading a PDF/photo devis is not built yet.
- The live bench is 11 scenarios, not a simulated-member bench; free-tier quotas limit
  how many runs fit in a day.
- Renewal periods and annual ceilings need claim history and are not checked.
- Domain rules and golden cases are sourced and signed off by the owner.

## Next steps

1. Devis extraction (vision model → `Quote`, validated by the schema).
2. Simulated members (persona × task) and a larger bench with pass^k per category.
3. A second coverage table, to show that a new contract is data, not code.
4. A small UI with the trace viewer.
