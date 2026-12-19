# Three wider exclusions, complete symmetric TSP

**INFERENCE (hand proof, separately cross-checked).** Work on the original complete undirected graph on [n], with symmetric exact rational costs. Target e={u,v} of an unrestricted Hamiltonian cycle. Exclusion means absent from **every** global optimum. No triangle inequality, planar constraint, nonnegative cost, branch assumptions, or claim that a refusal proves edge membership.

**Shared fact.** For f={a,b} disjoint from e, remove e and f from a tour containing both. Exactly one of the two alternate matchings of their endpoints joins the two paths. If both alternate sums are strictly smaller than c(e)+c(f), this tour is suboptimal; we may omit f *when reasoning about optimal tours containing e*. The e-compatible graph H keeps every other edge, including ties and incident edges, by exact recomputation. Replacement tours need not stay in H or retain e. This uses the exact strict 0012 lemma.

## B: bounded two-city block relocation (n≥5)

Choose a city w not in e. Enumerate all unordered neighbor pairs {a,b} at w in H except {u,v}, which would close a triangle with e. For each pair the certificate chooses one of the following:

1. **Single step**: shortcut a-w-b to ab, then insert w on e. The exact condition is c(u,w)+c(w,v)+c(a,b) < c(u,v)+c(a,w)+c(w,b).
2. **Block step**: choose p∈{a,b} outside e, q the other. For every t∉{q,w,p} for which pt∈H and {q,t}≠e, remove the block w,p from the path q-w-p-t and reinsert it on e in the cheaper orientation. Require
```
c(q,t) + min(c(u,w)+c(p,v), c(u,p)+c(w,v))
  < c(u,v) + c(q,w) + c(p,t).
```
The direction p must be selected before the universal t check; insertion orientation can differ. The internal edge wp stays, so cancels. A t=q would close a triangle, and {q,t}=e would close a 4-cycle, neither possible in an n≥5 tour.

Any optimal tour containing e has one of the covered neighbor pairs. Under step 1, deleting w leaves a simple cycle with e retained: a,b cannot already be joined without that triangle. Under step 2 the actual continuation is one of the checked t. Removing the two block vertices leaves at least three vertices, with e retained; the same triangle/quadrilateral argument ensures the shortcut is legitimate. In both cases we then insert on e, remove e, and obtain a strictly cheaper tour. A single endpoint overlap is allowed because a removed edge reused in the final cycle cancels exactly. No valid tour is omitted by a vacuous row (the pattern was impossible by compatibility or cycle legality). Each actual gain must be strict.

**Checker facts.** Size, exact square symmetric costs and canonical target; distinct witness w; canonical tuple with precisely all compatible pairs, exact integer entries; each row uses either the single certificate marker or an allowed direction; recompute all eligible continuations and the best-orientation strict gain. There are no asserted fit or work scores. Block proposer is just one generation method.

**Dropped as standalone.** Full one-city coverage at w over compatible neighbor pairs is equivalent to 0012 at the same w. If any compatible wx disjoint from e remains, pairs {u,x} and {v,x} are both present and after cancellation force exactly both strict 0012 inequalities, contradicting compatibility. If no wx remains, the only pair {u,v} is impossible and both tests pass. Keep the single step as a useful branch of B, not as a new family or measured increment.

## C: cheap internal path obstructions

Let W=[n]−{u,v}, and G=H[W]. Deleting the two adjacent vertices u,v from any optimum containing e gives a path spanning W and using only G edges. If three distinct W vertices have degree ≤1 in G, or for an explicitly chosen S⊆W with |S|≤2 we have more than |S|+1 connected components of G−S, no spanning path exists. In a spanning path at most two vertices can have degree below two; deletion of |S| vertices from the path leaves at most |S|+1 segments. Extra G edges can only merge segments. The empty cut is allowed; empty graph means zero components. Isolated vertices already give 0012, but G can have multiple nontrivial components, excessive leaves or separators without an isolated vertex.

**Checker facts.** Recompute G from actual symmetric costs (non-strict matches remain in the graph). Check a sorted tuple of distinct W vertices. Check the actual three degrees or the exact component count and cut size. No inferred proof from connectivity alone.

**Dropped alternative.** Starting forced-degree propagation on all of H with e forced adds nothing once 0012 fails: every nonendpoint has some compatible internal neighbor in addition to u and v, so degree is at least three; each endpoint has all original incident edges, and one forced edge alone triggers no saturation. Projecting away u,v makes the obstruction visible.

## D: complete compatibility-path refutation (4≤n≤12 here)

The same necessary condition can be tested completely without costs in the search: initialize reachable singleton endpoint bits and, from every mask S and reachable endpoint i, append every compatible j∉S. Induct on |S|: a represented path can append exactly those neighbors, and every longer path can be obtained by removing its last vertex. The full-mask endpoint set is empty iff G has no spanning path. All e-to-W edges remain allowed, so a spanning path is equivalent to a cycle in H containing e (not to an optimal cycle in the original instance). D subsumes C logically. It is exact for this relaxation, not Held–Karp cost optimization and not a proof of edge membership when it succeeds in finding a path.

**Checker facts.** Rebuild G, accept only bound domain and empty supplementary certificate, recompute reachable masks and demand empty full-mask endpoint set. This checker uses a bottom-up recurrence; proposer uses memoized route search. Every open edge in the experiment retains a concrete path, not just the failure to find a proof. A path after omitting some hypothesized edge is for triage only, never evidence for an exclusion checker.

## Literature and what is new

**SOURCE (accessed 2026-12-19 UTC).** [Cook, Helsgaun, Hougardy and Schroeder, *Local elimination in the traveling salesman problem*, MPC 16 (2024), §1.1 Example 3 and §2.1.2 eqs. (1)–(2)](https://link.springer.com/article/10.1007/s12532-024-00262-y): witness-family coverage, two-disjoint-edge incompatibility and distinct-five-vertex single-point test. [Hougardy and Schroeder, 2014, §2 Lemma 1 and §4 Theorem 4.1, eq. (7)](https://arxiv.org/html/1402.7301): close-point elimination over target-compatible neighbors, with the target-endpoint overlap covered. [Babin, Deneault and Laporte, 2005 author report, pp.1,4 and Fig.1](https://citeseerx.ist.psu.edu/document?doi=9f07a0a3660a901b8f9daa9414f06a4797a5bb0e&repid=rep1&type=pdf#page=5), [JORS published version 2007](https://doi.org/10.1057/palgrave.jors.2602160): Or-opt segment insertion; not an all-optima claim. [Henning, Ananchuen and Kaemawichanurat, *Traceability of connected domination critical graphs*, Observation 1](https://www.sciencedirect.com/science/article/abs/pii/S0096300320304161): components after vertex removal as a standard necessary path condition. [Bellman, *Dynamic Programming Treatment of the Travelling Salesman Problem*, JACM 1962](https://doi.org/10.1145/321105.321111) gives subset/end recurrence for path costs; D uses the Boolean feasibility recurrence on the restricted graph.

**INFERENCE.** No new general TSP elimination theorem is claimed. The deliverable is a bounded certification policy with exact controls, its comparison on the pinned public B1 corpus, and a constructive description of which pair-compatible paths and local patterns remain. At most a new scoped arithmetic result about this dataset, not general speed, extrapolation, or novel Or-opt.
