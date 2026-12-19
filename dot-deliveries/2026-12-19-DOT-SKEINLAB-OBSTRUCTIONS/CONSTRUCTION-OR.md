# Two-matrix optional/required collision at every size n ≥ 7

**INFERENCE (constructive claim for frozen V1, hence V0).** Use two
six-city templates L and R and write k=n−6 ≥ 1. All edges except the
ones listed cost two; the listed edges initially cost one, and the
diagonal is zero.

| Template | Initial cost-one edges | Anchor | Marked edge |
|---|---|---|---|
| L | 01, 02, 14, 15, 23, 24, 34, 35, 45 | 01 | 15 |
| R | 01, 04, 05, 12, 13, 15, 23, 34, 35 | 12 | 05 |

For each template, give its anchor (a,b) cost two and substitute the
new cost-one path (a–z_1–…–z_k–b), with (z_i=5+i).
All other new edges have cost two. Each resulting instance has exactly
9+k cost-one edges.

## Labels

Every cost-one tour on L uses anchor 01 before replacement because 0
has cheap degree two. The tours (0,1,5,3,4,2,0) and
(0,1,4,5,3,2,0) show marked 15 optional. On R, degree-two vertices
4 and 2 force the path (0–4–3–2–1), with sole completion (1–5–0).
Thus the anchor 12 and marked 05 are required. All k new vertices
have cheap degree two; contraction of the replacement path is a
bijection on cheap tours for the same reason as in FAMILY-PROOF.md.
Thus L and R both have OPT=n and the marked edges remain optional
and required, respectively. Explicit conditional optima are (n,n) on
L and (n,n+1) on R: for the avoiding optimum on R, extend the
cost-seven original tour (0,1,2,3,5,4,0), which uses anchor 12 and
pays cost two only on 45.

## Agreeing V0 fields and V1 tree fields

Global scalar costs agree since both matrices have the same n and
number of cost-one edges. Both marked edges cost one and their
endpoints all have cheap degree three after subdivision. Thus the
original cost ranks, ties and flags agree. In both matrices the
canonical degree dual has value n and pointed reduced cost zero.
Each cost-one Hamilton cycle gives a cheap nonroot spanning path,
so the fixed unforced 1-tree bound is n. On L the nonroot marked edge
15 can be put into a cheap spanning tree: add it to the cheap nonroot
path if necessary and delete another edge on the resulting cycle.
Complete with two cheap root stubs. On R the marked edge 05 is
already on the cheap tour. Hence both fixed forced 1-tree values
are n with alpha zero.

In lex Kruskal's tree on L, edges 14 and 15 are chosen, and the
new connector (1,z_k) is also chosen. When k≥2 it attaches an isolated
new endpoint before any new–new edges. When k=1 it links two old
components before old edge 24 is encountered: (0,z_1) has already
been chosen but (2,3) and (2,4) have not. No other tree edges touch
1 or 5, so the marked endpoints have tree degrees (3,1).
On R the lex tree uses 01,04,05 at vertex 0 and only 05 at vertex 5;
the anchor replacement touches neither endpoint. Thus both marked
edges are MST edges with path sum, hops and bottleneck one, and
endpoint strict/weak path ranks 0 and sorted (1,3). All entries of
the single-link ultrametric off the diagonal are one; its ranks
also agree.

## Agreeing proximal fields

Both Gabriel and relative-neighbourhood cost proxies on this palette
equal the relation which keeps every cheap edge, and every dear edge
with no common cheap neighbour. First remove the anchors and inspect
only old vertices. On L the two old proxy-neighbour sets are {0,4,5}
at 1 and {0,1,3,4} at 5, with intersection {0,4}. On R they are
{1,2,4,5} at 0 and {0,1,3} at 5, with intersection {1}.

If k≥2, these old sets cannot change, since no new vertex is cheap
adjacent to two old vertices. On L, the vertex 1 is proximal to all
new vertices except (z_{k-1}) (shared cheap neighbour (z_k)),
and 5 is proximal to all except (z_k) (shared cheap neighbour 1).
On R, both 0 and 5 are proximal to all new vertices except (z_1)
(shared cheap neighbour 1). In each case the two proxy degrees sort
to (k+2,k+3), and the common count is k: (2+(k-2)) on L or
(1+(k-1)) on R. The marked edges themselves, both cheap, are present.

If k=1 the old L edge 01 is blocked as a proxy edge by the new common
cheap neighbour (z_1). The marked endpoint 1 gains (z_1) as a
proxy neighbour (cheap) while the marked endpoint 5 does not
(witness 1). The degrees are thus 3 and 4 and the common count is
one. On R both marked endpoints see (z_1) blocked by the common
cheap neighbour 1, leaving degrees 4 and 3 with common count one.

## Agreeing cone distances

These fixed-order distances are all 1/2 in both matrices. On L, the
quadruple (0,1,2,5) violates A≤B by 2, an inequality in all three
cones. On R (0,3,4,5) violates A≤B by 2 for Kalmanson and Demidenko,
and (0,2,3,4) violates B≤Q by 2 for Supnick. Both Supnick witnesses
have adjacent middle labels, preserved since new labels are appended.
The four-distinct-coefficient inequality gives radius at least 1/2;
the uniform 3/2 matrix gives radius at most 1/2.

All 48 V1 coordinates therefore agree. The templates alone at n=6
do not have equal V1 (their Demidenko residuals differ). This does
not contradict the separately found n=5 and n=6 optional/required
collisions between other matrices.

**Finite replay (supplementary).** Exact features matched at
n=7,8,9,10,12,16,30. The hand proof covers all n≥7; for n>16 this
is a mathematical certificate, not a claim about the finite DP
receipt interface.
