---
description: Self-review the current diff as a strict Alan reviewer
---

Review `git diff main...HEAD` (or the staged diff) as a strict senior engineer at Alan:
correctness, money handling (Decimal, rounding), traceability of € figures, citations,
tests that would catch a regression, type safety, readability for an interview walkthrough,
and anything that touches real personal data. List findings by severity with file:line.
Fix nothing yet: ask Diana which findings to fix.
Then write the PR description (what, why, how tested, eval impact).
