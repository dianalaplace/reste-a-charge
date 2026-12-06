# Verification — mef26-base.json against the PDF

Diana ticks each line after checking it against the PDF page. Sign-off at the bottom.

| ✓ | Clause id | Page | Formula | PDF line |
| --- | --- | --- | --- | --- |
| [x] | `mef26-base.dental.fixed-visible.100-sante` | 5 | full | Prothèses dentaires et couronnes remboursées par la Sécurité sociale (panier 100% santé) — Entièrement remboursé |
| [x] | `mef26-base.dental.fixed-non-visible.100-sante` | 5 | full | Prothèses dentaires et couronnes remboursées par la Sécurité sociale (panier 100% santé) — Entièrement remboursé |
| [x] | `mef26-base.dental.temporary.100-sante` | 5 | full | Prothèses dentaires et couronnes remboursées par la Sécurité sociale (panier 100% santé) — Entièrement remboursé |
| [x] | `mef26-base.dental.fixed-visible.maitrise` | 5 | 375 % BRSS | Prothèses dentaires fixes (couronnes et bridges): dents visibles — Panier maîtrisé — 375 % |
| [x] | `mef26-base.dental.fixed-visible.libre` | 5 | 300 % BRSS | Prothèses dentaires fixes (couronnes et bridges): dents visibles — Panier libre — 300 % |
| [x] | `mef26-base.dental.fixed-non-visible.maitrise` | 5 | 375 % BRSS | Prothèses dentaires fixes (couronnes et bridges): dents non-visibles — Panier maîtrisé — 375 % |
| [x] | `mef26-base.dental.fixed-non-visible.libre` | 5 | 250 % BRSS | Prothèses dentaires fixes (couronnes et bridges): dents non-visibles — Panier libre — 250 % |
| [x] | `mef26-base.dental.temporary.maitrise` | 5 | 375 % BRSS | Prothèses dentaires provisoires — Panier maîtrisé — 375 % |
| [x] | `mef26-base.dental.temporary.libre` | 5 | 300 % BRSS | Prothèses dentaires provisoires — Panier libre — 300 % |
| [x] | `mef26-base.optical.simple.100-sante` | 4 | full | Verres simples et monture — 100 % Santé — Entièrement remboursé |
| [x] | `mef26-base.optical.simple.libre` | 4 | 170.00 € (frame ≤ 50.00 €, 2 y) | Verres simples et monture — Hors 100 % Santé — 170 € dont 50 € de monture |
| [x] | `mef26-base.optical.complex-single-vision.100-sante` | 4 | full | Verres complexes unifocaux — 100 % Santé — Entièrement remboursé |
| [x] | `mef26-base.optical.complex-single-vision.libre` | 4 | 270.00 € (frame ≤ 50.00 €, 2 y) | Verres complexes unifocaux — Hors 100 % Santé — 270 € dont 50 € de monture |
| [x] | `mef26-base.optical.complex-multifocal.100-sante` | 4 | full | Verres complexes multifocaux — 100 % Santé — Entièrement remboursé |
| [x] | `mef26-base.optical.complex-multifocal.libre` | 4 | 350.00 € (frame ≤ 50.00 €, 2 y) | Verres complexes multifocaux — Hors 100 % Santé — 350 € dont 50 € de monture |
| [x] | `mef26-base.optical.very-complex.100-sante` | 4 | full | Verres très complexes et monture — 100 % Santé — Entièrement remboursé |
| [x] | `mef26-base.optical.very-complex.libre` | 4 | 450.00 € (frame ≤ 50.00 €, 2 y) | Verres très complexes et monture — Hors 100 % Santé — 450 € dont 50 € de monture |

Notes:
- The PDF has one dental 100 % Santé line; it is repeated for each act type so lookup is exact.
- `period_years: 2` comes from the « À savoir » box on p. 4, not from the table rows.

Signed off by Diana: ☑  Date: 2026-12-06
