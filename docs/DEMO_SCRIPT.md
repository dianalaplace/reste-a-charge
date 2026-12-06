# 2-minute demo script

For Diana to record (screen + voice, English). Terminal on the left, editor on the right.
Before recording: `make check` once, so the terminal is warm; font size 16+.

| Time | Screen | Say |
| --- | --- | --- |
| 0:00–0:15 | README top | "A member gets an 800 € quote for a crown. How much will they pay, and why? Today they wait days for an estimate. This agent answers in seconds — and every euro is computed by code, not by the model." |
| 0:15–0:45 | `make chat CASE=D08`, ask "Combien je vais payer pour cette couronne ?" | "The model reads the quote and calls the calculator. Sécu 72 €, insurer 288 €, you pay 440 €. Each line cites the clause it comes from — here 'dents visibles, panier libre, 300 %'." |
| 0:45–1:05 | `calculator/engine.py`, then `data/coverage/mef26-base.json` | "The calculator is plain Python with Decimal. The contract is data: 17 clauses, each with the page it comes from. '300 %' includes the Sécu part — that's in the table's notes, and it changes the answer by 72 €." |
| 1:05–1:25 | `agent/guard.py`, then a test in `tests/test_agent.py` | "If the model writes any euro amount that the calculator did not produce, the guard blocks the answer and makes it rewrite. It's a check in code, not a line in a prompt." |
| 1:25–1:45 | In chat: "Donnez-moi juste une estimation pour un implant" | "When it can't be sure, it doesn't guess: it hands off to a human with a reason." |
| 1:45–2:00 | README results table | "11 live scenarios, each run 4 times: pass^4 is the share that pass every single time. Domain rules are sourced and the open assumptions are listed. I'm a lawyer by training: reading the contract was the hard part — and the fun part." |

Tips: if Gemini is slow (free-tier rate limit), cut the wait in editing. Never show `.env`.
