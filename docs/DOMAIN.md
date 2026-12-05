# Domain primer — French dental and optical reimbursement

Status: skeleton. Filled in Phase 1. **Every statement needs a source link.**
Unknowns are marked `TODO(domain)`; never fill them from memory.

## Vocabulary

| Term | Meaning | Source |
| --- | --- | --- |
| Devis | Quote given before care (dental prosthesis, glasses) | TODO |
| BRSS | Base de remboursement de la Sécurité sociale — the reference price | TODO |
| Taux de remboursement | Share of BRSS paid by Sécu for an act | TODO |
| Ticket modérateur | Part of BRSS not paid by Sécu | TODO |
| Dépassement d'honoraires | Amount charged above BRSS | TODO |
| 100% Santé | Baskets with zero out-of-pocket for dental, optics, hearing | TODO |
| Tableau de garanties | The insurer's coverage table | TODO |
| Reste à charge | What the member pays in the end | TODO |

## How the amount is computed

1. TODO(domain): Sécu part = BRSS × rate (check current dental and optical rates and dates).
2. TODO(domain): insurer part, when the table gives "% BRSS" — does it include the Sécu part?
   (Alan's tables state that a percentage is a percentage of the BRSS — confirm on the PDF.)
3. TODO(domain): insurer part, when the table gives a € forfait or a yearly ceiling.
4. TODO(domain): 100% Santé baskets vs. free-price baskets.
5. Out-of-pocket = amount charged − Sécu part − insurer part (never below 0).

## Example coverage tables (public)

- Alan MEF 2026 — base: https://www.cgtfinances.fr/IMG/pdf/alan_-_tableau_de_garanties_base.pdf
- Alan MEF 2026 — option 2: https://www.cgtfinances.fr/IMG/pdf/alan_-_tableau_de_garanties-avec_option2.pdf

## Supporting documents by case

TODO(domain): which documents are needed for dental prosthesis, orthodontics, glasses,
lenses (quote, detailed paid invoice, prescription, Sécu statement). Cite the insurer page.
