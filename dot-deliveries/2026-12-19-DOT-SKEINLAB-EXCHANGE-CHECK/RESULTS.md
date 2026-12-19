# PASS: exact prototype and frozen public-discovery comparison

**SOURCE.** Reproduced all **26** exchange exclusions beyond the fixed subtour and forced 1-tree bounds and independently recomputed both exact conditional optima for each. The non-fitted original-cost ordering found **24**, fit-guided **23**, and seeded random **7**, each from **6,934** proof attempts. The fit penalty did not improve this frozen comparison. No fresh look, claim, integration or solver speed result.

## Checker and controls

**INFERENCE.** LEMMA.md proves the known strict 2-exchange criterion in a small closed form. It is safe for complete symmetric unconstrained rational-cost TSP with n≥4; optional is not excluded, and a refusal proves nothing about membership. The checker reconstructs all partners and compares both exact alternative sums on the actual original matrix. The risk of accepting matching mistakes in both proposer and checker is reduced by independently enumerating K4 via complementary perfect matchings, using exact conditional tour DP for the 26, and mutating the checker at each refusal.

**SOURCE (tests and logs).** Thirteen of thirteen full refusal deletions changed the actual decision from the matching refusal to acceptance; the specifically matching delivered behavioral test failed each time, with no crashes. Negative cases include a wrong city with full coverage, omitted/duplicate/reordered partners, 75% coverage on a metric K7 whose target is required, exact ties for either reconnection, malformed data and bool indices/entries. K4 exhaustive check: 729 matrices of six costs in {0,1,2}, 4,374 independent edge classifications and both alternative witness cities per edge. Genuine signed Fraction positive case included. Checker import closure is skeinlab init plus checker only; source bindings for checker and proposer in logs. The project float guard scans postimages as Python in the scratch run; a later merge of the delivery directory has no .py files to scan. No existing tests modified or weakened.

**SOURCE (comparison.json).** Exhaustively offered 114,210 witness-city certificates across all 660 symmetric public B1 instances with exact labels (16,698 edges: 10,214 excluded, 3,052 optional, 3,432 required), independently checking all candidates and confirming proposer consistency. Accepted on 2,296 distinct edges; none optional or required. The 68 asymmetric labelled instances (4,028 arc labels) are not instances of this lemma and were not passed as undirected certificates. Of 16,698 symmetric labels, the exact bounds clear 8,475 with the subtour dual and a further 1,289 with the forced 1-tree; on the remaining 6,934, exhaustive exchange certifies 26. Public B1 evidence and the known 26 were bound before execution; neither is a new prediction.

## Pre-committed comparison

**SOURCE.** GitHub freeze `08520ca51dfa28a26695345903673829a6023c93` at **2026-12-18 18:32:18 CT**; comparison started **18:32:59 CT** after fetching and comparing the exact committed bytes. FREEZE.md fixes the algorithms, cohort, seed, per-edge single-attempt budget, and the raw ≥ fit ≥ random prediction. The same cohort and submitted full partner counts applied to all arms, with 34,822 nominal partner rows per arm. Early rejection can visit fewer rows, so equal budgets are checker calls, not equal CPU time.

| Order | Certified / attempts | Fraction of 26 accessible checks |
|---|---:|---:|
| Original cost | 24 / 6,934 | 24 / 26 |
| Fit-guided (tree and landmarks) | 23 / 6,934 | 23 / 26 |
| Seeded random | 7 / 6,934 | 7 / 26 |

**SOURCE.** Raw and fit overlap on 22 edges. Their union is 25; fit found one raw missed, raw found two fit missed. The single fit-only nomination used witness 3 for edge (1,2) on B1 instance tsp:c0863002576060f0ac19114bb713bc1c3801695d8bce4a29d17061d0f5a710e8; DP gives forced 79 vs avoided 77. All random hits overlap both. F3 favors fit 3–2; F1 and F6 favor raw by one each; no post-hoc retuning or resizing of the cohort.

**SOURCE / INFERENCE.** In the shared instrumented Python run raw acquisition/scoring totaled ≈43 ms; adding the fit cost another ≈62 ms for acquisition and score refinement; checks ≈67 ms raw, ≈68 ms fit, ≈66 ms random. Random scoring ≈44 ms. This is a diagnostic on one execution, not a timed solver competition; timing excludes common eligibility work, other project phases and retrospective exhaustive tests. The very strong original-cost witness ranking is the default I would keep. The marginal fit-only case motivates a *separately frozen* fallback or complementary proof-attempt order at equal total work, not a reason to buy the two fits for this check or to generalize to a learned portfolio. Try prioritizing whole proof types against exact control strategies before adding geometry.

**SOURCE.** Remote-price fixture: changing only disjoint edge 23 from cost 1 to 3 leaves target 01's cost unchanged. Cheapest tour with target goes 7→9, without target stays 8; strict exchange flips from refusal to exclusion. This verifies a specific mechanism, not which witness ordering wins.

**NOT RUN.** Reserved/fresh data, integrated stage, dispatcher, claims output, gate, full suite or second campaign. In the guard subset the built claims-index scan skipped because no claims-index file was materialized in the scratch copy (out of scope); source scan and other selected guards ran. This is author evidence, not project review/acceptance.
