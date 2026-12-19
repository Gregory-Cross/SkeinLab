# Card 0038: 2-opt exclusions versus the forced subtour LP

**Verdict (INFERENCE): Refuted at the minimum possible size, six cities, even for symmetric integer metric costs.** On the explicit six-city instance below, the forced subtour LP is 47, OPT is 48, and the best tour forced to use the marked edge costs 49. All 24 marked-edge tours have a strict 2-opt improvement. A separate eight-city witness even lets every improving move used in the argument remove the marked edge.

## Minimum six-city witness

INFERENCE: Let the cost vector in lexicographic pair order for A,B,C,a,b,c be **[10,10,9,14,14,10,14,4,12,14,12,4,10,10,10]**. The target is Aa. Equivalently, first put zero on the two triangles, −1/2 on Aa, −3 on Bb and Cc, 2 on Ab, Ac, Ba, Ca, and 1 on Bc and Cb. Double these costs and add ten off-diagonal. The resulting costs are positive and satisfy all triangle inequalities: after doubling, a triangle has at most one negative edge (the negative edges form a matching); the right-hand sum is therefore ≥−6 and the left-hand edge ≤4. Adding ten to each edge suffices. Every tour and SEP point has edge mass six, so objective order and strict exchange gains are preserved.

INFERENCE: The weighted prism point below has Aa=1, all three spokes at one and the triangle edges at one half. In the unshifted costs it attains −13/2. No feasible forced point can beat that value: the only negative terms are the three spokes and each has cap one. Thus the shifted LP value is 47. Every tour avoiding Aa costs at least −6; B–A–C–c–a–b–B attains −6. Every tour containing Aa and both Bb,Cc uses at least one other cross edge by parity and pays at least one more unit. If either Bb or Cc is absent it pays at least −7/2. A–a–b–B–c–C–A attains −11/2, proving that the metric OPT and forced integer optimum are 48 and 49.

INFERENCE: In a marked tour, orient A→a; name the remaining top vertices X,Y and bottom vertices i,j in the order they appear. The following table covers all 24 marked tours (six type patterns times four assignments). For each row the two named cuts are disjoint and the listed cross-pair reconnects the two paths to one tour. Gains are strict in the unshifted costs, so also after the metric transform.

| After A,a | Condition | Remove | Insert |
|---|---|---|---|
| X,Y,i,j | all | aX, ij | ai, Xj |
| X,i,Y,j | iY costs 1 | aX, iY | ai, XY |
| X,i,Y,j | iY costs −3 | aX, Yj | aY, Xj |
| X,i,j,Y | all | aX, ij | ai, Xj |
| i,X,Y,j | all | XY, jA | Xj, YA |
| i,X,j,Y | iX costs −3 | Aa, Xj | AX, aj |
| i,X,j,Y | iX costs 1 | iX, jY | ij, XY |
| i,j,X,Y | jX costs −3 | ij, YA | iY, jA |
| i,j,X,Y | jX costs 1 | ij, XY | iX, jY |

INFERENCE: For example, in the penultimate row the insertion costs −3+2 vs. 0; in the Aa-removal row the removed edges cost 1−1/2 vs. 0. In the XiYj row with iY a spoke, Yj and aX cost 1+2, while aY and Xj cost 2−3. The other rows follow from the same 0/1/2/−3 fixed table. Source items below provide every exact witness.

SOURCE: Frozen independent enumeration tested all 60 undirected tours, all 24 containing Aa, 31 representative shores and all metric triangles. All 24 had a strict improvement by re-pairing two edges; only 10 had any such improvement that drops Aa. Thus this is an exception for the actual 0035 definition, not a claim about the stronger deletion predicate at six cities. The n≤5 proof below makes the six-city threshold exact for X2.
## Definitions and prior evidence

SOURCE: Card 0035, public commit c831e9cfad31bf0313c1021ad55085efbece349d, REPORT.md and FREEZE.md: on the complete undirected graph, e is in X2 when no tour containing e is 2-local optimal. A cheaper neighbor may keep e. Neighbors replace at most two edges; ties do not improve. Let SEP have 0≤x≤1, x(δ(v))=2, x(δ(S))≥2 on all nonempty proper shores, and force x_e=1 for LP_e. OPT is the minimum over all tours. Costs in the witnesses below, after explicitly stated uniform shifts, are nonnegative symmetric integer metrics.

SOURCE: Sealed SkeinB2 LEMMAS.md §§3.0–3.3 defines the families, identifies the best bound over all forced-subtour dual solutions with LP_e by strong duality, and reports completeness for n≤5. This report gives an independent proof of that lower boundary below. The 0035 random observation at n=7,8 is compatible with these explicitly constructed exceptions.

## A reusable description of the fractional prism point

INFERENCE: Take top triangle ABC, bottom triangle abc, and matching spokes Aa, Bb, Cc. Give each spoke weight one and each triangle edge weight one half. The degree is two. A proper shore with no crossing spoke splits both triangles, yielding cut weight ≥2. A shore with one crossing spoke splits at least one triangle and gets ≥1+1. At least two crossing spokes suffice immediately. Subdividing any unit edge into a unit path preserves the degree and box conditions and all subtour inequalities: if the shore separates some but not all old vertices, the new crossing contribution is at least the old one; if all old vertices are on one side, any nonempty block of new internal vertices on the other side cuts the path at least twice.

INFERENCE: The cheap base graph G is this prism minus Aa and BC. It has no spanning A-to-a path. Otherwise adding Aa would give a prism Hamilton cycle using Aa and omitting BC. Such a cycle must cross between the two triangles an even positive number of times, necessarily twice, through Aa and exactly one of Bb or Cc. Its path on the top triangle runs from A to B or C, spans all three vertices and must use BC.

## Eight-city integer-metric witness

INFERENCE: Before shifting, assign cost 0 to the seven edges of G and to pA and qa, cost 4 to e=pq, and cost 3 to every other edge of K8. The forced LP witness is the weighted prism point with Aa subdivided into A–p–q–a. Among its positive coordinates, only pq (weight one) and BC (weight one half) have positive cost. Its value is 11/2. For an independent lower bound, let y be total LP weight on cost-3 edges and r_i that weight incident to i. Degree at B,C (and cap one on Bb,Cc) gives x_AB≥1−r_B and x_AC≥1−r_C. Degree at A gives x_pA+r_A≤r_B+r_C. Degree at p gives x_pA+r_p=1 since x_pq=1. Thus 1≤r_B+r_C+r_p−r_A≤2y. This proves LP_e=11/2 without depending on a numerical solver.

INFERENCE: A tour avoiding pq must use at least one cost-3 edge at each of p and q; a tour through pq must either use a cost-3 spoke or an expensive base edge (by the no-path fact above). The tour p–A–C–c–b–B–q–a–p attains 6 without e. The tour p–q–a–c–b–B–C–A–p attains 7 through e. Thus OPT=6 and forced integer optimum=7.

INFERENCE: Orient a tour through e as p,q,v1,…,v6,p. Cutting pq and vi–v(i+1), and inserting p–vi and q–v(i+1), creates one tour, not two cycles: the removed edges separate paths q,…,vi and v(i+1),…,p, and the insertions join opposite ends. If a base-path edge costs 3, the swap saves at least 4+3−6=1. Otherwise the base path is cheap and cannot have (v1,v6)=(a,A); take the outgoing path edge at A if A≠v6, or the incoming path edge at a if a≠v1. One inserted spoke is free and the other costs at most 3, whereas removing pq saves 4. Hence every e-tour has a strict 2-opt improvement dropping e, stronger than X2.

INFERENCE: Add 4 to all off-diagonal costs: distances are 4,7,8, satisfying the triangle inequality; every feasible tour or subtour LP point has total edge weight eight, so all relevant objective values shift by 32 and all exchange signs are unchanged. Exact metric values are OPT 38, forced LP 75/2, forced integer optimum 39.

SOURCE: Exact frozen witness replay enumerated 2,520 undirected tours, all 720 e-tours and 127 representative shores. Every e-tour has a strict two-edge removal of e; all shores, degree, bounds, costs and triangles passed. See logs/witness.log.

## Why the proposed general proof cannot work

INFERENCE: The strict improving swap may exist for every integral tour through e, yet a fractional point can use the two triangles at half weight and pay for only half of the obstruction edge. The primal witness forbids any feasible dual value above OPT by weak duality. This is not a solver limitation, an X2 tie or an artifact of leaving e in the improving neighbor.

## The lower boundary n≤5

INFERENCE: With n≤5, a smaller cut shore has size at most two. For a singleton the cut is a degree row; for a pair it is 4−2x_uv≥2. Thus SEP is the degree-box polytope. At any extreme point its fractional edges have minimum fractional-support degree two: one fractional edge cannot supply an integral residual degree. If a component has more edges than vertices, the unoriented incidence equations have a nonzero supported kernel, contradicting extremality by a sufficiently small perturbation of either sign. Otherwise the component is a cycle; even cycles also admit an alternating perturbation. Thus each fractional component is an odd cycle with residual degree one at its vertices (two fractional weights summing to an integer). The number of such vertices is even: each contributes exactly one incident unit edge and each other vertex contributes exactly two, whose total is twice the number of unit edges. Two disjoint odd cycles need at least six vertices. Hence there are no fractional vertices for n≤5. Integral degree-two graphs on 3–5 vertices are single cycles. The forced LP is a face; if X2 excludes e, no optimum contains it, so LP_e>OPT.

## Recheck of Card 0035

SOURCE: A second LP formulation eliminated e, used internal-edge inequalities obtained from the degree equations instead of cut-form rows, and used HiGHS-IPM rather than 0035's dual simplex to propose solutions. Every reported optimum was checked as exact rational primal/dual equality. A separate undirected-tour enumeration supplied the labels.

SOURCE: All 38 random X3 positive controls passed at the original exact values: 35 equalities and three strict gaps below OPT. Both adaptive hits and the prism also passed. The six prospectively selected X2 rows, in (cohort, draw, edge index, OPT, LP_e) order, are (n7,0,2,0,2), (n7,1,0,2,5), (n8a,0,5,7,9), (n8a,1,1,7,9), (n8b,0,0,10,13), (n8b,1,0,19,22). An unplanned superset was computed by the verifier: all 323 X2 edges in the first ten draws of each cohort, with 323 strict passes and minimum margin one. The extra 317 are supplementary, not preregistered estimates.

SOURCE / LIMIT: The X2 draws were regenerated from the frozen public seeds; the private original per-row tape and the original 1/2-margin row were not replayed. All original 38 X3 rational certificates are in public raw hit artifacts and were checked in addition to recomputation. No n=9–10 adversarial search ran because the hand proof and fixed checks settle the minimum. No novelty claim beyond the scoped result. The controls are from 0035 and were not refit or reclassified in response to the new witness.
