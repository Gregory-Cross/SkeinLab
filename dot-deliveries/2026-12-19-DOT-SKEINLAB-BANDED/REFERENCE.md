# Independent minimum tour reference

The input is a simple undirected graph, not a metric closure and not a
frontier sweep. Its text gives n on its own line, followed by one zero-based
u v integer_weight triple for every original edge. The solver has no input for
the candidate algorithm's costs, paths, orders, upper bounds, or decisions.

## Bound proof

A Hamilton cycle uses exactly two root-incident edges. Removing those
two edges and the fixed root gives a spanning path on the remaining
vertices, hence a spanning tree. Thus it belongs to the set of 1-trees
respecting every forced and forbidden edge of its search node.

Use vertex prices p and adjusted edge weights 128w(uv)+p(u)+p(v).
A cycle has adjusted cost exactly 128w(H)+2 sum(p), since each vertex
has degree two. The exact minimum 1-tree can be found by two disjoint
minimizations: minimum spanning tree away from the root and two
least-cost eligible edges at the root, respecting the mandatory edges
in both. Away from the root, contract the mandatory forest; Kruskal on
the contracted graph gives a minimum extension by the cut/exchange
property. A mandatory cycle, deficient root edge count, or failure to
connect the non-root vertices makes the constrained relaxation empty.
Therefore its adjusted minimum minus 2 sum(p) is a valid lower bound
on 128 times the original objective. The choice of p affects strength
but not correctness; the implementation's subgradient is only a heuristic.

For a validated incumbent U, prune only if this scaled bound is
strictly greater than 128(U−1), which rules out every strictly better
integer cost without using floating point. If a minimum 1-tree has
degree two everywhere then it is connected and 2-regular, hence is a
Hamilton cycle. Its original cost attains the lower bound and solves
that node. Every recorded tour is independently recosted from the
unmodified edge list before becoming an upper bound.

## Search proof

Vertex degree two forces remaining decisions once two incident edges
are mandatory or only two are available. A forced proper cycle cannot be
extended. No free edge may close a forced proper path into a cycle. For
any proper component of the forced graph, every spanning cycle must use
at least two edges across its cut, so fewer makes a node impossible and
exactly two forces both. These are necessary conditions only.

If no such check or 1-tree settles the node, its selected minimum
1-tree is not a cycle, so some vertex has degree >2 (the mean degree is
2). Such a vertex has at least one incident undecided edge in that
1-tree. The two recursive children that respectively exclude and force
that edge partition all tours allowed by the node. Each branch fixes one
additional decision and never undoes earlier decisions on that branch.
A completed search therefore proves the optimum or the absence of a
tour. The reference assumes a simple undirected cycle has length >=3.

Clock or node exhaustion produces only status cap and counters. It emits
no cost or tour for a partially searched graph. For exact status, tour
length and order, edge presence, and sum are checked independently of
the relaxation. check_controls.py additionally uses a separate subset
recurrence (rooted path endpoints/live vertex masks) to cross-check
costs or nonexistence on predeclared small controls.

## Interface

`g++ -std=c++17 -O2 -Wall -Wextra -pedantic exact_ref.cpp -o exact_ref`
`exact_ref [file|-] [wall_ms=25000] [node_cap=3000000]`

Status JSON: exact (cost and tour), infeasible, cap. Malformed input
returns exit status 2 rather than a mathematical result. Supported
integer weights are in [−10^12,10^12], and n<=63. Any incumbent sum has
absolute value at most 63×10^12. Each price is clamped to 2^44 and each
adjusted edge costs at most 128×10^12+2×2^44 in magnitude.
A full 1-tree has at most 63 edges, so even before cancellation the
scaled lower-bound magnitude is below 1.3×10^16. Thus signed 64-bit
integer additions, products used here, and sentinels have ample room.
