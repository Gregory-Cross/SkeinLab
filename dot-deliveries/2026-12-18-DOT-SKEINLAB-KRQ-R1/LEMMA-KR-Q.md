# Lemma KR-Q: a rooted orbit certificate for rational matching rank

**SOURCE.** The definitions of \(H_t\), the globally transitive trace argument (Lemma KR), and the historical control are in [A6-R4-LEMMAS.md](https://github.com/Gregory-Cross/SkeinLab/blob/b60344156a4587c1e1152cdc756aac99da69b646/handoffs/A6-R4-LEMMAS.md) and [A6-R4.md §5](https://github.com/Gregory-Cross/SkeinLab/blob/b60344156a4587c1e1152cdc756aac99da69b646/handoffs/A6-R4.md). The rooted quotient was proposed in the bound Duet review, P1. The proof and exact implementations below are this card's work.

## Statement

**INFERENCE.** Let \(H\) be a rational matrix indexed by a finite set \(I\) of size \(N\), commuting with a transitive group \(G\) of permutations of \(I\). Fix \(b\in I\) and any subgroup \(K\) fixing \(b\). Index coordinates by the \(K\)-orbits and put \(A_{ij}=\sum_{v\in O_j}H[r_i,v]\) for one representative \(r_i\in O_i\). Let \(e\) be the unit vector at the singleton orbit \(\{b\}\). For any \(q\in\mathbb Q[x]\) with \(q(0)\ne0\), if \(Aq(A)e=0\), then
```
u = q(A)e
dim ker H = N · u[{b}] / q(0)
rank H = N − dim ker H.
```
This is not the rank of the quotient or the trace of its projector. At \(t=4\), the quotient has two coordinates but the full matrix has rank 3.

## Proof

**INFERENCE.** Define the lift \(L\) by \((Lz)[v]=z[i]\) when \(v\in O_i\). It uses orbit *values*, not average row sums or coordinates multiplied by orbit sizes. If \(w=k r_i\) then \(H[w,v]=H[r_i,k^{-1}v]\), and \(k^{-1}\) permutes each orbit. Thus \(HL=LA\) and \(Le=e_b\). Applying this identity to all powers gives \(Hq(H)e_b=LAq(A)e=0\).

Every unit vector is a translate of \(e_b\) by \(G\). Since \(Hq(H)\) commutes with each such translation, \(Hq(H)=0\). Then \(P=q(H)/q(0)\) maps into \(\ker H\), and is the identity there because all positive powers of \(H\) vanish there. Consequently it is a projection and its trace is \(\dim\ker H\). The diagonal of \(P\) is constant by transitivity; its entry at \(b\) is \(u[\{b\}]/q(0)\). This proves the formula. No symmetry or spectral assumption is needed in this implication. Symmetry of \(H_t\) only guarantees that the proposer's minimal annihilator need not remove more than one factor of \(x\).

**INFERENCE (necessity).** The transitivity hypothesis is about \(G\), not \(K\). Without it, even a globally vanishing \(Hq(H)\) is insufficient: take \(H=\operatorname{diag}(0,1)\), trivial group, first coordinate as base and \(q=1-x\). The local trace formula would give 2; the kernel has dimension 1. Two indices are minimal for this failure.

## Matching orbits and all quotient entries

**INFERENCE.** On \(2n\) points let \(B\) be the base matching, \(R\) the row matching, and \(M\) a candidate column matching. The union has two colors, so a common edge is two parallel colored occurrences and forms a 2-cycle, including at \(t=2\). The half-lengths of cycles of \(B\cup R\) partition \(n\). Equal partitions give a color-preserving isomorphism of the disjoint alternating cycles; it permutes the points, preserves \(B\), and takes one \(R\) to the other. Conversely the stabilizer of \(B\) preserves the type. Every partition occurs by putting the base pairs in blocks and joining successive pairs around one cycle in each block. The type \((1^n)\) consists only of \(B\). All point permutations preserve \(H_t\) and act transitively on matchings, since one can biject pair by pair. Thus the hypotheses apply.

**INFERENCE.** Row \(\lambda\), column \(\mu\) counts the matchings \(M\) for which \(R\cup M\) is one cycle and \(B\cup M\) has type \(\mu\). A prescribed set of \(s\) reference pairs has \(2^{s-1}(s-1)!\) one-cycle partners: anchor and orient one reference edge, order the other edges and orient each, then join the successive edges. Each partner gives exactly one such walk. Splitting the labelled base edges into unordered blocks and multiplying these counts gives the orbit populations. Independently orbit–stabilizer gives \(2^n n!/\prod_s((2s)^{m_s}m_s!)\), with \(m_s\) equal cycles of length \(2s\) and \(2s\) choices for a color-preserving automorphism of each rooted-by-image cycle (including \(s=1\)). The total number of matchings is \((2n-1)!!\), by choosing the first point's mate repeatedly.

### Construction one: oriented cycle and words

**INFERENCE.** Start along a fixed \(R\)-edge in a fixed direction. Extend the single oriented \(R\cup M\) walk: after the current endpoint, pick an unused \(R\)-edge and its orientation, add the connecting \(M\)-edge, and traverse the chosen \(R\)-edge. Finally join the current endpoint to the anchor. Nothing closes prematurely in \(R\cup M\), and every permitted \(M\) determines one sequence.

For counting \(B\cup M\), compress each open alternating path to an edge weighted by its number of original \(B\)-edges; a closed component contributes its weight as one part. In the graph of these effective edges and unused \(R\)-edges there is one open path from the anchor to the current endpoint, plus closed alternating rings. The state is the ordered open-path word \(P\) from anchor to current and the multiset of ring words, each identified up to rotation and reversal. An unused \(R\)-edge on the path is between \(P_i,P_{i+1}\). Attaching the current endpoint to its earlier end joins the last B path to \(P_i\) and reverses the intervening tail; attaching to its later end keeps the prefix through \(P_i\) and detaches the tail as a ring, or as a closed B component if the chosen edge is the last R edge on the path. Attaching to a ring joins the last B path to its entered path and appends that ring's other weights in traversal order. These are the word updates in `_path_rows`. Starts have all weights 1. With no unused edge, the remaining open path has one weight, and the closing edge records it as the final part. Repeated equal rings and equal orientations are still counted by their edge choices. Caching only relabels the remaining choices; it does not divide counts.

### Construction two: unordered matching completion

**INFERENCE.** Independently construct \(M\) by choosing a free point and trying every possible mate. For both \(B\) and \(R\), the partial matching leaves alternating paths joining free endpoints. Store their endpoint mates separately; only the \(B\)-paths need weights. A new edge either splices two paths (add their weights on the B side) or closes a component. Record a closed B part; reject an R closure if other free points remain. The last R closure must then be the sole R component. Every completion uses exactly one mate of the selected point, so no matching is counted twice. The effective matchings with B weights have a complete relabelling normal form: the multiset of their alternating weight necklaces, each modulo rotations and reversal. Cache completion histograms in that normal form. Previously closed B parts are added on return, not lost or included as accidental extra distinctions. Here there is no rooted cycle, unused-R-edge list, or open-path word update. The two routes share the elementary alternating-path weight invariant, not code, indexing or traversal. The uncompressed control also checks representative rows on the original vertices without that invariant.

## Checker obligations and scope

**INFERENCE.** On its finite supported domain, even \(2\le t\le18\), the checker verifies standard argument sorts and shapes, nonnegative matrix entries, positive offered orbit counts, and a bounded nonzero-constant polynomial. It constructs the full quotient and orbit counts by both routes and requires exact agreement, then checks offered matrix and counts against them. Horner evaluation computes \(q(A)e\); it checks that every coordinate of \(Aq(A)e\) is zero. The integer trace formula is exact: divisibility and range follow from projection on an actual \(N\)-dimensional space. Card 0008 checks both explicitly before using the quotient; the checks protect against errors shared by both quotient builders. Orbit mass, constant degree and weighted reciprocity are also checked at run time; none substitutes for equality of the two constructions. The checker imports no proposer or literature formula. It trusts neither proposed entries nor proposed \(q\). It does not build or hash the full \(H_t\).

**SOURCE (review scope).** Separate private reasoning agents derived and cross-checked the lemma before it was written, including the required transitivity and two constructions; a separate implementation reproduced the larger arithmetic. These are checks of the card, not SkeinLab's formal stage review, binding or adoption.

**SOURCE (revision).** The original, independently reviewed method is carried forward from public card 0006 at commit 03bf657; the changed checker and new guard evidence are recorded in RESULTS.md.
