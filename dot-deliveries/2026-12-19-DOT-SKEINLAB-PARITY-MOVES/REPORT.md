# Card 0059: which moves connect the cylinder's completable covers?

**Verdict: SEALED for the fixed-cut tests and the bounded-length obstruction.** Once-winding simple alternating moves alone connect all completing covers at widths **6, 8 and 10**. Length-4 and length-6 moves do not: the strict graphs have **11, 27 and 50** components rather than one. Width 12 hit the frozen degree-search cap, so it supplies no measured component count. Both wrap parities occur at **every even width at least 6** of this fixed-cut family. Consequently no fixed maximum toggle length can connect it at all widths. Whether once-winding moves suffice at every width remains open.

## What was measured

**SOURCE.** The width-6 event 71 and width-8 event 91 cuts reserve edge (0,1). These are precisely the Card 0057 cuts, not a rerun of the selector. The width-10 and width-12 checks use the same explicit support shape. The inherited introduce/present/forget schedule independently places them at events 111 and 131. No claim is made about which cut a later selector chooses. See [the source bindings](SOURCE_BINDINGS.json) and [references](REFERENCES.md).

**INFERENCE (move definition).** A vertex is a concrete prefix path cover. A strict vertex must glue with the fixed suffix to a single spanning cycle. The larger graph permits any prefix passing the earlier necessary filters, while marking true completions as targets. One move flips one simple cycle in the prefix support whose edges strictly alternate present/absent. Length counts all edges toggled (half removed, half inserted). A winding move has signed angular displacement \(\pm t\); it is not merely a move touching a seam edge. The short arm permits lengths 4 or 6, including the once-winding six-cycles that actually exist at width 6. The expanded arm adds all simple once-winding moves; it does not add other long contractible moves or disconnected compound exchanges.

### Strict graph: every visited state is completable

**SOURCE.** Each cell below is moves / components. The t=10 bounded check exhausted; the width-12 scan stopped before constructing a complete prefix census.

| Width | Completing covers / descriptors | Length 4 | Length 4 or 6 | Short + once-winding | Once-winding alone |
|---:|---:|---:|---:|---:|---:|
| 6 | 158 / 4 | 0 / 158 | 225 / **11** | 1,207 / **1** | 992 / **1** |
| 8 | 415 / 6 | 0 / 415 | 655 / **27** | 5,109 / **1** | 4,454 / **1** |
| 10 | 1,152 / 8 | 0 / 1,152 | 2,130 / **50** | 24,870 / **1** | 22,740 / **1** |
| 12 | CAPPED at 2,000,000 degree calls | not run | not run | not run | not run |

**SOURCE.** At width 6, the short components have sizes \(1,2,2,3,3,3,3,8,11,18,104\). Completing cover 490 is the singleton (zero-based 0057 ID); cover 97 supplies a distinct completing vertex. This is a concrete counterexample at the first width in the frozen family for length 4 or 6 with exact intermediates. The largest short component has 48 covers at width 8 and 96 at width 10. See [EVIDENCE.json](EVIDENCE.json) for all component-population signatures and exact witnesses.

### Broader graph: necessary-pass intermediates allowed

**SOURCE.** Each cell is moves / all components / components that contain at least one true completion. Component counts are computed on all necessary-pass covers, not only those in the exact population.

| Width | Necessary-pass population | Length 4 | Length 4 or 6 | Short + once-winding | Once-winding alone |
|---:|---:|---:|---:|---:|---:|
| 6 | 287 | 359 / 12 / 12 | 766 / **1 / 1** | 3,798 / 1 / 1 | 3,043 / 1 / 1 |
| 8 | 1,453 | 3,283 / 4 / 2 | 5,853 / **3 / 2** | 51,174 / 1 / 1 | 45,321 / 1 / 1 |

**INFERENCE.** Width 6 is a sharp separation: admitting six-cycles makes every true completion reachable if inexact bridges are allowed, but not if every intermediate must complete. At width 8 there are two parity sectors even with bridges; the short arm's largest seed still reaches 237/415 true completions. The once-winding arm connects the endpoints while preserving exactness, so inexact bridges are not needed there. These results distinguish a move obstruction from a censored seed and do not identify a faster solver.

## All-width obstruction (paper proof)

**INFERENCE (family).** Denote vertex \((j,r)\) by \(jt+r\) on four rings, \(j=0,1,2,3\), rows modulo even \(t\ge6\). In the fixed prefix, take the three inner rings except for edge (0,1); the full first two radial bands; the four outer spokes at rows 0 through 3; and the outer path from row 0 to row 3. The suffix has the remaining support and must use (0,1). Its boundary consists of those two anchors, outer rows 0 and 3, and ring-2 rows 4 through \(t-1\). The boundary demands degree one from each side and an interior vertex demands two from its side. In the suffix, the outer boundary vertices force the wrap edge \((3,0)(3,t-1)\) and \((3,3)(3,4)\); every ring-2 boundary vertex forces its outer spoke. Outer rows 4 and \(t-1\) are now full. The even path of remaining row vertices 5 through \(t-2\) has only one perfect matching: peel successive adjacent pairs. The resulting unique suffix is a disjoint union of paths with the required degrees.

**SOURCE (two starts).** The independently replayed width-6 prefix IDs 97 and 100 both complete under that suffix. Their numbers of prefix seam edges modulo two are 0 and 1. In their completed tours the edges crossing specifically from row 4 to row 5 are respectively those of ring 0, and those of rings 0 and 1. They use no outer edge across this interface. The two base tours and the first insertion control are in [the witness log](logs/stretch.log).

**INFERENCE (extension).** Insert two rows after row 4, call them \(a,b\). Old row 5 becomes row 7, and all subsequent rows shift by two. Let \(a_j,b_j\) denote the new vertices of ring \(j\). All old tour edges still exist after relabeling except the selected row-4/row-5 edges. Replace those edges by disjoint paths in the wider support:
- For the ring-0-only interface, its replacement traverses \(a_0,a_1,a_2,a_3,b_3,b_2,b_1,b_0\) in order.
- For the rings-0-and-1 interface, the ring-0 replacement traverses \(a_0,b_0\), and the ring-1 replacement traverses \(a_1,a_2,a_3,b_3,b_2,b_1\).

The path endpoints attach to the two original stubs of the same ring. Each new vertex is visited exactly once; new outer spokes and \(a_3b_3\) are exactly the new suffix pieces from the forced matching above. All new edges avoid the seam, and the old suffix's wrap edge stays in the suffix. The set of selected ring edges crossing the new row-4/row-5 interface is unchanged. Thus both constructions can repeat, producing a completing cover in each parity at every even width in this family.

**INFERENCE (invariant).** Orient a toggle cycle and sum its ring steps \(+1,-1\) and radial steps 0. A closed walk has sum \(wt\) for integer \(w\), and \(w\) is congruent modulo two to the number of seam edges crossed: subtract the ordinary telescoping differences of the row labels and each seam crossing contributes exactly one signed \(t\). Flipping a cycle changes prefix seam parity by precisely this number modulo two. If its length is \(<t\) then the signed step sum has magnitude \(<t\), so \(w=0\). Therefore no sequence of toggles of maximum length \(<t\) crosses the two states just constructed. This remains true if intermediate covers need only satisfy the necessary filters. In particular the short class fails for all even \(t\ge8\) in either graph, and its smallest width failure with inexact bridges is 8. This is a lower bound on move length, not a proof that an arbitrary type of winding move is sufficient.

## Cost and replay

**SOURCE.** Within the specified strict expanded arm, the smallest maximum toggle length sufficient to connect all covers was **10, 14, 18** at widths **6, 8, 10**, respectively. With once-winding moves alone the corresponding values were **12, 16, 20**. The shortest available respective once-winding moves used 6, 10, 10 toggles; the longest ones 18, 24, 28. A short winding move existing is therefore not itself a connectivity proof. These are exact thresholds over the frozen arms, not over arbitrary cycle families.

**INFERENCE.** Applying a proposed length-\(\ell\) toggle requires \(\ell\) edge edits. A supplied ordered cycle takes \(O(\ell)\) edge-presence, simplicity, and alternation checks with indexed adjacency and edge membership. Checking the resulting full tour costs another \(O(t)\) on this four-ring strip (or a single \(O(t)\) contracted port walk once the new paths are known). Any parity-changing step uses at least \(t\) toggles. For comparison the actual suffix compatibility matrix has exactly **one column**; its physical rank is 1 as soon as one completing row is found. Testing a given prefix descriptor against the known suffix needs just one \(O(t)\) alternating port walk, or \(O(dt)\) to fill all \(d\) descriptor rows. Neither this rank calculation nor its one-bit answer implies connectivity of concrete covers. Card 0044's CKN projected ranks (3 and 4 on these exact-completable rows) concern different, formal columns. No speedup follows from the move graph.

**SOURCE (checks).** Reverse-vertex degree enumeration, then path-forest and full-tour checks, reproduced every published 0057 mask, necessary-pass flag, exact label, and parity at widths 6 and 8. A pair scan accepts precisely a connected alternating symmetric difference among the allowed lengths/windings; a separate oriented simple-path generator independently produced the same whole edge set in both small necessary-pass graphs. It exhausted at 129,961 and 1,416,405 path calls. The pair counts were 41,041, 1,054,878, and 662,976 at widths 6, 8, 10. At width 12 the truncated run saw 61,855 degree leaves, **not** a cover count. The deterministic full evidence, including component IDs and witnesses, replayed byte-for-byte. To reproduce, fetch the three pinned public source files from [REFERENCES.md](REFERENCES.md) under the names there and run:

    python -B postimage/moves59.py.txt path/to/src FREEZE.md fresh-results.json
    python -B postimage/compact59.py.txt fresh-results.json fresh-evidence.json
    python -B postimage/stretch59.py.txt path/to/src

**PROPOSED.** Try to explain the observed \(2t-2\) strict expanded-arm threshold by constructing a checked parent move to one canonical cover and proving it reaches that cover monotonically. The three finite thresholds do not support asserting that identity, let alone all-width sufficiency of the once-winding class.
