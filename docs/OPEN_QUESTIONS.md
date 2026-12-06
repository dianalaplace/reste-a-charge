# Open questions and working assumptions

Diana asked (2026-12-05) to keep building and review all questions at the end.
Every assumption below is used by the code or the golden cases; each has an id that is
cited where it is used. When Diana answers, update the assumption, the data and the cases.

| Id | Assumption we work with | Question for Diana | Where it is used |
| --- | --- | --- | --- |
| ASSUMPTION-1 | "Dents visibles" = incisors, canines and premolars (FDI positions 1–5); molars (6–8) are non-visible | Which teeth does Alan count as visible? | calculator `clause_act_type`, golden D4–D8, D10 |
| ASSUMPTION-2 | The BRSS of each act is read from the devis (the devis must show the Sécu amount, S3); rules give the rate and price ceiling | OK to trust the devis BRSS? | quote model, every case |
| ASSUMPTION-3 | Sécu rate for glasses is 60 % (same as dental prostheses) | Confirm on ameli (S7) | optics rules, golden O1–O6 |
| ASSUMPTION-4 | Rounding: each Sécu part is rounded to the cent, half up, per quote line | Real rounding rule? | calculator |
| ASSUMPTION-5 | Optics "170 € dont 50 € de monture": frame covered up to 50 €, lenses use the rest of the 170 € (e.g. frame 40 € → lenses up to 130 €) | Is the lens part capped at amount − 50 € instead? | calculator, golden O3 |
| ASSUMPTION-6 | Class A (100 % Santé) glasses and 100 % Santé crowns: insurer pays price − Sécu, RAC 0, as long as the price respects the legal ceiling; above the ceiling the excess is RAC | Correct reading of "Entièrement remboursé"? | calculator, golden D1–D3, O1 |
| ASSUMPTION-7 | Class B BRSS = 0,05 € per lens and per frame (S5) | Adult frame also 0,05 €? | golden O2–O6 |
| ASSUMPTION-8 | Class A BRSS values in golden cases are synthetic (taken from the synthetic devis), not real LPP tariffs | Real LPP values, if we want them | golden O1 |
| ASSUMPTION-9 | One equipment = frame + 2 lenses of the same class and same complexity; mixed classes/complexities are out of scope → handoff | Which line applies to mixed equipment? | calculator, agent |
| ASSUMPTION-10 | Renewal limits (2 years) are not checked by the calculator; the agent asks / hands off | — | agent |

Other questions from DOMAIN.md: 515 € vs 500 € ceiling (we use 515 €, S1 dated 2026-03-04).
