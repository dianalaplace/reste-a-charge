# Domain primer — French dental and optical reimbursement

Status: Phase 1 draft, written by Claude from official sources, **to be verified by Diana**.
Every statement has a source. Unknowns are marked `TODO(domain)`; never fill them from memory.

Scope for the first release (deadline-driven, see BUILD_LOG): **dental crowns** and
**glasses (frame + 2 lenses)**, adults, general regime (not Alsace-Moselle).
Out of scope for now: orthodontics, implants, bridges, dentures, contact lenses, hearing aids.

## Sources

| Id | Source | Date on page |
| --- | --- | --- |
| S1 | [ameli — Prothèses dentaires](https://www.ameli.fr/assure/remboursements/rembourse/soins-protheses-dentaires-optique-audition/consultations-soins-protheses-dentaires/protheses-dentaires) | 2026-03-04 |
| S2 | [ameli — Lunettes et lentilles](https://www.ameli.fr/assure/remboursements/rembourse/soins-protheses-dentaires-optique-audition/lunettes-lentilles) | 2026-01-13 |
| S3 | [ameli — Comprendre le devis de votre dentiste](https://www.ameli.fr/assure/remboursements/rembourse/soins-protheses-dentaires-optique-audition/consultations-soins-protheses-dentaires/comprendre-devis-dentiste) | 2026-03-26 |
| S4 | [Code de la sécurité sociale, art. R871-2 (contrat responsable)](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031829108/) | current version, to confirm |
| S5 | [Arrêté du 9 avril 2019 — tarifs de responsabilité, optique médicale](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000038376529) | 2019-04-09 |
| S6 | [Décret n° 2019-21 du 11 janvier 2019 (100 % Santé)](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000037995163) | 2019-01-11 |
| S7 | [ameli — Tableaux récapitulatifs des taux de remboursement](https://www.ameli.fr/assure/remboursements/rembourse/tableau-recapitulatif-taux-remboursement) | not read yet |

## Vocabulary

| Term | Meaning | Source |
| --- | --- | --- |
| Devis | Quote the dentist must give before a prosthetic treatment (crown, bridge, denture); signed by the patient. Opticians give a standardised devis. | S1, S3, S2 |
| BRSS / base de remboursement | Reference price set by the Assurance Maladie; the Sécu rate applies to it | S1 |
| Taux de remboursement | Share of the BRSS paid by the Sécu: **60 %** for dental prostheses | S1 |
| Ticket modérateur | Part of the BRSS not paid by the Sécu (here 40 % of BRSS) | follows from S1 |
| Montant maximum | Legal price ceiling for an act in the 100 % Santé and "maîtrisé" baskets | S1 |
| Panier 100 % Santé | Basket with **zero out-of-pocket** if the dentist is conventionné and the member has a *contrat responsable* | S1 |
| Panier à tarifs maîtrisés | Prices capped; out-of-pocket from 0 to "modéré" depending on the contract | S1 |
| Panier à tarifs libres | Free prices; out-of-pocket depends on the contract | S1 |
| Classe A / classe B (optics) | A = 100 % Santé lenses, no out-of-pocket; B = free-price lenses | S2 |
| Contrat responsable | Complementary contract meeting legal floors and ceilings (incl. optics) | S4 |
| Reste à charge (RAC) | What the member pays in the end | — |

## Dental crowns — reference figures (as of 2026-01-01, S1)

| Basket | Act (crown, dentoportée) | BRSS | Montant max |
| --- | --- | --- | --- |
| 100 % Santé | Ceramic monolithic (non-zirconia), incisor / canine / 1st premolar | 120 € | 515 € |
| 100 % Santé | Ceramo-metallic, incisor / canine / 1st premolar | 120 € | 515 € |
| 100 % Santé | Ceramic monolithic zirconia, non-molar | 120 € | 453,20 € |
| 100 % Santé | Ceramic monolithic zirconia, molar | 120 € | 453,20 € |
| 100 % Santé | Non-precious metal alloy | 120 € | 298,70 € |
| 100 % Santé | Transitional crown | 10 € | 61,80 € |
| Maîtrisé | Ceramic monolithic (non-zirconia), 2nd premolar and molars | 120 € | 566,50 € |
| Maîtrisé | Ceramo-metallic, 2nd premolar | 120 € | 566,50 € |
| Maîtrisé | Transitional crown | 10 € | 61,80 € |
| Libre | Any other crown (e.g. ceramo-metallic on a molar) | `TODO(domain)`: 120 €? | no ceiling |

Note: a search snippet showed 500 € instead of 515 € for the first row on another ameli page.
S1 (dated 2026-03-04) says 515 €. `TODO(domain)`: Diana confirms 515 €.

## Glasses — reference figures

- Glasses are covered **on medical prescription** (S2). Sécu rate for glasses:
  `TODO(domain)` — 60 % is expected, but S2 does not state it; check S7.
- Class A: zero out-of-pocket; frames up to **30 €** (S2).
- Class B: BRSS is **0,05 €** per lens (S5) and per frame (`TODO(domain)`: confirm the
  adult frame in S5). So the Sécu pays about 0,03 € — almost all of the cost falls on the
  complementary insurer and the member.
- A class A frame can be combined with class B lenses and vice versa; the two lenses must be
  of the same class (S2).
- Renewal: one pair **every 2 years** for adults 16+; earlier if sight changes (1 year) or for
  listed eye diseases (S2). Breakage or loss does not allow early renewal (S2).
- Contrat responsable, per equipment (2 lenses + frame), every 2 years, **amounts include the
  Sécu part** (S4):
  - frame covered at most **100 €** within the equipment total;
  - 2 simple single-vision lenses: **min 50 €, max 420 €**;
  - one simple + one complex lens: **125 € – 560 €**;
  - complex / progressive categories: up to **800 €** (`TODO(domain)`: copy the exact
    category table from S4).

## How the amount is computed

For one act or one optical equipment:

1. `brss` from the act (crown table above) or the LPP code on the devis (optics).
2. `secu = brss × rate` (60 % for crowns, S1). Rounded to the cent — `TODO(domain)`:
   rounding rule (half up?) is not stated in the sources read so far.
3. `insurer` from the coverage clause:
   - **"X % BRSS"** — `TODO(domain)`: does X % *include* the Sécu part (insurer pays
     X % × BRSS − secu) or come *on top* of it? Read the Alan table's own definition.
   - **€ forfait** — insurer pays up to the forfait, often per year or per 2 years.
   - **100 % Santé basket** — insurer pays the rest up to the montant max, so RAC = 0 (S1).
4. Cap: `secu + insurer ≤ price charged`, and for optics the contrat responsable ceilings (S4).
5. `reste_a_charge = price − secu − insurer`, never below 0.

### Worked example (to be checked together)

Ceramo-metallic crown on a molar (libre basket), price 800 €, BRSS 120 € (`TODO(domain)`),
clause "300 % BRSS, Sécu included":

| Step | Amount |
| --- | --- |
| Sécu: 120 × 60 % | 72,00 € |
| Clause total: 120 × 300 % | 360,00 € |
| Insurer: 360 − 72 | 288,00 € |
| Reste à charge: 800 − 72 − 288 | **440,00 €** |

If "300 %" came on top of the Sécu part, the insurer would pay 360 € and RAC would be 368 €.
That 72 € difference is exactly why the clause wording matters.

## Example coverage tables (public)

- Alan MEF 2026 — base: https://www.cgtfinances.fr/IMG/pdf/alan_-_tableau_de_garanties_base.pdf
- Alan MEF 2026 — option 2: https://www.cgtfinances.fr/IMG/pdf/alan_-_tableau_de_garanties-avec_option2.pdf

The site refuses automated downloads; Diana saves them to `data/coverage/sources/`.

## Supporting documents by case

- Dental prosthesis: the **devis** (treatment plan, materials, place of manufacture, fees,
  Sécu amount, basket of each act, RAC 0 or RAC modéré alternative, validity date) (S3);
  the **certificat de conformité** given at fitting (S3).
- Glasses: **prescription** (valid 5 years at 16–42, 3 years over 42) (S2); standardised devis (S2).
- `TODO(domain)`: which documents Alan asks for at claim time (paid invoice, Sécu statement).

## Open questions for Diana

1. "% BRSS" in the Alan table: Sécu included or on top? (blocks every dental golden case)
2. BRSS for a crown in the libre basket (e.g. ceramo-metallic on a molar): 120 €?
3. Sécu rate for glasses: 60 %? (S7)
4. Rounding rule for the Sécu part.
5. 515 € vs 500 € for the first 100 % Santé crown row.
