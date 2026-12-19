# Card 0067 · The shortest repairs of the cylinder's winding isolates

**Verdict — SEALED. A single contractible alternating six-cycle is enough, and no shorter exact move is possible at these isolates.** With the original once-winding moves kept, one such rectangle per isolate connects all **3,184** completing covers at width 12 and all **8,860** at width 14. The capped width-16 check exhausted without hitting a cap: the same shape connects all **24,920** covers there. An exact, finite-state proof gives a family of isolated covers at *every* even width at least 12; their rectangle repairs all have a once-winding neighbor. It does not prove that this list contains every isolate, or that the entire repaired graph is connected, beyond the tested widths.

## The state space and the recovered isolates

**SOURCE.** Use the four-ring cylinder and fixed close-(0,1) cut in [0065](REFERENCES.md#project-sources), not the cut selector's winner. A state is a concrete subset of prefix edges that completes with the unique, fixed suffix to one Hamiltonian cycle. In the original graph \(W\), two states are adjacent if their symmetric difference is one simple alternating cycle with absolute winding one. All intermediate states in a path in \(W\) must complete. Classifying endpoints alone does not permit an invalid intermediate. Card 0062's exact rank pertains to an **unwrapped** four-column grid, not this cylinder; it cannot decide this move graph.

**SOURCE.** Full-tour masks below include the suffix, which is fixed and never toggled. With \(j=0,\dots,3\) the ring and \(s\) the row modulo \(t\), bit \(4s+j\) denotes angular edge \((j,s)(j,s+1)\). Bit \(4t+3s+j\) denotes radial edge \((j,s)(j+1,s)\). Vertex IDs are \(jt+s\). IDs are the audit tape's even-parity-then-odd-parity order, numerically sorted within parity. [EVIDENCE.json](EVIDENCE.json) gives the full vertex order, explicit edge moves and a further winding-neighbor witness for each repaired cover.

| Width | Isolate ID | Defect row \(r\) | Isolate mask | Mask after shortest rectangle |
|---:|---:|---:|---|---|
| 12 | 137 | 7 | `925b24936b7b787b7b7b1` | `924b64936b7b7b4b7b7b1` |
| 14 | 137 | 7 | `24925b24936b7b7b787b7b7b1` | `24924b64936b7b7b7b4b7b7b1` |
| 14 | 425 | 9 | `2496c924936b7b787b7b7b1` | `2492d924936b7b7b4b7b7b1` |
| 16 | 137 | 7 | `924925b24936b7b7b7b787b7b7b1` | `924924b64936b7b7b7b7b4b7b7b1` |
| 16 | 425 | 9 | `92496c924936b7b7b787b7b7b7b1` | `92492d924936b7b7b7b4b7b7b7b1` |
| 16 | 1289 | 11 | `925b24924936b7b787b7b7b7b7b1` | `924b64924936b7b7b4b7b7b7b7b1` |

## Which winding moves are blocked

**SOURCE.** All listed isolates have even **prefix** wrap parity. Each of the following counts is per isolate at the stated width. No same-parity completing state is a \(W\) neighbor. For the opposite-parity states, a degree-four vertex in the difference forbids a *simple* move. In every remaining difference there is one winding circuit **and** one or two separate contractible squares. Dropping those squares does not make that target a neighbor.

| Width | Opposite-parity completing states | Difference has a degree-four vertex | Difference is winding + one square | Difference is winding + two squares |
|---:|---:|---:|---:|---:|
| 12 | 968 | 904 | 56 | 8 |
| 14 | 2,192 | 2,064 | 112 | 16 |
| 16 | 4,896 | 4,640 | 224 | 32 |

**SOURCE.** Single once-winding alternating circuits do exist out of the isolate if completion is relaxed *after* the move: there are 801 at width 12, 2,071 and 2,086 at width 14, and 5,411, 5,396 and 5,456 at width 16 in row order. In every case the new full degree-two set splits into at least two cycles. For example, 170 of the 801 width-12 moves produce two cycles, 292 produce three, and the rest produce four through seven. The primary count compares against all legal degree-two masks. The independent audit orients present edges from even \((j+s)\)-parity to odd, unused prefix edges from odd to even, enumerates directed simple cycles from their least vertex, and recounts components after every winding flip. The complete per-isolate cycle counts and example masks are in the evidence. Thus the obstruction is a missing **completion-preserving** winding move, not a shortage of degree-preserving winding moves.

## Which additions connect, and what is minimal

**SOURCE.** Every arm keeps all original \(W\) edges. In the table, **all (L)** means a single component and \(L\) is the smallest maximum toggle cardinality for the *added* edges while retaining all \(W\) edges at their original lengths. **Unchanged** means the original component sizes in the first row. Link counts include only pairs connecting distinct original \(W\) components and are in width-12/14/16 order. A disjoint compound flip changes both circuits at once, not through a published invalid intermediate.

| Added move class | Width 12 | Width 14 | Width 16 bounded check | Cross-component links |
|---|---:|---:|---:|---|
| None | \(3183+1\) | \(8858+1+1\) | \(24917+1+1+1\) | 0/0/0 |
| A square | Unchanged | Unchanged | Unchanged | 0/0/0 |
| A simple contractible cycle | **all (6)** | **all (6)** | **all (6)** | 5/10/15 |
| A simple twice-winding cycle | Unchanged | Unchanged | Unchanged | 0/0/0 |
| Two disjoint once-winding circuits | Unchanged | Unchanged | Unchanged | 0/0/0 |
| One winding circuit + disjoint square | all (24) | all (28) | all (32) | 56/224/672 |
| One winding + any disjoint contractible cycle | all (24) | all (28) | all (32) | 56/224/672 |
| Two disjoint contractible cycles | all (8) | all (8) | all (8) | 34/85/157 |
| Any two disjoint simple cycles | all (8) | all (8) | all (8) | 90/309/829 |
| Winding and square in either order, allowing a degree-only intermediate | all (24) | all (28) | all (32) | 360/1,624/5,424 |
| One connected balanced difference (may revisit vertices) | all (6) | all (6) | all (6) | 901/4,011/13,353 |
| Any exact endpoint replacement | **all (6)** | **all (6)** | **all (6)** | 3,183/17,717/74,754 |

**SOURCE.** Allowing the intermediate only to have the right degrees does add possibilities in the sequential arm. Of its cross-component pairs, 180/720/2,160 have an overlapping square/winding sequence. For each width the shortest sequence can be disjoint and its total operation length equals the table's toggle count. If the intermediate is required to complete, a winding step cannot leave an isolate and a square step also cannot leave it; those are not two strict moves around the obstruction. The successful simple six-cycle does not have this problem: its one new endpoint already completes.

**INFERENCE.** A simple circuit embedded in the cylinder has winding \(0\), \(1\), or \(-1\): flatten the cylinder to an annulus and use the oriented inside/outside index of a simple closed curve about the center. The absence of a simple twice-winding repair is not merely a finite non-hit; two disjoint essential circuits are a different move class and the census tests that class separately. For a connected difference of two equal-degree masks, present and absent degrees agree at every vertex. Pair opposite colors to form alternating circuits and splice circuits that share a vertex to obtain an alternating trail; the trail need not be simple. This is why the connected-difference control permits more moves than the simple-cycle arm.

**INFERENCE.** The absolute cardinality minimum here is six: the exhaustive unrestricted arm sees no nonzero exact difference of smaller size from an isolate, yet one allowed rectangle reaches the main component. Precisely one added graph edge per isolate suffices, also the fewest new edges possible when the old graph consists of one main component and singletons. This is a minimum *relative to keeping \(W\)*, not a bound on the largest \(W\) edge used and not a claim that bounded-length moves alone connect the family.

## An all-width motif and repair theorem

**INFERENCE (theorem).** For every even \(t\ge12\) and each odd \(r\) with \(7\le r\le t-5\), a completing cover \(I_{t,r}\) has no strict once-winding neighbor. It admits a repair by one contractible six-cycle, has no shorter exact repair, and the repaired cover has at least one strict once-winding neighbor. This constructs at least \((t-10)/2\) distinct isolates. The all-width winding claims use the finite-state proof below; the existence of the cover and the six-edge repair have direct proofs.

**INFERENCE (row recipe).** In each row use the indicated angular-out mask \(A_s\) and radial mask \(R_s\), with bit \(j\) standing for ring \(j\) in each mask:

- At rows 0 and 1 use \((A,R)=(1,6),(11,6)\).
- Subsequently the ordinary rows are \((7,4)\) at even rows and \((11,4)\) at odd rows.
- Replace row \(r\) by \((8,5)\) and row \(r+1\) by \((7,5)\). This is the two-rung defect.

The full tour traverses ring 0 from row 0 up to \(r\), then ring 1 backwards from \(r\) to 1. It enters ring 2 at row 1 and zigzags around rings 2 and 3: for each odd \(s\) from 1 to \(t-1\) use \((2,s),(3,s),(3,s+1),(2,s+1)\), taking the next ring-2 angular step between zigzags. From \((2,0)\) go to \((1,0)\), then backwards cyclically on ring 1 to row \(r+1\). Finish forward on ring 0 from \(r+1\) to 0. Each vertex is visited once and all fixed suffix edges are present. The two rings 0 and 1 supply the two selected prefix seam edges, so the prefix parity is even.

**INFERENCE (the six-cycle).** Take the rectangle on rings 0 and 1 and rows \(r-1,r,r+1\). In cyclic order call its vertices \(a,b,c,d,e,f\), starting along ring 0 at row \(r-1\), then back along ring 1. Remove \(ab,cd,ef\); insert \(bc,de,fa\). These are six prefix edges forming one alternating circuit, with no seam crossing. The tour above contains \(a,b,e,f,\dots,d,c,\dots,a\). Deleting the three specified edges yields paths \(b\leadsto e\), \(f\leadsto d\), and \(c\leadsto a\). The new edges connect all three into one cycle, so this is an exact repair. Its affected row masks at \(r-1,r,r+1\) become \((4,5),(11,5),(7,4)\).

**INFERENCE (no smaller exact replacement, all widths).** Any distinct equal-degree masks of the same size differ in an even number of edges; two changed edges would need to be parallel, and a four-edge difference in this simple bipartite graph must be a square. For the displayed tour, every alternating prefix face has its two chosen parallel edges oppositely directed in the tour, so its flip cuts the full tour into two cycles. To check orientation, ring 0 is forward and ring 1 backward on every occupied angular edge; ring 2's used angular edges are forward. The two defect rungs from ring 0 to 1 are traversed in opposite directions, as are the two head rungs between rings 1 and 2. In the third band, the only prefix faces are above rows 0, 1 and 2; their chosen spoke directions alternate, and no angular pair is both chosen. These exhaust the prefix faces. Thus four edges cannot suffice, and the rectangle attains six.

### Why the motif is isolated at every width

**INFERENCE (automaton invariant).** Fix the incoming seam choice \(s\) of a candidate second completing cover \(B\), which includes the fixed outer seam edge. The displayed template has seam mask 11. Require \(s\mathbin{\mathrm{xor}}11\) to have odd parity. While scanning rows track two planar degree graphs: \(B\), and the difference \(D=B\triangle I_{t,r}\) (or the repaired template in place of \(I\)). Both use the same support and demanded suffix as the finite tests; the \(B\) row must have degree two and the \(D\) row degree zero or two. Given incoming bits and radial bits of \(B\), its outgoing bits are forced by these degrees. Track separately for \(B,D\) the pairing of the open path ends among the four seam stubs and the four current frontier stubs. Paths are contracted to a matching on those stubs. Local radial edges and the incoming and outgoing stubs update this pairing by graph connectivity. A cycle that closes before the final seam is impossible for a successful full graph: both \(B\) and \(D\) have a nonempty seam, so a closed early component would remain separate. At the end, restore the same seam choice, close the stubs, and require one orbit for \(B\) and one for \(D\), with signed seam count of \(D\) equal to \(1\) or \(-1\). The difference is then alternating because two covers of equal degree contribute exactly one edge each at every changed vertex of degree two.

**INFERENCE (unbounded coverage).** Let \(k=(r-7)/2\) and \(h=(t-10)/2-k\), so \(k\ge0,h\ge1\). From the six head rows 0 through 5, the remaining row word is
\[
(\mathrm{even},\mathrm{odd})^k\ \cdot\
(\text{three defect rows or repaired rows})\ \cdot\
(\mathrm{odd},\mathrm{even})^h\ \cdot\ \mathrm{odd}_{\mathrm{seam}}.
\]
An identical *set* of frontier states after a repeat implies identical possibilities for every further repetition; the row operation is deterministic on sets. The tested states include all four possible candidate seam starts, not one seed. The following finite closure proves the two universal statements:

| Template | Set after head | Effect of an even/odd pre-pair | Set after defect and first odd/even post-pair | Effect of another post-pair | Accepting seam closures |
|---|---:|---|---:|---|---:|
| \(I\) | 13 | Identical set | 9 | Identical set | **0** |
| Repaired | 13 | Identical set | 17 | Identical set | **2 states** |

**SOURCE.** [MOTIF.json](MOTIF.json) records the explicit state sets and closure states, not just their sizes. [motif67.py.txt](motif67.py.txt) computes the transitions with 150 distinct single-state/row evaluations. The proof applies to any number of the two row-pair repetitions, rather than extrapolating the checks at 12, 14 or 16. The two accepting terminal states for the repaired template mean existence, not exactly two neighbors.

**PROPOSED (still open).** The observed totals \(1,2,3\) are exactly the proved motif count at 12, 14 and 16. Conjecture that these are **all** \(W\) isolates for this cut at every even \(t\ge12\), that the remaining \(W\) graph is one component, and hence that the specified rectangle family plus \(W\) suffices at all widths. The automaton proves absence and a local exit for the motif; it does not classify all nonmotif covers or prove their mutual reachability. Card 0065's parity argument still forbids a fixed total toggle bound on every move in any all-width connected class. The six-cycle repair preserves parity and only complements, rather than replaces, the long winding moves.

## Exactness and cost

**SOURCE.** The pre-run freeze fixed the width-16 caps. The census entered 7,496,199 forward row states (cap 10,000,000), tested 98,037,504 opposite-parity pairs for \(W\) (cap 180,000,000), checked 74,754 cross-component pairs (cap 5,000,000), and inspected 4,312,023 degree-only pairs for diagnosis (cap 20,000,000). All stages exhausted within budget. Widths 6 and 8 reproduce 0059/0065 populations and winding edge totals. The independent reverse degree recurrence matches the complete sets at each measured width. It validates the baseline forest, absence of any \(W\) link out of isolates, the full cross-component classification, and added forest links directly with colored adjacency. The clocked replays and compact/full digests are listed in [REPLAY.md](REPLAY.md).

**INFERENCE.** A proposed rectangle is checked by six local membership/alternation tests and a full-cycle check with the fixed suffix, \(O(t)\) for this four-ring graph; the row motif gives its position without a search if that motif is supplied. Verifying a supplied winding cycle whose length is \(L\) takes \(O(L)\) local tests plus an \(O(t)\) full-cycle check. Neither cost includes finding a winding cycle or enumerating the cover population. The fixed suffix has a one-column physical compatibility matrix of rank one when any completing cover exists; that rank does not distinguish the concrete isolated covers from their repaired neighbors.
