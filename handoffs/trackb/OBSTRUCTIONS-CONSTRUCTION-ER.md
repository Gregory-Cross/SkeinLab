# Equal all 48 exact features, opposite forced-edge labels, at every size n ≥ 6

**INFERENCE (constructive claim, limited to V1 at the frozen definitions).** For
each n ≥ 6 the following single complete labelled symmetric {1,2} instance has
two cost-one edges with identical V1 features, one excluded and one required.
Since V0 is a projection, that vocabulary also cannot distinguish them.
No numerical tolerance or appeal to a large-n DP is needed for the family.

Write k=n−6. The cost-one graph on vertices 0,…,5 initially has edges
01, 03, 05, 13, 14, 23, 24, 25 (abbreviating unordered pairs). If k>0,
replace 24 by the cost-one path 2–6–7–…–(5+k)–4; the edge 24 itself becomes
cost two. All other edges of the complete graph have cost two and the
diagonal is zero. The two marked edges are e=01 and f=03.

## Labels and exact conditional optima

Vertices 4 and 5 in the six-vertex cost-one graph have degree two, forcing
the path 1–4–2–5–0. The only completion through the remaining city 3 is
0–3–1. If k>0 the k new degree-two cities force the full replacement path;
contracting it gives a bijection on cost-one Hamilton cycles. Thus the
optimum is n, the unique unoriented cost-one cycle avoids e=01 and uses
f=03, and the bounded LP/1-tree scope applies.

The two six-city tours (0,1,4,2,5,3,0) and
(0,1,3,4,2,5,0) respectively force e and avoid f, paying cost two
exactly once (on 35 and 34, respectively). Both use 24, so subdividing
24 gives cost n+1 tours with the same properties at every size. A tour
cost below n+1 is possible only if all n edges cost one. Therefore
((m_{in},m_{out})(e)=(n+1,n)) and
((m_{in},m_{out})(f)=(n,n+1)).

## V0 equality

Global fields coincide because the matrix is the same. Costs of e and f
are both one. Each of the vertices 0, 1 and 3 has exactly three cost-one
neighbours, so the endpoint multisets and strict/weak tied ranks and
nearest-neighbour flags agree. The common fixed dual prices are (1/2)
and pointed reduced cost zero. Removing vertex 0 from the displayed
cost-one Hamilton cycle leaves a cost-one spanning path on the other
vertices. With that path, the root-0 attachment pair can include either
of e and f, using a second cost-one attachment (root degree three).
Hence the minimum root-0 1-tree and both forced root-0 minima are n,
with (alpha=0) on both edges. No claim is made about an independently
re-optimised forced Held–Karp bound.

## Extra V1 equality

- **Pointed Gabriel and relative-neighbourhood proxies.** On the {1,2}
  palette both proxies include all cost-one edges. A cost-two edge is
  present in either proxy iff its endpoints have no common cost-one
  neighbour. Among the old vertices, the proxy neighbours of 0, 1, 3
  are exactly their cost-one neighbours {1,3,5}, {0,3,4}, {0,1,2}.
  The six other pairs touching these three endpoints (02,04,12,15,34,35)
  stay blocked via witnesses (3,1,3,0,1,0), respectively. The common old
  neighbour is 3 for e or 1 for f. When k=0 all three proxy degrees
  are three and the common-neighbour count of each target is one.
  When k=1 the single new vertex is proximal to 0 and neither 1 nor
  3; degrees become 4,3,3 and the common count remains one.
  When k≥2, 0 is proximal to all k new vertices, 1 to all except the
  one adjoining 4, and 3 to all except the one adjoining 2. These
  exceptions are distinct and give the degree triple (k+3,k+2,k+2)
  and common count k for each target. In each case the proximate
  membership, sorted degrees and common count coincide for e,f.
- **Lexicographic cost MST.** With and without 24 the lex Kruskal MST
  on the six old cities is
  (T=\{01,03,05,14,23\}); the old edge 24, if present, is processed
  after these edges and is not accepted. If k=1 the two old-to-new
  edges are (2,6) and (4,6); the first joins the new vertex and the
  second would close a cycle. If k≥2, the two old-to-new edges have
  distinct new endpoints. They can only attach isolated new end
  vertices during the old-edge phase, and new-to-new edges are
  lexically after old-vertex pairs. Thus the old part of the MST
  stays T, and no new MST edges touch 0, 1 or 3. Both e,f are MST
  edges with path cost, hops and bottleneck one. Strict ranks are
  zero; weak ranks are the incident MST degrees, sorted as (2,3).
  All MST edges cost one, so all distinct-vertex single-link
  ultrametric entries are one, with tied endpoint ranks.
- **Exact ordered cone residuals.** These three residuals already
  agree as matrix-global features. Here they are also exactly 1/2,
  without any fallback. On ((i,j,k,l)=(0,2,3,5)) the required
  inequality (c_{02}+c_{35}≤c_{03}+c_{25}) is violated by two and
  appears in all three cones, including Supnick since 2,3 are
  adjacent middle indices. An off-diagonal ℓ∞ perturbation of size
  t changes its four-term gap by at most 4t. Thus t≥1/2 is necessary;
  assigning 3/2 to every off-diagonal entry attains t=1/2.

This proves equality of all V1 coordinates and different exact labels
for each n≥6. Grouping or relabelling changes that are not part of the
frozen vocabulary are not covered. These are explicit instances with
two target edges, not a positive density, generalisation, or universal
statement about other fits.

**Finite replay (supplementary).** Exact feature recomputation agreed at
n=6,7,8,9,12,16,30; the proof, not those observations, justifies all sizes.
