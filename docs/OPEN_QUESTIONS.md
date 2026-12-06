# Open questions and working assumptions

Diana asked (2026-12-05) to keep building and review all questions at the end.
Every assumption below is used by the code or the golden cases; each has an id that is
cited where it is used.

On 2026-12-06 each assumption was checked against public sources (official first:
ameli, Légifrance, service-public; then insurer documents and comparison sites).
The "Decision" column is the most likely correct value given that evidence.
**No value in the data had to change**: every assumption was either confirmed or remains the
best-supported reading. Decisions and golden cases signed off by Diana on 2026-12-06.

Confidence: **high** = stated by an official source; **medium** = consistent across several
non-official sources or implied by official wording; **low** = convention, no source found.

| Id | Decision | Confidence | Evidence |
| --- | --- | --- | --- |
| ASSUMPTION-1 | "Dents visibles" = incisors, canines, premolars (FDI positions 1–5); molars non-visible | medium | Alan's table does not define it. Most insurer tables use "dents visibles (incisives, canines, prémolaires)" [E1, E2]; a minority stop at the 1st premolar [E3]. Kept 1–5; the alternative (1–4) changes only 2nd-premolar crowns |
| ASSUMPTION-2 | BRSS read from the devis; a crown in the libre basket has BRSS 120 € | medium | The devis must show the Sécu amount (S3). 120 € BRSS for crowns is the 2026 ameli table value for every listed crown (S1); for a libre crown (ceramo-metallic on a molar) 120 € / Sécu 72 € is given by insurer guides [E4, E5] |
| ASSUMPTION-3 | Sécu rate for glasses = 60 % | **high** | ameli tableau récapitulatif, row "Optique 60 %" (S7, dated 2026-09-30); service-public says the same [E6]. Dental prostheses also 60 % (S1). Note: some comparison sites still say 70 % for prostheses, which is the pre-2023 rate |
| ASSUMPTION-4 | Sécu part rounded to the cent, half up, per quote line | low | No public source states the rounding rule. Kept as an explicit convention; amounts in our cases are exact to the cent, so the rule never fires in golden cases |
| ASSUMPTION-5 | "170 € dont 50 € de monture": 170 € is a global cap per equipment; the frame is a sub-limit of 50 € inside it (frame 40 € → lenses up to 130 €) | medium | Same structure as the legal ceiling in R871-2 (S4): "420 € … dont 100 € au maximum pour la monture", described by DREES as a cap for the whole equipment that includes at most 100 € for the frame [E7]. Alan's 2026 guide does not give a worked example |
| ASSUMPTION-6 | 100 % Santé (class A glasses, 100 % Santé crowns): insurer pays price − Sécu, RAC 0, within the legal price ceiling; above it, the excess is RAC | **high** | ameli: zero RAC when the price respects the ceiling (S1, S2); class A frame ≤ 30 € (S2). A price above the ceiling would not be a 100 % Santé act, so the excess is not covered |
| ASSUMPTION-7 | Class B BRSS = 0,05 € per lens and per frame (adults) | medium | Alan's 2026 glasses guide lists frame 0,05 € and single-vision lens 0,05 € [E8]; comparison sites agree (Sécu 0,03 € each) [E9]. Older figures (frame 2,84 €) predate the 2020 reform |
| ASSUMPTION-8 | Class A BRSS in golden cases: frame 9 € (real), lenses synthetic | medium (frame) / low (lenses) | A member's ameli décompte shows base 9 € for a 30 € class A frame [E10]; a Mutualité document shows the same 9 € [E11]. Alan's guide example implies a different split; RAC is 0 € either way, only the Sécu/insurer split moves |
| ASSUMPTION-9 | Equipment = frame + 2 lenses of the same class and complexity; mixed → handoff | medium | ameli forbids lenses of two different classes in one pair (S2). Mixed complexity is a separate category in R871-2 (S4), but Alan's table has no line for it, so the agent hands off instead of guessing |
| ASSUMPTION-10 | Renewal (2 years) not checked by the calculator; the agent asks / hands off | — | Rule confirmed by S2 and A1 p. 4; checking it needs the member's claim history, which we do not have |
| 515 € vs 500 € | 515 € | **high** | ameli table "au 1er janvier 2026" (S1). All 2026 ceilings are the 2025 values + 3 % (500 → 515, 290 → 298,70, 440 → 453,20) [E12]; 500 € pages are pre-2026 |

## Extra sources (E)

| Id | Source |
| --- | --- |
| E1 | [Mutuelle MGC — tableau de garanties (dents visibles: incisives, canines, prémolaires)](https://www.mutuellemgc.fr/static/JHipster-cms/garanties/TDG%20gammes/TDG%20LAB%20R24%202023-07_web.pdf) |
| E2 | [MGEN — garanties MAGENTA (incisives, canines, prémolaires vs molaires)](https://www.mgen.fr/fileadmin/documents/1_Particuliers/MISP/Garanties_sante_MGEN_MAGENTA.pdf) |
| E3 | [MGP — garanties actifs retraités (visible = up to 1st premolar)](https://www.mgp.fr/files/live/sites/mgp/files/PDF/Mini%20site%20PSC/Garanties-actifs-retraites.pdf) |
| E4 | [Groupama — prix d'une couronne dentaire](https://www.groupama.fr/mutuelle-sante/remboursement/dentaire/prix-couronne/) |
| E5 | [Mutuelle Conseil — couronne dentaire](https://www.mutuelle-conseil.com/remboursement-dentaire/prothese-fixe/couronne-dentaire) |
| E6 | [service-public — Lunettes et lentilles](https://www.service-public.gouv.fr/particuliers/actualites/A16344) |
| E7 | [DREES — La prise en charge en optique (fiche 22, 2025)](https://drees.solidarites-sante.gouv.fr/sites/default/files/2025-04/CS24%20-%20Fiche%2022%20-%20La%20prise%20en%20charge%20en%20optique%20%28MAJ%29.pdf) |
| E8 | [Alan — Remboursement des lunettes (updated 2026-04-02)](https://alan.com/fr-fr/assurance-sante/remboursements-sante/a/remboursement-lunettes-lentilles) |
| E9 | [Selectra — remboursement des lunettes](https://selectra.info/assurance/mutuelle-sante/remboursement/lunettes) |
| E10 | [Forum ameli — monture 100 % Santé (base 9 €)](https://forum-assures.ameli.fr/questions/3307626-monture-100-sante) |
| E11 | [MAPA / Mutualité — exemples de remboursement](https://www.mapa-assurances.fr/content/download/5908/171164/version/2/file/20231114_EDR_RL.pdf) |
| E12 | [JeChange — 2026 ceiling update for crowns](https://www.jechange.fr/assurance/mutuelle-sante/news/couronne-ceramique-molaire-zircone-0-euro-100-sante) |

## Decisions on the open readings (Diana, 2026-12-06)

The table does not define "dents visibles", does not say "au maximum" for the frame, and
says nothing about rounding. Diana decided:

- **ASSUMPTION-1 kept: positions 1–5 are visible.** It is the most common reading in insurer
  tables (E1, E2), and the wider reading is the one more favourable to the member; in French
  law an unclear term of a standard-form contract is read against the party that drafted it
  (Code civil art. 1190; Code de la consommation L211-1). The narrower reading (1–4) is the
  regulatory scope of the 100 % Santé basket for ceramic crowns, which is a different question.
- **ASSUMPTION-5 kept: one cap per equipment, frame as a sub-limit.** Same structure as
  R871-2 ("dont 100 € au maximum pour la monture", S4), as other insurers' wording, and as the
  table's own rule that separate purchases of one equipment add up to the cap.
- **ASSUMPTION-4 kept as an explicit convention**, not presented as a rule: no golden case
  needs rounding.

**What the review found.** Before this review no golden case could tell the readings apart:
D05 and D06 sit in the maîtrisé basket (375 % for visible and non-visible teeth alike), and in
O03 the lenses cost less than either lens limit. A calculator switched to the other reading
would still have passed. Fix: new case **D12** (free-price crown on tooth 15: 300 % vs 250 %,
RAC 340 € vs 400 €) and **O03** lenses raised to 125 € (RAC 0 € vs 5 €). Checked by
mutation: switching the calculator to positions 1–4 fails D05, D06 and D12; switching to a
fixed frame/lens split fails O03.
