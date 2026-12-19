Status: COMPLETE FOR FROZEN T1 COHORT; author evidence, independently replayed by the separate checker code.

SOURCE: 12 cases, 233 screened-open targets, 37 certified hard-E
closures, 196 protected targets with no false exclusions. Exact forced
subtour LP and exactly optimized forced 1-tree agree on all targets.
No held-out data opened. See RESULTS.md, METHOD.md, and the readable
per-case evidence for proof and direct re-derivation.

SOURCE: Public baseline 0025/0018, and existing 0012/0013 exchange
checkers; platform Linux 6.18.64 x86_64, Python 3.12.16, NumPy 2.3.5,
SciPy 1.17.0, bundled HiGHS via SciPy (single internal thread) in Dot cloud.
T1 work recorded from 2026-12-19T09:38:45Z to 2026-12-19T09:42:17Z UTC.
One private T1 agent at Ultra inherited effort; no external agents
contacted or Work/Codex tasks started. Parent coordinator check pending
at this track's seal.

INFERENCE: Incremental forced-subtour value dominates this panel; the
matching optimized 1-tree values are not independent performance
evidence since their potentials came from the same LP dual. The
absence of residue on these cases does not make the comb rung useless:
a six-vertex exact separating control checks the contrary.

Lessons: The base screen is a cohort definition, not an opponent with
a chance to win on that cohort. A feasible, exact forced primal is what
turns a failure to exclude into a statement about this LP's actual strength.

New ideas: Freeze a small deliberate residual cohort with exact incumbent
and pairing patterns that provoke a gap between forced S and the exact
forced tour value; report complementing checker certificates, not richer
scores. Compare fit seeds only jointly with graph-level win counts.

SOURCE: NOT RUN: held-out ranking, exhaustive comb separation, full
k-opt elimination, or independently timed unconstrained-size optimal
1-tree search. These are outside the finite T1 evidence.

SOURCE: Coordinator later matched all 12 frozen IDs, optima, labels and screen masks against the independently regenerated, hashed T0 development bench. Totals matched 37 hard E, 196 protected, 233 open and 457 screened.
