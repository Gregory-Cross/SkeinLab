# Verdict: safe reuse did not pay at equal end-to-end cost

SOURCE. Three adaptations preserved all 324 independent exact optima; no protected ordered arc was deleted. All 972 timed baseline, feasibility-only and sound-rule arms completed within their common per-instance budget. In the fresh set, the rule added 0 ATSP, 169 fixed-endpoint-path and 81 precedence-tour exclusions beyond feasibility-only. The extra work more than offset the exact solver's DP savings in every target. The mismatched controls would delete 2, 8 and 48 protected arcs on the fresh cases; they were never applied to a production solve. See REUSE.md and PROOFS.md.

SOURCE. The library has 162 small pointed records and 16 exact obstruction groups; independently re-solved 12 archived or reconstructed 0019 rule records (eight distinct large points) and two 0018 restricted-support examples. The frozen backward search found 14 closest-per-family protected near-misses, from five unique new points, and no false exclusion in 488 edits. Exact values, code and evidence scopes are in LIBRARY.md and BACKWARD.md.

INFERENCE. Keep the rule as a checked witness generator, not a default prepass on this cohort. Cheap target-specific local screening, before any per-target subset test, is a better next experiment than reusing the full computation unconditionally.
