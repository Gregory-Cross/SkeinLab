# Card 0065 · Once-winding moves fail first at width 12

**Verdict (INFERENCE, exact): the proposed all-width connectivity is false.** On the fixed cylinder family, the first failure is **width 12**: one completable cover is isolated, and the other **3,183** form one component under once-winding simple alternating moves. At width 14 there are two isolates and a component of **8,858**. Both new bounded checks exhausted; neither cap was reached. The bounded-length impossibility is true at every width scale: a parity-changing exchange must toggle at least the circumference.

## The fixed family and claim

**SOURCE.** Use the close-(0,1) cut family in [0059](REFERENCES.md#public-source-pins), not the selector's winner. Its positive connectivity at widths 6, 8 and 10 is finite, not a theorem at larger widths.

**INFERENCE (definition).** There are four rings of an even circumference \(t\ge6\); \((j,r)\) means vertex \(jt+r\), with \(0\le j\le3\) and rows modulo \(t\). Neighboring rows in one ring have an angular edge; neighboring rings at one row have a radial edge. The prefix support \(P\) is:

- all three inner ring cycles except the close \((0,1)\);
- all radial edges in the first two radial bands;
- the outer spokes at rows 0 to 3 and the outer path on rows 0 to 3.

The boundary is anchors 0 and 1, outer rows 0 and 3, and ring-2 rows 4 to \(t-1\); it has size \(t\). Each side gives one edge at each boundary vertex, degree two at its own interior. The suffix uses the close. At outer rows 0 and 3, the only available suffix edges are the outer wrap and the edge to row 4, respectively. The remaining ring-2 boundary vertices force their spokes. This fills outer rows 4 and \(t-1\). On rows 5 through \(t-2\) the even residual outer path has a unique perfect matching by repeatedly taking its first edge. These choices, together with the close, give the unique suffix \(S\), a forest of paths.

**INFERENCE.** A *completing cover* is an edge subset \(C\subseteq P\) with \(C\cup S\) a Hamiltonian cycle; the prefix then necessarily has the right degrees and no closed component. Two such covers are neighbors exactly when their symmetric difference is a **single simple alternating cycle** whose signed angular traversal is \(\pm t\). Angular steps count \(\pm1\) including the seam; radial steps count zero. All visited covers must complete. Allowing other intermediates or flipping multiple circuits at once changes the claim.

## First counterexample and exact counts

**SOURCE.** The freeze fixed 2,000,000 entered row states and 50,000,000 opposite-parity pairs per width, with width 6 and 8 controls and new checks at widths 12 and 14. In the following table, parity is for the **prefix**, not for the full tour (the suffix contributes one wrap).

| Width | Degree row states | Degree-two candidates | Completing covers (even / odd) | Opposite-parity pairs | Legal winding moves | Strict component sizes |
|---:|---:|---:|---:|---:|---:|---|
| 6, control | 2,299 | 762 | 75 / 83 | 6,225 | 992 | 158 |
| 8, control | 11,561 | 3,763 | 237 / 178 | 42,186 | 4,454 | 415 |
| 10, published 0059, not rerun here | 464,049 (older census) | 18,929 | 732 / 420 | 662,976 (all pairs) | 22,740 | 1,152 |
| 12 | 294,120 | 95,510 | 2,216 / 968 | 2,145,088 | 112,256 | **1 + 3,183** |
| 14 | 1,484,772 | 482,167 | 6,668 / 2,192 | 14,616,256 | 544,066 | **1 + 1 + 8,858** |

**SOURCE.** At \(t=12\) the isolated tour mask is `925b24936b7b787b7b7b1`; a tour in the large component is `9249244feb7b7b7b7bd81`. Masks include \(S\): bit \(4r+j\) is the angular edge from \((j,r)\) to \((j,r+1\bmod t)\), and bit \(4t+3r+j\) is the radial edge from \((j,r)\) to \((j+1,r)\). The isolated cover has even prefix parity. Across all 968 odd covers, 904 differences fail simple alternating degree and 64 are unions of multiple circuits. No even cover can be a once-winding neighbor. The independent checker also verified all 3,182 links of a spanning tree for the other covers. Thus neither isolation nor the large component depends on searching from one seed or on stopping before the cap. At \(t=14\) each isolate similarly has 2,064 degree failures and 128 multiple-circuit failures among 2,192 opposing covers; the remaining component has a checked spanning tree. [EVIDENCE.json](EVIDENCE.json) gives the masks as tours as well.

**INFERENCE (why the census is complete).** Fix the four seam bits. At each row, the four incoming bits and any choice of the three radial bits uniquely determine the four outgoing bits by degree two. Reject an outgoing value not in \(\{0,1\}\), a missing forced suffix edge, or any chosen forbidden suffix edge. The seam must close to the fixed bits. A backwards boolean table discards a partial row only if no sequence of legal row transitions can close the seam. Thus every permitted degree-two set appears once, and walking the cycle from vertex zero tests whether it visits all \(4t\) vertices. There is no filtering by learned score, cost, or necessary-only completion label. The move test uses just the symmetric difference: when the difference is a single simple circuit, its degree-two vertices each have one edge of each color because both covers have equal degrees. Absolute winding one is then the exact last test. Parity restricts the comparisons to opposite sides without losing an edge.

**SOURCE.** A separate Python implementation solves incoming bits instead, traverses rows in reverse, reconstructs the exact same full cover sets, checks every spanning-forest link via a colored adjacency scan and signed seam counts, and rechecks each purported isolate against every opposite-parity cover. The two controls reproduce 0059's population and winding move totals. Width 10 is the exhausted 0059 positive at the only intervening even width. The new width-12 result replaces that card's *capped check*, not any prior width-12 connectivity finding. See the clocked [primary](PRIMARY.log) and [audit](AUDIT.log) logs.

## Why a fixed length bound cannot suffice

**INFERENCE (lower bound, including compound exchanges).** Let \(F=C\triangle C'\) be any change between two covers with the same degree demands. Every vertex has even degree in \(F\). Summing those degrees over the four vertices of a row shows that the numbers of changed angular edges on the row's two interfaces have the same parity (radial edges count twice). Hence this parity is identical on all \(t\) interfaces, including the seam. Changing prefix seam parity therefore needs at least one toggled edge per interface: at least \(t\) in total. A once-winding simple cycle does change parity: its signed seam count is odd, since the signed step sum telescopes except for a circumference per seam crossing.

**SOURCE / INFERENCE (opposite parities persist).** At width 6 the following full tours, read cyclically, are checkable against the geometry above. Their sets of ring edges going from row 4 to row 5 are respectively in rings \(\{0\}\) and \(\{0,1\}\), and their prefixes have parity 0 and 1:

```text
0 1 2 3 9 8 7 6 11 17 23 18 12 13 19 20 14 15 21 22 16 10 4 5
0 1 2 3 9 15 16 22 21 20 19 18 23 17 12 13 14 8 7 6 11 10 4 5
```

**INFERENCE (extension).** Insert rows \(a,b\) after row 4, keeping all old vertex labels as ring/row names except that rows at least 5 shift by two. The inserted rows are now 5 and 6. Replace the chosen row-4/old-row-5 ring edges by disjoint paths with the same old ends. In the first tour, replace the ring-0 edge by the path through \(a_0,a_1,a_2,a_3,b_3,b_2,b_1,b_0\). In the second, let the ring-0 edge go through \(a_0,b_0\) and the ring-1 edge through \(a_1,a_2,a_3,b_3,b_2,b_1\). These paths use every new vertex once, preserve a single full cycle, and use exactly the new outer spokes and outer matching edge required by the suffix. Other required and forbidden suffix choices shift consistently. The selected rings entering the new row 5 stay the same, and no seam edge is changed. Repeat at the same interface. This gives both prefix parities at every even width at least six, independent of the move census. With any constant toggle cap, choose \(t\) larger; all steps then preserve parity, so no such move set connects all covers.

## Cost and replay

**INFERENCE.** One once-winding move of length \(\ell\) toggles \(\ell\) edges (half removed, half inserted), with \(t\le\ell\le3t+4\) here. Checking an ordered cycle for support, alternation, simplicity and winding takes \(O(\ell)\) with indexed edges; checking the target completes with the known suffix takes \(O(t)\), so the supplied-move check is \(O(t)\). Generating the move is different: the full audit tries \(N_0 N_1\) opposing pairs of known covers with an \(O(t)\) worst-case scan per pair, after finding the covers themselves. This is not a runtime bound for a better proposer. The **physical** compatibility matrix has one actual suffix column, so its rank is 1 as soon as one completing prefix is exhibited; a single descriptor/suffix test is an \(O(t)\) alternating port walk, or \(O(dt)\) for \(d\) prefix descriptors. This scalar rank cannot decide connectivity of concrete covers; both isolates are compatible rows of that same one-column matrix.

**SOURCE.** The two code paths are author-side replays, not independent team acceptance. No existing SkeinLab file is changed. From a fresh scratch directory with the delivery files:

```sh
c++ -x c++ -std=c++17 -Wall -Wextra -Werror -O3 check65.cc.txt -o check65
./check65 fresh-moves.txt
python -B audit65.py.txt fresh-moves.txt fresh-evidence.json
cmp fresh-evidence.json EVIDENCE.json
```

**PROPOSED.** Use the isolated cover as a permanent control when broadening the move class. The failure only refutes the named simple, once-winding class on exact intermediate states. It does not establish what additional moves suffice, nor a failure of a different cylinder cut.
