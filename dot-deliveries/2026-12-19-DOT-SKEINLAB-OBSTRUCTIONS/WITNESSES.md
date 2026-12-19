# Exact witnesses and smallest orders

**SOURCE.** Independent replay in the exact checker verifies each original cost matrix and marked edge, recomputes the rational tuple for both, and recomputes exact with/without minima. The attached REPLAYED-EXACT.json contains full matrices, equality tuples, and both minima for every row. No corpus IDs, fitted float outputs or data from card 0019 enter these proofs.

| ID | Vocabulary | Label pair | n | Same matrix? | Left edge; (with, without) | Right edge; (with, without) |
|---|---|---|---:|---|---|---|
| V0-OR | V0 | OR | 5 | yes | (0, 2); (5, 5) | (2, 3); (5, 6) |
| V1-OR | V1 | OR | 5 | no | (0, 3); (5, 5) | (0, 4); (5, 6) |
| V0-EO | V0 | EO | 6 | yes | (0, 2); (7, 6) | (0, 3); (6, 6) |
| V0-ER | V0 | ER | 6 | yes | (0, 3); (7, 6) | (1, 3); (6, 7) |
| V1-EO | V1 | EO | 6 | yes | (0, 2); (7, 6) | (0, 3); (6, 6) |
| V1-ER | V1 | ER | 6 | yes | (0, 2); (7, 6) | (0, 5); (6, 7) |

**SOURCE.** Every labelled symmetric binary palette matrix at n=4,5,6 was enumerated: 64/1,024/32,768, respectively; the DP admitted 10/218/10,078 with OPT=n. No one at n=4 splits a feature fibre. Optional/required first occurs at n=5, and pairs involving excluded first occur at n=6, for both fixed vocabularies. These are minima in the declared n≥4 atlas, not a universal minimum under real-valued Euclidean costs or another dual tie policy. All three label pairs also appeared in each tested n=7–12 band in fixed seeded searches. That is not a full census at those larger sizes.

## Constructive V0 family, all n≥6

**INFERENCE, hand proof.** Begin with the common cheap cycle 0–1–2–3–4–5–0, cost 1 per edge. A adds cheap chords 02 and 14; B adds 02 and 13; all remaining edges cost 2. In A, cities 3 and 5 have exactly two cheap neighbors and force the path 2–3–4–5–0. A cheap cycle then has to connect its endpoints through 1. Consequently A/02 is excluded, A/01 required. In B, cities 4 and 5 force 3–4–5–0. Both paths 0–1–2–3 and 0–2–1–3 complete cheap cycles, so B/02 is optional. Both optimum values are 6. All three marked targets have cost 1, both pointed degrees are 3, and the global cheap count is n+2. The canonical LP and 1-tree lower bounds and the target-forced 1-tree cost equal n. These are precisely enough to keep every V0 coordinate equal across the three records.

**INFERENCE.** In both matrices replace edge 34 by a cheap path through k new cities (each new vertex has no other cheap neighbor, and old 34 becomes expensive). Every cheap cycle uses the whole path and contracts to one in the old matrix, preserving all target labels. The marked endpoint degree counts and global n+2 cheap count are unchanged per pair. For strict minima, A/02 has a cost n+1 tour expanding (0,2,3,4,5,1); A/01 has a cost n+1 avoiding tour expanding (0,2,1,3,4,5). Thus the three pairs are constructive for every n≥6 in V0. Archive independently replayed samples n=6,7,8,12; n>16 lies outside the exact checker DP cap and the hand proof supplies the general claim. No assertion of a general V1 lift from this V0 construction.

## Larger constructive witnesses and V2

- [All three pairs on V1 for every n≥9](CONSTRUCTIONS-ALL-PAIRS.md), with separately checked finite examples.
- [Same matrix E/R on V1 for every n≥6](CONSTRUCTION-ER.md) and [O/R on V1 for every n≥7](CONSTRUCTION-OR.md). Exact hand proofs carry sizes beyond the certified DP cap; not an implicit extension of the verifier.
- [V2 quantitative near-collisions](V2-NEAR.md) and [stored pair receipts](V2-CASES.json). The best observed conservative distances are .158654 (E/O), .207693 (E/R), .175000 (O/R); these are margins tests in the stored coordinates, not equalities or findings of arbitrary closeness.

[Exact finite bridge](CHECKED-BRIDGE.json): all three V1 contrasts independently replayed at n=6,7,8. In combination with the hand families at every n≥9, this proves occurrence for each size n≥6, with O/R also at n=5. No numerical assertion extends the DP checker itself beyond n16.
