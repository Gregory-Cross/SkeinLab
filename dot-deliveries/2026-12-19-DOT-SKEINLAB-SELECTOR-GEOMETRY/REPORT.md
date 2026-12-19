# Card 0056 · Selector geometry versus the grid kernel

**SEALED · SOURCE.** The fixed width-20 grid cut (event 204) has the same teeth/path shape as the width-18 control (event 184). It has **one forced suffix**, one truly completable prefix descriptor, and physical compatibility rank **1**. The necessary-filter CKN matrix has rank **511 of 512**, with the predicted one-dimensional kernel. This is a result on the two named cuts, not a theorem about the selector at other widths. Both prefix censuses exhausted.

## Fixed cuts and exact ranks

**SOURCE.** The two input rows are `strip-grid-t20` and `strip-grid-t18` in the published 0031 manifests ([references](REFERENCES.md)). The replay read those rows and computed future edges as full support minus past edges minus the reserved close. It did not run a selector. The widths were run in the order 20, then 18. In both, the reserved close is `(0,1)`.

| Width | Event / forgotten vertex | Sorted boundary | Prefix decision nodes / concrete covers | Raw / necessary / actually completable descriptors | Compatible concrete prefix covers |
|---:|---|---|---:|---:|---:|
| 20 | 204 / 61 | `0,1,43..59,62` | 5,326,498 / 1,309,342 | 4,181 / 2,584 / 1 | 1,280 |
| 18 | 184 / 55 | `0,1,39..53,56` | 1,220,209 / 299,948 | 1,597 / 987 / 1 | 640 |

**SOURCE.** Ranks and right nullities below are over GF(2). CKN columns are the fixed 0031 ordering on ascending boundary ports. Physical columns instead enumerate the actual legal suffix descriptors.

| Width | Raw CKN rank / nullity | Necessary CKN rank / nullity | Actually completable CKN rank / nullity | Suffix-side CKN rank / nullity | Physical rank / nullity |
|---:|---:|---:|---:|---:|---:|
| 20 | 512 / 0 | 511 / 1 | 1 / 511 | 1 / 511 | 1 / 0 |
| 18 | 256 / 0 | 255 / 1 | 1 / 255 | 1 / 255 | 1 / 0 |

**SOURCE.** At width 20 the one nonzero generator of the necessary-filter right kernel has support `{255,383,447,479,495,503,507,509,510,511}`, indexed from zero. It annihilates every necessary row, and the computed rank gives dimension exactly one. At width 18 the support is `{127,191,223,239,247,251,253,254}`; the descriptor counts, four prefix/physical ranks and kernel match 0044. The two scans started below the prior 10-million-node cap and exhausted below it. 0031 had observed 511 at width 20 on a **capped** set of rows; the exhaustive result concerns the full fixed cut. See [the replay evidence](EVIDENCE.json) and [clocked run](RUN.log).

## Conditional shape lemma (selector not a premise)

**SOURCE.** The teeth/path construction for the earlier cuts is described in 0034, `GRID.md`, “Why suffix rank collapses here.”

**INFERENCE · Lemma.** Use column-major labels `c*t+r` in a four-column grid with even `t >= 6`; write `C_r=2t+r` and `D_r=3t+r`. Suppose the reserved close is `(0,1)`, the boundary is `{0,1,D_2} ∪ {C_r : 3<=r<t}`, unseen vertices are exactly `D_3,...,D_(t-1)`, and the future support consists exactly of the teeth `C_r D_r` for `3<=r<t` and the path edges `D_r D_(r+1)` for `2<=r<t-1`. The suffix must supply degree one on the boundary (including the mandatory close) and degree two on the unseen vertices. There is exactly one legal suffix edge set, and it is acyclic.

**INFERENCE · Proof.** Every nonanchor boundary vertex has exactly one allowed future edge. Thus all teeth and `D_2 D_3` are forced. Now `D_3` has its two edges, so `D_3 D_4` is forbidden. Each of `D_4,...,D_(t-1)` already has one tooth and needs one remaining edge along that path. This even-vertex path has exactly one perfect matching: its first vertex forces the first edge, and deletion of that pair repeats the argument until the path is empty. Adding the close gives disjoint paths: the close, `D_2 D_3 C_3`, and `C_r D_r D_(r+1) C_(r+1)` for even `r=4,6,...,t-2`. This realizes all quotas without a cycle. The proof uses every edge of the assumed future support and neither a selector nor an algebraic projection. It says nothing about whether a future selected cut satisfies its hypotheses.

**SOURCE.** Both actual future edge sets matched the formula, with no differing edge. The forced suffix consists of the following groups; an inclusive range of `r` below lists every edge in that group. The fully expanded lists and port matchings are in `EVIDENCE.json`.

| Width | Close | Teeth | Cap at the first tooth | Residual path edges |
|---:|---|---|---|---|
| 20 | `(0,1)` | `(40+r,60+r)`, `r=3..19` | `(62,63)` | `(64,65),(66,67),(68,69),(70,71),(72,73),(74,75),(76,77),(78,79)` |
| 18 | `(0,1)` | `(36+r,54+r)`, `r=3..17` | `(56,57)` | `(58,59),(60,61),(62,63),(64,65),(66,67),(68,69),(70,71)` |

## Why the two matrices differ

**INFERENCE.** A legal prefix and suffix are path forests with boundary degree one and disjoint interiors. Gluing makes a degree-two graph; it is one spanning cycle exactly when the two colored port matchings form one alternating cycle. Parallel descriptor edges are kept as separate colors. The actual incidence matrix has one column because the lemma gives one realizable suffix. Its rank is at most one, and the concrete full-cycle witness at each width makes it exactly one. Uniqueness of the suffix **does not imply** uniqueness of the compatible prefix descriptor; the latter is a separate observation from the exhaustive census. The fixed CKN coordinates include columns for formal matchings not realized by the suffix support.

**INFERENCE.** The future-support graph (all allowed edges, not the chosen suffix) connects every positive-demand suffix vertex. Its capacities suffice, and that component's total residual demand is `3*t-8`, which is even. Isolated anchors and retired vertices have zero residual demand. Thus the capacity and both parity screens pass for this shape. The remaining possible-connectivity test fails exactly when the prefix pairs anchors 0 and 1: then the anchor path plus the reserved close is disconnected from the nonanchor component; otherwise both anchors connect into that component. This is only an explanation of the **screen**, not of the screened matrix's rank or the actual completion condition. All 5,778 tabulated descriptor witnesses across the two widths were checked against this criterion and against the full possible-connectivity graph.

## Census and replay

**INFERENCE.** On the fixed prefix, each edge is either horizontal within a row or vertical between consecutive rows. Given the incoming vertical edges, a choice of within-row edges determines the outgoing vertical incidences from the integer degrees, or fails the quotas/ownership. Starting with no incoming edges and ending with no outgoing edges therefore enumerates every candidate cover once. The C++ census prunes an edge only if it makes a cycle in the already selected edges; such a cycle cannot disappear, so no path cover is lost. At a leaf, each component of positive-degree vertices is a path with two ports. Counts retain all concrete covers, while rank uses one row per distinct matching.

**SOURCE.** The Python replay independently walks the supplied concrete covers, checks the unique suffix by its degree/ownership and path structure, evaluates compatibility both by colored orbit and by connectivity of the physical union, and checks ranks by opposite pivot orders. It tests the frozen kernel vector on every necessary row. The negative control transfers tooth `(43,63)` out of the future; the geometry check names that missing edge and stops before enumeration. The evidence names the input and descriptor-stream digests, completion witnesses, and exact status; `null` in the third rank field means an explicit high-dimensional kernel basis was not printed.

**SOURCE · Reproduce.** With the two published manifests named `inputs-t20.json` and `inputs-t18.json` in a new scratch directory, and the two postimages beside them:

    c++ -x c++ -std=c++17 -O2 -Wall -Wextra -Werror enumerate-prefix.cc.txt -o prefix-census
    python -B check-geometry.py.txt ./prefix-census inputs-t20.json inputs-t18.json

The replay regenerates the entire census; the descriptor stream is hashed rather than embedded in the delivery. Timings are author-side run clocks, not a speed claim. No existing SkeinLab file was edited and no independent team review is implied.

**PROPOSED.** A useful next theorem would prove separately that the selector always returns the teeth/path support, and that the allowed prefix matchings span the predicted hyperplane. Neither statement follows from the shape lemma; neither is claimed here.
