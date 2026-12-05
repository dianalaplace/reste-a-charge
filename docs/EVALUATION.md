# Evaluation criteria

Two layers: how we measure **the agent**, and how we judge **the project as a whole**
(the way an Alan reviewer would).

## 1. Agent metrics

Exact checks come first. An LLM judge is used only for what code cannot check, and the
judge itself is validated against 30 dialogs labelled by Diana (agreement ≥ 85%).

| Metric | How it is computed | Target |
| --- | --- | --- |
| Calculator correctness | Golden cases matched to the cent | 100% (hard gate) |
| Unsupported € figures | Euro amounts in answers not produced by `compute_reimbursement` in the same conversation | 0 (hard gate) |
| Citation validity | Cited clause ids exist and match the act type | 100% (hard gate) |
| Extraction accuracy | Field-weighted accuracy; amounts weight 5, act codes 3, dates 2, names 1. Reported per layout and noise level | ≥ 0.95 on clean quotes; noisy reported honestly |
| Task success, pass^1 | Share of tasks where the final state matches the expected one | set after baseline (ADR) |
| Reliability, pass^4 | Share of tasks passed in all 4 independent runs | set after baseline (ADR) |
| Handoff precision / recall | Handed off when it should, and only then | recall ≥ 0.95 (missing a needed handoff is worse) |
| Late handoff | Handoff happened after ≥ 2 unproductive turns | report rate, lower is better |
| Missed question | Multi-topic messages where one topic went unanswered (LLM rubric) | report rate, lower is better |
| Cost and latency | € and seconds per conversation, p50 / p95 | report; budget set in ADR |

Why pass^k: an insurer cares less about "can the agent do it once" than "does it do it
every time". pass^k drops fast when behaviour is flaky, which a single success rate hides.

Error analysis is part of evaluation: every report lists the top failure types with
3 example traces each.

## 2. Project rubric

Used by Diana at the end of each phase, and in mock reviews. Score 1–5 per line.

| Criterion | Weight | What a 5 looks like |
| --- | --- | --- |
| Real problem, with evidence | 15% | The pain is sourced (Alan's own letters and blog, member reviews), scope is sharp |
| Works end to end | 20% | Upload a quote → cited answer, from a clean clone, in < 10 min |
| Evaluation rigour | 25% | Golden set, bench, pass^k, judge validation, honest weak spots |
| Engineering quality | 15% | Typed, tested, CI green, clear module boundaries, traced LLM calls |
| Clarity of writing | 15% | README and 2-page design doc that an Alan engineer reads in 5 minutes |
| Ownership and AI-native process | 10% | Prompts, ADRs and build log show Diana steering; she explains any file |

Pass bar before applying: no line below 3, weighted average ≥ 4.
