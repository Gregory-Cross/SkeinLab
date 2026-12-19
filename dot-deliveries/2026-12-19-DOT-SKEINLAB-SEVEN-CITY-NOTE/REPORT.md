# Seven cities separate strict direct 2-opt deletion from the forced subtour LP

**Verdict (INFERENCE, proved): the least size is seven.** If every tour using a marked edge has a strict 2-opt improvement that drops the edge, then the forced subtour LP strictly exceeds the tour optimum for $3\le n\le6$. On a seven-city integer metric, the forced LP and tour optimum both equal $72$, while the best marked tour costs $73$. The same construction gives a seven-city integer metric with a strict LP *underbid*, $143<144<145$. Both certificates replay exactly.

## 1. The two premises and the conclusion being tested

**SOURCE.** Card 0038 defines $X_2(e)$: every tour containing $e$ has a strictly cheaper tour obtained by changing at most two edges. The better tour may keep $e$. Card 0055 instead requires **strict direct deletion**, denoted $D_2(e)$: for every tour $T$ containing $e$ there is a tour $T'$ obtained by removing $e$ and one other edge and reconnecting the two paths, with $e\notin T'$ and $c(T')<c(T)$. Tours are undirected Hamilton cycles on the complete simple graph. Ties do not count. See [pinned sources P1–P3](REFERENCES.md#skeinlab-pins).

**INFERENCE.** Write $P_n$ for the degree-and-box polytope, with $x(\delta(v))=2$ and $0\le x_f\le 1$. Here $\delta(S)$ consists of edges with one end in $S$, and $x$ of an edge set denotes its total weight. Define the subtour-elimination polytope $S_n=P_n\cap\{x:x(\delta(S))\ge 2,\ \varnothing\ne S\subsetneq V\}$. Set
$$
L_e=\min\{c\cdot x:x\in S_n,\ x_e=1\},\qquad
O=\min_{T}c(T),\qquad O_e=\min_{T\ni e}c(T).
$$
A **strict forced-LP certificate** for deleting $e$ means $L_e>O$; a lower bound above the cost of an available tour would be sufficient as well. Both $X_2(e)$ and $D_2(e)$ imply $O_e>O$, with $D_2(e)$ the stronger premise. The question is whether $D_2(e)$ also implies $L_e>O$.

**INFERENCE (compare P2).** If the forced LP has even one integral optimum, its incidence vector is a tour containing $e$: every vertex has degree two, and the subtour cuts forbid multiple components. Then $X_2(e)$ suffices for $L_e>O$. The proof below treats the remaining fractional possibility, not only integral forced faces.

## 2. No counterexample on at most six cities

**INFERENCE · Degree-box vertices.** At a vertex of $P_n$, each vertex of the *fractional support* (only edges strictly between zero and one) meets at least two fractional edges: one such edge alone cannot fill an integral degree deficit. A connected component with more edges than vertices gives a nonzero direction in the kernel of the unoriented incidence matrix on that support; a small perturbation with either sign remains feasible. Otherwise minimum degree two makes the component a cycle. An even cycle likewise has a two-sided alternating perturbation. Thus the fractional components are odd cycles. At each fractional vertex the two fractional weights sum to one, so there is one incident unit edge and both fractional weights are $1/2$ (successively solve along the odd cycle). Each other vertex meets two unit edges. The number of fractional vertices is therefore even, by summing unit-edge incidences, and any fractional point that is a vertex requires at least two odd cycles.

**INFERENCE · Up to five.** There are no such fractional vertices for $n\le5$, and an integral degree-two simple graph there is a single cycle. No cut beyond the degree and box is needed: a smaller shore has size at most two, and for size two the cut weight is $4-2x_{uv}$. The hyperplane $x_e=1$ is a face because $x_e\le1$ already holds. Its minimum is attained at a tour, so $D_2(e)$ gives $L_e>O$.

**INFERENCE · Six before the cuts.** The fractional support can only be two vertex-disjoint triangles. The unit edges must be a matching across them (all internal edges are already fractional), giving a prism with half edges on each triangle and unit spokes. The integral vertices are tours or two disjoint unit triangles. The prisms are vertices: fix their zero and unit edges at bounds, then the triangle-degree equations determine all six halves. Each prism satisfies every cut. If no unit spoke crosses a proper cut, both triangles split and contribute one each. If one spoke crosses, at least one triangle splits. If at least two spokes cross, their contribution suffices.

**INFERENCE · Why the ten $3\!:\!3$ cuts create no further vertices.** The other cuts follow from degrees and box as before. A $3\!:\!3$ cut through the partition $A,B$ cuts off only the disconnected vertex $y$ with triangles on exactly $A$ and $B$. Another disconnected partition contributes four unit edges across $A,B$, and all tours and prisms satisfy the cut. To see it introduces no new vertices, work in the polytope after any earlier $3\!:\!3$ cuts and take a point $x$ close to $y$ in the relative interior of any edge from $y$. Let $M=(x_{ab})_{a\in A,b\in B}$ be its cross matrix, of mass $m$ with $0<m<2$. Zero mass would force all triangle edges to be one, giving $x=y$. In each triangle, the decreases from one on its three edges are nonnegative and total $m/2$ by the degree equations. Each row or column of $M$ has mass at most $m/2$, since its mass is the sum of the two internal decreases at its vertex.

Scale $M$ to mass two. Append a column of row deficits to one, a row of column deficits to one, and a zero in the bottom-right corner. The resulting $4\times4$ matrix is doubly stochastic. It decomposes into permutation matrices on its support: every set of rows has at least as many supported columns by summing the row mass, so Hall's condition supplies a permutation. Subtract the smallest entry along it and repeat on the residual of equal row and column masses; each step removes a positive entry. No supported permutation uses the bottom-right corner, so each contributes two cross edges with distinct ends in $A$ and distinct ends in $B$.

Delete the edge between the two selected ends in each old unit triangle, then insert the two cross edges. This gives a tour $T_i$ crossing the cut twice. The internal decreases of $x$ are uniquely determined by its cross row and column sums: the three incident-sum equations on a triangle have an invertible coefficient matrix. Consequently the decomposition on the cross block extends to the full vector:
$$
x=(1-m/2)y+(m/2)\sum_i \lambda_i\,\chi^{T_i},\qquad
\lambda_i\ge0,\quad\sum_i\lambda_i=1.
$$
All $T_i$ are feasible before the cut, even with earlier cuts in place. Since $x$ is in a one-dimensional face, each positive-weight $T_i$ belongs to that face, and, being a vertex other than $y$, is its other endpoint. Each old edge out of $y$ therefore ends at cut weight exactly two. Adding a halfspace can create a vertex only at a strict intersection in the interior of an old edge: in a face of dimension at least two, a single new hyperplane still leaves a direction in the face. Thus the cut introduces no vertex. Applying this at every $3\!:\!3$ cut shows that $S_6$ has only tours and prisms as vertices. The argument does not assume the forced LP has a tour optimum.

**INFERENCE · The prism obstruction.** A vertex of the forced face is a vertex of $S_6$. If a prism minimizes it, the mark is a unit spoke. Relabel its triangles as $012$, $345$, and its spokes as $03$, $14$, $25$, with mark $03$. Subtract vertex costs $\pi_u+\pi_v$ from each edge $uv$, choosing the three potentials per triangle to make all three internal costs zero. The three equations are invertible on each triangle; every degree-two objective shifts by the same $2\sum_v\pi_v$. Write $w_0,w_1,w_2$ for the new spoke costs, and $W=w_0+w_1+w_2$ for the prism cost. Suppose $W\le O$ in these shifted units. For each omitted spoke $i$, the other two spokes form a tour with a spanning path inside each triangle, of cost $W-w_i$, so $w_i\le0$. For each nonspoke cross edge $f$, the three spokes together with $f$ form a four-crossing tour after joining the two unsaturated vertices within each triangle, so $W+c_f\ge W$ and $c_f\ge0$. These internal joins give a single tour: the cross-only graph is a three-edge path plus the remaining spoke, and the joins connect their ends.

In the marked tour $0,3,4,5,2,1,0$, the only possible direct 2-opt partners of $03$ are $45,25,12$. The gains (old cost minus new cost) are respectively $w_0-c_{04}$, $w_0+w_2-c_{05}-c_{23}$, and $w_0-c_{13}$. All are nonpositive. So no marked prism can attain $L_e\le O$ when $D_2(e)$ holds. The integral-attainer argument covers all other vertices, proving the lower bound on the first counterexample size.

## 3. A seven-city certificate you can check by hand

**SOURCE (P3).** For vertices $0,\dots,6$, use the following upper triangle, with mark $06$.

| $a\backslash b$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 12 | 12 | 16 | 13 | 13 | 12 |
| 1 | | 12 | 16 | 8 | 16 | 11 |
| 2 | | | 16 | 16 | 8 | 11 |
| 3 | | | | 12 | 12 | 8 |
| 4 | | | | | 12 | 12 |
| 5 | | | | | | 12 |

**INFERENCE · Metric and direct deletion.** Every edge cost is in $[8,16]$, so all triangle inequalities hold. Orient any marked tour as $0,6,a_1,a_2,a_3,a_4,a_5,0$. For any successive $a,b$ on the five-vertex path, remove $06,ab$ and insert $0a,6b$, joining the distinct remaining paths into a single tour. Its gain is $12+c_{ab}-c_{0a}-c_{6b}$. The directed pairs $a\to b$ with gain $\le0$ are exactly:

| $a$ | Non-improving successors $b$ |
|---|---|
| 1 | 4 |
| 2 | 5 |
| 3 | 4, 5 |
| 4 | 1, 5 |
| 5 | 2, 4 |

If all four tested adjacencies of a tour were non-improving, vertex 3 would have to begin the five-vertex path (there is no incoming arc). Then 1 can only use 4 as another path vertex next to it, and 2 can only use 5. Neither can be internal in a path with distinct vertices, so both would have to end the path, a contradiction. This proves strict direct deletion for every marked tour without using the replay to establish coverage.

**INFERENCE · Primal.** Put value one on $06,36,14,25$ and $1/2$ on the three edges of each of $012$ and $345$; put zero elsewhere. This is the six-city prism with $03$ replaced by the unit path $0,6,3$. Its degrees are two and it has $x_{06}=1$. For a cut separating old vertices, the path crosses at least as much as the old unit edge; a proper cut separating only the subdivision vertex crosses twice. Thus it satisfies all subtour inequalities. Its cost is $36+36=72$.

**INFERENCE · Dual.** Give degree multiplier $\alpha_v=6$ for $v=0,\dots,5$ and $\alpha_6=5$. Give the forcing equality multiplier $+1$; set subtour multipliers to zero. Give upper-bound multipliers $\beta_{14}=\beta_{25}=-4$ and $\beta_{36}=-3$, all others zero, as appropriate for minimization with $x_f\le1$. For each edge $uv$, the left-hand side $\alpha_u+\alpha_v+\mathbf1_{uv=06}+\beta_{uv}$ does not exceed $c_{uv}$. The nonzero slacks $r_{uv}=c_{uv}-\alpha_u-\alpha_v-\mathbf1_{uv=06}-\beta_{uv}$ are 4 on $03,13,15,23,24$ and 1 on $04,05,46,56$. By weak duality this proves $L_{06}\ge2(6\cdot6+5)+1-4-4-3=72$. Together with the primal, $L_{06}=72$. No cut is needed in the dual; the **primal** nevertheless satisfies every subtour cut.

**INFERENCE · Tour minima.** For any tour vector $x$, the same multipliers and slacks give the identity
$$
c\cdot x=71+x_{06}+4(1-x_{14})+4(1-x_{25})+3(1-x_{36})+\sum_f r_f x_f .
$$
Equality to $71+x_{06}$ would demand all of $14,25,36$ and no positive-slack edge. Then the second selected edge at 6 must go to $0,1,$ or $2$. These three possibilities are zero-slack; $46,56$ are not. The top triangle $012$ would have exactly three crossing tour edges (the second edge at 6, plus $14,25$), since the cost table gives positive slack on all other cross edges. A tour has even cut cardinality. Thus $c(T)\ge72+x_{06}$ by integrality. The avoiding tour $0,1,4,3,6,2,5,0$ costs $72$; the marked tour $0,4,1,2,5,3,6,0$ costs $73$. This proves $O=72<O_{06}=73$.

**INFERENCE · Strict underbid at the same size.** Double all costs and subtract one only on $06$, i.e. $c'=2c-\mathbf1_{06}$. All off-diagonal costs still lie in $[16,32]$, so this is a positive integer metric. A strict direct gain $g\ge1$ becomes $2g-1\ge1$. Every forced LP point changes cost to $2c\cdot x-1$, and the same primal and dual certify exactly $143$ (double the degree and bound multipliers; the forcing multiplier becomes $2\cdot1-1=1$). The best avoiding/marked tour costs are $144$ and $145$. So the minimum is seven even if a counterexample is required to have $L_e<O$, not just $L_e\le O$.

## 4. Independent exact replay and literature boundary

**SOURCE (this delivery).** Run **python -B verify-fixed.py.txt**. The verifier was written for these fixed matrices, using no imports from 0055 and no solver. It checks all 116,280 seven-edge subsets of $K_7$; enforcing degree two then connectivity gives 360 tours (120 marked, 240 avoiding). It checks all 480 marked-to-avoiding edge-set differences that remove two edges, with best-gain histogram $1:8,\ 3:20,\ 4:44,\ 8:48$. The integer-doubled primal is checked on all 63 representative shores (one of each complementary pair), all seven degree rows, and all bounds; the dual is checked on all 21 columns. The transformed metric and its gains and primal/dual equality were replayed separately on the same fixed tours. All results and run clocks are in [REPLAY.log](REPLAY.log).

**SOURCE (P1, replay).** As a negative control for confusing the premises, 0038's six-city metric has a strict 2-opt neighbor on all 24 marked tours, but a strict **direct** deletion only on 10. The replay recovered those counts and the tour minima $48,49$ by the same independent edge-subset method. 0038 reports $L_e=47$ on this smaller $X_2$ counterexample, and also gives a direct-deletion example at eight cities with $L_e<O$. Neither contradicts the least-size result here.

**SOURCE / INFERENCE (prior status).** Strict local-improvement elimination is established, and the six-city prism and the exact seven-city primal vector are published. The first row of Boyd's published $n=7$ catalog is **exactly** the primal above after changing labels from $1,\ldots,7$ to $0,\ldots,6$. The catalog has no cost vector, marked edge, or strict-deletion predicate. For example, in the marked order `0,6,1,4,3,5,2,0`, no other disjoint tour edge gives a strict gain in both reconnections, although the actual order admits a strict direct deletion (using `43`). The older sufficient two-reconnection rule is not the predicate in this note. The closest comparison found, Cook–Helsgaun–Hougardy–Schroeder §5.2.1, separates local elimination from LP reduced-cost elimination, not from the optimum of the *full, re-solved forced subtour LP* under $D_2$. **The seven-city minimum for that precise marked implication was not located in the primary sources searched.** This is not a claim of priority. See [REFERENCES.md](REFERENCES.md) for statement locations, access dates, search terms and limits.

**INFERENCE (scope).** The note is about one logical separation and its first possible size on complete, undirected graphs with the stated relaxation. It gives no running-time, tractability, generic edge-elimination rate or Euclidean claim, and it does not rule out eliminating the marked edge with stronger inequalities. **PROPOSED.** Keep both the equality and strict-underbid witnesses as regression cases if comparing local certificates with a forced subtour bound.

