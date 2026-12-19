# Card 0035: 2-opt exclusion versus forced subtour-LP bounds

**Verdict: no 2-opt counterexample at n = 7 or 8 within the frozen budgets. All 79,073 random X2 candidates and 1,300 hill-climb X2 candidates have certified LP_e > OPT.** The identical 3-opt random control found 38 genuine separations.

## Exact frozen results

| Population | Instances / proposals | X2 certified / eligible | X3 separations / eligible | Distinct draws with an X3 separation |
| --- | ---: | ---: | ---: | ---: |
| n=7, costs 0–2 | 2,500 | 17,270 / 17,270 | 2 / 25,530 | 2 |
| n=8, costs 0–4 | 2,500 | 28,303 / 28,303 | 4 / 41,055 | 4 |
| n=8, costs 0–9 | 2,500 | 33,500 / 33,500 | 32 / 45,127 | 31 |
| n=8, adaptive hill climb | 100 | 1,300 / 1,300 | 2 / 1,730 | 1 |
| n=6, fixed prism control | 1 | 6 / 6 | 1 / 9 | 1 |

**SOURCE:** All frozen populations and the hill climb completed without a timeout, cap, abort, or unknown LP. The nearest X2 margin was `LP_e − OPT = 1/2` on the random draws and `1` on the adaptive arm. No accepted result relies on numerical tolerance.

**SOURCE / INFERENCE:** The random X3 positive control found 38 in 111,712 candidate edges (0.034%), compared with the cited prior 5 in 24,480 (0.020%). These are on a comparable order of magnitude overall, but not an equal-distribution sensitivity estimate. The random hits include 35 exact ties and 3 strict LP gaps, and all are X3-only. The wider-cost pool contributes disproportionately; cohort rates are not interchangeable.

The n=7 ternary exhaustive alternative was not affordable: 10,460,353,203 labelled matrices and at least 2,075,467 permutation orbits. The 2,500-draw sample does not certify the other orbits.

## Smallest observed minimized 3-opt controls

**SOURCE:** Lexicographic edge order; each row is checked independently. These controls are not counterexamples to X2.

- n=6, e=(0, 3), costs `[0, 2, 1, 2, 2, 2, 2, 0, 2, 4, 4, 0, 2, 2, 2]`, `OPT=6`, `LP_e=6`.

- n=7, e=(3, 4), costs `[1, 1, 2, 0, 2, 0, 1, 0, 0, 0, 0, 2, 0, 0, 2, 0, 1, 1, 1, 1, 1]`, `OPT=1`, `LP_e=1`.

- n=8, e=(0, 7), costs `[0, 0, 0, 2, 2, 2, 0, 0, 0, 1, 2, 2, 1, 1, 0, 2, 1, 1, 1, 0, 2, 1, 2, 0, 2, 2, 1, 1]`, `OPT=2`, `LP_e=2`.

Local reduction exhausted for 41 distinct (matrix, edge) separation inputs; all reduced endpoints are equality separators; ties among reductions were not searched globally. All raw separation rows are listed by population under `logs/`.

## What was checked

**SOURCE:** SkeinB2's sealed `LEMMAS.md` §3.0 defines X_k as absence of the edge in every k-local optimum. A tour is not k-local if some tour differing by at most k replaced edges is strictly cheaper, whether or not the cheaper tour drops the target. We used that definition, not the narrower FLOOD witness and not an exchange required to delete the target. Equal-cost neighbors never count as improvements.

**INFERENCE:** Enumerating all undirected tours gives both OPT and every local-optimality label. For each candidate edge, test the full forced subtour LP on the original matrix, not a sparsified or reduced graph. The solver's floating-point output proposes witnesses only: every optimum in the tables has exact rational primal feasibility, a weak-duality lower bound, and exact objective equality. Complementary shores have identical incidence; singletons and their complements follow from degree two. Card 0015's public [forced-bound certificate](https://github.com/Gregory-Cross/SkeinLab/blob/60ac02ffb430e2ae2a4be1aad87bf79f1e055f0a/handoffs/trackb/FORCED-BOUNDS-CERTIFICATE.md) gives the equivalent residual-edge form.

**SOURCE:** The known n=6 3-prism is a true positive: `e=(0,3)`, X3 true, X2 false, exact OPT 8 and forced LP 7. The separate no-proposer checker independently enumerates tours and checks every raw and reduced separator point and its dual certificate. A rejected or unverified point does not count as a negative. Independent positive replay passed all 41 native hit rows and all 41 locally reduced rows; verifier-only replay rechecked all 113,451 distinct-per-draw eligible LP receipts (overlapping X2/X3 edges were checked just once), with zero unknowns. The reviewer’s original scripts were not executed.

**INFERENCE:** None of this proves X2 implies D at n=7 or n=8, let alone in general. The labelled samples are uniform with replacement, not exhaustive orbits; the hill climb is adaptive and was intentionally kept out of the random denominators. Edge results within an instance are correlated. Minimized controls are only local minima under single-entry decreases and are ranked within the observed set. The next worthwhile mathematical question is whether the inability to find an X2 separator has a direct exchange inequality proof on the forced subtour face; this card does not supply one.

See `FREEZE.md` for the complete prospective design, `logs/` for the author/checker clocks and result totals, and `EVIDENCE.json` for the private exact proof tape digest.
