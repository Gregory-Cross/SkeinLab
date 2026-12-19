# Three infinite pair families for the exact frozen V1 vocabulary

**INFERENCE.** At every size \(n\ge9\) all three distinct unordered label
pairs occur at an identical 48-coordinate V1 vector (and hence also
identical V0). This supplies constructions, separate from the exhaustive
small-size minimum claims. It covers the pinned ordered cone residuals
and canonical proxies, not an arbitrary renumbering or feature set.

## Construction and label proof

The following table gives cheap (cost one) edges on six old vertices;
all other off-diagonals cost two and the diagonal is zero. Replace the
specified anchor \(ab\), \(a<b\), by a cheap path
\(a,6,7,\dots,n-1,b\), and turn \(ab\) itself to cost two. All other
new edges have cost two. Read target labels in the original full
instance after padding, not in an edge-restricted tour problem.

| Label pair | Side | Old cheap edges | Anchor | Mark | Label |
|---|---|---|---|---|---|
| E/O | left | 01 02 03 04 05 13 14 15 23 24 | 23 | 02 | excluded |
| E/O | right | 01 02 03 04 05 13 14 15 23 24 | 23 | 03 | optional |
| O/R | left | 01 02 14 15 23 24 34 35 45 | 01 | 15 | optional |
| O/R | right | 01 04 05 12 13 15 23 34 35 | 12 | 05 | required |
| E/R | left | 02 04 05 13 14 15 23 25 | 14 | 02 | excluded |
| E/R | right | 02 04 05 13 14 15 23 25 | 13 | 05 | required |

- **E/O.** Degree two at city 5 forces \(0,5,1\). The remaining
  path between 1 and 0 must traverse 2,3,4, with 2 in the middle
  because 34 is not cheap. The two completions are \(1,3,2,4,0\)
  and \(1,4,2,3,0\). Both use 23, neither uses 02, just one uses 03.
  The tour \(0,2,3,1,4,5,0\) uses 23 and 02 and pays cost two only
  on 45.
- **O/R.** On the left, degree two at 0 forces 01 and 02. The cheap
  tours \(0,1,5,4,3,2,0\) and \(0,1,4,5,3,2,0\) distinguish
  membership of 15. On the right, degree two at 2 and 4 forces
  \(1,2,3,4,0\). The unique completion through 5 uses 05. The
  tour \(0,1,2,3,5,4,0\) uses 12, avoids 05, and pays cost two
  only on 45.
- **E/R.** Degree two at 4 and 3 forces \(0,4,1,3,2\). The
  unique cheap completion is \(2,5,0\). It uses both anchors and
  05, and avoids 02. The force-02 tour \(0,2,3,1,4,5,0\)
  uses 14 and pays cost two only on 45. The avoid-05 tour
  \(0,2,3,1,5,4,0\) uses 13 and pays cost two only on 45.

Every added vertex has degree two in the cheap graph. Contracting the
replacement path identifies cheap padded tours bijectively with cheap
old tours that use the anchor. The anchor was on every old cheap tour
in each side. Thus OPT is \(n\), and the strict conditional side is
exactly \(n+1\) by the displayed single-expensive-edge tour (subdivide
its anchor as well) and integrality. The conditional \((in,out)\)
pairs are E/O \((n+1,n),(n,n)\); O/R \((n,n),(n,n+1)\); E/R
\((n+1,n),(n,n+1)\).

## Exact feature proof

After adding three vertices, the following hand-checkable fields
agree on the two sides for each pair; listed degrees and ranks are
sorted across the marked endpoints, as in V0 and V1.

| Pair | # cheap | Endpoint cheap degrees | Pointed proxy degrees; common | Pointed MST membership; path total, hops, bottleneck | Weak tree-distance ranks |
|---|---:|---|---|---|---|
| E/O | 13 | 3,5 | 4,6; 1 | yes; 1,1,1 | 2,5 |
| O/R | 12 | 3,3 | 5,6; 3 | yes; 1,1,1 | 1,3 |
| E/R | 11 | 3,3 | 5,6; 3 | yes; 1,1,1 | 1,3 |

For direct checking, the proxy sets of the two marked endpoints
at \(n=9\), in increasing endpoint order, are:
- E/O left \(\{1,2,3,4,5,7\};\{0,4,6,8\}\), right
  \(\{1,2,3,4,5,7\};\{0,1,6,8\}\).
- O/R left \(\{0,4,5,6,8\};\{0,1,3,4,6,7\}\), right
  \(\{1,2,4,5,7,8\};\{0,1,3,7,8\}\).
- E/R left \(\{2,4,5,6,7\};\{0,3,5,6,7,8\}\), right
  \(\{2,4,5,6,7,8\};\{0,1,2,7,8\}\).

As \(n\) increases, all other equalities follow from the following.

1. **V0.** Matrix order and the count of cheap edges are equal on
   both sides and that count grows by one per added vertex. Edge costs,
   pointed cheap degrees, strict/weak cost ranks and tied neighbour
   flags are equal and fixed after the first subdivision. An all-cheap
   tour attains the degree-LP value at constant dual price \(1/2\)
   per vertex and pointed reduced cost zero. The cheapest 1-tree rooted
   at 0 costs \(n\): an all-cheap tour minus 0 is a cheap spanning
   path on the other vertices and 0 has at least two cheap incident
   edges. Likewise the cheapest 1-tree through any cheap mark is
   \(n\): a non-root cheap edge extends to a cheap spanning tree on
   the connected non-root vertices, whereas a root mark can be paired
   with a second cheap root-incident edge. Thus both alpha values are zero.
2. **Proxy stability.** For this palette the two frozen proxies coincide:
   they include all cheap edges and include a cost-two edge precisely
   if there is no common cheap neighbour. Old-old proxy adjacency does
   not change with the number of added cities (no new city has two old
   cheap neighbours). Of the new cities, an old non-anchor can be
   nonproximal only to the first or last, according as it has a cheap
   neighbour among the two anchor endpoints. An old anchor endpoint
   has exactly one new nonproximal city: the second from its own end.
   For at least three new cities this exception is internal. A marked
   pair is not the two anchor endpoints, so there is at most one
   internal exception when combining their two exception sets. Each
   marked endpoint degree and their common-neighbour count therefore
   grows by exactly one per new city beyond the first three.
3. **MST stability.** Old cheap edges other than the anchor are
   connected (remove the anchor from a cheap tour). In lexicographic
   Kruskal, the two old-to-new cheap links can only attach separate
   isolated new endpoints while the old edges are processed. The new-to-new
   cheap links come later. The old part of the MST and incidence of the
   old-to-new links therefore stay the same. At \(n=9\) the old MST
   parts are E/O both \(\{01,02,03,04,05\}\); O/R left
   \(\{02,14,15,23,24\}\), right \(\{01,04,05,13,23\}\);
   E/R left \(\{02,04,05,13,15\}\), right
   \(\{02,04,05,14,23\}\). Each mark is a direct MST edge, so
   its distance, hop count and bottleneck equal one. The strict tree
   ranks are zero and the weak exact-distance ranks count incident
   MST edges. All MST edges are cheap; the single-link ultrametric is
   one off-diagonal, so its strict ranks are zero and weak ranks are
   \(n-1\) at both endpoints.
4. **Saturated cone residuals.** For quartet \(i<j<k<l\) write
   \(A=c_{ij}+c_{kl},B=c_{ik}+c_{jl},Q=c_{il}+c_{jk}\).
   Old-only violations of size two persist through all padding, so
   the corresponding radius is at least \(1/2\) by four-term
   perturbation, and the uniform \(3/2\) off-diagonal matrix attains
   it. The following witnesses are enough. A witness for Supnick
   has adjacent middle indices. Triplets show values **after** the
   old anchor is made expensive.

| Case | Kalmanson | Supnick | Demidenko |
|---|---|---|---|
| E/O both | 1234 (4,2,3), A>B | 1234 (4,2,3), A>B | 1234 (4,2,3), A>B |
| O/R left | 0124 (3,2,4), Q>B | 0125 (4,2,4), A>B | 0125 (4,2,4), A>B |
| O/R right | 0345 (4,2,2), A>B | 0234 (3,4,2), B>Q | 0345 (4,2,2), A>B |
| E/R left | 0123 (3,2,4), Q>B | 0234 (3,4,2), B>Q | 0145 (4,2,3), A>B |
| E/R right | 0124 (4,2,3), A>B | 0124 (4,2,3), A>B | 0124 (4,2,3), A>B |

**REPLAY.** The independent verifier replayed all 48 coordinates and
both exact original-matrix conditional minima at n=9, 10, 12 and 16
for each pair. It also recomputed exact feature equality at n=30,
outside the verifier's size cap for the label DP. These checks test
the construction; the argument gives the unbounded result on these
specific families. No claim of asymptotic population error follows.
