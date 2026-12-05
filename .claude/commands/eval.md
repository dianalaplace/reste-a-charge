---
description: Run evals and analyse the results
---

1. Run `make eval-smoke` (or `make eval` if $ARGUMENTS says "full"). Show the real output.
2. Compare with the previous report in evals/reports/: table of metric, before, after, delta.
3. Check the hard gates in docs/EVALUATION.md; any failure is the first thing you report.
4. Top 3 failure types, each with 1–2 trace ids and a one-line hypothesis of the cause.
5. Explain the results to Diana in simple Russian and propose the single next fix.
