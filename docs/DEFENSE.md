# How we defend this work

Alan's process: (1) application describing something you built, (2) team call,
(3) technical case, (4) fit interview. The defense is prepared for steps 1–3.

## The story in one paragraph

> Simple reimbursements at Alan are already fast. The pain left is the long tail: dental
> and optical quotes, missing documents, refusals nobody explains. I built an agent that
> answers "how much will I pay for this quote, and why" in seconds — the money computed by
> deterministic code, every rule cited to a clause. Then I built an open bench that
> simulates members and measures whether the agent can be trusted every time (pass^k),
> not just once. I built it AI-native: Claude Code wrote the code; I owned the spec,
> the domain rules, the golden set and the evals — the same role Alan's AI Supervisors
> play for its support agents.

## Artefacts

| Artefact | Where | Used in |
| --- | --- | --- |
| Repo with README results table | GitHub | Application |
| 2-minute demo video | README link | Application |
| 2-page design doc | `docs/DESIGN.md` | Application, team call |
| Eval report, before/after | `evals/reports/` | Team call, technical case |
| Build log, prompts, ADRs | `docs/BUILD_LOG.md`, `prompts/`, `docs/adr/` | AI-native questions |
| Trace viewer | `web/` | Live demo |

## Application text (≈150 words, write in Phase 6)

What I built · the problem with one source · one architecture sentence · 3 numbers
(calculator exact on N golden cases, pass^4 = X, unsupported € = 0) · what I would do
next at Alan · link.

## Live demo (10 minutes)

1. The problem — one member review, one line from Alan's shareholder letter (1 min).
2. Upload a messy dental quote → cited answer (2 min).
3. Open the trace: which tools ran, what the model saw (2 min).
4. The bench: a persona asking two things at once; the report; pass^1 vs pass^4 (3 min).
5. Before/after of one fix and why it worked (1 min).
6. What I would build next at Alan (1 min).

## Question bank — rehearse until answers are short

Product
- Why quotes and not claims automation? (Alan already automates claims; quotes are the
  unsolved, high-anxiety moment.)
- How would you measure impact in production? (Fewer "dossier incomplet" contacts, fewer
  quote-related emails, CSAT on quote answers.)

Agent design
- Why your own loop and not LangGraph?
- Why can't the LLM compute the amount?
- What happens when no clause matches? When the quote is unreadable?
- How do you handle a message with two questions?

Evaluation
- What is pass^k and why does it matter for an insurer?
- How do you know your LLM judge is right? (Validated on 30 labelled dialogs.)
- Where does the agent still fail? (Name the top failure type with an example.)
- Is the bench overfitted to your own agent?

Engineering
- How do you trace and debug a bad answer?
- Cost per conversation, and how you would cut it.
- How would this plug into Alan's coverage engine?

Data and compliance
- Why synthetic data? What would change with real data (GDPR, health data hosting)?

AI-native
- What exactly did you do vs. Claude? (Spec, domain, golden set, evals, every approval —
  show build log and prompts.)
- Show a moment Claude was wrong and how you caught it.
- Explain this file. (Any file — practised with explain-back after each task.)

## Rehearsal

Run a mock technical interview with Claude: `prompts/mock_interview.md`.
Do it in English, at least 3 times before step 3 of the process. Log weak answers here.

## Weak answers log

| Date | Question | What was weak | Fixed answer |
| --- | --- | --- | --- |
