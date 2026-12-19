# T1 results | exact forced bounds close every hard edge in this small panel

**SOURCE — verdict.** The 12 frozen development graphs left **37 hard E**
after the cheap screen. Exact forced subtour LP and the optimally
reweighted forced 1-tree each excluded all 37. Their equal bounds are
expected; the 1-tree penalties were recovered from the subtour dual and
priced separately. **No LP residue** exists in this panel. The 2-D-MDS
warm start did **worse** at the same step budget: 22 exclusions versus 27
for zero start, headroom −0.50 and 0 wins / 11 ties / 1 loss by graph.
Neither exchange witness added a closure. No false exclusion in the
102 optional + 94 required targets.

**SOURCE.** 690 original edges, 457 initially screened, 233 open and
attempted. All 12 incumbents were exactly optimal **in after-proposal
scoring**. Independently verified full primal/dual forced S optimum
and matching forced 1-tree optimum on all 233 targets (288 LP solves,
5,300 reported solver iterations, zero failed or capped attempts).
No held-out measurements. Counts derive from `logs/REPLAY.json`,
itself reproduced from the bound case receipts via `replay_t1.py`.

| Rung | Excluded hard E | Interpretation |
|---|---:|---|
| Original LP reduced cost and original 1-tree potentials | 0 | Existing screen; the cohort is open by construction. |
| 1-tree, finite zero start | 27 | 32 root plus eight forced pricing evaluations per edge. |
| 1-tree, finite fit start | 22 | Same budget. No edge closed only by the fit. |
| Reoptimized forced 1-tree | 37 | Exact LP-derived potentials and independent tree price. |
| Forced S | 37 | Independently checked complete S primal-dual. |
| Heuristic comb augmentation | 0 additional | 37 already closed; the other 196 returned integral S primals, so no candidate was required on those 196. Not an exhaustive comb comparison. |
| 2-opt full city witness | 0 | 233 attempts. |
| 3-opt conditional relocation subfamily | 0 | 233 attempts. |

**SOURCE.** Exact forced-S margin on the 37 closed hard E, in instance
cost units: 1 (5), 2 (4), 4 (3), 8 (2), 16 (2), 17 (4), 18 (2), 20 (4), 21 (2), 26 (3), 29 (1), 31 (1), 37 (1), 38 (1), 43 (1), 44 (1).

**SOURCE.** The only paired loss was road‐14 (ID beginning
00848315); the zero-only edges were 0–9, 3–5, 4–11, 5–7, 9–11. This is one case, not five
independent graph-level effects. The sum of author-side per-stage
elapsed timings was 1.518 s for forced S, 0.559 s *extra* to derive and
check exact forced 1-tree prices after LP, 0.286/0.272 s for zero/fit
bounded runs including root fitting and replays, 0.011 s for the comb
stage without any additional LP, 0.007 s for 2-opt, and 0.544 s for
the 3-opt witness attempts. These stage totals do not isolate or
compare optimizing a 1-tree from scratch.

## Completed cases

**SOURCE.** Full identifiers and individual counters are in the case
receipts; these display prefixes are unique within T1. All unlisted
n within 8..14 were absent from the pinned generator; no substitutions.

| Case ID prefix | Family | n | Run index | Open | Hard E | S | Zero | Fit |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0047a36dff5d28a6 | nonmetric | 8 | 9 | 8 | 0 | 0 | 0 | 0 |
| 005adda58ce13295 | metric | 8 | 24 | 16 | 3 | 3 | 3 | 3 |
| 0080f810a5311c6f | road | 8 | 36 | 8 | 0 | 0 | 0 | 0 |
| 001003254027dc8f | tie-rich | 10 | 22 | 18 | 1 | 1 | 1 | 1 |
| 003291c9248b6b3a | circle | 10 | 33 | 10 | 0 | 0 | 0 | 0 |
| 009fd6f02e361a28 | nonmetric | 10 | 64 | 10 | 0 | 0 | 0 | 0 |
| 00432a950b57cb57 | tie-rich | 12 | 93 | 25 | 0 | 0 | 0 | 0 |
| 0043303b7871a15f | circle | 12 | 13 | 12 | 0 | 0 | 0 | 0 |
| 007ba3c324b5de7a | metric | 12 | 19 | 27 | 8 | 8 | 8 | 8 |
| 0067cff7978a305f | grid | 14 | 43 | 14 | 0 | 0 | 0 | 0 |
| 008483155f0811cb | road | 14 | 7 | 40 | 19 | 19 | 15 | 10 |
| 009e4abf5b124f24 | drill | 14 | 54 | 45 | 6 | 6 | 0 | 0 |

## The residue and a separating control

**INFERENCE.** The pre-measurement prediction that at least half of
the exactly adjudicated hard-E bound residue would be incumbent-limited
is not assessable: its denominator is zero. Do not promote it to a
positive claim. If residue exists with a certified optimal forced S
value L and exact forced tour optimum F, separate F≤U (even exact
forcing cannot beat the current incumbent) from L≤U<F (actual
relaxation weakness). A capped or unmatched numerical status alone
proves neither.

**SOURCE — synthetic control, not part of the panel.** Two weight-one
triangles are linked by three matched cross edges of costs 0,0,1;
all other cross edges cost 9. Forcing the cost-one matching edge
gives true optimum 5 versus unrestricted optimum 4 (independent
brute force). The forced S/optimized 1-tree bound is exactly 4 (tie,
refuse), but the fixed three-tooth comb using the triangles' matching
pairs certifies 5 (strict, accept). `test_t1.py` also checks the
three-tooth inequality on all 60 and 360 tours of two n=6 and n=7
handmade comb masks and refuses eight malformed/mispriced inputs.

**PROPOSED — exact residue conjecture for a later frozen pilot.** In
symmetric n≤14 cases with exact U, consider a hard E edge with exact
forced S value equal to U. If at every vertex of the forced S optimal
face the fractional support is a disjoint union of half-weight triangles
and the weight-one edges form a perfect matching, conjecture that one
common three-tooth pair comb violates every vertex of that face. A
common comb would strictly close the edge, but the individual prism-like
obstructions do not establish a common handle and teeth.
Enumerate or optimize over the exact optimal face to test this; retain
counterexamples with primal/dual certificates. One separating fixture
is not an estimate of this pattern's prevalence.
