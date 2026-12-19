# T1 | exact exclusion certificates on the frozen development cohort

**SOURCE.** The track-wide `FREEZE.md` is committed at
`29706c7b7e58bd5a9e0dfe2ddc150a4c0c75ee83` before the first run; no
held-out inputs were opened. `generate25.py` has n=8,10,12,14 and additional
16/18 cases; in the fixed 8..14 range, n=9,11,13 have no cases. Take three
smallest distinct case SHA-256 identifiers for each available n before
anything is measured. Preserve the immutable case-generating order,
fingerprint deduplication, label-blind 0025 incumbent, and 0018 root
LP/1-tree screen and exact verifier. Include all open edges, not only the
ones known to be E. The table in RESULTS names the 12 completed cases.
All runtime timings below are author measurements, not matched speed
claims or platform-independent results.

**SOURCE.** The existing LP reduced cost and fixed-potential 1-tree from
0018 are exactly rechecked; they add no strict exclusions *on an
open-by-that-screen cohort*, by definition. At every target, independently
verify the bounded 0012 complete 2-opt city witness and the existing 0013
conditional relocation block witness (a subset of 3-opt), if proposed.
A failed local witness is not proof that no local exclusion exists.
[Hougardy & Schroeder (2014)](https://arxiv.org/abs/1402.7301) and
[Cook et al. (2023 preprint)](https://arxiv.org/abs/2307.07054) describe
local exchange elimination; see the latter's abstract and its discussion
of Jonker–Volgenant. Accessed 2026-12-19 UTC.

## What is checked, not merely proposed

**INFERENCE (LP lower certificate).** For target e set x_e=1; all other
variables remain in [0,1]. Equality multipliers p are unrestricted for
the degree-2 equations. Nonnegative y multiply stated valid inequalities
Ax>=b. If w=c-D^T p-A^T y, the rational lower bound is
`2 sum(p) + b·y + w[e] + sum(min(0,w[f]), f≠e)`. This is weak duality
with the exact forced box minimum. The checker recomputes row validity,
RHS, reduced costs, and the independently priced feasible tour; only
strict L>U excludes. When an exact feasible primal has the same objective,
as certified by degrees, box constraints, target e, rational cut values
and exact global mincut, the S optimum is proved, not presumed from a
solver's termination flag. NumPy and SciPy/HiGHS produce candidates only.
The checker recomputes exact rational arithmetic without the numerical LP
backend; rational primal separation uses an independent exact
Stoer–Wagner implementation, while the proposer scans all root-free shores
on n≤14. The 24 rounds are shared S then S+C; up to four violated shores
per round; two seconds max per numerical solve. A checked bound remains
valid even when the proposer cannot certify exact LP optimality.

**INFERENCE (optimized 1-tree).** For any vertex potential p, minimize
the changed costs c(uv)+p[u]+p[v] over root-0 1-trees required to include
e, then subtract 2 sum(p). The proposer uses Kruskal with contraction,
while the exact checker uses a Prim-style independent minimum. This is
a lower bound since forced tours are degree-two forced 1-trees. The
forced subtour primal also lies in the forced 1-tree hull: delete root
0; degree plus subtour imply the spanning-tree inequalities on the
nonroot vertices with the prescribed total n−2; root edges have sum
two and box constraints; forcing one edge is a face of this product.
Hence its original cost is an upper bound on *every* penalized 1-tree
minimum after subtracting 2 sum(p). For a full forced-S primal/dual
certificate, p_i = −pi_i − sum(y[S]:i in S), where S avoids root 0.
Applying x(delta S)=sum deg(S)−2 x(E(S)) shows this choice attains the
lower bound from the certified dual; independent exact equality of the
prices was still required before awarding “optimal.” The two exact
columns thus test the same mathematical bound with a shared proposal,
not two independently timed optimizers. The separate short warm-start
experiment does not reuse these LP potentials.
[Held & Karp (1970)](https://pubsonline.informs.org/doi/10.1287/opre.18.6.1138)
introduce the transformed 1-tree bound;
[Shmoys & Williamson (1990), abstract and p. 282](https://www.sciencedirect.com/science/article/pii/002001909090028V)
describe the unforced optimized bound's equivalence to subtour LP.
The (x_e=1) face argument above is the application in this track.
Accessed 2026-12-19 UTC.

**INFERENCE (classical comb certificate).** A candidate has a nonempty
handle H, three disjoint teeth T_i of size two or three, each meeting H
and its complement, and RHS 10 for
`x(delta H)+sum_i x(delta T_i)`. To see this for a tour, split every
tooth into its nonempty inside and outside parts. Each part meets at
least two tour edges in its cut. If a tooth has no tour edge joining
these parts then its cut has size at least four; otherwise its cut has
size at least two and it contributes a distinct crossing to the handle.
If k≤2 teeth have such a crossing, total is at least 12−k≥10. If k=3,
the handle cut is even and at least four, again giving ten. The checker
reconstructs the cut coefficients, enforces disjoint teeth, and accounts
for the forced edge, independently of proposal. The proposal checks
at most 24 generated candidates per unresolved target (up to 12
triple handles, two choices each), skips already integral x and skips
S-excluded targets. No global comb separation/optimality is claimed.
[Letchford & Lodi (2002), §1 definition (5)](https://www.lancaster.ac.uk/staff/letchfoa/other-publications/2002-IPCO-comb.pdf),
accessed 2026-12-19 UTC.

**SOURCE.** Warm starts are paired on exactly the same targets: all-zero
versus a label-blind classical 2-D MDS seed, half of the centred row
mean of the distance residual clipped at the median cost in absolute
value, rounded to the same 0018 integer scale. Both use exactly 32
root evaluations and eight forced evaluations per edge with the
same declining 0018 step schedule, retaining the maximum verified
forced lower bound across those eight. No labels or optimality tests
enter either proposer; score only after the proposals are complete.
The comparison bar is >0.05 signed headroom and more per-instance
wins than losses. Normalized lift is
(fit closures−zero closures)/(hard E−zero closures), UNDEFINED if
zero remaining hard E after baseline.

## Readable evidence and replay

**SOURCE.** `logs/CASES.json` fixes case IDs; `logs/case-00.json` through
`case-11.json` bind costs, incumbent, checked screen receipt, all target
row records and exact certificates. Each numerical proposed S dual is
checked whether or not strict; when a claimed optimal forced value is
present, an exact primal is present. The case receipt's
`screen_replay_ns` field is a legacy misnomer for wall time through
the proposal; use `screen_ns` for screen time including re-verification.
Timings are not evidence of speed differences in this tiny parallel
author run. The scale units are raw instance integer distances; per-edge
certificate costs are valid only relative to their own incumbent.

**SOURCE.** Independently replay with `replay_t1.py`, the pinned T0
runtime, and the exact 0012/0013 checker files copied to the same
directory as the checker (paths in INPUT_BINDINGS). Rename all
`*.py.txt` postimages to `*.py` only in scratch. Run:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B replay_t1.py <delivery/logs> <T0-pinned-base>
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B test_t1.py <T0-pinned-base>
```

**SOURCE.** To rerun from committed code also copy the original 0012/0013
*proposers* beside the local verifier, and run
`python -B run_t1.py <T0-pinned-base> <fresh-log-dir> --select` then
`--task 0` through `--task 11`. Do not expect author timing bytes to
match. T0-pinned-base is as materialized from the committed dependencies
by T0; no hidden or sealed evaluation data are needed. The held-out and
publication gates are not run.
