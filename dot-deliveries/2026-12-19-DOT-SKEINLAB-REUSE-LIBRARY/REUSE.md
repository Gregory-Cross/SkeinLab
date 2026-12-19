# 0024 A — Frozen orientation-rule reuse

**Verdict: PROVED ADAPTATIONS, NO END-TO-END SPEEDUP on these exact small cases.** The additional cost filter certifies exclusions on the path and precedence targets. It contributes none on the directed target with the frozen safe reversal bound. Every safe output retained its independently calculated optimum and every optimal directed-arc member. The intentionally mismatched variants would delete protected arcs on all three targets.

**SOURCE — setup.** Protocol commit `a7d2c2a`, unchanged reuse executable lock `1bb7c74f6c0a64c250ac644c8abc07b97b3504aa`; every locked byte matched before data generation. The fresh salt matched its prior SHA-256 commitment. Development and fresh each had 6 instances per target × style × size cell, 162 total in each pool. Fingerprint control admitted 324 nonduplicate matrices. The cost baseline and screen arms use the same anchored exact cost DP; only the accepted arc set changes. The safe screen and its exact feasibility-only control never consult labels. The independent suffix/count oracle reports complete optimal arc membership on all 324; all 108 size-six label maps also match permutation enumeration. Distinct fixed path and rooted-precedence inputs have distinct feasible traversals; none of these measures is an undirected-edge metric.

| Pool / target | Cases | True exclusions | Feasibility-only | Safe total | Added by cost | Protected would-drops, mismatch | Base / feasibility / safe total ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development ATSP | 54 | 2640 | 0 | 0 | 0 | 1 | 41.92 / 62.66 / 135.83 |
| Development path | 54 | 2697 | 756 | 918 | 162 | 3 | 20.27 / 104.06 / 324.30 |
| Development precedence | 54 | 2675 | 954 | 1036 | 82 | 38 | 6.61 / 402.67 / 745.77 |
| Fresh ATSP | 54 | 2666 | 0 | 0 | 0 | 2 | 38.96 / 56.67 / 121.45 |
| Fresh path | 54 | 2691 | 756 | 925 | 169 | 8 | 21.42 / 110.35 / 359.81 |
| Fresh precedence | 54 | 2645 | 1015 | 1096 | 81 | 48 | 6.78 / 374.74 / 669.83 |

**SOURCE — matched budget.** All 972 verified arm outputs earned credit at the same 100 ms per-instance deadline. This is a measured completion cutoff, not early killing: late results would earn no credit. The table prices full candidate proposal, every positive certificate replay and exact DP under that same protocol. Timing excludes reference labels and deliberately invalid controls, with cyclic arm ordering. No exclusive machine claim. The safe arm was slower than baseline on every measured case. The feasibility-only overhead did not improve aggregate time and reduced no cost DP transition count: its exclusions were already unavailable inside the cost recurrence.

| Fresh target | Baseline DP transitions | Safe DP transitions | Safe proposer ms | Safe replay ms | Safe DP ms |
|---|---:|---:|---:|---:|---:|
| ATSP | 193,716 | 193,716 | 83.06 | 0.05 | 38.34 |
| Path | 74,664 | 61,985 | 204.29 | 129.84 | 25.68 |
| Precedence | 14,701 | 14,076 | 256.12 | 402.05 | 11.65 |

**INFERENCE — where the mechanism helped.** The path screen avoided 12,679 downstream fresh transitions, 17.0%, but the time of screening and checking swamped the savings. Its largest absolute reduction was at n=10 (9,601); our prediction of the largest *relative* reduction there missed: at n=6 the decrease was 456 of 1008 (45.2%), versus 9601 of 64800 (14.8%) at n=10. The constrained cycle's antichain-limited cost tests saved just 625 fresh transitions. The global asymmetric reversal correction makes most comparisons uninformative; this is not evidence that all directed exchange certificates are useless. No extrapolation to larger n, sparse adjacency, time windows, or other algorithms.

**SOURCE — controls.** Checker refusal tests cover wrong receipt version/binding/edge/envelope, cycle in precedence, asymmetry on symmetric domain, wrong mode, live path, and mismatch not allowed. Exact tie, rational, directed reversal, fixed terminal, and precedence traps pass. On 108 symmetric matrices reused purely as a zero-skew unrestricted-cycle audit, the new ATSP checker on canonical edges agreed with the byte-pinned 0017 symmetric checker on all 3,168 receipts (1,266 positive). This extra audit was not a timed experiment or a held-out model change. Mismatch protected drops were 42 development and 58 fresh; neither quarantined screen modified any tested exact search. The first counterexamples are in the reusable matrix record and replay package.

**PROPOSED — only priced successor.** Replace separate per-arc exact reachability with a cheap test only if it can be independently checked; for ATSP tighten the nonnegative reversal upper bound using permissible segment vertices before doing additional exact work. For precedence, reuse the task's legal-order closure across all targets rather than proving impossible adjacent arcs separately. Adopt nothing from the current timing result.
