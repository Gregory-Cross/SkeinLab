# Card 0057: a genuinely completable cylinder seed

**Verdict — SEALED, NO on both fixed cuts. A verified completable seed cannot reach all completable covers using within-cut two-edge re-pairings, even if the walk may pass through covers that meet only the necessary filters.** At event 71, all **158** completable covers are isolated in the graph that requires completion at every step. Allowing necessary-only intermediates raises the best one-seed reach to **83/158 covers and 2/4 descriptors**, but it does not remove the obstruction. The event-91 width-8 follow-up gives the same qualitative result: **237/415 covers and 3/6 descriptors** at best.

## Fixed cuts and results

**SOURCE — prior cut identity.** Card 0044's named separating case is the width-6 cylinder at zero-based event 71 with reserved edge `(0,1)`, not the selector's global best under a different reserved edge at the same event. The width-8 follow-up fixes the same reserved edge at event 91. The graphs are four concentric rings with radial edges, labelled column-major. The suffix is fixed, includes the reserved edge, and is unique as a concrete cover at each event. Source pins are in [REFERENCES.md](REFERENCES.md); the exact past and future supports, degree profile and suffix edges are in [COMPONENTS.json](logs/COMPONENTS.json).

**SOURCE — exhausted replay.** A cover is a concrete edge set with boundary degree one, interior degree two and no closed path component. A descriptor is the matching of path endpoints; multiple edge sets can have the same descriptor. A move swaps two disjoint prefix edges for the other pairing of the same four vertices, using only available prefix edges.

| Fixed case | Path covers / descriptors | Necessary passes / descriptors | Truly completable covers / descriptors | Compatible-only graph: edges / components | Necessary-pass graph: edges / components |
|---|---:|---:|---:|---:|---:|
| `t=6`, event 71, close (0,1) | 491 / 10 | 287 / 8 | 158 / 4 | 0 / 158 | 359 / 12 |
| `t=8`, event 91, close (0,1) | 2,113 / 33 | 1,453 / 28 | 415 / 6 | 0 / 415 | 3,283 / 4 |

| Case | Necessary-pass components: size : truly completable : distinct completable descriptors | Best seed, covers / descriptors | Fewest seeds to reach all truly completable covers |
|---|---|---|---|
| `t=6` | `167:83:2`, `108:64:2`, `3:2:1`, and nine `1:1:1` | 83/158; 2/4 | 12 with necessary-only intermediates; 158 without |
| `t=8` | `830:178:3`, `619:237:3`, `3:0:0`, `1:0:0` | 237/415; 3/6 | 2 with necessary-only intermediates; 415 without |

**SOURCE — concrete transition that the strict graph disallows.** At `t=6`, the shortest route between distinct completable descriptors in the broader graph is two moves: cover **60 → 186 → 153** (zero-based IDs). First remove `(2,3),(8,9)` and add `(2,8),(3,9)`. Then remove `(4,10),(5,11)` and add `(4,5),(10,11)`. The middle cover passes the necessary filters but its glued union is not a single cycle. This is a real benefit of traversing the larger graph, not a change to which endpoints count as completable. At `t=8`, the matching control is **102 → 120 → 114**. Complete edge sets and moves for both routes are in the compact evidence file.

## Why the two obstructions are distinct

**INFERENCE — no single compatible-to-compatible move on these supports.** A re-pairing toggles four edges forming a 4-cycle. On these two cylinders all such cycles are elementary ring-by-column faces: staying on one ring cannot give a 4-cycle, and leaving it and returning uses exactly two radial edges joining adjacent rings. The geometry audit also lists 18 and 24 such faces, respectively, with no other 4-cycle. Draw the rings concentrically. The open face lies on one side of any completing Hamiltonian cycle. If the cycle uses opposite sides of this face, it traverses those sides in a consistent direction around the face boundary. Label them `a→b` and `c→d` in that direction. Deleting them leaves paths `b…c` and `d…a`. Inserting the other two face sides closes the paths separately, so the new cover cannot glue to the same suffix as a single cycle. The legal re-pairing still may lead to a necessary-pass vertex, as the replay shows.

**INFERENCE — crossing to the other parity is impossible even through inexact covers.** Mark the within-ring wrap edges from row `t−1` to row 0. Every face toggle changes zero or two marked edges, so parity of the number of marked prefix edges is invariant. The verified completable covers occupy both parities (at `t=6`: 75 even, 83 odd; at `t=8`: 237 even, 178 odd). Concrete witnesses of both parities are bound in the evidence. At width 6, parity does not explain all twelve components: there are smaller even components. At width 8 each parity's completable covers form one component of the necessary-pass graph, although two additional even components have no completable cover.

**INFERENCE — the scope of the answer.** These are exact move-space obstructions with censoring removed and genuinely completable starting vertices. They separate connectivity from the choice of the first seed on the two named cuts only. No wider cut was run and no claim about the old `t=16` trial follows.

**PROPOSED.** If this seed method is reused, stratify the first seed by a proved move invariant and measure coverage against concrete covers and descriptors separately. Two appropriately chosen seeds already reach all completable descriptors in the necessary-pass graph on each named cut, but they do not reach all concrete covers at width 6.

## Independent checks

**SOURCE — witness and coverage checks.** The vertex-bundle and reversed edge-subset enumerators agreed on every degree solution, including the cyclic rejects. Path cover enumeration then exhausted on each side under the frozen cap. The two literal re-pairings and a scan of every pair of covers produced identical edge sets. Full-edge connectivity and contracted alternating port walks agreed for every glue. A separate replay using the pinned 0044 geometry generator and 0034 checker recovered every prefix descriptor's multiplicity and agreed with every necessary-filter and exact-completion label. It also reproduced the historical raw / filtered / exact CKN ranks 4/4/3 and 8/8/4, which are not the sizes or connectivity of the move graphs. See [REPLAY.md](REPLAY.md) for the public-only replay.
