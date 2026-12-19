# Card 0045: n=10 exact finite falsification audit

**Verdict:** Four base locks remain structurally vacuous at n=10. Base multi-01 becomes nonvacuous and has no certified protected firing on this panel. Base multi-04 remains unresolved, including one required-edge exposure. Old expanded any-03 is nonvacuous and has no protected firing on this panel. No rule was refuted; no rule was certified safe to apply.

## Per-rule evidence

| Original 0030 identity | Decided legal exposures | Unresolved E/O/R | Verified firing E/O/R | Disposition |
|---|---:|---:|---:|---|
| base multi-01 | 27,315 | 0/0/0 | 76/0/0 | Nonvacuous bounded non-hit |
| base multi-02 | 27,315 | 0/0/0 | 0/0/0 | Structurally vacuous at n=10 |
| base multi-04 | 27,135 | 179/0/1 | 0/0/0 | Unresolved |
| base multi-05 | 27,315 | 0/0/0 | 0/0/0 | Structurally vacuous at n=10 |
| base multi-06 | 27,315 | 0/0/0 | 0/0/0 | Structurally vacuous at n=10 |
| base multi-08 | 27,315 | 0/0/0 | 0/0/0 | Structurally vacuous at n=10 |
| expanded any-03 (old) | 27,315 | 0/0/0 | 23/0/0 | Nonvacuous bounded non-hit |

SOURCE. The 240 originals and 1,920 scheduled potential images produced 607 legal rows (231 ordinary, 93 tie-rich, 283 Manhattan) and 1,553 explicit negative-domain refusals (489/627/437). There were no applicability abstentions apart from those domain refusals; unavailable proof for multi-04 is accounted as unresolved, not abstention. Legal rows contribute 19,136 E, 3,731 O, and 4,448 R exposures (counting case-edge positions, not independent trials or unique orbits). The symmetrized kNN missing matching has size 1/2/3/4 on 187/288/108/24 legal rows. All unconditional records and every firing are in panel.jsonl. The conditional minimization stage was not entered: no certified protected firing exists to minimize.

SOURCE. Historical provenance: 0030 original lock 28dab15174caa3fd73d207a4192d1d9b1e5a2f46; 0036 audit/crosswalk 3fda0c1d9e6b0a2b40c624c4cee6ef081f4d29b7; 0045 freeze 7c2b2d60409e0bc0179c574744f4d71bbef8ef50. The pinned main tree 60ac02ffb430e2ae2a4be1aad87bf79f1e055f0a is the delivery base, not a replacement for the historical source pins. Old expanded any-03 is candidate-001 in 0036 and was renamed new locked any-01; its single unchanged atom is all_incident(b2a_trop_path_r2_signed) >= 1386. The newly renamed any-03 is a different rule (candidate-021). The independent call to the unchanged original tropical emitter matched all exact context scores across every legal row.

INFERENCE. At n=10 each vertex omits exactly one incident neighbor according to the original cost/vertex-ID order. The omitted edges that remain missing after symmetrization form a matching of size m <= 5. For knn_edge every strict ordinal is at most floor(4096*5/44)=465. No selected partner minimum can reach 1319, eliminating multi-02/06/08. A degree_max edge is low precisely when both endpoints are among the 2m matched vertices; the high ordinal exists only when m<5 and is maximized at m=4, with floor(4096*28/44)=2606. The both-end reducer is bounded by the same value; subtracting a nonnegative wheel ordinal cannot reach 3549, eliminating multi-05. The 2503 multi-01/04 atom can only pass when m=4 and the target touches an unmatched vertex; a positive wheel-membership ordinal would alone refute the atom. These are bounds on frozen predicates at n=10, not pruning rules or claims for other widths.

METHOD. A seeded Random(4501) generates 80 lex-ordered matrices over integers 0..20, 80 over 0..3, and 80 Manhattan originals (ten sampled distinct grid points in sample order). Independent RNG seed (4501 XOR 0x45) generates eight vectors per original: first four integer coordinates from -3..3, last four half-integer coordinates with numerators from -3..3. Cost numerators are stored at denominator 2 without loss. Exact 64-bit integer exhaustive scans compare all 181,440 anchored and unoriented tours for each of 240 original matrices; the documented bound keeps every sum far within signed 64-bit range. Per-image exact identities verify that each edge gained its endpoint potentials and transport the complete original minimizing incidence counts because the sum of vertex potentials is counted twice in each tour. Original and shifted label indices are therefore identical; shifted optimum numerators are logged.

METHOD. On m=4 cases necessary base-atom screening uses the exact graph weight ordering: literal kNN plus lexicographic Kruskal support, unsupported edges weight zero, and order on support given by the clipped rational exponent. The wheel uses the source-defined cost-only MDS hub/rim; interval eigenvalue inertia and coordinate/angular order are certified with outward rounding to 10^-24, and each possible rim angle-preserving Hamiltonian cycle is evaluated with exact integer costs. Any tied wheel optima with differing target membership remain unresolved. The original unrounded rational-interval attempt was slow; the complete replay uses a fresh output and unchanged input schedule. Multi-04 additionally requires the original hyperbolic rank, for which there is no independent exact certificate on its remaining 180 edges; do not replace the frozen comparison with a float-only decision.

INFERENCE. The observed protected-firing count for each fully decided rule is zero over 8,179 legal protected exposures. For multi-04, it is zero over 8,178 decided protected exposures with one unresolved R exposure; there is no unqualified zero protected rate for that rule. These finite ratios do not estimate an error probability, and the potential images are correlated. Do not apply any tested rule to exclude an edge.


**SOURCE.** The unresolved protected case is ordinary integer base case 54, shift slot zero, edge (0,6), unique optimum 37 (stored numerator 74). This is not a verified firing, and it is not a clear.
