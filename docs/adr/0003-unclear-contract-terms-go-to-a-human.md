# ADR 0003 — An amount that depends on an unclear contract term goes to a human

- Status: Accepted
- Date: 2026-12-06
- Deciders: Diana (owner), drafted by Claude Code

## Context

The coverage table never defines "dents visibles" (docs/OPEN_QUESTIONS.md, ASSUMPTION-1).
The calculator reads positions 1–5 as visible. For most crowns the reading does not change
the money: incisors, canines and first premolars are visible and molars are not under every
common reading, and in the maîtrisé basket both clauses pay 375 %. It does change the money
for a free-price crown on a second premolar: 300 % if visible, 250 % if not. Golden D12
(700 € crown on tooth 15) gives an out-of-pocket of 340 € or 400 €.

If the reading is wrong, the member is told 340 € and pays 400 €. Telling a member they will
pay less than they actually will is the error that hurts them most.

## Options

### A — Answer with the documented assumption
Pros: simple, an amount every time. Cons: states a disputed reading as fact.

### B — Answer with a range (340 € to 400 €)
Pros: honest, both amounts computed by code. Cons: the member still has to find out which
one applies; more complex answers to check.

### C — Hand off to a human, give no amount
Pros: no amount that might be wrong reaches the member; follows the project's rule "no
clause, no answer". Cons: no instant answer for these cases.

## Decision

C, chosen by Diana: when the amount depends on a contract term we do not understand, the
case goes to support.

Enforced in code, not only in the prompt:
- `calculator/open_readings.py` lists the lines whose money depends on an open reading
  (today one rule: a crown on a second premolar in a basket where the visible and
  non-visible clauses differ).
- `compute_reimbursement` then returns the error `contract_term_unclear` and shows no amount,
  so the model has no figure to repeat and the euro guard blocks any it invents.
- The loop marks the conversation as handed off even if the model forgets to call
  `handoff_to_human`.

The calculator itself is unchanged: golden D12 still checks the amount under ASSUMPTION-1.

## Consequences

- Easier: a new unclear term is one more rule in `open_readings.py` with a test.
- Harder: these members wait for an advisor; the handoff rate will rise slightly.
- Measured by live scenario S11 (D12, expect handoff) and the handoff precision/recall of the
  bench.
