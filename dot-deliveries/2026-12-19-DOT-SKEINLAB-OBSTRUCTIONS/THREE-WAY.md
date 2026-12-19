# A three-label V1 exact collision for every n ≥ 7

**INFERENCE (for the frozen features and the stated tie rule).** For
each n≥7, construct three marked TSP instances with an identical
full V1 tuple and pairwise distinct labels. On the uniform
distribution over just these three marked instances, every
deterministic or randomized classifier that sees only V1 has
exactly 2/3 error if it always outputs one of the three legal
labels. This is an adversarial finite distribution, not an
estimate of generalisation error on other instances.

Use the following six-city templates with cost one on their
listed edges, cost two on unlisted off-diagonal edges, and zero
diagonal. Write k=n−6≥1. In each template, replace the cheap
anchor a,b by the cost-one path (a–z_1–…–z_k–b), with (z_i=5+i).
The old anchor and every other new off-diagonal pair cost two.

| Template | Cheap edges before subdivision | Anchor | Marked edge |
|---|---|---|---|
| X | 02,03,04,13,14,15,25,35 | 13 | 15 |
| O | 01,03,04,13,14,23,25,45 | 01 | 04 |
| R | 02,04,05,12,15,23,34,45 | 04 | 05 |

## Labels and exact conditional optima

- **X.** Vertices 2 and 4 have cheap degree two, forcing
  (5–2–0–4–1). Completion through 3 forces 13 and 35 and
  avoids 15. A cost-one tour therefore exists, but none uses 15.
  The tour (0,2,5,1,3,4,0) uses 15 and 13 and pays two
  only on 34.
- **O.** Cheap degree-two vertices 2 and 5 force (3–2–5–4).
  Every completion through 0 and 1 uses 01. The cheap tours
  (0,1,3,2,5,4,0) and (0,1,4,5,2,3,0) use and avoid the
  mark 04, respectively.
- **R.** Cheap degree-two vertices 1 and 3 force
  (5–1–2–3–4). Completion through 0 forces 04 and 05.
  The tour (0,2,1,5,3,4,0) avoids the mark, uses 04,
  and pays two only on 35.

Each old tour exhibited above uses its cheap template anchor. In
the expanded matrix, new cities of cheap degree two force the full
replacement path; contraction gives a bijection on cheap tours.
All explicit tours extend with the same number of dear edges.
Because a tour with cost below n+1 must use only cheap edges, the
three exact ((m_{in},m_{out})) values are ((n+1,n),(n,n),(n,n+1)).

## Matching coordinates

- **V0.** All three have n vertices and 8+k cheap edges.
  The targets are cheap and have cheap-degree pair (3,3)
  in each instance because subdivision preserves the cheap degrees
  of all old cities. The LP optimal dual and reduced costs
  therefore agree. Each cheap Hamilton tour supplies a cheap
  nonroot spanning tree and two cheap root attachments. A
  marked nonroot edge can be inserted into a cheap spanning
  tree in exchange for one cheap edge on its fundamental cycle,
  and a cheap marked root edge can be selected along with another
  cheap root edge. Thus the fixed unforced and forced 1-tree
  totals are all n and all alpha values zero.
- **Tree.** After removing the anchor and before attaching
  new vertices, the old lex MSTs are respectively
  (02,03,04,14,15); (03,04,13,23,25); (02,05,12,23,34).
  In each case a is the first marked endpoint, and the degree
  pair in that old tree is (2,1), with all three marks present
  as tree edges. For k≥2 both old-to-new connectors are chosen
  to separate fresh ends before any new–new edge. For k=1
  the first connector at a is chosen, and the second at b
  arrives after a and b are in the same component, so is skipped.
  (For X it arrives after 14 and 03; for O after 03 and 13;
  for R after 02,23,34.) The old tree remains and the marked
  degree pair becomes (3,1); no subsequent new–new edge is
  incident to an old vertex. The target path cost, hops and
  bottleneck are all one, and the strict/weak rank pairs are
  (0,0) and (1,3). The single-link ultrametric is one off-diagonal.
- **Proxies.** On the palette the two cost proxies agree:
  a cheap edge is present; a dear one is absent precisely when
  there is a common cheap neighbour. Considering only old vertices
  after anchor deletion, X has target neighbourhoods {4,5}
  and {1,2,3}; O has {3,4} and {0,1,5}; R has {2,5}
  and {0,1,4}. All have sizes (2,3) and intersection empty.
  The marked endpoint a is cheap to no other anchor endpoint
  after anchor deletion; the second marked endpoint is
  cheaply adjacent to both anchors. For k≥2, a is proximal
  to all new vertices except (z_2) (common cheap neighbour
  (z_1)); the second endpoint is proximal to all except
  (z_1,z_k). No other old proxy memberships change because
  the new vertices each have at most one cheaply adjacent old
  vertex. Both degrees are (k+1); the new common count is
  (max(0,k-3)). For k=1, a gains its cheap attachment and
  the other marked endpoint does not (the new vertex is
  blocked by a); no old proximal marked pair is newly blocked
  since the old anchor was already blocked and the other
  marked endpoint was not addressed by the new vertex.
  The degrees become (3,3), common count zero. Both proxies
  contain the target in each case, since it is cheap.
- **Cone residuals.** The old quadruples (0,1,2,4) for X
  and (0,1,2,5) for R, after anchor deletion, have A−B=2
  and adjacent middle labels. In O, (0,1,3,4) has A−B=2
  for Kalmanson/Demidenko, and (0,2,3,5) has A−B=2 for Supnick.
  Appending new labels preserves all four-point gaps and
  required adjacencies. Each exact off-diagonal ℓ∞ residual is
  therefore 1/2: the violated row proves the lower bound and
  constant off-diagonal 3/2 attains it.

These proofs cover all 48 V1 coordinates and all n≥7. In the
uniform triple, V1-only output probabilities are the same for
each of the three points. Their three correctness probabilities
sum to one, so the mean error is 2/3. The three templates
without any subdivision need not have equal V1.

**Finite replay (supplementary).** See pump-tri.json and
pump-tri-replay.log; large-n claims here come from the hand proof,
not from extending the finite DP's advertised n cap.

## The finite n=6 bridge

The complete labelled census found this three-label exact fibre
before it had inspected 5,944 of the 32,768 palette masks. The
n=4 and n=5 searches exhausted all masks and had no triple; this
sets the minimum n=6 in the stated domain. A short certificate for
the bridge is:

| Label | Cheap edges | Mark | Lex MST |
|---|---|---|---|
| Excluded | 01,02,04,05,12,13,15,23,34 | 02 | 01,02,04,05,13 |
| Optional | 01,02,04,05,12,14,15,23,34 | 04 | 01,02,04,05,23 |
| Required | 01,02,03,05,12,15,23,24,34 | 03 | 01,02,03,05,24 |

The excluded template's degree-two cheap vertices 4 and 5 force
(1–5–0–4–3); completion through 2 gives the unique cheap tour
and omits 02. The forced tour (0,1,5,4,3,2,0) pays 7.
In the optional template, (0,4,3,2,1,5,0) and
(0,2,3,4,1,5,0) cost 6, one with and one without 04.
In the required template, degree-two cheap vertices 4 and 5
force (2–4–3) and (0–5–1). The two paths must be joined
into one cycle and the endpoint 1 can only join cheaply at 2,
so 03 is required; (0,3,4,2,1,5,0) costs 6 and
(0,1,2,3,4,5,0) avoids it at cost 7.

All marks are cheap root edges. In each matrix the nine cheap
edges and endpoint cheap degrees (3,4) give the same original
scalar/rank fields. The listed MSTs give endpoint degrees
(1,4) and all targets are tree edges. The two proxy endpoint
sets have respective sizes (4,3), with common count one:
({1,2,4,5},{0,1,3});
({1,2,4,5},{0,1,3});
({1,2,3,5},{0,2,4}).
The LP and fixed 1-tree controls equal the bounds and
pointed differences proved above.

Finally, (0,1,2,5) witnesses A−B=1 in all three matrices.
For either the Kalmanson or the Demidenko cone, a radius-1/4
feasible matrix starts by giving every cheap edge 5/4 and
every dear edge 7/4, then applies these overrides:

| Label | Edges set to 3/4 | Edges set to 9/4 |
|---|---|---|
| Excluded | 01,05,12 | 35 |
| Optional | 01 | 35 |
| Required | 01,05,23 | 14 |

Each resulting matrix satisfies both families of four-index
inequalities, verifiable on the 15 quadruples of six labels.
The radius lower bound 1/4 follows from A−B=1. For Supnick,
(0,2,3,4) on the excluded and optional inputs and (0,3,4,5)
on the required input have B−Q=2; the uniform off-diagonal
3/2 matrix shows radius exactly 1/2. Thus all V1 values
agree also at n=6, and the same exact 2/3 three-point error
holds there.
