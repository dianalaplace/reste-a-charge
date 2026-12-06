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

## 2026-12-05 — Phase 0 — CI, LLM layer, tracing, hello (0.2–0.5)
Prompt (summary): approve 0.2–0.5 as one block to save time; create public GitHub repo.
Plan approved: yes (one approval for four tasks, deadline pressure).
Decision: our own `Message`/`ContentBlock`/`LLMResponse` types (Pydantic) behind an
`LLMClient` Protocol; Claude SDK types never leave `llm/claude.py`. Tracing is a wrapper
(`TracedLLM`) so it works for any provider and for `FakeLLM`. Cost in `Decimal` from one
price table with its source. CI = GitHub Actions running `make check` with `uv sync --locked`.
Result: `make check` green (ruff, mypy strict on 9 files, 6 tests). Repo created at
github.com/dianalaplace/reste-a-charge. Pending: push blocked until the gh token gets the
`workflow` scope; `make hello` waits for ANTHROPIC_API_KEY in `.env`.
Explain-back: pending.
Claude mistakes caught: (1) `mypy` rejected an ambiguous TypedDict for messages — fixed with
explicit `UserMessageParam`/`AssistantMessageParam`. (2) Tests and `python -m` failed with
`No module named reste_a_charge`: macOS flags uv's editable `.pth` file as hidden and Python
skips it. Fixed by putting `src` on `PYTHONPATH` in the Makefile and pytest config.
Weak spots: thinking blocks are not yet carried across tool-use turns (TODO phase 3);
Haiku cache-read price is an assumption, marked in `pricing.py`.

## 2026-12-05 — Phase 0 — closed
Exit criteria: CI green on GitHub (run 47537726473) — met. `make check` passes locally — met.
Trace after a real hello call — deferred: no paid Anthropic API key yet. Phases 1–2 need no LLM.
Decision (Diana): add a Gemini provider at the start of Phase 3 (free tier) and record it in
ADR 0002; Claude stays available behind the same `LLMClient` interface. `make hello` runs then.

## 2026-12-05 — Phase 1 — Domain rules with sources (1.1)
Prompt (summary): fill docs/DOMAIN.md from official sources; compressed scope (crowns + glasses,
15 golden cases) because of the application deadline.
Plan approved: yes.
Decision: ameli.fr pages (dated 2026) for dental baskets, BRSS and ceilings; Légifrance for the
contrat responsable optics ceilings and class B tariffs. Anything not on a read page is
`TODO(domain)`. Five open questions listed for Diana at the end of DOMAIN.md.
Result: DOMAIN.md rewritten (7 sources, crown table, optics rules, algorithm, worked example).
Coverage PDFs not downloaded: cgtfinances.fr returns 403 to automated clients; Diana saves them.
Explain-back: pending.
Claude mistakes caught: none yet — Diana's verification pending.

## 2026-12-05 — Phase 1 — Domain models (1.2)
Prompt (summary): Pydantic models for Sécu rules and coverage tables; explain first.
Plan approved: yes.
Decision: `Clause.formula` is a discriminated union (`percent_brss` | `flat_amount` | `full`)
instead of a free-text "300 %" parsed later. Money/percent type `Amount` = Decimal that
refuses floats. `CoverageTable.find()` returns None when no clause matches — the agent's
handoff signal. Table-level `includes_secu` records how the table reads percentages.
Result: `domain/{money,coverage,rules}.py`, `tests/test_domain.py`. `make check`: ruff ok,
mypy ok (13 files), 13 tests passed.
Explain-back: pending.
Claude mistakes caught: none.
Weak spots: period_years and frame sub-cap are stored but not applied yet (calculator, Phase 2);
"dents visibles" mapping waits for Diana.

## 2026-12-05 — Phase 1 — Base coverage table and Sécu crown rules as JSON (1.3)
Prompt (summary): convert the in-scope lines of Alan MEF 2026 base to JSON; Sécu crown rules too.
Plan approved: yes.
Decision: 17 clauses (dental crowns/bridges/temporary × 3 baskets; glasses × 4 complexities ×
2 classes). The PDF's single dental 100 % Santé line is repeated per act type so `find()` stays
exact. 9 Sécu crown rules from ameli (2026-01-01). Loader in `coverage/loader.py`.
A checklist `data/coverage/VERIFY_mef26-base.md` records Diana's line-by-line check.
Result: `make check` green — mypy 15 files, 16 tests.
Explain-back: pending. Diana's verification: pending.
Claude mistakes caught: none yet.
Weak spots: rule act types (material + tooth) are not yet mapped to clause act types
(visible / non-visible) — needs Diana's definition of "dents visibles".

## 2026-12-05 — Phase 1 — Quote model, optics rules, 18 golden cases (1.4)
Prompt (summary): Diana: "work without questions for now, we review them all at the end".
Plan approved: standing approval for autonomous work; questions batched in docs/OPEN_QUESTIONS.md.
Decision: 10 explicit working assumptions (ASSUMPTION-1..10) instead of stopping; each is cited
in the data and code that relies on it. BRSS is read from the devis (ASSUMPTION-2), rules give
the rate and ceiling. Golden numbers are literals computed by hand, never generated by code.
Result: `domain/quote.py`, `data/rules/secu-optical.json`, libre crown rule, `data/golden/cases.json`
(11 dental, 6 optics, 1 expected error). All pending Diana's sign-off.
Claude mistakes caught: none yet.
Weak spots: Claude wrote both the cases and (next) the calculator under the same assumptions;
only Diana's sign-off breaks that circularity.

## 2026-12-05 — Phase 2 — Deterministic calculator
Prompt (summary): continue autonomously; calculator exact to the cent, property tests.
Decision: `calculator/engine.py`, pure functions, Decimal, ROUND_HALF_UP per line (ASSUMPTION-4).
Errors are values (`CalculationError` with a code) so the agent can hand off. Each line result
carries the clause id, the rule ids and human-readable steps (used later by the agent's answer).
Result: golden 18/18 exact (incl. 1 expected error); hypothesis invariants on 300 random lines:
amounts ≥ 0, Sécu + insurer ≤ price, RAC = price − Sécu − insurer, cents only, optics ceiling.
`make check`: mypy 18 files, 36 tests passed.
Claude mistakes caught: ruff flagged Unicode × and − in f-strings (ambiguous characters); replaced.

## 2026-12-05 — Phase 3 — Agent: Gemini provider, tools, loop, guard, CLI, API
Prompt (summary): continue autonomously; agent on Gemini (free tier), questions at the end.
Decision: ADR 0002 (Gemini default, Claude kept). Own loop (ADR 0001), max 8 steps then forced
handoff. Tools without arguments the model must invent: read_quote, compute_reimbursement,
check_documents, handoff_to_human(reason). Playbook versioned in `agent/playbook.md`.
Non-negotiable 2 enforced in code: `agent/guard.py` extracts every euro amount from the draft
answer; any amount not in a compute_reimbursement output sends the draft back to the model.
Result: CLI (`make chat CASE=D08`), Flask API (`make serve`), 9 scripted tests with FakeLLM
(happy path, invented amount rejected, amount before computation rejected, calculation error →
handoff, unknown tool, max steps, French number formats, API + trace, Gemini mapping).
`make check`: mypy 28 files, 45 tests passed.
Not verified: no real Gemini call yet (needs GEMINI_API_KEY); the 10 manual scenarios of the
Phase 3 exit criteria are still to run.
Claude mistakes caught: (1) an f-string regex `rf"\d{1,3}"` would have been formatted as a
tuple — caught before running, rewritten with concatenation; (2) literal no-break spaces in a
regex flagged by ruff.

## 2026-12-06 — Phase 3 — First real runs on Gemini; 10 scripted scenarios
Prompt (summary): Diana added a Gemini key; run hello and the Phase 3 scenarios.
Result: `make hello` works (trace with tokens, latency 2.8 s; cost null — no Gemini prices yet).
Phase 0 exit criterion met. `make scenarios` (new runner, `evals/scenarios.json`, code checks
only): **10/10 passed on gemini-3.5-flash-lite**, one run each — results are run-dependent,
pass^k not measured yet. Report committed: `evals/reports/scenarios-20261205T225824.json`.
Checks: no unsupported euro amount, expected out-of-pocket present, handoff as expected
(S07 mixed optics, S09 member pushing for an implant guess), expected tools called.
Observed weak spots (reading the answers, not caught by the checks):
- internal line ids leak into answers ("line l1") — playbook fix for Phase 6;
- amounts copied as "440.00 €" (dot) in French answers — format in tool output;
- compute_reimbursement sometimes called twice (S05, S06, S10) — wasted calls.
Claude mistakes caught: default model id `gemini-2.5-flash` was a guess and is retired (404);
free-tier daily quota (20/day on 3.8-flash) not anticipated — burned by the first run.

## 2026-12-06 — Phase 3 — Answer polish after the first real run
Prompt (summary): fix the three weak spots seen in real answers, then PR to main.
Decision: fix at the source, in tool outputs, not only in the prompt: lines are described as the
member knows them ("couronne, dent 46"), amounts are pre-formatted in French ("440,00 €"), and
a second compute_reimbursement call returns a note that nothing changed. Playbook → version 2.
Result: `make check` 47 tests. Real rerun on gemini-3.5-flash-lite: 10/10, no internal ids and
no dot-formatted amounts in answers; double computation down from 3 to 2 scenarios (one run
each, so not a measured improvement). Report: `evals/reports/scenarios-20261205T230746.json`.

## 2026-12-06 — Assumptions checked against public sources

- **Prompt (Diana):** look at open sources and choose the most likely correct value for every
  assumption instead of waiting for answers.
- **Done:** searched ameli, Légifrance (R871-2), service-public, DREES, Alan's public guides and
  insurer tables. Results in `docs/OPEN_QUESTIONS.md` (decision, confidence, evidence, E1–E12).
- **Outcome:** no data value changed. Confirmed by official sources: Sécu 60 % for glasses and
  prostheses, 515 € ceiling (2025 + 3 %), 100 % Santé reading. Medium: dents visibles = 1–5,
  frame as sub-limit of the equipment cap (same structure as R871-2), class B 0,05 €.
  Low: rounding convention (no source exists publicly).
- **Caught:** some comparison sites still quote 70 % for prostheses (pre-2023 rate) and
  500 € (pre-2026 ceiling); the official pages win.

## 2026-12-06 — pass^4, Gemini prices, guard fix, README, DESIGN

- **Prompt (Diana):** finish what is needed to attach the project to the application.
- **pass^k:** `make scenarios TRIALS=4` repeats the 10 scenarios and reports pass^k,
  tokens and cost per conversation (prices in `llm/pricing.py`, Gemini added with source).
- **Run 1** (`scenarios-20261206T154347`): 39/40, pass^4 = 0.9. S10 trial 4: correct answer
  quoting the clause limit "450 € dont 50 € de monture" was blocked twice by the guard, then
  the model handed off. The guard fired 12 times in 40 conversations.
- **Fix:** the guard accepts the euro limits of the clauses the calculator applied
  (`AgentContext.clause_amounts`); still rejects limits of other clauses (test).
- **Run 2** (`scenarios-20261206T155235`): 40/40, pass^4 = 1.0, 0 guard interventions,
  8/8 handoffs, 0/32 false handoffs, median 3.3 s and $0.0013 per conversation (paid-tier).
- **Docs:** README rewritten in English with results; `docs/DESIGN.md`; `docs/DEMO_SCRIPT.md`.
- **Weak:** 10 scenarios is small; same model as in development (no held-out scenarios).

## 2026-12-06 — Repo tidy before applying
Prompt (summary): put the repo in order for reviewers.
Decision: keep the public repo about the work itself. Interview-preparation notes
(defense notes, mock-interview prompt, Russian start note) moved out of the repo; the build
prompts stay as evidence. The claim about Alan's AI Supervisors now links to Alan's own blog post.
Result: no dead links; `make check` green.

## 2026-12-06 — Golden review: decisions on open readings, two cases that test them
Prompt (summary): Diana reviewed ASSUMPTION-1, -4 and -5 with the table (A1) and other
insurers' wording, and agreed with the proposals.
Decision: keep all three readings (see OPEN_QUESTIONS.md).
Finding: no golden case discriminated between the readings, so a calculator using the other
reading would have passed. Added D12 (libre crown on tooth 15) and raised O03 lenses to 125 €.
Result: mutation check — positions 1–4 fails D05, D06, D12; a fixed frame/lens split fails O03.
`make check`: 54 tests passed. Golden set: 18 cases + 1 expected error, sign-off next.

## 2026-12-06 — Unclear contract term → human (ADR 0003)
Prompt (summary): when we do not understand the contract, send the member to support.
Decision: ADR 0003, option C (handoff, no amount), chosen by Diana over a range or the
documented assumption. Enforced in code: `calculator/open_readings.py` flags lines whose money
depends on an open reading (crown on a 2nd premolar where visible/non-visible clauses differ);
`compute_reimbursement` then returns `contract_term_unclear` with no amount; the loop marks the
conversation handed off even if the model forgets. Playbook → version 3. Calculator unchanged.
Result: tests for the rule (D12 flagged; D05, D06, D08, D07, D01, O03 not), for the tool (no €
in the output), for the forced handoff, and for a guessed 340 € being blocked. New live
scenario S11 (D12, expect handoff) — to be run by Diana with her Gemini key.

## 2026-12-06 — Live run with S11 (ADR 0003)
Run on Diana's machine, `make scenarios TRIALS=4`, gemini-3.5-flash-lite.
Result: 44/44 runs, pass^4 = 1.0. Handoff 12/12 when expected (S07, S09, S11), 0/32 false
handoffs, no guard intervention. S11 answers name the unclear term (is tooth 15 visible?) and
give no amount. Median 2.7 s, 3 053 input + 152 output tokens, $0.0013 at paid-tier prices.
A first attempt stopped at trial 3 on a DNS error on the machine (network, not the agent);
re-run from scratch. Report: `evals/reports/scenarios-20261206T173255.json`.
