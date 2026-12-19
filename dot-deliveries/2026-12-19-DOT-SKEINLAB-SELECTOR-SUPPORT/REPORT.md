# Card 0062: the grid selector and the one-dimensional loss

**SEALED · INFERENCE (proved).** Both propositions hold for the frozen column-major selector on the unwrapped four-column grids at every even width `t ≥ 6`. It chooses the teeth/path cut at event `10t+4`. On that cut the necessary-filter CKN rank over GF(2) is **2^(t/2−1)−1**, with exactly the previously predicted kernel. The physical suffix matrix has rank **1** and **no** right kernel; the CKN matrix on actually completable rows also has rank **1**, but has `2^(t/2−1)` columns. These are different matrices.

## Definitions and the two propositions

**SOURCE.** Card 0031 fixes the edge-presentation/forget schedule, capacity checks, ordering of candidate stages, and bit convention for CKN columns ([pinned sources](REFERENCES.md)). Cards 0034, 0044 and 0056 measured separate subsets of the same cuts. In particular 0056's shape lemma was conditional on the cut; here the selector premise is proved as well.

**INFERENCE · Scope.** Write the four columns as `A,B,C,D`. Vertex `X_r` has label `c*t+r`, for column number `c=0,1,2,3` and row `0 ≤ r < t`. Only within-row and within-column nearest grid edges exist; no wrapping or costs. A side cover uses only owned edges, has degree one at each boundary vertex and degree two at each vertex internal to that side, and has no cycles. Its endpoint pairing is a *descriptor*. A gluing entry equals one when the two colored perfect matchings form one alternating cycle. Here the prefix covers are selected before imposing the four necessary screens `c,p,k,D` from 0031. For a prefix descriptor `M` let `h(M,N)` be its gluing entry against any matching `N` on the same boundary.

- **INFERENCE · A (frozen selector).** Among size-`t` stages passing both capacity checks, the lexicographic winner reserves `A_0A_1` and is the event forgetting `D_1` at the processing position of `D_2`. The score is `(1,3t−5,2t+3,0,−(10t+4))`. Its boundary is `{A_0,A_1,D_2} ∪ {C_3,…,C_(t−1)}`; its unseen vertices are `D_3,…,D_(t−1)`. The unreserved future support is exactly the teeth `C_rD_r` for `3 ≤ r < t` and the path `D_rD_(r+1)` for `2 ≤ r < t−1`.
- **INFERENCE · B (screened span).** Set `m=t/2−1`, `K=2^m`. The row of `M` is `(h(M,X(b)))` over the fixed ascending-label CKN columns `X(b)`, indexed by bit word `b` as an integer, low bit first along the groups. The screened realized rows span the hyperplane perpendicular to the vector supported on `{K−1−2^j : 0 ≤ j < m}`, with `K−1` also included if `m` is odd. There are no further linear constraints.

## A. The selector proof

**SOURCE (0031, `run31.py.txt:choose`).** For each edge at vertex zero, the selector reserves it and keeps both anchors live. At increasing vertex positions it introduces a non-anchor, presents all unreserved edges with that high endpoint in edge-ID order, then forgets nonanchors whose last neighbor position has just occurred, in ascending vertex ID. It scores every snapshot of live size `t` passing the past and future capacities. The past capacity must be at least one at each live vertex and two at each retired vertex. The future check ignores the anchors and retired vertices: it requires one residual option at a live nonanchor and two at an unseen vertex. The score is (minimum live past degree, sum of live past degrees, number retired, minus close ID, minus step index).

**INFERENCE.** Only closes `A_0A_1` and `A_0B_0` can be tried. In column `A`, any size-`t` stage lacks a processed edge of an anchor: `A_0` for close `A_0A_1`, or `B_0` for close `A_0B_0`. This fails past capacity. For close `A_0A_1`, the first two introduces of column `B` have no left forget because both left endpoints are anchors. Live size goes from `t` to `t+2`; every subsequent introduce/left-forget pair ends back at `t+2`, including in column `C`. For close `A_0B_0`, column `A` ends at live size `t+1`, `B_0` is already live and skips introduction, and column `B` stays at size at least `t+1`. The `C_0` introduce has no left forget (its left neighbor is anchor `B_0`), after which column `C` stays at size at least `t+2`. Thus no column-`B` or column-`C` snapshot at width `t` is missed.

**INFERENCE.** Both close cases enter column `D` with `t+2` live vertices. At `D_0` there is one introduce and one forget (`C_0`), leaving size `t+2`. At `D_r` for `1 ≤ r < t−1` there is one introduce and two forgets, `C_r` and `D_(r−1)`, in that order, leaving `t+2−r`. The final position has the extra forget of `D_(t−1)` and cannot restore width `t`. Hence only three types of width-`t` snapshots occur in column `D`:

| Snapshot | Capacity outcome |
|---|---|
| After both forgets at `D_2` | Admitted. Retired vertices have all incident options presented. The live past degrees and the future shape are counted below. |
| After forgetting `C_3` at `D_3` | Refused. `D_2` still lives but its last incident edge has just been presented. |
| After introducing `D_4` and before its first forget | Refused. Before its first presented edge, `D_4` has no past option. Once its left edge is presented, `C_4` has no future option and remains live until its forget. |

**INFERENCE.** At the admitted stage the present graph is all of `A,B,C` and `D_0,D_1,D_2`; every edge induced on those vertices has been presented except the close. The live nonanchors are `C_3,…,C_(t−1),D_2`. Unpresented edges are exactly the claimed teeth and path, giving one residual option at each live nonanchor and at least two at each unseen vertex. Every retired vertex has grid degree at least two and all its neighbors already offered. The anchor past degrees are one and two in both close cases. Among live nonanchors, `C_3,…,C_(t−2)` have past degree three and `C_(t−1),D_2` have two. Together these give the first two score entries `1,3t−5` and the retired count is `2t+3`. The earlier close ID of `A_0A_1` breaks the tie. There have been `3t+1` introduces, `5t+1` edge presentations (of `7t−4` total edges, omit `2t−6` future edges and the close), and `2t+3` forgets. Their sum is `10t+5`, making the chosen zero-based index `10t+4`. This proves A without searching for covers or consulting a rank.

## B. The prefix span proof

### Which rows are geometric?

**INFERENCE · Filtering.** At the selected cut the future support is one connected tree on all positive-demand vertices: the unanchored ports require one each, the unseen vertices two each, and the total residual degree is `3t−8`, even. The anchors and retired vertices have zero residual demand. Thus capacity and both parity screens pass for every prefix cover. In the connectivity screen, the live nonanchor ports lie in one possible-future component. After adding the two anchor singleton components, the reserved close and the prefix endpoint links, connectivity fails exactly when `M` pairs the two anchors. Nothing stronger about actual completion follows from passing these screens.

**INFERENCE · Upper and lower geometric descriptions.** The outer boundary of the prefix's planar support (with the reserved edge drawn as part of the enclosing outline but not usable in the prefix) orders ports cyclically as

    L = (A_1, A_0, D_2, C_3, …, C_(t−1)).

Disjoint paths imply a noncrossing perfect matching in that order: interleaving pairs would force a crossing in the disk bounded by the outline. Encode its matching by the Dyck word that opens at a pair's first endpoint and closes at its second. Through the first two positions height is already at most two. At every subsequent position, the number of open paths equals the number of pairs straddling the corresponding row cut. Each such path must use one of the at most three vertical edges across the cut `A,B,C`, so the word height is at most three. The first two ports are paired exactly when the word starts `()`. Therefore the admissible diagrams have no anchor pair.

**INFERENCE · Constructive converse.** The upper bound on word height is exact, not merely an obstruction. For each height-at-most-three Dyck word, select the following cap on rows 0–2. The common edges (notation `Ar-Br` is an edge, not a directed path) are:

    A0-B0  C0-D0  B0-B1  C0-C1  D0-D1  C1-C2  D1-D2  A2-A3

| Initial word | Additional cap edges | Resulting paths ordered by open ports |
|---|---|---|
| `(((` | `A1-A2 B1-B2 B2-B3 C2-C3` | `A1→A3, A0→B3, D2→C3` |
| `(()` | `A1-A2 B1-B2 B2-C2` | `A1→A3` and the finished pair `A0—D2` |
| `()(` | `A1-B1 A2-B2 B2-C2` | `D2→A3` and the finished pair `A1—A0` |

**INFERENCE.** At each row `r≥3` maintain the open path ends on the first `h` of rails `A,B,C`, in opening order. Consecutive heights differing by one are connected by the following local choices on that row; outgoing vertical edges are on the first `h'` rails. A close attaches the new port `C_r` to the last incoming end; an open supplies a new last end. The earlier active rails continue straight.

| Height pair (either direction) | Horizontal edges |
|---|---|
| `0↔1` | `A_rB_r` and `B_rC_r` |
| `1↔2` | `B_rC_r` |
| `2↔3` | none |

**INFERENCE.** Each row gives degree two at `A_r,B_r` and degree one at `C_r`. The top caps meet the other quotas, and final height zero leaves no outgoing edges. Continuing a strand, starting it at a new endpoint, or closing it at a new endpoint creates no cycle, and the stack order gives exactly the intended pairs. Thus these are all and only the realized descriptors. Screened descriptors are exactly the ones starting `((`. In particular they are not arbitrary matchings.

### A full-rank comparison family minus one row

**INFERENCE.** Rotate the order to `P=(A_0,D_2,C_3,…,C_(t−1),A_1)` and number its positions from zero. For every subset `S⊆{1,…,m}`, split the `t/2` consecutive pairs of positions into blocks with separators after the pairs numbered by `S`. Within each block use the first–last edge and pair the interior consecutively. This yields a noncrossing matching `M_S` of Dyck height at most two in `P`. Only `M_empty` pairs positions 0 and `t−1` (the anchors). For any `M_S`, move the final port to the front to recover order `L`. Its former partner changes from an opening to a closing; until the partner the height increases by one, and thereafter decreases by one relative to the original word. Height remains at most three and nonnegative (the old partner stayed open until the last position). Hence all these matchings are realized by the cap/row construction; exactly the nonempty `S` survive the screens.

**INFERENCE · Exact comparison cells.** In order `P` use CKN columns `X_P(b)`: each two-vertex group `(2j−1,2j)` has left entry into its smaller member if `b_j=1`, its larger member if `b_j=0`; the other member exits to the next group. For all `S,b`,

    h(M_S,X_P(b)) = 1  iff  S ∩ {j : b_j=1} is empty.

**INFERENCE (proof).** Each group not in `S` is paired internally by `M_S`. Suppress that two-vertex segment along the alternating chain: its two external `X_P` edges splice into one `X` edge between the preceding and following groups. This preserves components and all bits of retained groups. The reduced `M_S` is the adjacent-position pairing. If any retained `b_j=1`, the middle cut within that group separates both matchings, so they cannot glue into a single cycle. If all retained bits are zero, contract the adjacent-position pairing edges. For `r=|S|≥2` the `r+1` resulting vertices have edges `0–1`, `r−1–r` and `i–(i+2)` for `0≤i≤r−2`. The two parity chains and the end links make one cycle. For `r=1` the two contracted vertices are joined by both edges; for `r=0` there was one coincident pair on two ports, a colored two-cycle. They also pass. This proves the cell formula in every case.

**INFERENCE (rank lower bound).** The square comparison matrix is the tensor power of `[[1,1],[1,0]]` over GF(2), with a literal bit reorder if necessary. It is invertible, so omitting the empty-set row leaves `K−1` independent rows. Cygan–Kratsch–Nederlof's basis factorization ([Theorem 3.4 and Corollary 3.5](https://arxiv.org/pdf/1211.1506#page=9), read 2026-12-19 UTC) says any matching column is a linear combination of the ascending-label CKN columns. Therefore these same rows remain independent when measured in the historical ascending-label coordinates. The reordered tests were used only to prove that rank statement. Including the empty-set row shows raw CKN rank `K`.

### The exact annihilating vector

**INFERENCE · Geometric annihilator.** Let `J` pair the neighbor positions `(0,1),(2,3),…` in rotated order `P`. If a noncrossing matching `M` glues with `J` into a single cycle, contract the disjoint neighbor pairs of `J` along the outer circle. The surviving cycle is noncrossing on `t/2≥3` points in circular order. It must be the perimeter: any nonperimeter chord separates vertices on its two sides, so the remaining single path between the chord ends cannot visit both sides without crossing it or revisiting an endpoint. Undoing contraction, each pair of consecutive original positions must connect its first endpoint to its preceding block, its second to its following block; the opposite assignment crosses those two incident edges. Thus `M` is the other alternating neighbor matching, which pairs the anchors at the ends of `P`. It does not pass the screens. This proves `h(M,J)=0` on every retained row.

**INFERENCE · Coordinates in the original order.** In the ascending-label order, write the internal groups as `l_j=2j−1, r_j=2j` for `j=1,…,m`. Now `J` is the pair of extremes `(0,2m+1)` and the cyclic links `(r_j,l_(j+1))` (taking `j+1` cyclically). Suppress the two extremes in the alternating gluing of `J` with `X(b)`. Each interface of cyclic groups carries one `J` and one `X` strand, keeping both if coincident. A zero bit switches the strands through that group: the `J` strand entering on one side leaves as `X` on the other and vice versa. A one bit caps both strands on each side separately. Accordingly, if at least one bit is one, the intervals between successive caps form exactly as many cycles as there are ones (a consecutive pair of caps can give a two-edge cycle). If all bits are zero, following the two switched strands around the circle gives one cycle exactly for odd `m`. Hence `h(J,X(b))` is one exactly when `b` has one one, or `b=0` with odd `m`.

**SOURCE · Change of basis.** CKN Theorem 3.4 gives `h(M,J)=Σ_b h(M,X(b))h(J,X(complement b))` over GF(2), using Definition 3.1's same group orientation. Thus the left factor uses the reported bit indices, not an unindexed multiset of test matchings.

**INFERENCE (rank upper bound and conclusion).** The annihilator has support exactly the one-zero words, plus the all-ones word for odd `m`. It is nonzero. All screened rows annihilate it by geometry; combined with the independent `K−1` rows this proves B and the claimed full right kernel.

## Combining A and B with the actual suffix

**INFERENCE.** Proposition A realizes all hypotheses of 0056's shape lemma. Every tooth and `D_2D_3` is forced by its live endpoint. `D_3` is saturated; the rest of the unseen path needs exactly a perfect matching on an even number of consecutive vertices, forced by peeling its end pairs. Adding the reserved close yields the unique actual suffix. Its port descriptor is the shifted neighboring pairing in order `P` (including the anchor pair). The admissible matching `J=M_{all separators}` glues with it around the perimeter. By the same neighboring-pair contraction argument, applied after rotating the starting point by one, `J` is also the only noncrossing descriptor that glues with it. Thus the physical incidence matrix has one nonzero column; the exact-completable CKN matrix has one distinct nonzero row (its test against the physical suffix is one by the factorization). This proves both rank-one statements here, without inferring either from an unrelated cylinder case or from the screened deficiency.

**INFERENCE · Descriptor counts.** For pairs of consecutive word steps, the heights at even times are 0 and 2. The transfer matrix is `[[1,1],[1,2]]`: a two-step return from height two can dip to one or peak at three. So on `t=2k` ports the raw count is the `00` entry of its `k`th power, `F_(t−1)` with `F_0=0,F_1=1` (initial counts 1,1 and recurrence `a_(k+2)=3a_(k+1)−a_k`). Removing the words beginning `()` subtracts `F_(t−3)`, leaving `F_(t−2)`. These are descriptor counts, not concrete-cover multiplicities and not rank formulas.

## Finite corroboration and replay

**SOURCE.** The new fixed-width replay constructs each Dyck descriptor's concrete cover and verifies ownership, degrees, path structure, all four screens, the neighboring probe, the separator comparison cells, and the two pivot orders. An independent direct event simulation checks both closes. The all-width deductions stand without this corroboration. Numbers below agree with the earlier exhaustive concrete-cover censuses at the seams shown in [references](REFERENCES.md).

| Width | Event | Raw / screened / complete descriptors | Raw / screened / complete CKN rank | Physical rank |
|---:|---:|---:|---:|---:|
| 6 | 64 | 5 / 3 / 1 | 4 / 3 / 1 | 1 |
| 8 | 84 | 13 / 8 / 1 | 8 / 7 / 1 | 1 |
| 10 | 104 | 34 / 21 / 1 | 16 / 15 / 1 | 1 |
| 12 | 124 | 89 / 55 / 1 | 32 / 31 / 1 | 1 |
| 14 | 144 | 233 / 144 / 1 | 64 / 63 / 1 | 1 |
| 16 | 164 | 610 / 377 / 1 | 128 / 127 / 1 | 1 |
| 18 | 184 | 1597 / 987 / 1 | 256 / 255 / 1 | 1 |
| 20 | 204 | 4181 / 2584 / 1 | 512 / 511 / 1 | 1 |

**SOURCE.** [RUN.log](RUN.log) gives the clocked results, exact comparisons against the pinned 0031 cut manifests at 14, 16, 18 and 20, and refusal of the wrong-close and missing-tooth controls. [EVIDENCE.json](EVIDENCE.json) retains exact scores, ranks, kernel supports and one full completion witness per width. [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json) identifies the byte-checked public blobs used in the replay. See [REPLAY.md](REPLAY.md). No code from an earlier proposer was imported or executed.

**PROPOSED.** Keep the two proof obligations separate when changing the traversal or the support. The geometry proof only covers this selector and unwrapped grid family; the span proof explains where extra independent rows might appear after perturbing the cut but asserts no such result. No running-time, optimality, other-family or independent team-review claim is made.
