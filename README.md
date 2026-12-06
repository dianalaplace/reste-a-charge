# Reste à charge

**How much will I pay for this dental or optical quote, and why?**
An AI agent that answers a French health-insurance member in seconds. Every euro comes from
deterministic code, and every coverage claim cites a clause of the coverage table. When it
cannot be sure, it hands off to a human instead of guessing.

> Not affiliated with Alan. A public coverage table is used as example data.
> All quotes, members and conversations are synthetic.

## The problem

In France, the Sécurité sociale pays a share of a fixed reference price (BRSS), the
complementary insurer pays its share by contract, and the member pays the rest: the
*reste à charge*. For dental crowns and glasses, the price is often far above the BRSS, and
contracts are written in percentages of the BRSS with notes that change the meaning.

Example: a ceramic crown on tooth 21 (upper incisor), quoted 800 €, free-price basket. BRSS 120 €, Sécu rate 60 %
([ameli](https://www.ameli.fr/assure/remboursements/rembourse/soins-protheses-dentaires-optique-audition/consultations-soins-protheses-dentaires/protheses-dentaires)),
contract "dents visibles, panier libre: 300 %", and the table's notes say percentages
*include* the Sécu part:

| | |
| --- | --- |
| Sécu: 120 × 60 % | 72,00 € |
| Insurer: 120 × 300 % − 72 | 288,00 € |
| **Reste à charge: 800 − 72 − 288** | **440,00 €** |

Reading "300 %" as *on top of* the Sécu part gives 368 €. The model must not do this math,
and must not pick the reading. That is what this project is about.

## Results

| What | Result |
| --- | --- |
| Calculator vs hand-computed golden cases | **19/19 exact to the cent**, signed off by the owner |
| Calculator property tests (hypothesis) | 300 examples per property, e.g. Sécu + insurer + RAC = price |
| Live agent, 11 scenarios × 4 runs | **44/44** runs pass |
| **pass^4** (scenario passes in all 4 runs) | **1.0** (was 0.9 before the guard fix below) |
| Unsupported euro amounts shown to the member | **0** |
| Handoff when it should / when it should not | **12/12** / **0/32** false handoffs (incl. the unclear contract term, S11) |
| Per conversation (median) | 2.7 s · 3 053 input + 152 output tokens · $0.0013 at paid-tier prices ($0 on the free tier) |

Model: `gemini-3.5-flash-lite` (free tier). Each run is checked by code, not by an LLM judge:
no euro amount outside the calculator output, expected reste à charge present, handoff as
expected, the right tools called. Reports: `evals/reports/`.

**What the bench caught.** The first pass^4 run scored 39/40 (pass^4 = 0.9). In the failing
run the model's answer was right, but it quoted the contract limit ("up to 450 € of which
50 € for the frame"); the guard only knew the computed amounts, blocked the answer twice,
and the model handed off. Across the 40 runs the guard had fired 12 times. Fix: the guard
also accepts the limits of the clause the calculator applied, which the calculator returns
with its result; a regression test pins it, and another checks that limits of *other*
clauses are still blocked. Re-run: 40/40, pass^4 = 1.0, zero guard interventions.
A single run would have shown 10/10 and hidden this.

## How it works

```
question ─▶ agent loop ─▶ LLM (Gemini or Claude)
              │ tools: read_quote · compute_reimbursement · check_documents · handoff_to_human
              │                         │
              │                         └─▶ calculator (Decimal) ─▶ coverage table + Sécu rules (JSON, sourced)
              ▼
        euro guard: any amount not produced by the calculator → answer blocked, model rewrites
```

Key decisions (details in [docs/DESIGN.md](docs/DESIGN.md) and [docs/adr/](docs/adr/)):

1. **Code computes, the model explains.** The calculator is a pure function with `Decimal`
   and no LLM. Each result line carries its clause id, rule ids and the steps.
2. **A guard, not a prompt.** After each answer, every euro amount is checked against the
   calculator outputs of the conversation. An unsupported amount never reaches the member.
3. **Never guess.** No clause, a calculation error (e.g. lenses of two classes), a request
   for an estimate, or too many steps → `handoff_to_human` with a reason. When the amount
   depends on a contract term the table leaves undefined (is a second premolar a "visible"
   tooth?), no amount is shown at all and the case goes to a human
   ([ADR 0003](docs/adr/0003-unclear-contract-terms-go-to-a-human.md)).
4. **Our own loop, no framework** ([ADR 0001](docs/adr/0001-own-orchestration.md)): about
   150 lines, tested with a scripted fake LLM.
5. **Provider-agnostic** ([ADR 0002](docs/adr/0002-gemini-default-provider.md)): Gemini by
   default (free tier), Claude through the same interface. Every call is traced to JSONL with
   tokens, latency and cost.
6. **Rules come from sources.** Every Sécu rule has `source_url` and `effective_from`;
   where sources are silent, the choice is an explicit `ASSUMPTION-n`, checked against public
   sources in [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md).

## Run it (under 10 minutes)

Needs Python 3.12 and [uv](https://docs.astral.sh/uv/). A free Gemini key comes from
[Google AI Studio](https://aistudio.google.com/apikey).

```bash
make setup
cp .env.example .env      # then put your GEMINI_API_KEY in .env
make check                # lint + mypy strict + 54 tests, no key needed
make chat CASE=D08        # talk to the agent about the 800 € crown
make scenarios TRIALS=4   # the live bench (about 120 model calls)
make serve                # Flask API on :5000
```

## Scope and limits

- Dental crowns (100 % Santé, maîtrisé, libre) and glasses (frame + 2 lenses, class A/B),
  adults, one public coverage table (2026).
- Quotes are structured JSON; reading a PDF or photo devis is the next step.
- 11 live scenarios is a small bench; free-tier quotas cap how many runs fit in a day.
- Renewal periods and annual ceilings need claim history and are not checked.
- Domain rules are sourced; three assumptions are medium/low confidence and listed openly.

## Repository

```
src/reste_a_charge/
  domain/       Pydantic models (Quote, Clause, CoverageTable, Rule)
  coverage/     loading coverage tables and rules
  calculator/   deterministic reimbursement engine
  agent/        loop, tools, playbook, euro guard, CLI
  llm/          provider interface, Gemini + Claude clients, tracing, prices
  api/          Flask app
  evals/        live scenario runner, pass^k
data/           coverage table, Sécu rules, golden cases (all with sources)
docs/           design, domain primer, open questions, ADRs, build log
```

## Built AI-native

The code is written by Claude Code under my direction. I own the scope, the domain
reading (I have a law degree: the contract is the spec), the golden cases, the evaluation
and every approval. Prompts, decisions and the build log are in the repo:
[docs/AI_NATIVE.md](docs/AI_NATIVE.md), [docs/BUILD_LOG.md](docs/BUILD_LOG.md).

## License

MIT
