# T3 | The ripple

**Verdict — SOURCE + INFERENCE.** Logical propagation is order-independent and useful after the existing certificates: it proved **4,914 of the 26,506 hard-E edges (18.5%)** and forced **45,901 required edges** on the development corpus. No optional or required edge was excluded. The adaptive choice of a 1-tree root can change which edges are proved even if the scans fully saturate the chosen policy; a fixed monotone exact policy does not have this defect.

## Exact development closure

**SOURCE.** The regenerated T0/0025 development universe has 6,360 cases and 375,180 edge rows. It includes 120 stretch cases at n=16,18, in addition to the 6,240 core cases at n=8,10,12,14. The cheap screen excluded 264,858 of the 291,364 true-E edges. Its existing certificate checker ran during pinned regeneration. The separate T3 checker replayed all **152,445** logical deductions in **19,080** complete lexicographic, reverse and salted-random runs. All three final supports and forced sets matched on all 6,360 cases. All 21,716 O and 62,100 R labels remained protected; no E or O label was forced.

| n | Completed cases | Screen E | Added excluded | Forced | Undecided edges | Empty undecided kernels | Residual hard E |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 1,560 | 26,766 | 1,078 | 9,742 | 6,094 | 1,080 | 1,305 |
| 10 | 1,560 | 47,711 | 1,098 | 10,962 | 10,429 | 896 | 3,203 |
| 12 | 1,560 | 73,334 | 1,254 | 11,667 | 16,705 | 750 | 6,069 |
| 14 | 1,560 | 104,713 | 1,352 | 12,553 | 23,342 | 663 | 9,625 |
| 16 | 60 | 5,426 | 53 | 501 | 1,220 | 23 | 556 |
| 18 | 60 | 6,908 | 79 | 476 | 1,717 | 16 | 834 |
| **All** | **6,360** | **264,858** | **4,914** | **45,901** | **59,507** | **3,428** | **21,592** |

**SOURCE.** At least one additional exclusion occurred in 2,015 cases; at least one forcing in 5,459. Allowed support after closure totaled 105,408 edges, including those already forced. Undecided kernel size was 0 / 0 / 87 (min / median / max) per graph. On 901 cases the screen-allowed set already equalled the final undecided kernel, exactly the zero-degree-two cases. The largest kernels and all completed cases are named in the public logs. The largest exclusion gains were 11 each, both clustered (n=14) (`ce49d377f1257bd3...`, `a5bb9f45f6555545...`). Both kernels became empty. The largest undecided kernel was the n=18 Supnick case `bc4d66a0df889fa2...`: 87 unknown including 69 hard-E.

**INFERENCE.** If the screen left no allowed-degree-two vertex, the logical closure cannot even start with no initial forces. [Theory notes](THEORY-NOTES.md) give the exact onset test and proof and explain what happens once the first vertex is forced. [Summary](logs/SUMMARY.json) includes residual-size counts by both family and size, and by the number of initial degree-two vertices. An empty kernel here says the known safe support determines the optimal tour; a nonempty kernel is not an optimality or impossibility claim.

## Oracle singleton cascades

**SOURCE.** The predetermined round-robin cohort had 192 cases. Of these, 87 had at least one applicable residual hard-E seed; 105 generated none. All **1,098** eligible edges were tried independently (cap 6,000, not reached). An intervention starts by assuming one edge is already excluded. **882** seeds triggered no logical deduction; **216** triggered additional forces; **119** triggered additional exclusions. No forced-only step was counted as an exclusion. Across the independently reset trials there were **274 downstream exclusions**, **577 downstream forces**, and **21** trials that emptied the kernel. The maximizer `0f6685fb12fff8d7...` edge index 71 added 9 exclusions and 6 forces. Check the public seed CSVs for the full IDs and specific edges. Counts across independently reset trials can include the same downstream edge more than once. Zero unsafe actions.

**INFERENCE.** The logical onset lemma predicted all 216 activated seeds exactly by whether an endpoint had allowed degree three. It does not decide how far the ripple runs. For the narrower outcome of **any additional exclusion**, there were 45 informative case groups (both positive and negative among that case's tried seeds). Instance-equal AP used strict score order with tie groups, averaged across the same 45 groups. The constant-score control had macro AP 0.2534. Values are descriptive, not held-out lifts.

| Frozen prospective descriptor | Macro AP | Headroom used over constant | Wins / ties / losses vs. constant |
|---|---:|---:|---:|
| Smaller sum of endpoint allowed degrees | 0.6643 | +0.5503 | 45 / 0 / 0 |
| Smaller minimum endpoint allowed degree | 0.6188 | +0.4894 | 40 / 5 / 0 |
| Larger additive-tree absolute residual | 0.5362 | +0.3787 | 40 / 0 / 5 |
| Larger original edge cost | 0.3778 | +0.1666 | 28 / 2 / 15 |
| Larger maximum endpoint cost midrank | 0.3522 | +0.1323 | 25 / 5 / 15 |

**INFERENCE.** Against sum of degrees directly, the fit loses 0.1281 macro AP, with 14 wins, 5 ties and 26 losses. These are hypotheses about prioritizing already success-capable proofs, not evidence that the proposed edge itself can be certified. Only the fit examined here was compared; do not infer a negative result for all structure fits.

## Bound order and cross-check

**SOURCE / INFERENCE.** For one bound query on a single (K_4), querying a tour edge or a diagonal first gives either zero or two final exclusions. In the uncapped (K_5) example, the adaptive-root arms reach two different fixed points (five exclusions in lex, two in reverse), each with strictly priced valid certificates; the two fixed-root controls agree (three in each). These examples are minimal in the qualified senses in [METHOD.md](METHOD.md), not claims about metric costs or a state-independent relaxation. The independently checked fixture receipts are public. Review found that admitting a query before preceding logical closure was an implementation hole in the fixture checker; that order is now refused. Deleting that guard makes the targeted test fail. No original receipt or evidence was changed.

## Frozen T2 rules after ripple

**SOURCE.** Read the T2 locked development rules; no refitting, no new rule search, no held-out. All target edges were undecided after logical closure, a scope containing 21,592 hard-E. Either (a) use the original complete-graph antecedents and merely mask the target edges to the undecided set, or (b) keep each fit and its original rank normalization fixed but restrict the context edges to the surviving graph (allowed = forced plus undecided) before evaluating each antecedent. Counts below are distinct instance-edge pairs across the selected rules, not sums of rule incidences.

| Locked rule set | Number tested | E, O, R with original context | E, O, R with residual context | Rules with at least one residual protected trigger |
|---|---:|---:|---:|---:|
| Base | 9 | 268, 0, 0 | 249, 1, 0 | 1 |
| Expanded | 13 | 284, 0, 0 | 9,908, 4,180, 8,264 | 4 |

**SOURCE.** Base had 246 shared targets, 22 original-only and 4 residual-only, with residual firings in 73 cases. Expanded had 250 shared targets, 34 original-only, and 22,102 residual-only, with residual firings in 2,155 cases. These are proposed targets, not actual exclusions. No T2 proposal was applied to the graph.

- **Base probe:** In `d83ee44b072ecf6d7...` (n=18), `multi-08` newly fired on optional edge `[5,8]`. Its `both_end_exists` spectral-resistance rank minus the edge's ultrametric residual rank went **1,913 → 404**, now satisfying at most 1,365. The other two atoms were unchanged and already passed. Exact DP gives optimal cost 58 and finds this edge in 48 of 288 optimal tours. A separate preexisting branch-and-bound produced a priced tour of cost 58 containing it; its capped attempt without the edge was unresolved. The optional status rests on the exact DP counts.
- **Expanded probe:** The `any-03` tropical minimum statistic over all incident context edges went **0 → 2,578** for required edge `[3,6]` in n=8 case `6a6894b49001a133...`, crossing the fixed threshold 1,386. The exact DP has this edge in both optimal tours, and the independent checker-priced witness costs the exact optimum 243. The four rules with protected triggers were `multi-02`, `multi-05`, `any-03`, and `any-05`. All four have an `all_incident >= threshold` antecedent; dropping context edges can increase its minimum without any change to the original fit. The displayed probe ranks are defined integers, not missing values.

**INFERENCE.** A numerical predicate with a universal “all neighbors” term is not the same predicate after its neighbor set shrinks. The unchanged-context rerun was just a restriction of the original fires and did not lose its finite development safety, while the changed-context candidate had direct counterexamples. Coverage numbers from the latter are not certificate throughput. If a later campaign wants residual-domain antecedents, treat them as new hypotheses, freeze them over that domain and falsify again or supply a context-robust certificate. Original-context rule selection in T2 has its own evidence and limits; the residual counterexamples neither replace nor expand that evidence.

**SOURCE.** [Residual aggregates](logs/RESIDUAL-AGGREGATES.json) independently rebuild from the public SHOTS files and match the locked-run counters; each representative case's cost matrix edge vector, context mask, rank comparisons, and exact/conditioned evidence is in its named probe JSON. No held-out cases were opened.
