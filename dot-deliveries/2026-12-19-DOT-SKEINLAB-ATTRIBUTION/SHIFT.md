# Objective-preserving vertex-potential shift

## Why this shift preserves labels

**INFERENCE (exact).** Let `s = sum_i π_i`. Since any Hamiltonian cycle visits each vertex with degree two, changing each off-diagonal edge from `c_ij` to `c_ij + π_i + π_j` changes every cycle's price by exactly `2s`. Tour ordering, ties, E/O/R labels, and all strict gaps between tours are invariant. For any triangle with intermediate vertex k, the (possibly negative) violation `c_ij - c_ik - c_kj` decreases by exactly `2π_k`, so nonnegative potentials cannot introduce a new triangle violation.

**SOURCE.** For each graph draw label-blind integers uniformly from `0..floor(median(c)/10)` using the specified frozen `shift-0027-v1` SHA frame keyed by the original immutable cost ID; the median is that of distinct edge positions (duplicate costs retained). Leave diagonal at zero. Keep coordinates fixed as side data rather than pretending that the changed matrix is still their Euclidean metric. Recompute all source- and cost-derived features, including the tie proxy and verified cheap screens. Unchanged cases (including small integer costs whose ceiling on π is zero) are retained in the intention-to-intervene primary shifts and separately counted.

**INFERENCE.** Verify both original and shifted cheap screens exclude no protected edge using exact labels, but hold original hard eligibility fixed on both sides of the fit-effect contrast so metric movement cannot silently redefine the ranking population. Separately report open entries, exits, Jaccard and closure counts under recomputed shifted cheap screens. Differences can result from changed starting tours, finite bound computations, or raw predictor changes without any change in exact optimal structure. The shifted proof-difficulty comparison is intentionally omitted. Stability supports only robustness to this particular finite family and fixed shift, not a causal claim or invariance to arbitrary potentials.

**SOURCE (executed, `SHIFT-DATA-CENSUS.csv`).** Cheap-screen eligibility itself changed even as exact E/O/R stayed fixed. Counts are edges; Jaccard is pooled intersection/union. The two ID rows overlap; only the gate row enters confirmation.

| Pool or slice | Original open | Shifted open | Enter | Leave | Jaccard | Matrices unchanged |
|---|---:|---:|---:|---:|---:|---:|
| ID, all | 47,616 | 47,443 | 2,350 | 2,523 | .9025 | 276 |
| ID, gate | 44,924 | 44,765 | 2,243 | 2,402 | .9015 | 232 |
| Annulus | 105,686 | 105,472 | 4,186 | 4,400 | .9219 | 0 |
| Ripple | 24,621 | 24,442 | 1,845 | 2,024 | .8538 | 132 |
| Checkerboard | 10,919 | 11,083 | 778 | 614 | .8810 | 301 |

Across all actual pools, 12,305 matrices changed and 709 did not. Every annulus and ripple matrix remained metric. ID exact-metric count rose 2,163→2,179; checkerboard rose 5→38 (all unchanged in original gate membership). No protected edge was proved excluded by either cheap view. All 71 predeclared shifted DP replays agreed with the potential identity and with the original exact E/O/R labels, and the 17 n=8 permutation controls agreed with original DP.

## Vertex-potential intervention

**SOURCE.** Recomputed CT and CTSF logits after an exact, label-preserving perturbation; scored both on the same original-eligible rows. The last column is the perturbation-induced change in **CTSF minus CT**, not the change in F|S. CT and CTSF columns are medians of each arm’s per-salt paired AP deltas; taking a difference of those medians need not equal the median paired contrast change.

| Pool | Target | Median CT Δ | Median CTSF Δ | Median contrast change | Separate 95% interval extrema of change | Cheap-mask Jaccard |
|---|---|---:|---:|---:|---:|---:|
| ID, gate slice | X | +.00093 | +.00071 | −.00016 | −.00263 to +.00233 | .90152 |
| ID, gate slice | O/R | −.00091 | −.00021 | +.00076 | −.00089 to +.00219 | .90152 |
| Annulus | X | +.00123 | +.00034 | −.00094 | −.00209 to −.000018 | .92185 |
| Annulus | O/R | +.00062 | −.00027 | −.00092 | −.00306 to +.00062 | .92185 |
| Ripple | X | +.00568 | +.00090 | −.00444 | −.00922 to −.00156 | .85381 |
| Ripple | O/R | −.00137 | −.00121 | +.00009 | −.00103 to +.00140 | .85381 |
| Checkerboard | X | +.00293 | −.00292 | −.00448 | −.01578 to +.00517 | .88100 |
| Checkerboard | O/R | −.00094 | −.00249 | −.00158 | −.00468 to +.00303 | .88100 |

**INFERENCE.** Small signed relative erosion on Annulus X and clearer descriptive erosion on Ripple X largely come from improvement of CT on the shifted costs, not from a shared decline in full scores. The perturbation materially changes some eligibility masks (ID gate 2,243 entrances and 2,402 exits; Annulus 4,186/4,400; Ripple 1,845/2,024; checkerboard 778/614), but those changes do not select or remove any original AP rows. This is a sensitivity result for one objective-preserving perturbation; it is not evidence for or against a causal geometric mechanism.

