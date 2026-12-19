# Card 0047: adjacent tours and signed-walk locality

**Verdict: CONFIRMED.** Adjacent distinct tours on the symmetric complete graph satisfy s≥k+1, where s is the count of shared edges and k is the count of nonempty components of the symmetric difference. With the exposed ladder and the signed-walk lemma from Card 0042, this gives W(n)=2n−4 for every n≥4, not just the tested sizes. The weaker “share at least two edges” result was already published. All three requested forced-LP counterexamples and R2 checked exactly.

## Argument audit

**INFERENCE · A0.** The signed-walk formula is as in 0042: pair positive and negative incidences, splice alternating circuits in each component, and bridge components using one traversal of each color per connector. Connected support needs k−1 outside-support edges, each used at least twice. This gives exactly |D|+2(k−1) in K_n. Isolated vertices outside the support do not count.

**SOURCE · A1.** Thomason’s original Theorem 2.1 is stated for 4-regular multigraphs with at least three vertices. It counts unordered Hamiltonian pairs with the two selected edge copies in the **same** cycle. The surrounding parity consequences also give the different-cycle version. For the next step the same-cycle version already suffices. See REFERENCES.md.

**INFERENCE · A2.** If s=0, select two edges of T as the specified same-cycle pair. An even number of decompositions contain the given decomposition, so another exists. If there is just one shared edge f, double it with distinguishable copies f1 and f2; take a to be the edge of T other than f at one endpoint of f. Require f1 and a in the same cycle. Each Hamiltonian cycle uses at most one f copy (otherwise those two vertices form a separate 2-cycle). For the original unordered projected pair there is exactly one eligible lift: the unique cycle containing a must get f1. The second decomposition therefore cannot be a renamed copy of the first. Its projected pair gives the same midpoint of incidence vectors and proves nonadjacency. With two shared edges the same counting argument no longer forces a different projected pair, because a second label can be swapped.

**INFERENCE · A3.** A useful stronger form for k≥2 counts p, the number of edge-bearing shared paths, rather than shared edges. The shared-edge subgraph of either tour is the same and consists of p paths. If there is no shared edge, each private tour is connected and k=1. Otherwise each tour alternates p shared paths and p private runs; every private run stays inside one component of D. Each support vertex has private degree 2−deg(shared) in *both* colors, so every component contains both colors and p≥k. If p=k, each component contains exactly one private run of each tour. Each such run covers the entire support of that component: every support vertex has a private edge of its color, and there is just one run there. Its endpoints, exactly the vertices with shared degree 1 in that component, are the same for both tours. Swap the two runs in a single component; both tours still span exactly the same vertices and close with the same shared-path attachments. The new pair differs from the old one in both swapped and unswapped components, and has the same incidence sum. Thus adjacent tours with k≥2 satisfy s≥p≥k+1. This verifies the step about exactly one run, without needing all shared paths to be single edges.

**INFERENCE · Consequences.** A2 covers k=1 and A3 covers k≥2, hence |D|+2(k−1)≤2n−4. The ladder exposes a pair attaining equality at all n≥4. Every adjacent pair differs by at most n−2 replaced edges, so inspecting all such moves has no non-global strict local minimum; if no neighbour is cheaper, the tangent cone gives global optimality. The ladder pair exposed alone can be perturbed so one is uniquely best and the other second. Any neighbourhood limited to n−3 changes misses that only improvement. This is a statement about exact neighbourhoods, not a performance or tractability claim.

## Exact finite checks

**SOURCE.** Card 0042’s complete exact upper screen through n=10 and the signed length identity are equivalent to s≥k+1 for all adjacent pairs over that range: 2(n−s)+2(k−1)≤2n−4. Reuse its midpoint evidence rather than rerunning the same experiment. In the separate n=8 check T=(0,1,2,3,4,5,6,7) and S=(0,1,5,4,7,6,2,3) have s=4, k=2, length 10. Set base edge costs −3 on their common edges, 0 on the rest of their union, and 3 outside; add one to each of edges 07 and 15. All 2,520 tours were enumerated: exactly T and S cost −11, the next costs −10. That integral exposing vector proves they are adjacent.

**SOURCE.** Exact primal/dual LP checks and independent marked-tour enumeration reproduce:

| Case | Mark | OPT | Forced tour | LP | Forced LP | Marked tours with strict 2-change |
|---|---|---:|---:|---:|---:|---:|
| n=6 nonmetric integer | 14 | 8 | 9 | 15/2 | 15/2 | 24/24 |
| n=6 metric | 14 | 26 | 27 | 51/2 | 51/2 | 24/24 |
| n=7 {0,1,3} | 01 | 3 | 4 | 2 | 5/2 | 120/120 |

**INFERENCE · R2.** If LP=OPT and all vertices of the unforced optimal face are tours, an excluded edge has coordinate zero at every one of those vertices, hence throughout the face. The compact forced face x_e=1 therefore cannot attain OPT, so LP_e>OPT. Exact sharp criterion at LP=OPT: the maximum x_e on the unforced optimal face must be <1 (or equivalently no optimal SEP vertex saturates that coordinate). The three witness examples above have an unforced gap and do not test the R2 premise. Card 0046 is a different sufficient condition: an excluded edge needs only one integral optimum of its *forced* face to imply LP_e=OPT_e>OPT, whether the ordinary relaxation is tight or not. See the cross-reference in REFERENCES.md.

**OPEN · attribution.** The weaker two-shared-edge theorem is known. The exact component-sensitive strengthening, its signed-walk threshold consequence and the sharper shared-path count p were not located in the checked literature. That is a bounded search result, not a priority claim. No claim about minimum cost ranges from the Duet solver is made.
